"""阶段 25 只读核对：独立复算主线、强化及双目标进度，逐格核对三表，可选核对 CLI。Python 3.10+。"""

import argparse
import subprocess
from io import StringIO
from itertools import product
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
SENSITIVITY = run_path(str(ROOT / '核对参数敏感性.py'))
GROWTH, BOUNDS = SENSITIVITY['GROWTH'], SENSITIVITY['BOUNDS']
coverage, compare, delta = BOUNDS['coverage'], BOUNDS['compare'], SENSITIVITY['delta']
FILES = dict(growth='主线组合', upgrades='强化组合', joint='双目标进度')
COLUMNS = dict(xp='经验百分数', stamina='体力百分数', gold='金币百分数', factors='双因子百分数',
               devices='每日突破装置', stones='每日强化突破石', chapter='章', grade='目标级', days='期限天数')
DAYS = 365
MAIN_GRID = tuple(product((50, 100, 110, 150), (5, 10, 50, 100)))
UPGRADE_GRID = tuple(product((50, 100, 150), (50, 100, 150), (1, 8), (0, 1)))


def interaction(both, first, second, base):
    # 在同一材料条件下比较两次边际变化。缺日期时不能将未达标当作第 366 天。
    return delta(delta(both, second), delta(first, base))


def growth(scene, budget):
    gates = [r for r in BOUNDS['gates'](DAYS) if r['场景'] == scene.name]
    assert len(gates) == 37
    paths, arrivals = {}, {}
    for x, s in MAIN_GRID:
        xp = (budget.daily_xp + budget.active_xp + scene.extraexp) * x // 100
        stamina = budget.stamina * s // 100
        config = GROWTH['custom'](days=DAYS, extraexp=xp, regen=stamina)
        trace = list(GROWTH['simulation'](config))
        first = {event[1]: d.number for d in trace for event in d.events if event[0] == 'clear'}
        lost = sum(d.discarded_stamina for d in trace)
        end = trace[-1]
        assert len(first) == end.cleared and lost + end.stamina + sum(d.spent_stamina for d in trace) == DAYS * stamina
        arrivals[x, s] = first
        paths[x, s] = xp, stamina, end, lost

    for (x, s), (xp, stamina, end, lost) in paths.items():
        for gate in gates:
            copy = int(gate['首副本'])
            xp_day = coverage(gate['沿途经验下界'], xp)
            stamina_day = coverage(gate['累计体力'], stamina)
            earliest = max(1, xp_day, stamina_day)
            names = '|'.join(name for name, n in [('经验', xp_day), ('体力', stamina_day)] if n == earliest)
            base = gate['模拟首通日']
            assert base == arrivals[100, 100].get(copy)
            only_xp = arrivals[x, 100].get(copy)
            only_stamina = arrivals[100, s].get(copy)
            actual = arrivals[x, s].get(copy)
            assert actual is None or earliest <= actual <= DAYS
            yield dict(经验百分数=x, 体力百分数=s, 每日经验=xp, 每日体力=stamina, 章=gate['章'], 首副本=copy,
                       首关序号=gate['首关序号'], 经验最早日=xp_day, 体力最早日=stamina_day, 合并最早日=earliest,
                       下界限制=names, 基准首通日=base, 仅改经验日=only_xp, 仅改体力日=only_stamina, 组合首通日=actual,
                       首通日差=delta(actual, base), 交互天数=interaction(actual, only_xp, only_stamina, base),
                       晚于下界天数=delta(actual, earliest), 期末等级=end.level, 累计通关=end.cleared, 累计弃置体力=lost)


