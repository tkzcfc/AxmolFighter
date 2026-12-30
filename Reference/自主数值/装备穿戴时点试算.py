"""按主线逐胜经验重放 33 笔可选给装，默认只写同名 CSV，--check 只读复核。"""

import argparse
import csv
import io
from dataclasses import dataclass
from pathlib import Path

import 满级节奏对照 as pace
from 装备换代试算 import BANDS, SLOTS, SOURCES, TASK_COUNT
from 逐级经验与双路线试算 import CAP, Progress, check


OUTPUT = Path(__file__).with_suffix('.csv')
# 同一类每档都试给同一部位，才能比较下一件的替换时点。不是正式物品或入池配置。
POSITIONS = {'武器': '武器', '防具': '衣服', '首饰': '项链'}
CASES = ('同基础档', '低3级', '低5级')
# 仅供离线逐件填 LevelAtLeast 的三组试值。同档三件取同一组，不是运行时派生条件。
WEAR = {
    1: (1, 1, 1), 10: (10, 7, 5), 20: (20, 17, 15), 30: (30, 27, 25),
    40: (40, 37, 35), 50: (50, 47, 45), 60: (60, 57, 55), 70: (70, 67, 65),
    80: (80, 77, 75), 90: (90, 87, 85), 100: (100, 97, 95),
}


@dataclass(frozen=True)
class Win:
    number: int          # 本人累计有效胜局，不含失败尝试。
    entry: int           # 此胜入场时的等级，禁止倒借结算后的升级。
    after_clear: int     # 本局副本经验到账后，交本步经验任务前。
    after_task: int      # 若是本步末胜则含随后交付的任务经验，否则与上一项相同。


def replay(source):
    """任务用逐级表的编排顺序寻址，人物等级仅由两类到账事件推进。"""
    steps, ledger, gifts = source
    p = Progress()
    wins, receipts, actions = [], {}, []
    for node, row in enumerate(ledger, 1):
        check(p.level >= row['段首级'], f'Locked segment at task {node}')
        actions.append('经验接取')
        for i in range(row['主线本步局数']):
            entry = p.level
            actions.append('胜局')
            p.runs += 1
            p.dungeon += row['每局经验']
            p.grant(steps, row['每局经验'])
            after_clear = p.level
            if i + 1 == row['主线本步局数']:
                actions.append('经验交付')
                p.quests += row['每步任务额外经验']
                p.grant(steps, row['每步任务额外经验'])
            wins.append(Win(p.runs, entry, after_clear, p.level))
        check((p.runs, p.dungeon, p.quests, p.level) ==
              (row['主线累计局数'], row['主线累计副本经验'], row['主线累计任务经验'], row['到达级'])
              and p.dungeon + p.quests == row['到达级累计所需'] + p.carry + p.excess,
              f'Experience mismatch after task {node}')
        if node in gifts:
            # 只假设另交成功入包，沿用节奏样本的操作顺序，不借用其穿戴结论。
            actions.extend(('给装接取', '给装交付'))
            receipts[node] = wins[-1]
    original, end = list(pace.schedule(pace.MAIN, source))[-1]
    check(actions == [action for action in original if action != '换装'] and
          len(wins) == end['成功局'] == 256 and p.level == CAP and
          len(ledger) == TASK_COUNT == 109 and len(receipts) == len(gifts) == 33,
          'Mainline actions or sample size changed')
    return wins, receipts


def threshold(wins, minimum):
    """只算到级，不假设此时已持有。0 胜表示建角。"""
    if wins[0].entry >= minimum:
        return 0, '建角'
    for win in wins:
        if win.after_clear >= minimum:
            return win.number, '副本结算后'
        if win.after_task >= minimum:
            return win.number, '经验交付后'
    raise ValueError(f'Unreachable wear threshold {minimum}')


