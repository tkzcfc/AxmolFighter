"""普通难度离线交叉验收。默认生成同名段首摘要；--check 只比对已有摘要。"""

import argparse
import csv
import io
from itertools import product
from pathlib import Path

from 逐级经验与双路线试算 import CAP, GOLD, JUMP_FROM, JUMP_TO, Progress, check, compare, make_steps
from 装备换代试算 import (BANDS, EMPTY, SLOTS, SOURCES, TASK_COUNT, TRIAL_RANKS, entry_gear,
                        equipment_bonus, read_samples)
from 怪物成长试算 import JOBS, sample


ROOT = Path(__file__).resolve().parent
KILL = '主通道击杀次数含致死击'
SURVIVE = ('物理不倒次数', '魔法不倒次数')
NORMAL = '普通'


def inputs():
    """验上游表与生成函数同版。直接取逐级 CSV 的关序、段首、局数和收入，计价另查装备基础级。"""
    steps = make_steps()
    with (ROOT / '逐级经验与双路线试算.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]
    check(rows == compare(steps), 'Experience CSV is out of sync')
    heads = {r['首关序']: r['段首级'] for r in rows if r['起始级'] == r['段首级']}
    check(len(heads) == 11 and heads.get(1) == 1 and 2 not in heads, 'Unexpected segment layout')
    check(len(rows) == TASK_COUNT and SOURCES[1] == (5, 6, 7), 'Unexpected task schedule')
    offers = {}  # 键仅表示经验任务编排位置，值是可另交付的主线装备；不能用于查图掉落。
    for base, nodes in SOURCES.items():
        check(len(nodes) == len(SLOTS), 'Missing source slot')
        for slot, node in enumerate(nodes):
            check(1 <= node <= len(rows) and node not in offers, f'Invalid task position at {node}')
            offers[node] = slot, base
    prices = {}
    with GOLD.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            base = int(r['level'])
            cost = sum(int(r[f'costPlus{i}']) for i in (1, 2, 3))
            check(base not in prices and cost == int(r['costToPlus3']) > 0, 'Invalid upgrade price')
            prices[base] = cost
    return steps, rows, heads, offers, prices


def allowed(heads, facts, level, number, difficulty=NORMAL):
    """首进和重刷都查本角色的准确前置。本关孤立记录不替代前关，等级只放行后续普通段首。"""
    if number == 1:
        return True
    # 仅此样本连续编排；正式前关取明确配置的目标，不对 Copy 编号做减法。
    previous = (number - 1, difficulty) in facts
    if number == 2:
        return previous
    return previous or (difficulty == NORMAL and number in heads and level >= heads[number])


def gate_checks(heads, last):
    """逐图交叉前关、本关、异难度前关及无关段事实。对照表顺序为（未到未过、未到已过、到级未过、到级已过）。"""
    previous_only = (False, True, False, True)
    dual_entry = (False, True, True, True)
    total = 0
    for difficulty, other in ((NORMAL, '其他'), ('其他', NORMAL)):
        check(allowed(heads, set(), 1, 1, difficulty), 'First map must be open')
        for number in range(2, last + 1):
            threshold = heads.get(number, 30)  # 非段首用 30 级作干扰值，不能形成等级通路。
            table = dual_entry if difficulty == NORMAL and number > 2 and number in heads else previous_only
            unrelated = next(n for n in heads if n > 1 and abs(n - number) > 1)
            for level in (threshold - 1, threshold, CAP):
                for prev, current, wrong, distant in product((False, True), repeat=4):
                    facts = set()
                    if prev:
                        facts.add((number - 1, difficulty))
                    if current:
                        facts.add((number, difficulty))
                    if wrong:
                        facts.add((number - 1, other))
                    if distant:
                        facts.add((unrelated, difficulty))
                    expected = table[2 * (level >= threshold) + prev]
                    original = facts.copy()
                    check(allowed(heads, facts, level, number, difficulty) == expected and facts == original,
                          f'Gate mismatch: {number}, {difficulty}, level {level}, {original}')
                    total += 1
    print('开图真值表（另验首关）', total)

    # “本人已交”指独立常驻转职任务；主线已交不能代替。19 级已交为边界注入。
    for level, submitted, expected in ((19, False, ()), (19, True, ()),
                                       (20, False, ()), (20, True, ('甲', '乙'))):
        branches = ('甲', '乙') if level >= 20 and submitted else ()
        check(branches == expected, 'Unexpected branch eligibility')
        check(allowed(heads, set(), level, 20) == (level == 20) and
              allowed(heads, {(19, NORMAL)}, level, 20) and not allowed(heads, {(2, NORMAL)}, level, 2)
              and allowed(heads, {(1, NORMAL)}, level, 2), 'Profession affected map eligibility')


def fight(data, player_level, map_level, gear, profile, rank):
    """角色取入场实际等级；怪物只取图所属编排步，均不读取强化压力账。"""
    hero = data[player_level, profile, rank][0]
    monster = data[map_level, profile, rank][1]
    bonus = equipment_bonus(*gear)
    equipped = {k: v + bonus.get(k, 0) for k, v in hero.items()}
    return sample(player_level, profile, equipped, rank, monster)


def submit_gear(task, submitted, delivered, offers):
    """本人另交给装任务且验包成功才返回入包件，不负责穿戴；未交经验任务或重送不发。"""
    if task not in submitted or task in delivered or task not in offers:
        return None
    delivered.add(task)
    return offers[task]


def replay(inputs_, data, main):
    """两条成功路径各走一遍；每局分别代入三职业及两个假想目标，奖励不按对照数翻倍。"""
    steps, rows, heads, offers, prices = inputs_
    prefix = '主线' if main else '纯刷'
    route = prefix if main else '纯刷零实取无换装压力'
    p, facts, gear = Progress(), set(), list(EMPTY)
    submitted, delivered = set(), set()
    spent, payments, fights = 0, [], []
    for task, r in enumerate(rows, 1):
        node, first, last = r['起始级'], r['首关序'], r['末关序']
        count = r['主线本步局数' if main else '纯刷本步总局数']
        check(p.level == node and tuple(gear) == (entry_gear(task) if main else EMPTY),
              f'Invalid entry at step {node}')
        for offset in range(count):
            number = min(first + offset, last)
            check(allowed(heads, facts, p.level, number), f'Locked map {number}')
            for profile in JOBS:
                for rank in TRIAL_RANKS:
                    hit = fight(data, p.level, node, gear, profile, rank)
                    fights.append((number, rank, hit))
            # 从这里起假设本人本局成功，固定金币全部到账，重刷不重复交任务或再换同档样本。
            before = p.gold
            facts.add((number, NORMAL))
            p.runs += 1
            p.gold += r['每局固定金币']
            p.dungeon += r['每局经验']
            p.grant(steps, r['每局经验'])
        if main:
            # 这里单独模拟本人逐项交付。仅有地图通关、尚未交任务时不得发装备。
            check((last, NORMAL) in facts and submit_gear(task, submitted, delivered, offers) is None,
                  'Map clear incorrectly granted gear')
            p.quests += r['每步任务额外经验']
            p.grant(steps, r['每步任务额外经验'])
            submitted.add(task)
            if task in offers:
                slot, base = submit_gear(task, submitted, delivered, offers)
                check(submit_gear(task, submitted, delivered, offers) is None, 'Duplicate task grant')
                gear[slot] = base  # 另假定已成功换上，下一局才计入。
                spent += prices[base]
                payments.append((task, p.gold * 4 // 5 - spent, before * 4 // 5 - spent))
        expected = (r['到达级'], r[prefix + '累计局数'], r[prefix + '累计金币'],
                    0 if main else r['纯刷本步末余量'], 0 if main else r['纯刷满级未计'])
        check((p.level, p.runs, p.gold, p.carry, p.excess) == expected, f'Ledger mismatch at {node}')
        check(p.dungeon == r['主线累计副本经验' if main else '纯刷累计应发经验'] and
              p.quests == (r['主线累计任务经验'] if main else 0), 'Experience source mismatch')
    check(len(facts) == 256 and p.runs == (256 if main else 411) and p.level == CAP, 'Route incomplete')
    if main:
        check(delivered == set(offers) and len(payments) == 33 and min(x[2] for x in payments) >= 0,
              'Upgrade budget failed')
    else:
        check(not submitted and not delivered and not payments and not spent and tuple(gear) == EMPTY,
              'Unexpected equipment on zero-pickup route')
    check(len(fights) == p.runs * len(JOBS) * len(TRIAL_RANKS), 'Incomplete combat samples')
    print(route, '局/图/金币/满级未计/累计+3', p.runs, len(facts), p.gold, p.excess, spent)
    if payments:
        print('最小预算余量(任务进度,含最近局,不含最近局)', min(payments, key=lambda x: x[1]),
              '不含最近局最小值', min(x[2] for x in payments))
    for rank in TRIAL_RANKS:
        for field in (KILL, *SURVIVE):
            values = [(h[field], n, h['职业']) for n, k, h in fights if k == rank]
            print(route, rank, field, '最小/最大(次,关序,职业)', min(values), max(values))


def next_map(steps, heads, node, level):
    """从零图打完首步的新图各一次，不交任务、不刷级、不预设取得任何装备。"""
    p, facts = Progress(level=level), set()
    step = steps[node]
    for n in range(step.first, step.last + 1):
        check(allowed(heads, facts, p.level, n), f'Blocked opening at {n}')
        facts.add((n, NORMAL))
        p.grant(steps, step.xp)
    check(allowed(heads, facts, p.level, steps[node + 1].first), 'Blocked following step')
    check(len(facts) == step.count and (node == 1 or not allowed(heads, facts, p.level, 2)),
          'Opening filled an earlier gap')
    return p.level


def outpost_checks(steps, heads, data):
    """每次从零历史开始，空装与外部预置旧装只作面板对照，不由关卡生成。"""
    for worn in (EMPTY, (20, 20, 20), (None, 20, 20)):
        p, facts = Progress(level=32), set()
        hits = []
        for node in (30, 31, 32):
            step = steps[node]
            for n in range(step.first, step.last + 1):
                check(allowed(heads, facts, p.level, n), f'Outpost blocked at {n}')
                counts = {fight(data, p.level, node, worn, profile, NORMAL)[KILL] for profile in JOBS}
                check(len(counts) == 1 and (worn[0] is not None or counts == {5}), f'Unexpected hit count at {n}')
                hits.append((n, p.level, counts.pop()))
                facts.add((n, NORMAL))
                p.grant(steps, step.xp)
        check([level for _, level, _ in hits] == [32, 32, 32, 32, 33] and (p.level, p.carry) == (33, 698),
              'Outpost experience mismatch')
        check(all(allowed(heads, facts, p.level, n) for n in range(30, 36)) and
              not allowed(heads, facts, p.level, 2), 'Outpost equipment or replay mismatch')
        print('前哨固定面板/各图(关序,玩家级,单怪击数)', worn, hits)


def jump_checks(inputs_, data):
    """逐段重置为零图。等级门槛验差一级、恰好和跨级；压力对照不写入装备或战果。"""
    steps, rows, heads, _, _ = inputs_
    p = Progress(level=JUMP_FROM)
    jump = sum(steps[i].need for i in range(JUMP_FROM, JUMP_TO))
    p.grant(steps, jump)
    start = steps[p.level].segment
    target = steps[start].first
    check((p.level, p.carry, p.gold, target) == (32, 0, 0, 30), 'Unexpected jump')
    serial = sum(r['不同关数'] * r['每局实际秒'] for r in rows if r['起始级'] < start)
    check(serial == 87 * 60, 'Unexpected serial detour')
    print('跳级经验/落点级/目标关序/串行反例秒', jump, p.level, target, serial)
    # 只认本次目标图，未给被跳过的关发任何历史、金币、经验或装备。
    facts = set()
    check(allowed(heads, facts, p.level, target) and not allowed(heads, facts, p.level, target + 1),
          'Invalid direct entry')
    check(not facts and not allowed(heads, {(2, NORMAL)}, p.level, 2), 'Isolated second clear bypassed gate')
    facts.add((target, NORMAL))
    p.grant(steps, steps[start].xp)
    p.gold += steps[start].gold
    check((p.level, p.carry, p.gold) == (32, 390, 1018) and facts == {(30, NORMAL)}, 'Invalid direct rewards')
    check({n for n in range(1, 33) if allowed(heads, facts, p.level, n)} == {1, 10, 20, 30, 31},
          'Invalid post-jump history or replay')
    print('仅通关目标图后 等级/余量/金币/已通', p.level, p.carry, p.gold, facts)
    p.grant(steps, steps[start].task)
    check((p.level, p.carry, p.gold, facts) == (32, 624, 1018, {(30, NORMAL)}), 'Task changed map facts')
    print('另交本步经验任务后 等级/余量', p.level, p.carry)
    outpost_checks(steps, heads, data)

    summary = []
    cases = [(number, node, node) for number, node in heads.items()]
    cases.append((target, start, JUMP_TO))
    for number, node, level in cases:
        old = (max((base for base in BANDS if base < node), default=None),) * len(SLOTS)
        after = next_map(steps, heads, node, level)
        check(allowed(heads, set(), level, number), 'Empty history rejected')
        check(len(set(old)) == 1, 'Expected a single prior band at segment start')
        for profile, (job, _) in JOBS.items():
            for rank in TRIAL_RANKS:
                regular = fight(data, node, node, old, profile, rank)
                bare = fight(data, level, node, EMPTY, profile, rank)
                same = fight(data, level, node, old, profile, rank)
                # 漏掉某件就留空，不以装备档位、跳级或通关事实自动填回。
                missing = []
                for i in range(len(SLOTS)):
                    gear = list(old)
                    gear[i] = None
                    missing.append(fight(data, level, node, gear, profile, rank))
                check(same[KILL] <= missing[0][KILL] == bare[KILL] and
                      all(bare[k] <= x[k] <= same[k] for x in missing for k in SURVIVE), 'Missing gear mismatch')
                row = {'段首级': node, '关序': number, '本步末关序': steps[node].last, '玩家级': level,
                       '职业': job, '假想目标': rank, '假设旧装基础级': old[0], '同级假设旧装击数': regular[KILL]}
                for label, result in [('空装', bare), ('同玩家级旧装', same)]:
                    row[label + '单击'] = result['玩家主通道单击']
                    row[label + '击数'] = result[KILL]
                    for field in SURVIVE:
                        row[label + field] = result[field]
                row['漏武器击数'] = missing[0][KILL]
                for slot, result in zip(SLOTS[1:], missing[1:]):
                    for field in SURVIVE:
                        row['漏' + slot + field] = result[field]
                row['次步玩家级'] = after
                row['次步图级'] = node + 1
                row['次步仍空装击数'] = fight(data, after, node + 1, EMPTY, profile, rank)[KILL]
                row['次步假设旧装击数'] = fight(data, after, node + 1, old, profile, rank)[KILL]
                check(row['次步仍空装击数'] >= row['次步假设旧装击数'], 'Unexpected weapon penalty')
                summary.append(row)
    check(len({(r['段首级'], r['玩家级'], r['职业'], r['假想目标']) for r in summary}) == len(summary) == 72,
          'Missing or repeated jump samples')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing')
    args = parser.parse_args()
    sources, data = inputs(), read_samples()
    gate_checks(sources[2], sources[1][-1]['末关序'])
    for main_route in (True, False):
        replay(sources, data, main_route)
    rows = jump_checks(sources, data)
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    result = buf.getvalue().encode('utf-8')
    path = Path(__file__).with_suffix('.csv')
    if args.check:
        check(result == path.read_bytes(), 'Segment CSV differs')
    else:
        path.write_bytes(result)
    print('OK:', len(rows), 'segment samples')


if __name__ == '__main__':
    main()
