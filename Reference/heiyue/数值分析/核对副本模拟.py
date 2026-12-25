"""阶段 20 只读核对：从 00/02/03/05/14 的 CSV 独立复算，可选核对 CLI 和正式表。Python 3.10+。"""

import argparse
import csv
import math
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from io import StringIO
from itertools import product
from json import loads
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
CHECK = run_path(str(ROOT / '核对.py'))
raw = cache(CHECK['raw'])
rows = CHECK['rows']
FILTERS = dict(table='入口表', id='原键', tier='难度档', slot='关卡序号')
KEY = tuple(FILTERS.values())
PREFIX = KEY + tuple('难度 归属 选关口径 章节键 章内序号 入口名 stage_id stage状态 room_id add_level 系统开放等级 '
                     '难度开放等级 请求显示等级 开放等级 任务键 任务开放等级 unlock_type unlock_value '
                     'recommend_fighting 推荐战力 战力口径 cost_strength stage_pass_time'.split())
HEADERS = {
    'entries': PREFIX + tuple('首房规则 首房敌级 首房敌HP 口径 计入房数 可选或候选房数 计入敌数 计入敌HP 试算HP 生存秒 '
                              '追加波数 参照键 参照HP 参照攻 参照防 窗口百分数 每段命中 普攻六击 技能合计 '
                              '逐批整轮 折合输出秒 峰值探针 可承探针 预留击数 预留后HP'.split()),
    'waves': KEY + tuple('stage_id room_id 路径性质 计入 规则 波次 来源房间 敌数 敌HP 试算HP 整轮 峰值探针'.split()),
    'boss': tuple('样本 取样口径 入口键 stage_id room_id 难度档 人物模型 人物HP Boss BossHP 场景限时秒 窗口百分数 '
                  '每段命中 预留击数 普攻六击 技能合计 敌首击中值 可承中值击 预留后HP 单次自损 血量允许施技数 '
                  '最少整轮 折合输出秒 限时整轮 最多施技数 所需施技数 限时输出 余缺 预算状态'.split()),
}
FILES = dict(entries='逐档预算', waves='房间波次', boss='Boss预算')
IDENTITY = dict(entries=KEY, waves=KEY + ('room_id', '波次'), boss=('样本', '人物模型'))
MAIN, EXPLORE = 'map_copy_main', 'map_copy'


def index(records, columns):
    result = {}
    for row in records:
        key = tuple(str(row[c]) for c in columns)
        assert key not in result, ('duplicate', columns, key)
        result[key] = row
    return result


@cache
def hit_chain():
    groups = defaultdict(list)
    for r in rows('05实战/命中链.csv'):
        assert r['hurt_type'] == '0'
        groups[r['skill_leaf'] if r['组'] == '主角' else r['组']].append(float(r['hurt_rate']))
    assert groups['10010'] == [.3, .3, .3, .3, .4, .6] and groups['10050'] == [.4] * 3
    return groups


def cycle(standard, hits):
    # 每段先取整；重复只增加技能段，不增加普攻，也不增加一次施技的自损。
    basic, skill = (sum(math.floor(standard * rate) for rate in hit_chain()[leaf])
                    for leaf in ('10010', '10050'))
    return basic, hits * skill


def incoming(standard, atk, defense, rate=1):
    return math.floor(standard * (atk / (atk + defense)) * rate)


def survivable(hp, damage):
    n = math.ceil(hp / damage) - 1
    assert n * damage < hp <= (n + 1) * damage, (hp, damage, n)
    return n


