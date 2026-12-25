"""阶段 26 只读核对：独立复算章首、七项日供及两方案重放，可选核对 CLI 和报告。Python 3.10+。"""

import argparse
import subprocess
from html.parser import HTMLParser
from io import StringIO
from json import loads
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
SENSITIVITY = run_path(str(ROOT / '核对参数敏感性.py'))
GROWTH, BOUNDS = SENSITIVITY['GROWTH'], SENSITIVITY['BOUNDS']
coverage, compare = BOUNDS['coverage'], BOUNDS['compare']
FILES = dict(anchors='章首对照', budgets='逐章预算', replay='进度重放')
RESOURCES = ('经验', '体力', *GROWTH['RESOURCE_NAMES'])
PLANS = ('仅终点', '逐章')
YEAR, DEFAULT = 365, 186
REPORT_DAYS = (90, 120, DEFAULT, YEAR)
PERIODS = (1, 2, 7, 90, 120, 185, DEFAULT, 187, 364, YEAR)


def anchors():
    scene, = (s for s in GROWTH['profiles'](YEAR) if s.name == '挂机＋材料')
    assert scene.economy.vip == 0
    trace = list(GROWTH['simulation'](scene))
    arrival = {e[1]: day for day in trace for e in day.events if e[0] == 'clear'}
    b = trace[0].budget
    limits, end, _ = SENSITIVITY['upgrade_path']((b.gold, b.atk, b.defense, scene.devices, scene.stones))
    assert end == trace[-1].enhancement
    gates = run_path(str(ROOT / '核对成长卡点.py'))['gates']()
    needs = [g for g in BOUNDS['gates'](YEAR) if g['场景'] == scene.name]
    previous = None
    for gate, need, combat in zip(gates, needs, BOUNDS['combat'](), strict=True):
        assert gate['章'] == need['章'] == combat['章']
        assert str(gate['首副本']) == need['首副本'] == combat['首副本']
        day = arrival[gate['首副本']]
        assert day.number == need['模拟首通日']
        costs, stats = BOUNDS['equipment']()[day.enhancement]
        assert stats == day.enhancement_stats
        # 同日跨过多章时使用同一份日末快照；下步按累计覆盖最迟的资源判定，而非当天余额。
        row = {c: gate[c] for c in ('章 首副本 首关序号 任务开放级 直接等级 推荐键 任务级标准战力 推荐战力 '
                                    '推荐除任务级标准 首房规则 推荐整轮 任务级整轮 推荐可承探针 任务级可承探针').split()}
        row.update(轮伤差额=combat['轮伤差额'], 生命差额=combat['生命差额'], 沿途经验下界=need['沿途经验下界'],
                   累计体力=need['累计体力'], 首通日=day.number, 距前章天数=SENSITIVITY['delta'](day.number, previous),
                   日末等级=day.level, 日末通关=day.cleared, 日末强化=day.enhancement, 强化增攻=stats[0], 强化增防=stats[1],
                   强化增生命=stats[2], 下步限制=limits[day.enhancement + 1][1])
        row.update(('累计' + name, cost) for name, cost in zip(GROWTH['RESOURCE_NAMES'], costs, strict=True))
        previous = day.number
        yield row


def budgets(source, days):
    finish = source[-1]['首通日']
    targets = [coverage(r['首通日'] * days, finish) for r in source]
    assert targets[-1] == days and min(targets) >= 1
    by_resource = {}
    for name in RESOURCES:
        field = '沿途经验下界' if name == '经验' else '累计' + name
        demand = [r[field] for r in source]
        lower = [coverage(n, t) for n, t in zip(demand, targets, strict=True)]
        endpoint, every = lower[-1], max(lower)
        constrained = '|'.join(str(r['章']) for r, n in zip(source, lower, strict=True) if every and n == every)
        # 独立核对全局日供恰好可覆盖全部检查点，且任何更小的非负常数日供都不可行。
        assert all(every * t >= n for n, t in zip(demand, targets, strict=True))
        assert not every or any((every - 1) * t < n for n, t in zip(demand, targets, strict=True))
        by_resource[name] = []
        prefix = 0
        for r, target, n, bound in zip(source, targets, demand, lower, strict=True):
            prefix = max(prefix, bound)
            by_resource[name].append(dict(周期天数=days, 章=r['章'], 基准日=r['首通日'], 目标日=target,
                目标强化=r['日末强化'], 资源=name, 累计需求=n, 本章日供下界=bound, 截至本章日供下界=prefix,
                仅终点日供=endpoint, 逐章日供=every, 日供差=every - endpoint, 约束章=constrained,
                仅终点累计缺口=max(0, n - endpoint * target)))
    return [row for group in zip(*by_resource.values(), strict=True) for row in group]


