"""阶段 23 只读核对：从成长模拟、章首与逐批预算反推三份门槛表，可选核对 CLI。Python 3.10+。"""

import argparse
import csv
import subprocess
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from heapq import heapify, heapreplace
from io import StringIO
from math import ceil
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
GROWTH = run_path(str(ROOT / '核对成长模拟.py'))
DUNGEON = run_path(str(ROOT / '核对副本模拟.py'))
raw = GROWTH['raw']
rows = GROWTH['CHECK']['rows']
FILES = dict(gates='章首供给下界', upgrades='强化供给下界', combat='等效攻防门槛')
RESOURCES = GROWTH['RESOURCE_NAMES']
HORIZONS = (1, 7, 8, 29, 30, 185, 186, 201, 202, 365)


@cache
def chapters():
    result = GROWTH['CHECK']['keyed']('22成长卡点/章首压力.csv', '章')
    assert list(result) == list(range(1, 38))
    return result


@cache
def profiles():
    # 只保存反推需要的日末进度；截取观察期不改变此前的首通和强化达到日。
    result = {}
    for s in GROWTH['profiles'](365):
        trace = list(GROWTH['simulation'](s))
        b = trace[0].budget
        rates = b.gold, b.atk, b.defense, s.devices, s.stones
        assert all(d.budget == b and not d.stage_coin for d in trace)
        assert [d.number for d in trace] == list(range(1, 366))
        result[s.name] = (b.daily_xp + b.active_xp + s.extraexp, b.stamina, rates,
                          [d.cleared for d in trace], [d.enhancement for d in trace])
    assert len(result) == 4
    return result


def reached(progress, target, days):
    i = bisect_left(progress, target, hi=days)
    return i + 1 if i < days else None


def coverage(need, rate):
    if not need:
        return 0
    if not rate:
        return None
    day = (need + rate - 1) // rate
    assert (day - 1) * rate < need <= day * rate
    return day


def gates(days):
    route = GROWTH['story']()[0]
    costs = [0]
    for stage in route:
        costs.append(costs[-1] + stage.stamina)
    for scene, (xp, stamina, _, clears, _) in profiles().items():
        bound = 0
        for chapter, r in chapters().items():
            pos, gap = int(r['首关序号']), int(r['账面差额'])
            assert route[pos - 1].copy == int(r['首副本'])
            bound = max(bound, gap)
            cost = costs[pos]
            min_xp, min_stamina = coverage(bound, days), coverage(cost, days)
            xp_day, stamina_day = coverage(bound, xp), coverage(cost, stamina)
            earliest = None if None in (xp_day, stamina_day) else max(1, xp_day, stamina_day)
            actual = reached(clears, pos, days)
            if actual is not None:
                assert earliest is not None and earliest <= actual, (scene, chapter, earliest, actual)
            yield dict(场景=scene, 观察天数=days, 章=chapter, 首副本=r['首副本'], 首关序号=pos,
                       任务开放级=r['任务开放级'], 直接等级=r['直接等级'], 账面差额=gap, 沿途经验下界=bound,
                       累计体力=cost, 日均经验下界=min_xp, 日均体力下界=min_stamina, 每日固定经验=xp, 每日毛体力=stamina,
                       需日补经验=max(0, min_xp - xp), 需日补体力=max(0, min_stamina - stamina),
                       经验最早日=xp_day, 体力最早日=stamina_day, 合并最早日=earliest, 模拟首通日=actual,
                       晚于下界天数=None if actual is None else actual - earliest, 期末状态='已首通' if actual else '未首通')


@cache
def equipment():
    # 成本累计到目标级，属性直接取目标级，不能累加各级属性或把突破材料提前一级。
    gains = DUNGEON['index']((r for r in rows('17养成收益/逐级收益.csv') if r['系统'] == '八件同步'), ('目标级',))
    total, result = Counter(), {}
    for grade, (price, stats) in enumerate(GROWTH['equipment']()[1:], 1):
        total.update(price)
        costs = tuple(total[item] for item in GROWTH['EQUIPMENT_ITEMS'])
        source = gains[str(grade),]
        assert costs == tuple(int(source['累计' + name]) for name in RESOURCES), grade
        assert stats == tuple(int(source[c]) for c in ('目标攻击', '目标防御', '目标生命')), grade
        result[grade] = costs, stats
    assert len(result) == 380
    return result


