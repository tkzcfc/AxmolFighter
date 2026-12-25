"""阶段 22 只读核对：用阶段 19/20 的独立 Python 模型复算三表，可选核对 CLI。Python 3.10+。"""

import argparse
import csv
import subprocess
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from io import StringIO
from itertools import groupby
from json import loads
from math import ceil
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
GROWTH = run_path(str(ROOT / '核对成长模拟.py'))
DUNGEON = run_path(str(ROOT / '核对副本模拟.py'))
raw = GROWTH['raw']
RESOURCES = GROWTH['RESOURCE_NAMES']
FILES = dict(gates='章首压力', arrivals='首通与停留', stalls='连续卡点')
KEYS = dict(gates=('章',), arrivals=('场景', '章'), stalls=('场景', '类别', '起日'))
HORIZONS = (1, 7, 8, 30, 185, 186, 202, 205, 365)


def pressure(stage, level):
    # 只展开当前章首的必经批次；同一批次集合分别代入推荐键和任务开放级。
    entries, first, rooms, *_ = DUNGEON['sources']()
    key = DUNGEON['MAIN'], str(stage.copy), '1', '1'
    entry = entries[key]
    assert int(entry['stage_id']) == stage.stage and int(entry['recommend_fighting']) == stage.recommend
    batches = [(w, enemies, timer) for w, enemies, timer in DUNGEON['batches'](key) if w['计入']]
    timers = [timer for _, _, timer in batches if timer]
    assert len(timers) <= 1
    extra = sum(w['波次'] > 0 for w, _, _ in batches)
    scope = '主线图必经'
    if timers:
        scope += '；生存到时或清场，不估输出'
    if extra:
        scope += '；防守逐波取整，不含等待'
    if any(r['路径性质'] == '图必经' and r['room_type'] != '0' and r['规则'] in ('无', '清怪') and int(r['敌Boss'])
           for r in rooms[entry['stage_id']]):
        scope += '；假设KO清场，仅计Boss血量'

    def panel(ref):
        stats = raw('entity_fight_value')[ref]
        standard = int(stats['atk']) + int(raw('skill_hurt')[ref]['hurt'])
        damage = sum(DUNGEON['cycle'](standard, 1))
        rounds = None if timers else sum(ceil(w['试算HP'] / damage) for w, _, _ in batches)
        peak = max(DUNGEON['incoming'](s, atk, int(stats['def']))
                   for _, enemies, _ in batches for _, s, atk in enemies)
        return rounds, DUNGEON['survivable'](int(stats['hp']), peak), peak

    rec, task = panel(stage.recommend), panel(level)
    return dict(首房规则=first[key]['首房规则'], 口径=scope, 生存秒=timers[0] if timers else None, 追加波数=extra,
                计入敌HP=sum(w['敌HP'] for w, _, _ in batches),
                试算HP=None if timers else sum(w['试算HP'] for w, _, _ in batches),
                推荐整轮=rec[0], 任务级整轮=task[0], 推荐可承探针=rec[1], 任务级可承探针=task[1],
                推荐峰值探针=rec[2], 任务级峰值探针=task[2])


def gates():
    route, chain, _ = GROWTH['story']()
    _, cumulative = GROWTH['experience']()
    tasks, rewards = {}, 0
    for task in chain:
        tasks[task.key] = task.level, rewards
        rewards += task.xp
    power = {k: int(r['fight_value']) for k, r in raw('entity_fight_value').items()}
    chapters = GROWTH['CHECK']['keyed']('01成长/普通主线章节对照.csv', '章')
    order = loads(raw('map_province')[1]['stage_chapter_id'])[0]
    assert len(order) == len(chapters) == 37 and set(order) == chapters.keys()
    offset = prior = 0
    previous = None
    result = []
    for chapter in order:
        source = chapters[chapter]
        ids = loads(raw('map_chapter')[chapter]['main_copys'])
        stages = route[offset:offset + len(ids)]
        assert [s.copy for s in stages] == ids
        assert [int(source[c]) for c in ('首副本', '末副本', '本章关数')] == [ids[0], ids[-1], len(ids)]
        stage = stages[0]
        key = stage.gates[1]
        level, before = tasks[key]
        gap = cumulative[level] - prior - before
        assert (key, level, gap) == tuple(int(source[c]) for c in ('首关条件1任务', '任务开放级', '到任务级账面差额'))
        rec = power[stage.recommend]
        result.append(dict(章=chapter, 首副本=stage.copy, stage_id=stage.stage, 首关序号=offset + 1, 本章关数=len(ids),
                           任务键=key, 任务开放级=level, 直接等级=stage.gates.get(2), 到级经验=cumulative[level],
                           章前首通经验=prior, 前置任务经验=before, 账面差额=gap,
                           较前章差额变化=None if previous is None else gap - previous,
                           推荐键=stage.recommend, 推荐战力=rec, 任务级标准战力=power[level],
                           推荐除任务级标准=round(Decimal(rec) / power[level], 8), **pressure(stage, level)))
        previous = gap
        prior += sum(s.xp for s in stages)
        offset += len(stages)
    assert offset == len(route) and result[1]['较前章差额变化'] == -9400
    assert (result[23]['推荐整轮'], result[23]['任务级整轮']) == (293, 508)
    return result