@cache
def sources():
    entries = index(rows('02副本入口/入口.csv'), KEY)
    first = index(rows('14成长与难度/成长难度对照.csv'), KEY)
    assert entries.keys() == first.keys() and len(entries) == 949
    stages = index(rows('03关卡/关卡.csv'), ('stage_id',))
    rooms, monsters = defaultdict(list), defaultdict(list)
    for r in rows('03关卡/房间.csv'):
        if r['stage_id']:
            rooms[r['stage_id']].append(r)
    for m in rows('03关卡/怪物.csv'):
        if m['stage_id']:
            monsters[m['stage_id'], m['room_id'], int(m['波次'])].append(m)
    defense = index(rows('03关卡/防守波次.csv'), ('stage_id', 'room_id', '波次'))
    attrs = index(rows('03关卡/属性.csv'), ('monster_id', '等级'))
    missing = Counter()
    for key, e in entries.items():
        sid = e['stage_id']
        assert all(e[k] == first[key][k] for k in PREFIX), key
        if int(sid) not in raw('map_stage'):
            assert e['stage状态'] == '缺表键' and not rooms[sid] and (sid,) not in stages, key
            missing[sid] += 1
            continue
        stage = stages[sid,]
        assert e['stage状态'] == '已关联' and e['room_id'] == raw('map_stage')[int(sid)]['room_id']
        assert {int(r['room_id']) for r in rooms[sid]} == set(loads(stage['房间集合'])), key
        if e['入口表'] == MAIN:
            for col, path in [('图必经房', '图必经'), ('图可选房', '图可选')]:
                assert {int(r['room_id']) for r in rooms[sid] if r['路径性质'] == path} == set(loads(stage[col])), key
        else:
            assert [r['room_id'] for r in rooms[sid] if r['路径性质'] == '配置起点'] == [e['room_id']], key
    assert (len(missing), sum(missing.values())) == (15, 25)
    return entries, first, rooms, monsters, defense, attrs


@cache
def batches(key):
    entries, first, rooms, monsters, defense, attrs = sources()
    e = entries[key]
    sid, main = e['stage_id'], e['入口表'] == MAIN
    result, levels = [], set()
    for room in rooms[sid]:
        rid, rule = room['room_id'], room['规则']
        included = room['路径性质'] == ('图必经' if main else '配置起点')
        timer = loads(room['battle_rule_param'])[0] if main and rule == '生存' else None
        # 以模板枚举批次，不让空房、只有守护对象的波零随敌方筛选消失。
        for wave, src in enumerate([int(rid), *loads(room['后续波次模板'])]):
            enemies, bosses = [], []
            for m in monsters[sid, rid, wave]:
                assert int(m['来源房间']) == src and m['路径性质'] == room['路径性质']
                if m['敌方'] != '1':
                    continue
                lv = int(m['房间值']) + int(e['add_level'])
                a = attrs[m['monster_id'], str(lv)]
                assert a['状态'] == '已算' and Decimal(a['def']) == 0, (key, rid, lv)
                hp, damage = Decimal(a['hp']), Decimal(a['标准伤害'])
                if e['入口表'] == EXPLORE:
                    i = int(e['难度档']) - 1
                    assert lv == loads(m['探索各档等级'])[i]
                    assert hp == loads(m['探索各档HP'], parse_float=Decimal)[i]
                    assert damage == loads(m['探索各档标伤'], parse_float=Decimal)[i]
                else:
                    assert (lv, hp, damage) == (int(m['等级']), Decimal(m['hp']), Decimal(m['标准伤害']))
                if rid == e['room_id']:
                    levels.add(lv)
                enemies.append((hp, float(damage), float(a['atk'])))
                if m['role_type'] == '4':
                    bosses.append(hp)
            total = sum((enemy[0] for enemy in enemies), Decimal(0))
            if rule == '防守':
                w = defense[sid, rid, str(wave)]
                assert (src, len(enemies), total) == (int(w['来源房间']), int(w['敌方数']), Decimal(w['敌HP合计']))
            ko = main and rule in ('无', '清怪') and room['room_type'] != '0' and bosses
            trial = None if timer else sum(bosses) if ko else total
            row = {c: e[c] for c in (*KEY, 'stage_id')}
            row.update(room_id=rid, 路径性质=room['路径性质'], 计入=int(included), 规则=rule, 波次=wave,
                       来源房间=src, 敌数=len(enemies), 敌HP=total, 试算HP=trial)
            result.append((row, enemies, timer))
    start = [w for w, _, _ in result if w['room_id'] == e['room_id']]
    if result:
        assert start[0]['规则'] == first[key]['首房规则'] and len(levels) <= 1, key
        assert next(iter(levels), None) == (int(first[key]['首房敌级']) if first[key]['首房敌级'] else None), key
        assert sum(w['敌HP'] for w in start) == Decimal(first[key]['首房敌HP']), key
    return result


