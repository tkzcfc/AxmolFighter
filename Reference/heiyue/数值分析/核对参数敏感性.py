"""阶段 24 只读核对：复用阶段 19/20 的独立 Python 模型做单参数试算，逐格核对三表。Python 3.10+。"""

import argparse
import subprocess
from collections import Counter
from fractions import Fraction
from io import StringIO
from math import ceil
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
BOUNDS = run_path(str(ROOT / '核对模型反推.py'))
GROWTH, DUNGEON = BOUNDS['GROWTH'], BOUNDS['DUNGEON']
coverage, compare = BOUNDS['coverage'], BOUNDS['compare']
FILES = dict(growth='主线敏感性', upgrades='强化敏感性', combat='攻防敏感性')
PERCENTAGES = (50, 90, 110, 150)
DAYS = 365


def delta(trial, base):
    return None if trial is None or base is None else trial - base


def growth(scenario, baseline):
    budget = baseline[0].budget
    fixed = budget.daily_xp + budget.active_xp + scenario.extraexp
    gross = budget.stamina
    base_clears = [d.cleared for d in baseline]
    gates = [g for g in BOUNDS['gates'](DAYS) if g['场景'] == scenario.name]
    assert len(gates) == 37 and (fixed, gross) == (32000, 200)

    def simulate(xp, stamina):
        # 主线只读取每日经验和毛体力；将两项分别注入额外经验和显式恢复，仍按日结算任务、封顶、弃体。
        s = GROWTH['custom'](days=DAYS, regen=stamina, extraexp=xp)
        return list(GROWTH['simulation'](s))

    for d, b in zip(simulate(fixed, gross), baseline, strict=True):
        assert (d.events, d.level, d.xp, d.stamina, d.discarded_stamina, d.discarded_xp) == (
            b.events, b.level, b.xp, b.stamina, b.discarded_stamina, b.discarded_xp), d.number
    for axis, base in [('每日经验', fixed), ('每日体力', gross)]:
        for pct in (10, *PERCENTAGES):
            value = base * pct // 100
            xp, stamina = (value, gross) if axis == '每日经验' else (fixed, value)
            trace = simulate(xp, stamina)
            end = trace[-1]
            clears = [d.cleared for d in trace]
            lost = sum(d.discarded_stamina for d in trace)
            assert lost + end.stamina + sum(d.spent_stamina for d in trace) == DAYS * stamina
            for g in gates:
                pos = g['首关序号']
                first = BOUNDS['reached'](base_clears, pos, DAYS)
                actual = BOUNDS['reached'](clears, pos, DAYS)
                earliest = max(1, coverage(g['沿途经验下界'], xp), coverage(g['累计体力'], stamina))
                assert first == g['模拟首通日'] and (actual is None or earliest <= actual)
                yield dict(参数=axis, 比例百分数=pct, 基准值=base, 试算值=value, 章=g['章'], 首副本=g['首副本'],
                           首关序号=pos, 基准首通日=first, 试算首通日=actual, 首通日差=delta(actual, first),
                           试算最早日=earliest, 晚于下界天数=delta(actual, earliest), 基准期末等级=baseline[-1].level,
                           试算期末等级=end.level, 基准累计通关=base_clears[-1], 试算累计通关=end.cleared,
                           通关数差=end.cleared - base_clears[-1], 试算弃置体力=lost)


def upgrade_path(rates):
    # 先独立逐日扣费，再以五项累计需求的覆盖天数交叉验证。覆盖天数不截断到观察期。
    items = GROWTH['EQUIPMENT_ITEMS']
    daily = Counter(dict(zip(items, rates, strict=True)))
    balance, paid = Counter(), {}
    steps = GROWTH['equipment']()
    for day in range(1, DAYS + 1):
        balance.update(daily)
        while len(paid) + 1 < len(steps):
            grade = len(paid) + 1
            price, _ = steps[grade]
            if not price <= balance:
                break
            balance.subtract(price)
            paid[grade] = day
    limits = {}
    for grade, (costs, _) in BOUNDS['equipment']().items():
        days = [coverage(cost, rate) for cost, rate in zip(costs, rates, strict=True)]
        group = None if None in days else max(days)
        names = '|'.join(name for name, n in zip(GROWTH['RESOURCE_NAMES'], days, strict=True) if n == group)
        assert paid.get(grade) == (group if group is not None and group <= DAYS else None), (rates, grade, days)
        limits[grade] = group, names
    return limits, len(paid), steps[len(paid)][1]