def upgrades(days):
    for scene, (_, _, rates, _, progress) in profiles().items():
        for grade, (costs, stats) in equipment().items():
            atk, defense, hp = stats
            row = dict(场景=scene, 观察天数=days, 目标级=grade, 强化增攻=atk, 强化增防=defense, 强化增生命=hp)
            limits = {}
            for name, cost, rate in zip(RESOURCES, costs, rates, strict=True):
                minimum = coverage(cost, days)
                limits[name] = coverage(cost, rate)
                row.update({'累计' + name: cost, '每日' + name: rate, '日均下界' + name: minimum,
                            '需日补' + name: max(0, minimum - rate), '覆盖天数' + name: limits[name]})
            group = None if None in limits.values() else max(limits.values())
            names = '|'.join(name for name, day in limits.items() if day == group)
            actual = reached(progress, grade, days)
            # 五种资源都只用于同步强化，故整组覆盖首次成立的当天必能升到该级。
            assert actual == (group if group is not None and group <= days else None), (scene, grade, days, group, actual)
            row.update(整组覆盖天数=group, 限制资源=names, 模拟达到日=actual, 期末状态='已达到' if actual else '未达到')
            yield row


def inverse_damage(batches, budget):
    # 正整数轮伤下，先把各批 HP 向上取整到点不改变轮数。每个非空批次先分一轮；
    # 若要降低最大所需轮伤，当前要求最高的批次必须再分一轮，直至耗完推荐轮数。
    heap = [(-hp, hp, 1) for hp in batches if hp]
    assert 0 < len(heap) <= budget
    heapify(heap)
    for _ in range(budget - len(heap)):
        _, hp, count = heap[0]
        heapreplace(heap, (-(coverage(hp, count + 1)), hp, count + 1))
    damage = -heap[0][0]
    assert damage > 1
    at, below = (sum(coverage(hp, d) for hp in batches) for d in (damage, damage - 1))
    assert at <= budget < below, (batches, budget, damage, at, below)
    return damage, at, below


def combat():
    def normal(path):
        return (r for r in rows('20副本模拟/' + path) if r['入口表'] == 'map_copy_main'
                and r['难度档'] == '1' and r['关卡序号'] == '1')

    entries = DUNGEON['index'](normal('逐档预算.csv'), ('原键',))
    waves = defaultdict(list)
    for w in normal('房间波次.csv'):
        if w['计入'] == '1':
            waves[w['原键']].append(w)

    def cycle(key):
        standard = int(raw('entity_fight_value')[key]['atk']) + int(raw('skill_hurt')[key]['hurt'])
        return sum(DUNGEON['cycle'](standard, 1))

    for chapter, r in chapters().items():
        copy = r['首副本']
        entry = entries[copy,]
        assert entry['stage_id'] == r['stage_id'] and waves[copy]
        assert all(w['stage_id'] == r['stage_id'] for w in waves[copy])
        level, rec = int(r['任务开放级']), int(r['推荐键'])
        rec_damage, task_damage = cycle(rec), cycle(level)
        assert rec_damage == int(entry['普攻六击']) + int(entry['技能合计'])
        minimum = at = below = None
        if r['生存秒']:
            assert not r['推荐整轮'] and not r['任务级整轮'] and not r['试算HP']
        else:
            hp = [Decimal(w['试算HP']) for w in waves[copy]]
            assert sum(hp) == Decimal(r['试算HP'])
            for damage, col in [(rec_damage, '推荐整轮'), (task_damage, '任务级整轮')]:
                assert sum(ceil(n / damage) for n in hp) == int(r[col]), (copy, col)
            minimum, at, below = inverse_damage([ceil(n) for n in hp], int(r['推荐整轮']))
            assert minimum <= rec_damage

        hits, peak = int(r['推荐可承探针']), int(r['任务级峰值探针'])
        task_hp = int(raw('entity_fight_value')[level]['hp'])
        assert (task_hp - 1) // peak == int(r['任务级可承探针'])
        # 生命恰好耗尽算死亡；比最低生命少一点时，最后一击不能承受。
        min_hp = hits * peak + 1
        assert DUNGEON['survivable'](min_hp, peak) == hits
        assert DUNGEON['survivable'](min_hp - 1, peak) == hits - 1
        yield dict(章=chapter, 首副本=copy, stage_id=r['stage_id'], 首房规则=r['首房规则'], 生存秒=r['生存秒'],
                   任务开放级=level, 推荐键=rec, 推荐整轮=r['推荐整轮'], 任务级整轮=r['任务级整轮'],
                   推荐轮伤=rec_damage, 任务级轮伤=task_damage, 等效最低轮伤=minimum, 临界整轮=at, 少一点整轮=below,
                   轮伤差额=None if minimum is None else minimum - task_damage, 推荐可承探针=hits,
                   任务级可承探针=r['任务级可承探针'], 任务级峰值探针=peak, 任务级生命=task_hp,
                   等效最低生命=min_hp, 生命差额=min_hp - task_hp)