def routes(window=65, hits=1, reserve=0, level=None, **filters):
    entries, first, *_ = sources()
    budgets, waves = [], []
    for key, e in entries.items():
        if any(e[FILTERS[k]] != str(v) for k, v in filters.items()):
            continue
        row = {c: e[c] for c in PREFIX}
        row.update({c: first[key][c] for c in ('首房规则', '首房敌级', '首房敌HP')})
        budgets.append(row)
        if e['stage状态'] == '缺表键':
            row.update(逐批整轮=None, 折合输出秒=None)
            continue
        ref = level or (int(e['recommend_fighting']) if e['recommend_fighting'] else None)
        if ref is not None:
            panel = raw('entity_fight_value')[ref]
            hp, atk, defense = (int(panel[c]) for c in ('hp', 'atk', 'def'))
            basic, skill = cycle(atk + int(raw('skill_hurt')[ref]['hurt']), hits)
        else:
            assert e['入口表'] == EXPLORE and e['难度档'] == '2'
            row.update(参照键=None, 参照HP=None, 参照攻=None, 参照防=None, 普攻六击=None, 技能合计=None,
                       峰值探针=None, 可承探针=None, 预留后HP=None)
        selected, timers = [], []
        for batch, enemies, timer in batches(key):
            w = batch.copy()
            waves.append(w)
            if w['计入']:
                selected.append(w)
                if timer:
                    timers.append(timer)
            if ref is not None and enemies:
                w['峰值探针'] = max(incoming(s, attack, defense) for _, s, attack in enemies)
                if w['试算HP'] is not None:
                    w['整轮'] = math.ceil(w['试算HP'] / (basic + skill))
            if ref is None or timer:
                w['整轮'] = None
            if ref is None:
                w['峰值探针'] = None
        n = sum(w['敌数'] for w in selected)
        nr = sum(w['波次'] == 0 for w in selected)
        assert nr and len(timers) <= 1, key
        row.update(计入房数=nr, 可选或候选房数=sum(w['波次'] == 0 and not w['计入'] for w, _, _ in batches(key)),
                   计入敌数=n, 计入敌HP=sum(w['敌HP'] for w in selected), 追加波数=len(selected) - nr,
                   逐批整轮=None, 折合输出秒=None)
        if timers:
            row.update(生存秒=timers[0], 试算HP=None)
        elif n:
            row['试算HP'] = sum(w['试算HP'] for w in selected)
        if ref is not None and n:
            peak = max(w['峰值探针'] for w in selected if w['敌数'])
            row.update(参照键=ref, 参照HP=hp, 参照攻=atk, 参照防=defense, 窗口百分数=window, 每段命中=hits,
                       普攻六击=basic, 技能合计=skill, 峰值探针=peak, 预留击数=reserve, 预留后HP=hp-reserve*peak)
            if peak:
                row['可承探针'] = survivable(hp, peak)
            if not timers:
                rounds = sum(w['整轮'] for w in selected if w['敌数'])
                row.update(逐批整轮=rounds, 折合输出秒=rounds * 400 / window)
    return budgets, waves


@cache
def panels():
    bosses = index((r for r in rows('05实战/房间怪物.csv') if r['类型'] == '4'), ('样本',))
    data = index(rows('05实战/攻防窗口.csv'), IDENTITY['boss'])
    assert len(bosses) == 14 and len(data) == 31
    assert set(bosses) == {(sample,) for sample, _ in data}
    return [(r, bosses[sample,]) for (sample, _), r in data.items()]