def upgrades(scenario, baseline):
    b = baseline[0].budget
    rates = b.gold, b.atk, b.defense, scenario.devices, scenario.stones
    assert b.atk == b.defense and scenario.stones == 0 and all(not d.stage_coin for d in baseline)
    base_limits, base_grade, base_stats = upgrade_path(rates)
    assert (base_grade, base_stats) == (baseline[-1].enhancement, baseline[-1].enhancement_stats)
    for axis, slots in [('每日金币', (0,)), ('攻击因子', (1,)), ('防御因子', (2,)), ('双因子', (1, 2)),
                        ('突破装置', (3,)), ('强化突破石', (4,))]:
        base = rates[slots[0]]
        trials = ([(p, base * p // 100) for p in PERCENTAGES] if base else
                  [(None, n) for n in (1, 2, 4, 8)])
        for pct, value in trials:
            trial = tuple(value if i in slots else n for i, n in enumerate(rates))
            limits, grade, stats = upgrade_path(trial)
            for target, (days, names) in limits.items():
                before, old_names = base_limits[target]
                yield dict(参数=axis, 比例百分数=pct, 基准值=base, 试算值=value, 目标级=target,
                           基准覆盖天数=before, 试算覆盖天数=days, 覆盖天数差=delta(days, before),
                           基准限制资源=old_names, 试算限制资源=names, 基准期末强化=base_grade,
                           试算期末强化=grade, 强化级差=grade - base_grade, 基准增攻=base_stats[0], 试算增攻=stats[0],
                           基准增防=base_stats[1], 试算增防=stats[1], 基准增生命=base_stats[2], 试算增生命=stats[2])


def fight(batches, hurt, atk, defense, hp, enemy_pct, probe_pct):
    damage = sum(DUNGEON['cycle'](atk + hurt, 1))
    # HP 以有理数缩放，保留到逐批向上取整；探针则遵循浮点倍率在最后一次向下取整前生效的口径。
    rounds = None if any(timer for _, _, timer in batches) else sum(
        ceil(Fraction(w['试算HP']) * enemy_pct / (100 * damage)) for w, _, _ in batches)
    peak = max(DUNGEON['incoming'](standard, attack, defense, probe_pct / 100.0)
               for _, enemies, _ in batches for _, standard, attack in enemies)
    return damage, rounds, peak, DUNGEON['survivable'](hp, peak)


def combat():
    data = []
    raw = GROWTH['raw']
    for chapter, r in BOUNDS['chapters']().items():
        key = DUNGEON['MAIN'], r['首副本'], '1', '1'
        batches = [(w, enemies, timer) for w, enemies, timer in DUNGEON['batches'](key) if w['计入']]
        assert batches and all(w['stage_id'] == r['stage_id'] for w, _, _ in batches)
        level = int(r['任务开放级'])
        panel = raw('entity_fight_value')[level]
        hurt = int(raw('skill_hurt')[level]['hurt'])
        inputs = [int(panel[c]) for c in ('atk', 'def', 'hp')] + [100, 100]
        base = fight(batches, hurt, *inputs)
        assert base[1:] == tuple(int(r[c]) if r[c] else None for c in ('任务级整轮', '任务级峰值探针', '任务级可承探针'))
        data.append((chapter, r, batches, hurt, inputs, base))

    for index, axis in enumerate(('参照攻', '参照防', '参照生命', '敌方血量', '探针倍率')):
        for pct in PERCENTAGES:
            for chapter, r, batches, hurt, inputs, base in data:
                trial = inputs.copy()
                trial[index] = inputs[index] * pct // 100
                damage, rounds, peak, hits = fight(batches, hurt, *trial)
                yield dict(参数=axis, 比例百分数=pct, 基准值=inputs[index], 试算值=trial[index], 章=chapter,
                           首副本=r['首副本'], stage_id=r['stage_id'], 任务开放级=r['任务开放级'], 首房规则=r['首房规则'],
                           生存秒=r['生存秒'], 基准轮伤=base[0], 试算轮伤=damage, 轮伤差=damage - base[0],
                           基准整轮=base[1], 试算整轮=rounds, 整轮差=delta(rounds, base[1]), 基准峰值探针=base[2],
                           试算峰值探针=peak, 探针差=peak - base[2], 基准可承探针=base[3], 试算可承探针=hits,
                           可承次数差=hits - base[3])


def model():
    scenario, = (s for s in GROWTH['profiles'](DAYS) if s.name == '挂机＋材料')
    baseline = list(GROWTH['simulation'](scenario))
    assert (baseline[-1].level, baseline[-1].cleared, baseline[-1].enhancement) == (141, 362, 200)
    data = dict(growth=list(growth(scenario, baseline)), upgrades=list(upgrades(scenario, baseline)), combat=list(combat()))
    assert [len(data[k]) for k in FILES] == [370, 9120, 740]
    assert sum(r['试算整轮'] is None for r in data['combat']) == 80
    starts = {(r['参数'], r['试算值']): r for r in data['growth'] if r['章'] == 37}
    slow = starts['每日经验', 16000]
    assert slow['试算首通日'] is slow['首通日差'] is slow['晚于下界天数'] is None and slow['试算最早日'] == 371
    assert starts['每日经验', 48000]['试算期末等级'] == 150 and starts['每日体力', 20]['试算弃置体力'] == 5340
    levels = {(r['参数'], r['试算值']): r for r in data['upgrades'] if r['目标级'] == 201}
    assert levels['双因子', 5796]['试算期末强化'] == 193
    stone = levels['强化突破石', 1]
    assert stone['基准覆盖天数'] is stone['覆盖天数差'] is None
    assert (stone['试算覆盖天数'], stone['试算限制资源'], stone['试算期末强化']) == (205, '攻击因子|防御因子', 246)
    defense, = (r for r in data['combat'] if r['章'] == 24 and r['参数'] == '敌方血量' and r['试算值'] == 50)
    assert (defense['基准整轮'], defense['试算整轮']) == (508, 256)
    return data


def cli_checks(exe, data):
    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *, default=False, **filters):
        args = ['sensitivity'] if default else ['sensitivity', mode]
        args.extend(f'{key}={value}' for key, value in filters.items())
        columns = dict(axis='参数', value='试算值', chapter='章', grade='目标级')
        expected = [r for r in data[mode] if all(r[columns[k]] == v for k, v in filters.items())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(StringIO(p.stdout), expected, args)

    verify('growth', default=True)
    verify('growth', default=True, axis='每日经验', value=16000, chapter=37)
    for mode in FILES:
        verify(mode)
    verify('growth', axis='每日体力')
    verify('growth', chapter=1)
    verify('growth', value=3200)
    verify('upgrades', grade=1)
    verify('upgrades', grade=380)
    verify('upgrades', value=8)  # 同时匹配突破装置的向下取整结果和强化突破石的绝对值。
    verify('upgrades', axis='双因子', grade=200, value=10432)
    verify('upgrades', grade=201, axis='强化突破石', value=1)
    verify('combat', chapter=37)
    verify('combat', value=50)
    verify('combat', axis='参照攻', value=data['combat'][0]['试算值'])
    verify('combat', axis='探针倍率', chapter=14, value=150)
    verify('combat', axis='敌方血量', value=50, chapter=24)

    report = call('sensitivityreport')
    assert report.returncode == 0 and not report.stderr and '<html' in report.stdout.lower(), report.stderr
    path = ROOT / '分析器/参数敏感性对照.html'
    assert report.stdout == path.read_text(encoding='utf-8-sig'), ('report differs from default CLI', path.name)

    invalid = [('unknown',), ('growth', 'combat'), ('grade=1',), ('growth', 'grade=1'), ('upgrades', 'chapter=1'),
               ('combat', 'grade=1'), ('days=365',), ('scene=挂机＋材料',), ('axis=',), ('axis=每日经验 ',),
               ('growth', 'axis=强化突破石'), ('combat', 'axis=每日体力'), ('upgrades', 'axis=参照攻'),
               ('axis=每日经验', 'axis=每日体力'), ('value=20', 'value=20'), ('upgrades', 'grade=2', 'grade=3'),
               ('combat', 'chapter=1', 'chapter=1')]
    for mode, key, good in [('growth', 'chapter', 1), ('combat', 'chapter', 1), ('upgrades', 'grade', 1),
                            ('growth', 'value', 20), ('upgrades', 'value', 8), ('combat', 'value', 50)]:
        for bad in ('', '0', f'0{good}', f'-{good}', f'+{good}', f'{good}.0', f'{good}x', f' {good}', f'{good} ', '9' * 30):
            invalid.append((mode, f'{key}={bad}'))
    invalid.extend([('growth', 'chapter=38'), ('combat', 'chapter=38'), ('upgrades', 'grade=381')])
    rejected = [('sensitivity', *args) for args in invalid] + [('sensitivityreport', 'growth'), ('sensitivityreport', 'value=1')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、报告、参数筛选及 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对正式 CSV 后，额外核对分析器 sensitivity 和 sensitivityreport 命令')
    args = parser.parse_args()
    data = model()
    for mode, name in FILES.items():
        path = ROOT / '24参数敏感性' / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(stream, data[mode], path.name)
        print(f'{path.name}：{len(data[mode])} 行核对通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), data)


if __name__ == '__main__':
    main()