def upgrades(budget):
    paths = {}
    for g, f, devices, stones in UPGRADE_GRID:
        rates = budget.gold * g // 100, budget.atk * f // 100, budget.defense * f // 100, devices, stones
        limits, end, stats = SENSITIVITY['upgrade_path'](rates)
        paths[g, f, devices, stones] = limits, rates, end, stats

    for (g, f, devices, stones), (limits, rates, end, stats) in paths.items():
        # 两个单因素和基准路径均保留当前装置、石头的绝对日供给。
        controls = [paths[a, b, devices, stones][0] for a, b in [(100, 100), (g, 100), (100, f)]]
        for grade, (costs, _) in BOUNDS['equipment']().items():
            days = [coverage(cost, rate) for cost, rate in zip(costs, rates, strict=True)]
            base, only_gold, only_factors = (control[grade][0] for control in controls)
            actual, names = limits[grade]
            assert (grade <= end) == (actual is not None and actual <= DAYS)
            yield dict(金币百分数=g, 双因子百分数=f, 每日突破装置=devices, 每日强化突破石=stones,
                       每日金币=rates[0], 每日攻击因子=rates[1], 每日防御因子=rates[2], 目标级=grade,
                       金币覆盖日=days[0], 攻击因子覆盖日=days[1], 防御因子覆盖日=days[2], 装置覆盖日=days[3],
                       石头覆盖日=days[4], 同材料基准日=base, 仅改金币日=only_gold, 仅改双因子日=only_factors,
                       组合覆盖日=actual, 覆盖日差=delta(actual, base), 交互天数=interaction(actual, only_gold, only_factors, base),
                       限制资源=names, 期末强化=end, 期末增攻=stats[0], 期末增防=stats[1], 期末增生命=stats[2])


def joint(data, chapter=37, grade=201, days=DAYS):
    main = [r for r in data['growth'] if r['章'] == chapter]
    gear = [r for r in data['upgrades'] if r['目标级'] == grade]
    assert len(main) == len(MAIN_GRID) and len(gear) == len(UPGRADE_GRID)
    statuses = {(True, True): '均达标', (True, False): '仅主线达标', (False, True): '仅强化达标', (False, False): '均未达标'}
    for a, b in product(main, gear):
        clear, upgrade = a['组合首通日'], b['组合覆盖日']
        # 期限只改变达标判定和余量，不截断年度观测，也不截断强化理论覆盖日。
        both = None if clear is None or upgrade is None or upgrade > DAYS else max(clear, upgrade)
        status = statuses[clear is not None and clear <= days, upgrade is not None and upgrade <= days]
        yield dict(经验百分数=a['经验百分数'], 体力百分数=a['体力百分数'], 金币百分数=b['金币百分数'],
                   双因子百分数=b['双因子百分数'], 每日突破装置=b['每日突破装置'], 每日强化突破石=b['每日强化突破石'],
                   章=chapter, 首副本=a['首副本'], 目标级=grade, 期限天数=days, 下界限制=a['下界限制'], 限制资源=b['限制资源'],
                   主线首通日=clear, 强化覆盖日=upgrade, 双目标达到日=both, 强化晚于主线天数=None if both is None else upgrade - clear,
                   期限余量=delta(days, both), 期限状态=status, 期末等级=a['期末等级'], 累计通关=a['累计通关'], 期末强化=b['期末强化'])


def model():
    scene, = (s for s in GROWTH['profiles'](DAYS) if s.name == '挂机＋材料')
    budget = GROWTH['economy_budget'](scene.economy)
    data = dict(growth=list(growth(scene, budget)), upgrades=list(upgrades(budget)))
    data['joint'] = list(joint(data))
    assert [len(data[k]) for k in FILES] == [592, 13680, 576]
    assert {r['期限状态'] for r in data['joint']} == {'均达标', '均未达标', '仅主线达标', '仅强化达标'}
    assert any(r['下界限制'] == '经验|体力' for r in data['growth'])
    for mode in ('growth', 'upgrades'):
        assert any(r['交互天数'] for r in data[mode])
    control = dict(经验百分数=100, 体力百分数=100, 金币百分数=100, 双因子百分数=100, 每日突破装置=8, 每日强化突破石=1)
    for days, status in [(185, '均未达标'), (186, '仅主线达标'), (204, '仅主线达标'), (205, '均达标')]:
        row, = (r for r in joint(data, days=days) if all(r[k] == v for k, v in control.items()))
        assert (row['主线首通日'], row['强化覆盖日'], row['强化晚于主线天数']) == (186, 205, 19)
        assert (row['期限状态'], row['期限余量']) == (status, days - 205)
    high = list(joint(data, chapter=1, grade=380, days=1))
    assert all(r['双目标达到日'] is r['强化晚于主线天数'] is r['期限余量'] is None for r in high)
    assert any(r['强化覆盖日'] and r['强化覆盖日'] > DAYS for r in high)
    return data