def boss_rows(window=65, hits=1, reserve=0):
    result = []
    for p, b in panels():
        sample = p['样本']
        tier = int(b['AI下标'])
        assert b['entity_role'] == p['Boss'] and b['只数'] == '1' and b['取样口径'] == p['取样口径']
        hp, target = Decimal(p['人物HP']), Decimal(b['HP'])
        assert target == Decimal(p['BossHP']) and float(b['DEF']) == 0
        standard = float(p['人物ATK']) + int(raw('skill_hurt')[int(p['人物等级'])]['hurt'])
        basic, skill = cycle(standard, hits)
        hit = incoming(float(b['标准伤害']), float(b['ATK']), float(p['人物DEF']), hit_chain()[sample][0])
        assert (basic, skill, hit) == (int(p['普攻六击中值']), hits * int(p['技能三击中值']), int(p['敌首击中值'])), sample
        tax = -hp * loads(raw('buff_base')[30000042]['param_value'], parse_float=Decimal)[0] if b['取样口径'] == '试炼' else 0
        assert tax == Decimal(p['每次触发房间自损'])
        left, limit = hp - reserve * hit, int(p['场景限时秒'] or 0)
        row = dict(样本=sample, 取样口径=b['取样口径'], 入口键=b['入口键'], stage_id=b['stage'], room_id=b['房间键'],
                   难度档=tier, 人物模型=p['人物模型'], 人物HP=hp, Boss=b['entity_role'], BossHP=target,
                   场景限时秒=limit if p['场景限时秒'] else None, 窗口百分数=window, 每段命中=hits, 预留击数=reserve,
                   普攻六击=basic, 技能合计=skill, 敌首击中值=hit, 可承中值击=survivable(hp, hit), 预留后HP=left, 单次自损=tax)
        result.append(row)
        if left <= 0:
            row.update(dict.fromkeys('普攻六击 技能合计 最少整轮 折合输出秒 限时整轮 最多施技数 所需施技数 限时输出 余缺'.split()))
            continue
        allowance = survivable(left, tax) if tax else None
        if tax:
            row['血量允许施技数'] = allowance

        def casts(n):
            return 0 if not skill else n if allowance is None else min(n, allowance)

        def output(n):
            return basic * n + skill * casts(n)

        # 仅普攻必能覆盖目标，按单调输出二分，不使用限时轮数作为搜索上限。
        lo, hi = 0, math.ceil(target / basic)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if output(mid) >= target:
                hi = mid
            else:
                lo = mid
        assert output(hi-1) < target <= output(hi)
        row.update(最少整轮=hi, 折合输出秒=hi*400/window)
        if limit:
            timed = limit * window // 400
            gap = max(0, target - timed * basic)
            row.update(限时整轮=timed, 最多施技数=casts(timed), 限时输出=output(timed), 余缺=output(timed)-target)
            if skill or not gap:
                row['所需施技数'] = math.ceil(gap / skill) if gap else 0
            assert (hi <= timed) == (row['余缺'] >= 0)
    return result


