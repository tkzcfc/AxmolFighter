"""独立段首起档。只写同名 CSV；--check 逐字节比对，不写文件。"""

import argparse
import csv
import io
from pathlib import Path

from 成长路线交叉验收 import KILL, NORMAL, SURVIVE, allowed, fight, inputs, submit_gear
from 满级节奏对照 import MAIN, PACES, PUSH, SWAP, timed
from 怪物成长试算 import JOBS
from 装备换代试算 import BANDS, EMPTY, SLOTS, read_samples
from 逐级经验与双路线试算 import JUMP_TO, Progress, check


TASK = '另交给装任务'
XP_ONLY = '只交经验任务'
BARE = '纯刷零实取无换装压力'
# 两份外部实取记录只用于窗口末的穿戴对照，和地图、段级、任务进度无关；不模拟随机抽取。
OBSERVED = {'随机实取武器对照': (0, 1), '随机实取防具对照': (1, 1)}
PLANS = (TASK, XP_ONLY, BARE, *OBSERVED)
OUTPUT = Path(__file__).with_suffix('.csv')


def route(source, data, band, level, profile, plan):
    steps, rows, heads, offers, _ = source
    # 观察首段七步、其余段三步及紧接的一图。按经验表顺序定位任务计划，不借跳过的提交历史。
    segment = [(pos, steps[r['起始级']]) for pos, r in enumerate(rows, 1) if r['段首级'] == band]
    width = 7 if band == 1 else 3
    window, following = segment[:width], segment[width][1]
    first = window[0][1].first
    check(heads[first] == band <= level, 'Invalid opening')
    p, facts, actions = Progress(level=level), set(), []
    with_tasks = plan in (TASK, XP_ONLY)
    submitted, delivered = set(), set()
    worn, milestones = list(EMPTY), []
    opening_hits, incoming = [], []
    empty_runs = weaponless = 0

    def clock():
        # 中档计时器只接受成对任务动作。外部实取不伪造接交，换装时间单独加一次。
        ledger = {'路线': MAIN if with_tasks else PUSH, '成功局': p.runs}
        result = timed(actions, ledger, '中', PACES['中'])
        return result['累计秒'] + (len(milestones) * SWAP if plan in OBSERVED else 0), result['失败局']

    def win(step, number):
        nonlocal empty_runs, weaponless
        check(allowed(heads, facts, p.level, number) and (number, NORMAL) not in facts,
              f'Locked or repeated map {number}')
        hit = fight(data, p.level, step.level, worn, profile, NORMAL)
        empty_runs += tuple(worn) == EMPTY
        weaponless += worn[0] is None
        if number <= (5 if band == 1 else window[0][1].last):
            check(tuple(worn) == EMPTY, 'Borrowed opening equipment')
            opening_hits.append(hit[KILL])
            incoming.append(tuple(hit[k] for k in SURVIVE))
        facts.add((number, NORMAL))
        actions.append('胜局')
        p.runs += 1
        p.gold += step.gold
        p.dungeon += step.xp
        p.grant(steps, step.xp)
        return hit

    def equip(item):
        slot, base = item
        check(worn[slot] is None, 'Duplicate slot in trial')
        received = clock()[0]
        if plan == TASK:
            actions.extend(('给装接取', '给装交付', '换装'))
            received = clock()[0] - SWAP
        # 假定本人验包成功且满足穿戴条件；实取对照只知道核包时刻，不倒推战中拾取时点。
        worn[slot] = base
        milestones.append((SLOTS[slot], received, received + SWAP))
        check(clock()[0] == received + SWAP, 'Swap timing mismatch')

    for pos, step in window:
        if with_tasks:
            actions.append('经验接取')
        for number in range(step.first, step.last + 1):
            win(step, number)
        if with_tasks:
            actions.append('经验交付')
            submitted.add(pos)
            p.quests += step.task
            p.grant(steps, step.task)
            if plan == TASK and pos in offers:
                equip(submit_gear(pos, submitted, delivered, offers))

    if plan in OBSERVED:
        equip(OBSERVED[plan])
    check(len(delivered) == (3 if plan == TASK else 0) and delivered <= submitted,
          'Missing or unsolicited task gear')
    check(len(milestones) == len(delivered) + int(plan in OBSERVED), 'Unexpected item history')
    if band == 100:
        check(first == 217 and len(opening_hits) == 4, 'Late opening changed')
    before = clock()[0]
    next_level = p.level
    boss = fight(data, p.level, following.level, worn, profile, '首领')
    normal = win(following, following.first)
    total, losses = clock()
    # 观察末图不再接任务。用上游逐级 CSV 反核本段，最后一步只结算一图。
    ledger = [rows[pos - 1] for pos, _ in window]
    check(facts == {(n, NORMAL) for n in range(first, following.first + 1)} and p.runs == len(facts),
          'Invalid history')
    check(p.gold == sum(r['主线本步金币'] for r in ledger) + following.gold, 'Gold mismatch')
    check(p.dungeon == sum(r['主线本步副本经验'] for r in ledger) + following.xp and
          p.quests == sum(rows[pos - 1]['每步任务额外经验'] for pos in submitted) and
          p.dungeon + p.quests == sum(steps[n].need for n in range(level, p.level)) + p.carry and
          not p.excess, 'XP mismatch')
    item, received, equipped = milestones[0] if milestones else (None, None, None)
    full = milestones[2] if None not in worn else (None, None, None)
    return {
        '段首级': band, '起档级': level, '职业': JOBS[profile][0], '路径': plan,
        '首图': first, '开场空装图数': len(opening_hits), '逐图普通单怪击数': '/'.join(map(str, opening_hits)),
        '开场最低物理不倒': min(x[0] for x in incoming), '开场最低魔法不倒': min(x[1] for x in incoming),
        '累计空装胜局': empty_runs, '累计无武器胜局': weaponless, '经验任务笔': len(submitted),
        '给装任务笔': len(delivered), '地面实取件': int(plan in OBSERVED), '换装件': len(milestones),
        '首件': item, '首件核包秒': received, '首件穿好秒': equipped,
        '三件核包秒': full[1], '三件穿好秒': full[2],
        '下一图': following.first, '下一图怪级': following.level, '下一图入场级': next_level,
        **{slot + '实装档': base for slot, base in zip(SLOTS, worn)}, '下一图前累计秒': before,
        '下一图普通单击': normal['玩家主通道单击'], '下一图普通击数': normal[KILL],
        '下一图首领靶击数': boss[KILL], '首领靶物理不倒': boss[SURVIVE[0]], '首领靶魔法不倒': boss[SURVIVE[1]],
        '累计胜局': p.runs, '累计败局': losses, '副本经验': p.dungeon, '任务经验': p.quests,
        '累计经验': p.dungeon + p.quests, '累计金币': p.gold, '结算级': p.level, '本级余量': p.carry, '累计秒': total,
    }


def generate():
    source, data = inputs(), read_samples()
    cases = [(band, band) for band in BANDS] + [(source[0][JUMP_TO].segment, JUMP_TO)]
    rows = [route(source, data, band, level, profile, plan)
            for band, level in cases for profile in JOBS for plan in PLANS]
    keys = {(r['段首级'], r['起档级'], r['职业'], r['路径']) for r in rows}
    check(len(keys) == len(rows) == 180, 'Missing or duplicate cases')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing')
    args = parser.parse_args()
    rows = generate()
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content = stream.getvalue().encode('utf-8')
    if args.check:
        check(OUTPUT.read_bytes() == content, 'Supply CSV differs')
    else:
        OUTPUT.write_bytes(content)
    print('OK:', len(rows), 'supply samples')


if __name__ == '__main__':
    main()