def model():
    data = dict(gates=list(gates(365)), upgrades=list(upgrades(365)), combat=list(combat()))
    assert [len(data[k]) for k in FILES] == [148, 1520, 37]
    arrivals = DUNGEON['index'](rows('22成长卡点/首通与停留.csv'), ('场景', '章'))
    for r in data['gates']:
        assert arrivals[r['场景'], str(r['章'])]['首通日'] == str(r['模拟首通日'] or '')
    assert sum(r['等效最低轮伤'] is None for r in data['combat']) == 4
    for days in HORIZONS:
        starts = {(r['场景'], r['章']): r for r in gates(days)}
        assert starts['仅主线', 1]['经验最早日'] == 0 and starts['仅主线', 6]['合并最早日'] is None
        for chapter, first in [(6, 8), (37, 186)]:
            r = starts['日常', chapter]
            assert r['合并最早日'] == first and r['模拟首通日'] == (first if first <= days else None)
        levels = {(r['场景'], r['目标级']): r for r in upgrades(days)}
        assert levels['挂机', 20]['覆盖天数突破装置'] == 0 and levels['挂机', 21]['覆盖天数突破装置'] is None
        assert levels['挂机', 201]['限制资源'] == '突破装置|强化突破石'
        assert levels['挂机＋材料', 201]['限制资源'] == '强化突破石'
        for grade, first in [(100, 30), (200, 202)]:
            r = levels['挂机＋材料', grade]
            assert r['整组覆盖天数'] == first and r['模拟达到日'] == (first if first <= days else None)
    return data


def compare(stream, expected, label):
    reader = csv.reader(stream, strict=True)
    header = next(reader, None)
    assert header == list(expected[0]), (label, header, list(expected[0]))
    actual = list(reader)
    assert len(actual) == len(expected), (label, len(actual), len(expected))
    for line, (got, row) in enumerate(zip(actual, expected, strict=True), 2):
        assert len(got) == len(header), (label, line, len(got))
        for col, text in zip(header, got, strict=True):
            want = '' if row[col] is None else str(row[col])
            assert text == want, (label, line, col, text, want)


def cli_checks(exe, data):
    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *, default=False, days=None, **filters):
        args = ['threshold'] if default else ['threshold', mode]
        records = data[mode]
        if days is not None:
            args.append(f'days={days}')
            records = gates(days) if mode == 'gates' else upgrades(days)
        args.extend(f'{key}={value}' for key, value in filters.items())
        columns = dict(chapter='章', grade='目标级', scene='场景')
        expected = [r for r in records if all(r[columns[k]] == v for k, v in filters.items())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(StringIO(p.stdout), expected, args)

    verify('gates', default=True)
    verify('gates', default=True, days=7, chapter=6, scene='日常')
    for mode in FILES:
        verify(mode)
    for days in HORIZONS:
        verify('gates', days=days)
        verify('upgrades', days=days)
    for chapter in (1, 14, 24, 26, 37):
        verify('combat', chapter=chapter)
    verify('gates', chapter=37)
    verify('gates', scene='仅主线')
    verify('gates', days=186, scene='挂机', chapter=37)
    verify('upgrades', scene='日常')
    for grade in (1, 20, 21, 200, 201, 380):
        verify('upgrades', grade=grade)
    verify('upgrades', days=201, grade=200, scene='挂机＋材料')
    verify('upgrades', days=202, scene='挂机＋材料', grade=200)
    report = call('thresholdreport')
    assert report.returncode == 0 and not report.stderr and '<html' in report.stdout.lower(), report.stderr

    invalid = [('unknown',), ('gates', 'combat'), ('grade=1',), ('gates', 'grade=1'), ('upgrades', 'chapter=1'),
               ('combat', 'grade=1'), ('combat', 'scene=挂机'), ('combat', 'days=1'), ('unknown=1',),
               ('gates', 'scene='), ('gates', 'scene=挂机+材料'), ('upgrades', 'scene=挂机 '), ('upgrades', 'scene=自定义'),
               ('scene=日常', 'scene=挂机'), ('days=7', 'days=7'), ('upgrades', 'grade=2', 'grade=3'),
               ('combat', 'chapter=1', 'chapter=1')]
    for mode, key, high in [('gates', 'chapter', 37), ('combat', 'chapter', 37), ('upgrades', 'grade', 380),
                            ('gates', 'days', 365), ('upgrades', 'days', 365)]:
        for value in ('', '0', str(high + 1), '01', '-1', '+1', '1.0', '1x', ' 1', '1 ', '9' * 30):
            invalid.append((mode, f'{key}={value}'))
    rejected = [('threshold', *args) for args in invalid] + [('thresholdreport', 'gates'), ('thresholdreport', 'days=1')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、报告、筛选、{len(HORIZONS)} 个观察期及 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对正式 CSV 后，额外核对分析器 threshold 和 thresholdreport 命令')
    args = parser.parse_args()
    data = model()
    for mode, name in FILES.items():
        path = ROOT / '23可复用模型' / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(stream, data[mode], path.name)
        print(f'{path.name}：{len(data[mode])} 行核对通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), data)


if __name__ == '__main__':
    main()