def cli_checks(exe, data):
    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *, default=False, **filters):
        args = ['coupling'] if default else ['coupling', mode]
        args.extend(f'{k}={v}' for k, v in filters.items())
        records = data[mode]
        if mode == 'joint':
            records = joint(data, **{k: v for k, v in filters.items() if k in ('chapter', 'grade', 'days')})
        expected = [r for r in records if all(r[COLUMNS[k]] == v for k, v in filters.items())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(StringIO(p.stdout), expected, args)

    verify('joint', default=True)
    verify('joint', default=True, chapter=1, grade=1, days=1)
    for mode in FILES:
        verify(mode)
    verify('growth', chapter=37)
    verify('growth', xp=50, stamina=5)
    verify('growth', stamina=10, chapter=6, xp=110)
    verify('upgrades', grade=380)
    verify('upgrades', gold=50, factors=150, stones=0, devices=1)
    verify('upgrades', factors=100, grade=201, stones=1)
    verify('joint', grade=380, days=365)
    verify('joint', chapter=6, grade=20, days=7)
    verify('joint', days=30, xp=150, stamina=5, devices=1, stones=0)
    for days in (185, 186, 204, 205):
        verify('joint', xp=100, stamina=100, gold=100, factors=100, devices=8, stones=1, chapter=37, grade=201, days=days)

    report = call('couplingreport')
    assert report.returncode == 0 and not report.stderr and '<html' in report.stdout.lower(), report.stderr
    path = ROOT / '分析器/联合目标与成长节奏.html'
    assert report.stdout == path.read_text(encoding='utf-8-sig'), ('report differs from default CLI', path.name)

    invalid = [('unknown',), ('growth', 'joint'), ('other=1',), ('joint', 'foo'), ('joint', 'xp=50=50')]
    invalid.extend(('growth', opt) for opt in ('gold=100', 'factors=100', 'devices=8', 'stones=0', 'grade=1', 'days=1'))
    invalid.extend(('upgrades', opt) for opt in ('xp=100', 'stamina=5', 'chapter=1', 'days=365'))
    for key, good, bad in [('xp', 50, 90), ('stamina', 5, 150), ('gold', 100, 110), ('factors', 50, 90),
                           ('devices', 8, 2), ('stones', 0, 2), ('chapter', 1, 38), ('grade', 1, 381), ('days', 1, 366)]:
        invalid.append(('joint', f'{key}={good}', f'{key}={good}'))
        full_width = str(good).translate(str.maketrans('0123456789', '０１２３４５６７８９'))
        for value in ('', str(bad), f'0{good}', f'-{good}', f'+{good}', f'{good}.0', f'{good}x', f' {good}', f'{good} ',
                      full_width, '9' * 30):
            invalid.append(('joint', f'{key}={value}'))
        if good:
            invalid.append(('joint', f'{key}=0'))
    rejected = [('coupling', *args) for args in invalid] + [('couplingreport', 'joint'), ('couplingreport', 'days=365')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、联合目标、期限边界、报告及 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对正式 CSV 后，额外核对分析器 coupling 和 couplingreport 命令')
    args = parser.parse_args()
    data = model()
    for mode, name in FILES.items():
        path = ROOT / '25多参数耦合' / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(stream, data[mode], path.name)
        print(f'{path.name}：{len(data[mode])} 行核对通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), data)


if __name__ == '__main__':
    main()