def report(source, wins, receipts):
    _, ledger, gifts = source
    check(tuple(sorted(SOURCES)) == BANDS == tuple(sorted(WEAR)) and tuple(POSITIONS) == SLOTS,
          'Unknown band or slot plan')
    for base, levels in WEAR.items():
        check(levels == tuple(max(1, base - n) for n in (0, 3, 5)), f'Invalid wear trial {base}')
    for case, name in enumerate(CASES):
        rows = []
        previous = {}
        for node, receipt in receipts.items():
            slot, base = gifts[node]
            category = SLOTS[slot]
            position = POSITIONS[category]
            check(SOURCES[base][slot] == node, f'Incorrect gift task {node}')
            minimum = WEAR[base][case]
            reached, stage = threshold(wins, minimum)
            ready = max(receipt.number, reached)
            ready_level = (wins[ready - 1].after_clear if ready > receipt.number and stage == '副本结算后'
                           else wins[ready - 1].after_task)
            step = ledger[node - 1]
            row = {
                '穿戴试案': name, '基础档': base, '给装类别': category, '试填部位': position,
                '最低穿戴级': minimum, '对应经验任务序': node, '段首要求级': step['段首级'],
                '本步胜数': step['主线本步局数'], '经验交付所在胜序': receipt.number,
                '该胜入场级': receipt.entry, '该胜副本经验': step['每局经验'],
                '副本结算后级': receipt.after_clear, '另交经验所得': step['每步任务额外经验'],
                '经验交付后级': receipt.after_task, '另交给装所在胜序': receipt.number,
                '实领时等级': receipt.after_task, '仅达级胜序': reached, '仅达级时点': stage,
                '达级到实领间隔胜数': max(0, receipt.number - reached),
                '实领时还差级数': max(0, minimum - receipt.after_task),
                '实领后等胜数': ready - receipt.number, '最早可穿胜序': ready,
                '最早可穿时点': '给装交付后' if ready == receipt.number else stage,
                '最早可穿级': ready_level,
                '首次穿入胜序': ready + 1 if ready < len(wins) else '',
                '首次穿入等级': wins[ready].entry if ready < len(wins) else '',
                '下一同位基础档': '', '下一同位实领胜序': '', '下一同位可穿胜序': '',
                '窗口末胜序': len(wins), '可带入胜数': len(wins) - ready, '窗口边界': '末档截至满级',
            }
            # 后一件在胜后换上；该胜入场时仍由旧件贡献，不能提前少算这一胜。
            if position in previous:
                old = previous[position]
                check(base > old['基础档'] and ready >= old['最早可穿胜序'], 'Regressive swap')
                old.update(下一同位基础档=base, 下一同位实领胜序=receipt.number,
                           下一同位可穿胜序=ready, 窗口末胜序=ready,
                           可带入胜数=ready - old['最早可穿胜序'], 窗口边界='胜后换下一档同位')
            previous[position] = row
            rows.append(row)
        for position in POSITIONS.values():
            group = [row for row in rows if row['试填部位'] == position]
            check(len(group) == len(BANDS) and all(row['可带入胜数'] > 0 for row in group)
                  and sum(row['可带入胜数'] for row in group) + group[0]['最早可穿胜序'] == len(wins),
                  f'Incomplete wear windows for {position}')
        yield from rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读复算并逐字节核对同名 CSV')
    args = parser.parse_args()
    source = pace.inputs()
    wins, receipts = replay(source)
    rows = list(report(source, wins, receipts))
    check(len(rows) == 99 and len({(r['穿戴试案'], r['对应经验任务序']) for r in rows}) == 99,
          'Missing or duplicate report row')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue().encode('utf-8')
    if args.check:
        check(OUTPUT.read_bytes() == data, 'Wear timing CSV differs')
    else:
        OUTPUT.write_bytes(data)
    print(f'OK: {len(wins)} wins, {len(receipts)} gifts, {len(rows)} rows x {len(rows[0])} fields')


if __name__ == '__main__':
    main()
