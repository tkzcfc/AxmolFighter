"""普通一人队时长敏感性。默认只写同名 CSV，--check 只读比对。"""

import argparse
import csv
import io
from collections import Counter
from pathlib import Path

from 装备换代试算 import SOURCES
from 逐级经验与双路线试算 import (ACCEPT, CAP, DAILY, OUTPUT as XP_CSV, RUN_SECONDS,
                              SUBMIT, Progress, check, compare, days, make_steps)


TARGETS = (10, 30, 50, 70, 90, CAP)  # 角色首次达到这些等级时截账，不按图号截断。
PACES = {'快': 120, '中': RUN_SECONDS, '慢': 240}  # 成功整轮现实秒数；定价仍从上游读。
FAIL_EVERY = 10       # 按全程成功局序，每逢其倍数就在该胜局前插一场失败。
SWAP = 20             # 一件装备在城镇比较、换上及确认的额外秒数。
MAIN = '主线一次'     # 顺推且选做全部经验任务和给装任务。
GRIND = '逐级纯刷'    # 不接任务，每步按逐级表刷到升级。
PUSH = '推图优先'     # 不接任务，先过完所有图，再重复末图。
OUTPUT = Path(__file__).with_suffix('.csv')


def inputs():
    """只取稳定逐级账和主线任务计划；不读装备或交叉验收的生成结果。"""
    steps = make_steps()
    with XP_CSV.open(encoding='utf-8-sig', newline='') as stream:
        rows = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(stream)]
    check(rows == compare(steps), 'Experience CSV is out of sync')
    gifts = {}  # 键为经验任务的编排步，不是关序、实际交付次数或角色等级。
    for base, tasks in SOURCES.items():
        for slot, task in enumerate(tasks):
            check(task in steps and task not in gifts, 'Invalid equipment task')
            gifts[task] = slot, base
    check(len(gifts) == 33, 'Unexpected task plan')
    return steps, rows, gifts


def schedule(route, source):
    """按首次到账的实际顺序排动作。只算成功局；失败不改变进度，由计时层插入。"""
    steps, rows, gifts = source
    p = Progress()
    facts = set()      # 本人普通难度实际通关的样本序号。三条路线均主动顺推。
    submitted = set()  # 本人已成功交付的经验任务；纯刷和推图优先始终为空。
    claimed = set()    # 本人已交付的独立给装任务，按关联经验任务防重。
    worn = {}          # 主线任务实装样本；压力路线不预支随机地面件。
    actions = []       # 按发生次序排列的不可拆现实动作，阶段只取此前的前缀。
    reached = []
    for r in rows:
        node, last = r['起始级'], r['末关序']
        if route == MAIN:
            check(p.level >= r['段首级'], 'Locked task segment')
            actions.append('经验接取')
        count = r['纯刷本步总局数' if route == GRIND else '主线本步局数']
        offset = 0
        while offset < count or (route == PUSH and node == CAP - 1 and p.level < CAP):
            number = min(r['首关序'] + offset, last)
            check(p.level < CAP and (number == 1 or number in facts or number - 1 in facts),
                  f'Invalid sequential route at map {number}')
            first = number not in facts
            facts.add(number)
            offset += 1
            actions.append('胜局')
            p.runs += 1
            p.gold += r['每局固定金币']
            p.dungeon += r['每局经验']
            p.grant(steps, r['每局经验'])
            if route == MAIN and first and number == last:
                actions.append('经验交付')
                submitted.add(node)
                p.quests += r['每步任务额外经验']
                p.grant(steps, r['每步任务额外经验'])
            # 先截到级时刻；之后另办给装任务，绝不由胜局或到级直接发装备。
            if len(reached) < len(TARGETS) and p.level >= TARGETS[len(reached)]:
                check(p.level == TARGETS[len(reached)], 'Skipped milestone')
                check(p.dungeon + p.quests == rows[p.level - 2]['到达级累计所需'] + p.carry + p.excess,
                      'Experience ledger mismatch')
                reached.append(p.level)
                yield actions.copy(), {
                    '路线': route, '到达级': p.level, '到级关序': number, '不同图数': len(facts),
                    '成功局': p.runs, '其中复刷': p.runs - len(facts), '副本应发经验': p.dungeon,
                    '任务应发经验': p.quests, '本级余量': p.carry, '满级未计': p.excess, '固定金币': p.gold,
                    '地面实取件': 0, '主线给装实领件': len(claimed),
                }
            if node in submitted and node in gifts and node not in claimed:
                slot, base = gifts[node]
                actions.extend(('给装接取', '给装交付'))
                claimed.add(node)
                # 假设本职业有格、确认领到且满足该件穿戴条件，不由基础档推导穿戴级。
                check(worn.get(slot, 0) < base, 'Duplicate or regressive gear')
                actions.append('换装')
                worn[slot] = base
        if route != PUSH:
            prefix = '主线' if route == MAIN else '纯刷'
            check((p.level, p.runs, p.gold) == (node + 1, r[prefix + '累计局数'], r[prefix + '累计金币']),
                  f'Upstream mismatch at {node}')
    check(tuple(reached) == TARGETS and actions.count('换装') == len(claimed) ==
          (len(gifts) if route == MAIN else 0) and claimed <= submitted,
          'Incomplete milestones or equipment')
    check(len(facts) == 256 and p.runs == {MAIN: 256, GRIND: 411, PUSH: 358}[route], 'Route changed')
    check(actions.count('经验交付') == (len(rows) if route == MAIN else 0) and
          actions.count('给装交付') == len(claimed), 'Task count mismatch')
    if route == PUSH:
        check(p.gold == rows[-1]['主线累计金币'] +
              (p.runs - len(facts)) * rows[-1]['每局固定金币'], 'Push assumptions changed')