def arrivals(trace, chapters):
    end = trace[-1]
    cleared = [int(d['累计通关']) for d in trace]
    waits = defaultdict(list)
    for d in trace:
        if d['下关副本']:
            waits[int(d['下关副本'])].append(d)

    # 同一天可以连过多章；不能用日末下关是否曾指向章首来判断首通。
    def clear_day(position):
        i = bisect_left(cleared, position)
        return i + 1 if i < len(trace) else None

    for g in chapters:
        position = g['首关序号']
        first = clear_day(position)
        blocked = waits[g['首副本']]
        last = blocked[-1] if blocked else {}
        yield dict(场景=end['场景'], 观察天数=len(trace), 章=g['章'], 首副本=g['首副本'], 首关序号=position,
                   首通日=first, 章末通关日=clear_day(position + g['本章关数'] - 1),
                   首次停留日=blocked[0]['天'] if blocked else None, 末次停留日=last.get('天'), 章首停留天数=len(blocked),
                   章首状态='已首通' if first else '仍停留' if blocked else '未抵达', 末次阻塞=last.get('下关阻塞'),
                   末次差到级经验=last.get('下关差到级经验'), 末次任务差经验=last.get('当前任务差到级经验'),
                   末次差体力=last.get('下关差体力'), 期末等级=end['期末等级'], 期末通关=end['累计通关'],
                   期末强化=end['八件同步强化级'])


def stalls(trace):
    for kind, column in [('主线', '下关副本'), ('强化', '下步强化目标')]:
        main = kind == '主线'

        def reason(d):
            return d['下关阻塞'] if main else '|'.join(c for c in RESOURCES if int(d['下步缺' + c]) > 0)

        # 缺口或原因改变不解除停留；按日末目标分段，空目标也会截断上一段。
        for target, group in groupby(trace, key=lambda d: d[column]):
            if not target:
                continue
            days = list(group)
            a, b = days[0], days[-1]
            stop = int(b['天'])
            ongoing = stop == len(trace)
            yield dict(场景=a['场景'], 观察天数=len(trace), 类别=kind, 目标=target, 起日=int(a['天']), 止日=stop,
                       停留天数=len(days), 解除日=None if ongoing else stop + 1, 期末仍停留=int(ongoing),
                       首日原因=reason(a), 末日原因=reason(b), 首日等级=a['期末等级'], 末日等级=b['期末等级'],
                       末日通关=b['累计通关'], 末日强化=b['八件同步强化级'],
                       差到级经验=b['下关差到级经验'] if main else None, 差任务经验=b['当前任务差到级经验'] if main else None,
                       差体力=b['下关差体力'] if main else None,
                       **{'缺' + c: None if main else b['下步缺' + c] for c in RESOURCES})


def model():
    chapters = gates()
    # 阶段 19 日结不依赖未来天数。先模拟全年，再按观察期切片，避免提前看到解除日。
    traces = [list(GROWTH['daily_projection'](s, GROWTH['simulation'](s))) for s in GROWTH['profiles'](365)]
    cases = {}
    for days in HORIZONS:
        visits = [r for trace in traces for r in arrivals(trace[:days], chapters)]
        runs = [r for trace in traces for r in stalls(trace[:days])]
        assert len(visits) == 148
        for kind, column in [('主线', '下关副本'), ('强化', '下步强化目标')]:
            assert sum(r['停留天数'] for r in runs if r['类别'] == kind) == sum(
                bool(d[column]) for trace in traces for d in trace[:days])
        cases[days] = dict(gates=chapters, arrivals=visits, stalls=runs)

    def daily(days, chapter):
        return next(r for r in cases[days]['arrivals'] if r['场景'] == '日常' and r['章'] == chapter)

    assert daily(1, 5)['首通日'] == 1 and daily(1, 5)['章末通关日'] is None and daily(1, 6)['章首状态'] == '未抵达'
    assert daily(7, 6)['章首状态'] == '仍停留' and daily(7, 6)['末次差到级经验'] == '14070'
    assert daily(8, 6)['首通日'] == 8 and daily(8, 6)['章首停留天数'] == 6
    assert daily(30, 6)['期末通关'] == '122' and daily(30, 6)['末次停留日'] == '7'
    assert daily(185, 37)['末次任务差经验'] == '8670' and daily(186, 37)['章末通关日'] == 186
    assert len(cases[365]['stalls']) == 232
    for days in (202, 205, 365):
        run, = (r for r in cases[days]['stalls'] if r['类别'] == '强化' and r['目标'] == '201')
        assert run['起日'] == 202 and run['止日'] == days and run['首日原因'] == '攻击因子|防御因子|强化突破石'
        assert run['末日原因'] == (run['首日原因'] if days == 202 else '强化突破石')
    return cases