def check_routes():
    budgets, waves = routes()
    by_key = index(budgets, KEY)
    assert len(by_key) == 949 and len(index(waves, IDENTITY['waves'])) == 2940
    assert sum(w['波次'] == 0 for w in waves) == 2785
    assert sum(r['stage状态'] == '缺表键' for r in budgets) == 25
    assert sum(r.get('计入敌数') == 0 for r in budgets) == 10
    assert sum(bool(r.get('生存秒')) for r in budgets) == 40

    def main(cid):
        return by_key[MAIN, str(cid), '1', '1']

    a, b = main(805), main(809)
    assert a['参照键'] == b['参照键'] == 35 and (a['计入敌HP'], b['计入敌HP']) == (4309240, 19391576)
    assert (a['逐批整轮'], b['逐批整轮']) == (21, 93)
    # 14-7 终房规则为无，也按清场判胜；仅此房假设 KO 清残敌。
    last = main(1407)
    assert (last['计入敌HP'], last['试算HP'], last['逐批整轮']) == (75716176, 59433128, 87)
    for r in (a, b):
        assert (r['普攻六击'], r['技能合计'], r['峰值探针'], r['可承探针']) == (136123, 74250, 26964, 22)
    ko = main(2601)
    assert ko['计入敌HP'] == Decimal('2407259239.4') and ko['试算HP'] == Decimal('2272019956.4')
    assert (ko['逐批整轮'], ko['峰值探针'], ko['可承探针']) == (235, 1956656, 14)
    d = main(2401)
    defense = [w for w in waves if w['stage_id'] == d['stage_id']]
    assert [(w['波次'], w['敌数'], w.get('整轮')) for w in defense] == [
        (0, 0, None), (1, 4, 56), (2, 4, 56), (3, 4, 56), (4, 4, 125)]
    assert d['追加波数'] == 4 and d['试算HP'] == d['计入敌HP'] == 1888865265
    assert d['逐批整轮'] == 293 > math.ceil(d['试算HP'] / (d['普攻六击'] + d['技能合计']))
    s = main(1401)
    assert (s['生存秒'], s['试算HP'], s['逐批整轮'], s['折合输出秒']) == (45, None, None, None)
    branch = main(306)
    assert (branch['计入房数'], branch['可选或候选房数'], branch['计入敌HP']) == (4, 2, 1608840)
    assert {w['room_id'] for w in waves if w['stage_id'] == branch['stage_id'] and not w['计入']} == {'2021402', '2021404'}
    assert by_key['map_copy_partner', '101', '1', '1']['stage状态'] == '缺表键'
    one, two, three = [by_key[EXPLORE, '2', str(i), '1'] for i in (1, 2, 3)]
    assert (one['计入敌HP'], two['计入敌HP'], three['计入敌HP']) == (54048, 403536, 403536)
    assert two['参照键'] is two['逐批整轮'] is None
    override, _ = routes(table=EXPLORE, id=2, slot=1, level=20)
    assert len(override) == 3 and override[1]['峰值探针'] == override[2]['峰值探针'] == three['峰值探针']
    assert override[1]['逐批整轮'] == override[2]['逐批整轮'] == three['逐批整轮']
    return budgets, waves


def check_boss():
    trial = next(r for r in boss_rows() if r['取样口径'] == '试炼')
    assert (trial['敌首击中值'], trial['可承中值击'], trial['单次自损'], trial['血量允许施技数']) == (5086, 75, 19128, 19)
    assert (trial['最少整轮'], trial['所需施技数'], trial['余缺']) == (53, 28, -400097)
    cases = {}
    for hits, reserve in product((0, 1, 2), (0, 10, 30, 75, 76)):
        group = cases[65, hits, reserve] = boss_rows(65, hits, reserve)
        r = next(r for r in group if r['取样口径'] == '试炼')
        if reserve == 76:
            assert r['预留后HP'] < 0 and r['最少整轮'] is r['限时输出'] is None
        else:
            allowed = {0: 19, 10: 17, 30: 12, 75: 0}[reserve]
            assert r['血量允许施技数'] == allowed and r['最多施技数'] == (allowed if hits else 0)
            assert r['限时整轮'] == 48 and r['限时输出'] == 48 * 86812 + allowed * 47352 * hits
    controls = list(rows('05实战/试炼血量预算.csv'))
    assert len(controls) == 18
    for source in controls:
        args = int(Decimal(source['窗口比']) * 100), int(source['每技能段次数']), int(source['预留敌首击数'])
        if args not in cases:
            cases[args] = boss_rows(*args)
        r = next(r for r in cases[args] if r['样本'] == source['样本'])
        for k, c in [('限时整轮', '完整四秒轮'), ('血量允许施技数', '血量允许施技数'), ('最多施技数', '按窗口最多施技数'),
                     ('所需施技数', '补足BossHP所需施技数'), ('限时输出', '可输出中值'), ('余缺', '对BossHP余缺')]:
            assert r[k] == Decimal(source[c]), (args, k, r[k], source[c])
    for args in [(1, 0, 0), (100, 1000, 0), (100, 1000, 1000000)]:
        cases[args] = boss_rows(*args)
    assert all(r['最少整轮'] is None for r in cases[100, 1000, 1000000])
    return cases


def parse_csv(stream, mode):
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames
    assert header and all(header) and len(set(header)) == len(header), (mode, header)
    assert tuple(c for c in header if c in HEADERS[mode]) == HEADERS[mode], (mode, header)
    data = list(reader)
    assert all(None not in r and None not in r.values() for r in data), mode
    return header, data