def timed(actions, ledger, pace, win):
    """只变局长，不改动作顺序、成功数、资格、供给和定价。每场失败单独占一个动作。"""
    loss = win * 2 // 3  # 含失败退出及重新可开局，成功重试已在胜局中。
    seconds = {'胜局': win, '经验接取': ACCEPT, '经验交付': SUBMIT,
               '给装接取': ACCEPT, '给装交付': SUBMIT, '换装': SWAP}
    counts = Counter(actions)
    blocks = []
    wins = 0
    for action in actions:
        if action == '胜局':
            wins += 1
            if wins % FAIL_EVERY == 0:
                blocks.append(loss)
        blocks.append(seconds[action])
    failures = wins // FAIL_EVERY
    check(wins == ledger['成功局'] and len(blocks) == len(actions) + failures, 'Attempt mismatch')
    check(counts['给装交付'] == counts['换装'] and (ledger['路线'] == MAIN or
          not (counts['换装'] or counts['经验交付'])), 'Unexpected equipment or task time')
    for kind in ('经验', '给装'):
        check(counts[kind + '接取'] == counts[kind + '交付'], 'Unpaired handoff')
    tasks = counts['经验交付'] * (ACCEPT + SUBMIT)
    gear = counts['给装交付'] * (ACCEPT + SUBMIT)
    swaps = counts['换装'] * SWAP
    total = wins * win + failures * loss + tasks + gear + swaps
    check(total == sum(blocks), 'Overlapping time charges')
    return {
        '节奏': pace, **ledger, '失败局': failures, '总尝试': wins + failures,
        '单胜秒': win, '单败秒': loss, '成功秒': wins * win, '失败秒': failures * loss,
        '经验任务笔': counts['经验交付'], '经验交接秒': tasks, '给装任务笔': counts['给装交付'],
        '给装交接秒': gear, '换装件': counts['换装'], '城镇换装秒': swaps, '累计秒': total,
        '累计时分秒': f'{total // 3600:02}:{total // 60 % 60:02}:{total % 60:02}',
        **{f'每日{minutes}分到达日': days(blocks, minutes) for minutes in DAILY},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify existing CSV without writing')
    args = parser.parse_args()
    source = inputs()
    paths = [sample for route in (MAIN, GRIND, PUSH) for sample in schedule(route, source)]
    rows = [timed(actions, ledger, pace, win) for pace, win in PACES.items() for actions, ledger in paths]
    check(len({(r['节奏'], r['路线'], r['到达级']) for r in rows}) == len(rows) == 54, 'Missing samples')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue().encode('utf-8')
    if args.check:
        check(data == OUTPUT.read_bytes(), 'Duration CSV differs')
    else:
        OUTPUT.write_bytes(data)
    for r in rows:
        if r['到达级'] == CAP:
            print(r['节奏'], r['路线'], r['累计时分秒'], *(r[f'每日{m}分到达日'] for m in DAILY))
    print('OK:', len(rows), 'duration samples')


if __name__ == '__main__':
    main()