def replay(source, rows):
    checkpoints = [r for r in rows if r['资源'] == '经验']
    statuses = {(True, True): '均达标', (True, False): '仅主线达标', (False, True): '仅强化达标', (False, False): '均未达标'}
    for plan in PLANS:
        rates = {r['资源']: r[plan + '日供'] for r in rows}
        assert tuple(rates) == RESOURCES and all(r[plan + '日供'] == rates[r['资源']] for r in rows)
        # 周期只约束目标日。实际主线继续按任务、等级、弃体规则跑满一年，不能把下界当成首通日。
        config = GROWTH['custom'](days=YEAR, extraexp=rates['经验'], regen=rates['体力'])
        trace = list(GROWTH['simulation'](config))
        first = {e[1]: d.number for d in trace for e in d.events if e[0] == 'clear'}
        limits, end, _ = SENSITIVITY['upgrade_path'](tuple(rates[k] for k in GROWTH['RESOURCE_NAMES']))
        # 每个同步强化级恰好达到一次，按当日达到的级数累计得到日末进度。
        grades = [0] * (YEAR + 1)
        for day, _ in limits.values():
            if day is not None and day <= YEAR:
                grades[day] += 1
        for day in range(1, YEAR + 1):
            grades[day] += grades[day - 1]
        assert grades[-1] == end
        for a, r in zip(source, checkpoints, strict=True):
            target, grade = r['目标日'], r['目标强化']
            clear, upgrade = first.get(a['首副本']), limits[grade][0]
            joint = None if clear is None or upgrade is None or upgrade > YEAR else max(clear, upgrade)
            cleared, enhanced = trace[target - 1].cleared, grades[target]
            main_ok, gear_ok = cleared >= a['首关序号'], enhanced >= grade
            assert main_ok == (clear is not None and clear <= target)
            assert gear_ok == (upgrade is not None and upgrade <= target)
            yield dict(周期天数=r['周期天数'], 方案=plan, 章=a['章'], 目标日=target, 目标强化=grade,
                       主线首通日=clear, 强化覆盖日=upgrade, 联合达成日=joint, 期限余量=SENSITIVITY['delta'](target, joint),
                       期限状态=statuses[main_ok, gear_ok], 目标日通关=cleared, 目标日强化=enhanced)


def model():
    source = list(anchors())
    assert len(source) == 37 and source[-1]['首通日'] == DEFAULT
    assert source[0]['距前章天数'] is None and source[1]['距前章天数'] == 0
    assert (source[-1]['日末等级'], source[-1]['日末通关'], source[-1]['日末强化']) == (107, 362, 194)
    cases = {}
    for days in PERIODS:
        rows = budgets(source, days)
        result = list(replay(source, rows))
        assert len(rows) == 259 and len(result) == 74
        assert all(not r['约束章'] and not r['逐章日供'] for r in rows if r['资源'] == '强化突破石')
        if days == 1:
            assert all(r['目标日'] == 1 and not r['日供差'] for r in rows)
        assert all(r['期限状态'] == '均达标' for r in result if r['方案'] == '逐章')
        cases[days] = dict(anchors=source, budgets=rows, replay=result)
    assert all(r['基准日'] == r['目标日'] for r in cases[DEFAULT]['budgets'])
    assert {r['期限状态'] for r in cases[DEFAULT]['replay']} == {'均达标', '仅强化达标', '仅主线达标', '均未达标'}
    assert [r['逐章日供'] for r in cases[DEFAULT]['budgets'][:7]] == [31971, 165, 74583, 11582, 11582, 8, 0]
    return cases