def compare(mode, actual, expected, args):
    got, want = (index(data, IDENTITY[mode]) for data in (actual, expected))
    assert got.keys() == want.keys(), (args, len(got), len(want), list(got.keys() ^ want.keys())[:5])
    # 仅断言已定义的值和明确要求的空值；说明文字由正式报表与默认 CLI 互核。
    for key, row in want.items():
        for col, value in row.items():
            text = got[key][col]
            if value is None or isinstance(value, str):
                ok = text == ('' if value is None else value)
            elif col == '折合输出秒':
                ok = text and math.isclose(float(text), value, rel_tol=0, abs_tol=5.01e-7)
            else:
                ok = text and Decimal(text) == value
            assert ok, (args, key, col, text, value)


def route_cases():
    for opts in [dict(id=101), dict(tier=''), dict(table=MAIN, id=2401, level=1, hits=0, window=1, reserve=1000000),
                 dict(table=MAIN, id=2601, level=150, hits=1000, window=100, reserve=10), dict(table=EXPLORE, slot=2),
                 dict(table=EXPLORE, id=2, tier=2, slot=1, level=20, hits=2, reserve=30), dict(table=EXPLORE, tier=3)]:
        es, ws = routes(**opts)
        assert es and ws, opts
        if opts.get('level') == 1:
            assert es[0]['预留后HP'] < 0 and es[0]['折合输出秒'] == es[0]['逐批整轮'] * 400
        yield [f'{k}={v}' for k, v in opts.items()], es, ws


def cli_checks(exe, budgets, waves, cases, filtered):
    def call(*args):
        return subprocess.run([str(exe), 'dungeon', *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, expected, *args):
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        header, data = parse_csv(StringIO(p.stdout), mode)
        compare(mode, data, expected, args)
        return header, data

    for mode, expected in [('entries', budgets), ('waves', waves), ('boss', cases[65, 1, 0])]:
        actual = verify(mode, expected, mode)
        with (ROOT / '20副本模拟' / f'{FILES[mode]}.csv').open(encoding='utf-8-sig', newline='') as f:
            assert parse_csv(f, mode) == actual, ('formal CSV differs from default CLI', mode)
        if mode == 'entries':
            assert verify(mode, expected) == actual

    for args, es, ws in filtered:
        verify('entries', es, *args)
        verify('waves', ws, 'waves', *args)
    for (window, hits, reserve), expected in cases.items():
        verify('boss', expected, 'boss', f'window={window}', f'hits={hits}', f'reserve={reserve}')
    invalid = [('bad',), ('entries', 'hits=1', 'hits=2'), ('waves', 'id=2', 'id=2'), ('entries', 'unknown=1'),
               ('entries', 'window=0'), ('window=101',), ('boss', 'hits=-1'), ('hits=1001',), ('hits=1.5',),
               ('reserve=-1',), ('reserve=1000001',), ('level=0',), ('waves', 'level=151'), ('level=',),
               ('tier=0',), ('tier=4',), ('slot=-1',), ('id=x',), ('table=',), ('window=99999999999999999999999',)]
    invalid.extend(('boss', arg) for arg in ('level=1', 'table=map_copy', 'id=2', 'tier=1', 'tier=', 'slot=1'))
    for args in invalid:
        p = call(*args)
        assert p.returncode > 0 and not p.stdout and p.stderr, (args, p.returncode, p.stdout[:200], p.stderr)
    print(f'CLI：三份正式表、默认模式、筛选和参数边界、{len(cases)} 组 Boss 预算及 {len(invalid)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='可选：核对分析器 dungeon 命令及已生成的三份正式 CSV')
    args = parser.parse_args()
    budgets, waves = check_routes()
    cases, filtered = check_boss(), list(route_cases())
    print(f'原表：{len(budgets)} 个复合键（含 25 个缺键入口）、{len(waves)} 条房间波次、'
          f'{len(panels())} 条 Boss 样本 × {len(cases)} 组参数、{len(filtered)} 组筛选通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), budgets, waves, cases, filtered)


if __name__ == '__main__':
    main()
