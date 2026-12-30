"""截取中档两条路线的首次达级时间；--check 只读复核，不改上游里程碑。"""

import argparse
import csv
import io
from pathlib import Path

import 满级节奏对照 as pace
from 逐级经验与双路线试算 import ACCEPT, CAP, STARTS, SUBMIT, Progress, check


WINDOWS = (15, 20, 25, 30)  # 20 级已选，另三档仅作到级时间对照。
SKILLS = (5, 10)             # 提前观察基础招节奏的等级，不表示到级自动装招。
TRIAL = 120                  # 可选隔离试用每支整轮秒数，含进入和退出。
MENTOR = 60                  # 城镇往返导师及讲解试算秒数，不是任务目标或最低停留时间。
OUTPUT = Path(__file__).with_suffix('.csv')
FIELDS = ('成功局', '失败局', '成功秒', '失败秒', '经验任务笔', '经验交接秒',
          '给装任务笔', '给装交接秒', '换装件', '城镇换装秒')  # 可由前后累计差得到的分项。


def clock(seconds):
    return f'{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}'


def checkpoints(route, source, original):
    """重放上游完整动作；发经验的那一刻截账，不把后续给装或换装提前。"""
    steps, rows, _ = source
    samples = list(pace.schedule(route, source))
    actions, end = samples[-1]
    check(end['到达级'] == CAP, 'Missing final milestone')
    main = route == pace.MAIN
    prefix = '主线' if main else '纯刷'
    p = Progress()
    reached = {}
    for index, action in enumerate(actions, 1):
        if action not in ('胜局', '经验交付'):
            continue
        step = steps[p.level]
        if action == '胜局':
            p.runs += 1
            p.dungeon += step.xp
            p.gold += step.gold
            p.grant(steps, step.xp)
        else:
            check(main and p.runs == step.last, 'Task outside its last map')
            p.quests += step.task
            p.grant(steps, step.task)
        if p.level == step.level:
            continue
        r = rows[step.level - 1]
        check(p.level == r['到达级'] and p.runs == r[prefix + '累计局数'] and
              p.gold == r[prefix + '累计金币'] and p.dungeon + p.quests ==
              r['到达级累计所需'] + p.carry + p.excess, f'Level ledger differs at {p.level}')
        if p.level not in (*STARTS, CAP, *WINDOWS, *SKILLS, *pace.TARGETS):
            continue
        # 一直从创角计胜局和整动作排日；切段只对累计值做差。
        ledger = {'成功局': p.runs, '到达级': p.level, '路线': route, '固定金币': p.gold,
                  '本级余量': p.carry, '满级未计': p.excess, '副本应发经验': p.dungeon,
                  '任务应发经验': p.quests}
        reached[p.level] = pace.timed(actions[:index], ledger, '中', pace.PACES['中'])
    for block, facts in samples:
        level = facts['到达级']
        sample = pace.timed(block, facts, '中', pace.PACES['中'])
        check({key: str(value) for key, value in sample.items()} == original[route, level],
              f'Original milestone CSV differs at {route} {level}')
        check(all(sample[key] == value for key, value in reached[level].items()),
              f'First arrival differs at {route} {level}')
    return reached


def report(route, points):
    """分段行不重叠；转职和技能观察行只展示累计，不重复计入分段总和。"""
    result = []
    totals = {field: 0 for field in (*FIELDS, '累计秒')}
    for kind, start, level in [
        *(('分段', a, b) for a, b in zip(STARTS, (*STARTS[1:], CAP))),
        *(('基础招观察', None, b) for b in SKILLS),
        *(('转职已选' if b == 20 else '转职对照', None, b) for b in WINDOWS),
    ]:
        now = points[level]
        row = {'路线': route, '用途': kind, '起始级': start or '', '首次到达级': level}
        if start is not None:
            before = {} if start == 1 else points[start]
            delta = {k: now[k] - before.get(k, 0) for k in totals}
            check(delta['累计秒'] == sum(delta[k] for k in FIELDS if k.endswith('秒')),
                  f'Incorrect time breakdown at {level}')
            for key in totals:
                totals[key] += delta[key]
            row.update({'本段' + k: delta[k] for k in FIELDS})
            row.update({'本段秒': delta['累计秒'], '本段时分秒': clock(delta['累计秒'])})
        row.update({'累计' + k: now[k] for k in FIELDS})
        row.update({k: now[k] for k in ('累计秒', '累计时分秒', '每日30分到达日', '每日60分到达日')})
        result.append(row)
    check(all(points[CAP][k] == v for k, v in totals.items()), 'Segments do not sum to final ledger')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify existing CSV without writing')
    args = parser.parse_args()
    source = pace.inputs()
    routes = (pace.MAIN, pace.GRIND)
    with pace.OUTPUT.open(encoding='utf-8', newline='') as stream:
        selected = [r for r in csv.DictReader(stream) if r['节奏'] == '中' and r['路线'] in routes]
    original = {(r['路线'], int(r['到达级'])): r for r in selected}
    check(len(original) == len(selected) == len(routes) * len(pace.TARGETS), 'Invalid milestone count')
    rows = []
    for route in routes:
        points = checkpoints(route, source, original)
        rows.extend(report(route, points))
        task = ACCEPT + MENTOR + SUBMIT
        print(route, '20 + task:', clock(points[20]['累计秒'] + task),
              '20 + both trials + task:', clock(points[20]['累计秒'] + 2 * TRIAL + task))
    check(len(STARTS) == 11 and len(rows) == len(routes) * (len(STARTS) + len(SKILLS) + len(WINDOWS)),
          'Unexpected report size')
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = buffer.getvalue().encode('utf-8')
    if args.check:
        check(data == OUTPUT.read_bytes(), 'Segment CSV differs')
    else:
        OUTPUT.write_bytes(data)
    print('OK:', len(rows), 'rows;', len(original), 'milestones verified')


if __name__ == '__main__':
    main()