class Report(HTMLParser):
    def __init__(self, expected):
        super().__init__()
        self.expected = expected
        self.blocks = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        key = dict(attrs).get('id')
        if tag == 'script' and key in self.expected:
            assert key not in self.blocks, ('duplicate report data', key)
            self.current = key
            self.blocks[key] = []

    def handle_data(self, data):
        if self.current is not None:
            self.blocks[self.current].append(data)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.current = None

    def check(self, html):
        self.feed(html)
        self.close()
        assert self.blocks.keys() == self.expected.keys(), ('missing report data', self.expected.keys() - self.blocks.keys())
        for key, rows in self.expected.items():
            table = loads(''.join(self.blocks[key]))
            assert table['c'] == list(rows[0]) and len(table['r']) == len(rows), key
            for i, (got, row) in enumerate(zip(table['r'], rows, strict=True), 1):
                want = ['' if row[c] is None else str(row[c]) for c in table['c']]
                assert got == want, (key, i, got, want)


def cli_checks(exe, cases):
    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *, default=False, days=None, **filters):
        args = ['architecture'] if default else ['architecture', mode]
        if days is not None:
            args.append(f'days={days}')
        args.extend(f'{key}={value}' for key, value in filters.items())
        fields = dict(chapter='章', resource='资源', plan='方案')
        expected = [r for r in cases[days or DEFAULT][mode] if all(r[fields[k]] == v for k, v in filters.items())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(StringIO(p.stdout), expected, args)

    verify('anchors', default=True)
    verify('anchors', default=True, chapter=1)
    for mode in FILES:
        verify(mode)
        verify(mode, chapter=37)
    for days in PERIODS:
        verify('budgets', days=days)
        verify('replay', days=days)
    for resource in RESOURCES:
        verify('budgets', resource=resource)
    verify('budgets', days=120, chapter=1, resource='经验')
    verify('budgets', days=365, resource='突破装置', chapter=17)
    for plan in PLANS:
        verify('replay', plan=plan)
        verify('replay', days=90, plan=plan, chapter=1)

    p = call('architecturereport')
    assert p.returncode == 0 and not p.stderr and '<html' in p.stdout.lower(), (p.returncode, p.stderr)
    blocks = {'anchors-data': cases[DEFAULT]['anchors']}
    for days in REPORT_DAYS:
        for mode in ('budgets', 'replay'):
            blocks[f'{mode}-{days}-data'] = cases[days][mode]
    Report(blocks).check(p.stdout)

    invalid = [('unknown',), ('anchors', 'replay'), ('other=1',), ('days=186',), ('anchors', 'days=1'),
               ('anchors', 'resource=经验'), ('anchors', 'plan=逐章'), ('budgets', 'plan=仅终点'),
               ('replay', 'resource=体力'), ('budgets', 'resource='), ('budgets', 'resource=经验 '),
               ('budgets', 'resource=强化石'), ('replay', 'plan='), ('replay', 'plan=终点'), ('replay', 'plan= 逐章'),
               ('budgets', 'resource=经验', 'resource=体力'), ('replay', 'plan=逐章', 'plan=逐章')]
    for mode, key, high in [('anchors', 'chapter', 37), ('budgets', 'chapter', 37), ('replay', 'chapter', 37),
                            ('budgets', 'days', YEAR), ('replay', 'days', YEAR)]:
        invalid.append((mode, f'{key}=1', f'{key}=2'))
        for bad in ('', '0', str(high + 1), '01', '-1', '+1', '1.0', '1x', ' 1', '1 ', '１', '9' * 30):
            invalid.append((mode, f'{key}={bad}'))
    rejected = [('architecture', *args) for args in invalid] + [('architecturereport', 'anchors'), ('architecturereport', 'days=90')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、筛选、{len(PERIODS)} 个周期、报告 {len(blocks)} 份数据和 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对正式 CSV 后，额外核对 architecture 和 architecturereport 命令')
    args = parser.parse_args()
    cases = model()
    for mode, name in FILES.items():
        path = ROOT / '26体系架构' / f'{name}.csv'
        expected = cases[DEFAULT][mode]
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(stream, expected, path.name)
        print(f'{path.name}：{len(expected)} 行核对通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), cases)


if __name__ == '__main__':
    main()