def compare(mode, stream, expected, label):
    reader = csv.DictReader(stream, strict=True)
    assert reader.fieldnames == list(expected[0]), (label, reader.fieldnames, list(expected[0]))
    actual = list(reader)
    assert all(None not in r and None not in r.values() for r in actual), label
    got, want = (DUNGEON['index'](records, KEYS[mode]) for records in (actual, expected))
    assert got.keys() == want.keys(), (label, len(got), len(want), list(got.keys() ^ want.keys())[:5])
    for key, row in want.items():
        for column, value in row.items():
            text = got[key][column]
            if isinstance(value, Decimal):
                ok = text and Decimal(text) == value
            else:
                ok = text == ('' if value is None else str(value))
            assert ok, (label, key, column, text, value)


def cli_checks(exe, cases):
    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *, default=False, days=None, **filters):
        args = ['bottleneck'] if default else ['bottleneck', mode]
        if days is not None:
            args.append(f'days={days}')
        args.extend(f'{key}={value}' for key, value in filters.items())
        fields = dict(chapter='章', scene='场景', kind='类别')
        expected = [r for r in cases[days or 365][mode] if all(r[fields[k]] == v for k, v in filters.items())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(mode, StringIO(p.stdout), expected, args)

    verify('gates', default=True)
    verify('gates', default=True, chapter=26)
    for mode in FILES:
        verify(mode)
    for chapter in (1, 14, 24, 37):
        verify('gates', chapter=chapter)
    for days in HORIZONS:
        verify('arrivals', days=days)
        verify('stalls', days=days)
    verify('arrivals', chapter=37)
    verify('arrivals', days=8, scene='日常', chapter=6)
    verify('arrivals', scene='仅主线')
    verify('stalls', kind='主线')
    verify('stalls', scene='挂机')
    verify('stalls', days=205, kind='强化', scene='挂机＋材料')

    invalid = [('unknown',), ('gates', 'arrivals'), ('days=1',), ('gates', 'scene=日常'), ('gates', 'kind=主线'),
               ('arrivals', 'kind=强化'), ('stalls', 'chapter=1'), ('stalls', 'kind=装备'), ('stalls', 'kind='),
               ('arrivals', 'scene=挂机+材料'), ('stalls', 'scene=挂机 '), ('arrivals', 'scene='), ('unknown=1',),
               ('arrivals', 'scene=日常', 'scene=挂机'), ('stalls', 'kind=主线', 'kind=强化'),
               ('stalls', 'days=7', 'days=7'), ('chapter=6', 'chapter=7')]
    for mode, key, high in [('gates', 'chapter', 37), ('arrivals', 'chapter', 37),
                            ('arrivals', 'days', 365), ('stalls', 'days', 365)]:
        for value in ('', '0', str(high + 1), '01', '-1', '+1', '1.0', '1x', ' 1', '1 ', '9' * 30):
            invalid.append((mode, f'{key}={value}'))
    rejected = [('bottleneck', *args) for args in invalid] + [('bottlereport', 'gates'), ('bottlereport', 'days=1')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、筛选、{len(HORIZONS)} 个观察期及 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对正式 CSV 后，额外核对分析器 bottleneck 命令')
    args = parser.parse_args()
    cases = model()
    for mode, name in FILES.items():
        path = ROOT / '22成长卡点' / f'{name}.csv'
        expected = cases[365][mode]
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(mode, stream, expected, path.name)
        print(f'{path.name}：{len(expected)} 行核对通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), cases)


if __name__ == '__main__':
    main()
