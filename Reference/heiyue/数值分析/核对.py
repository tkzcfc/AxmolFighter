"""Python 3.10+；仅使用交付目录的 CSV、Markdown 和关卡推导函数，不依赖游戏或中间数据。"""
import csv
import re
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise
from json import loads
from math import ulp
from pathlib import Path
from runpy import run_path
from statistics import median
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
DETAIL = ROOT / '00数据/明细'


def rows(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, strict=True)


def keyed(path, field):
    result = {}
    for row in rows(path):
        key = int(row[field])
        assert key not in result, (path, field, key)
        result[key] = row
    return result


def raw(name):
    return keyed(DETAIL / f'{name}.csv', '原行键')


def files():
    sizes = {}
    for path in ROOT.rglob('*.csv'):
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, strict=True)
            header = next(reader, [])
            assert header and all(header) and len(set(header)) == len(header), path
            count = 0
            for count, row in enumerate(reader, 1):
                assert len(row) == len(header), (path, reader.line_num, len(row), len(header))
            sizes[path] = count, header
    docs = list(ROOT.rglob('*.md'))
    links = 0
    for path in docs:
        text = re.sub(r'(?ms)^```.*?^```[^\n]*|`[^`\n]*`', '', path.read_text(encoding='utf-8-sig'))
        # 行内链接、图片和引用定义；只检查本地路径，不校验锚点或访问网络。
        for dest in re.findall(r'(?:\]\(\s*|^\s*\[[^\]\n]+\]:\s*)(<[^>\n]+>|(?:[^\s()]|\([^()]*\))+)', text, re.M):
            url = urlsplit(dest.strip('<>'))
            if not url.scheme and not url.netloc and url.path and not url.path.startswith('/'):
                links += 1
                assert (path.parent / unquote(url.path)).exists(), (path, dest)
    index = list(rows('00数据/表索引.csv'))
    assert len(index) == len({r['表名'] for r in index}) == 420
    assert sum(int(r['行数']) for r in index) == 220797
    details = {r['表名']: r for r in index if r['收录'] == '明细'}
    assert len(details) == 364 and set(details) == {p.stem for p in DETAIL.glob('*.csv')}
    for name, r in details.items():
        n, header = sizes[DETAIL / f'{name}.csv']
        fields = r['原字段'].split('|')
        assert (n, len(fields), len(header)-1) == tuple(int(r[k]) for k in ('行数', '字段数', '导出字段数')), name
        assert header == ['原行键'] + [k for k in fields if k not in r['明细排除字段'].split('|')], name
    print(f'结构：{len(sizes)} CSV、{len(docs)} Markdown、{links} 个相对链接；'
          f'索引 {len(index)} 表，明细 {len(details)} 表 / {sum(int(r["行数"]) for r in details.values())} 行')


def growth():
    exp, fight = raw('other_exp'), raw('entity_fight_value')
    levels = keyed('01成长/等级战力对照.csv', '键')
    assert set(fight) == set(range(201)) and set(levels) == set(range(1, 201))
    power, cumulative, total, rounded = {}, {}, 0, 0
    for k, row in fight.items():
        a, d, h, power[k] = (int(row[c]) for c in ('atk', 'def', 'hp', 'fight_value'))
        assert power[k] == a + d + (h + 5) // 10, k
        rounded += power[k] - (a + d + h // 10)
    for k in range(1, 201):
        r = levels[k]
        assert int(r['战力']) == power[k] > power[k-1], k
        if k <= 150:
            cumulative[k] = total
            assert (r['到级累计经验'], r['本级经验条']) == (str(total), exp[k]['exp']), k
            total += int(exp[k]['exp'])
    assert (cumulative[150], total, rounded) == (14319270, 14522330, 81)
    print(f'成长：到 150 级 {cumulative[150]}，填满 {total}；战力公式 {len(power)}/201，较向下取整多 1 的有 {rounded} 键')
    return power, cumulative


def entries(power):
    data = list(rows('02副本入口/入口.csv'))
    assert len(data) == len({tuple(r[k] for k in ('入口表', '原键', '难度档', '关卡序号')) for r in data}) == 949
    stages = keyed('03关卡/关卡.csv', 'stage_id')
    source = raw('map_stage')
    assert len(stages) == 1100 and stages.keys() == source.keys()
    for sid, stage in stages.items():
        assert all(stage[k] == source[sid][k] for k in ('room_id', 'exp', 'cost_strength', 'stage_pass_time')), sid
    targets = Counter(int(r['stage_id']) for r in data)
    hits = sum(targets[k] for k in stages)
    assert (len(targets), len(targets.keys() & stages.keys()), hits) == (785, 770, 924)
    for r in data:
        stage = stages.get(int(r['stage_id']))
        assert r['stage状态'] == ('已关联' if stage else '缺表键'), r['stage_id']
        assert all(r[k] == (stage[k] if stage else '') for k in ('room_id', 'cost_strength', 'stage_pass_time')), r['stage_id']
        if r['recommend_fighting']:
            assert int(r['推荐战力']) == power[int(r['recommend_fighting'])], r['原键']
    normal = [r for r in data if r['入口表'] == 'map_copy_main' and r['归属'] == '章节内'
              and r['难度档'] == '1' and r['选关口径'] != '仅配置']
    main = {int(r['原键']): r for r in normal}
    assert len(main) == len(normal) == 362
    print(f'入口：{len(data)} 个复合键 → {len(stages)} 关，{hits} 行命中，{len(data)-hits} 行缺键；普通章内 {len(main)} 关')
    return main, stages


def chapters(main, stages, power, cumulative):
    tasks = {k: t for k, t in raw('other_task').items() if t['task_type'] == '1'}
    successor = {int(t['task_open_prev_id']): k for k, t in tasks.items()}
    before, task, rewards = {}, 0, 0
    while task in successor:
        task = successor[task]
        assert task not in before, task
        before[task] = rewards
        t = tasks[task]
        rewards += sum(n for item, n in zip(loads(t['task_gift']), loads(t['task_gift_num']), strict=True) if item == 18003)
    assert len(before) == len(tasks) == 101 and rewards == 895000
    report = keyed('01成长/普通主线章节对照.csv', '章')
    order = loads(raw('map_province')[1]['stage_chapter_id'])[0]
    assert len(order) == len(report) == 37 and set(order) == set(report)
    books, copies, hurt = raw('map_chapter'), raw('map_copy_main'), raw('skill_hurt')
    rooms = {(r['stage_id'], r['room_id']): r for r in rows('03关卡/房间.csv') if r['stage_id']}
    prior_exp, gates, lookups, seen = 0, [], Counter(), []
    stamina, checkpoints = 0, {}
    for ch in order:
        ids, summary = loads(books[ch]['main_copys']), report[ch]
        assert [int(summary[k]) for k in ('首副本', '末副本', '本章关数')] == [ids[0], ids[-1], len(ids)], ch
        for pos, cid in enumerate(ids, 1):
            seen.append(cid)
            r, src = main[cid], copies[cid]
            assert (int(r['章节键']), int(r['章内序号'])) == (ch, pos), cid
            assert all(r[k] == src[k] for k in ('stage_id', 'add_level', 'recommend_fighting', 'unlock_type', 'unlock_value')), cid
            stage = stages[int(r['stage_id'])]
            levels = loads(rooms[r['stage_id'], r['room_id']]['monster_levels'])
            assert len(set(levels[:3])) == 1 and r['add_level'] == stage['主线增级'] == '0', cid
            m, k = levels[0] + int(r['add_level']), int(r['recommend_fighting'])
            h, d = (m + 9) // 10, max(1, m // 10)
            assert (hurt[h]['hurt'], hurt[d]['monster_hurt']) == ('800', '0'), cid
            lookups[h-k, d-k] += 1
            cond = dict(zip(loads(src['unlock_type']), loads(src['unlock_value']), strict=True))
            assert r['开放等级'] == str(cond.get(2, '')), cid
            if 2 in cond:
                assert pos == 1 and cond[2] == int(tasks[cond[1]]['task_open_level']), cid
                gates.append((ch, cond[2]))
                checkpoints[cond[2]] = dict(关数=len(seen)-1, 体力=stamina, 升级经验=cumulative[cond[2]],
                                             关卡经验=prior_exp, 任务经验=before[cond[1]])
            if pos == 1:
                task = cond[1]
                lv = int(tasks[task]['task_open_level'])
                assert (r['任务键'], r['任务开放等级']) == (str(task), str(lv)), cid
                ratio, gap = power[k] / power[lv], cumulative[lv] - prior_exp - before[task]
                expected = {'首关条件1任务': task, '任务开放级': lv, '首关条件2等级': cond.get(2, ''),
                            '到任务级累计经验': cumulative[lv], '此前各关一次展示经验': prior_exp, '主线依赖链前置任务经验': before[task],
                            '到任务级账面差额': gap, '首推荐战力': power[k], '任务级标准战力': power[lv], '首推荐键': k,
                            '首关首房': r['room_id'], '首房普通怪级': m, '怪物HP查表级': h, '怪物出手标准伤害查表级': d}
                assert all(summary[key] == str(v) for key, v in expected.items()), ch
                assert float(summary['首推荐除任务级标准']) == round(ratio, 5), ch
                if ch in (6, 24, 26):
                    print(f'{cid}：推荐/任务级标准={power[k]}/{power[lv]}={ratio:.5f}；'
                          f'章前差额={cumulative[lv]}−{prior_exp}−{before[task]}={gap}；怪级 {m} → HP/标伤键 {h}/{d}')
            prior_exp += int(stage['exp'])
            stamina += int(stage['cost_strength'])
    assert len(seen) == len(main) and set(seen) == set(main) and gates == list(zip(range(6, 37, 2), range(30, 106, 5)))
    assert lookups == {(0, 0): 121, (1, 0): 96, (0, -1): 145} and prior_exp == 144800
    print(f'{len(order)} 章、{len(gates)} 处等级条件；(HP键−推荐键, 标伤键−推荐键)={dict(lookups)}；'
          f'一次预算 {prior_exp}+{rewards}={prior_exp+rewards}，占到级经验 {(prior_exp+rewards)/cumulative[150]:.2%}')
    # 在计入门槛首关前取快照；相邻快照相减，含起点、不含终点。
    gaps = {}
    for a, b in pairwise(checkpoints):
        gap = {c: n - checkpoints[a][c] for c, n in checkpoints[b].items()}
        gap['差额'] = gap['升级经验'] - gap['关卡经验'] - gap['任务经验']
        gaps[a, b] = gap
    return gaps


def compare(main, stages):
    groups = defaultdict(dict)
    for cid, row in main.items():
        stage = stages[int(row['stage_id'])]
        if loads(stage['图可选房']) == [] and set(loads(stage['各房规则'])) == {'清怪'}:
            hp = Decimal(stage['图必经房敌HP'])
            assert hp > 0 and hp == Decimal(stage['并集敌HP合计']), cid
            groups[int(row['推荐战力'])][cid] = hp
    ratios = [max(g.values()) / min(g.values()) for g in groups.values() if len(g) > 1]
    count, mid, twice = sum(map(len, groups.values())), median(ratios), sum(x >= 2 for x in ratios)
    assert (count, len(ratios), twice, round(mid, 3)) == (302, 78, 36, Decimal('1.930'))
    print(f'无可选房且全清怪：{count} 关 / {len(groups)} 推荐战力档；{len(ratios)} 个多关档内必经敌 HP 最高/最低，'
          f'中位数 {mid:.9f} ≈ {mid:.3f}，其中 {twice} 档 ≥2')
    power = int(main[805]['推荐战力'])
    g = groups[power]
    assert (power, g[805], g[809]) == (182822, 4309240, 19391576)
    assert g[805] == min(g.values()) and g[809] == max(g.values())
    print(f'推荐 {power}：805（stage {main[805]["stage_id"]}）{g[805]}，809（stage {main[809]["stage_id"]}）{g[809]}，'
          f'比值 {g[809]/g[805]:.7f}；仅比较配置 HP，不推断实际难度。')


def amounts(row, ids, values):
    result = Counter()
    for key, n in zip(loads(row[ids]), loads(row[values]), strict=True):
        result[key] += n
    return result


def stats(values):
    return values[6], values[7], values[5]


def monster_curves():
    # 仅加载函数，不运行生成入口；保留插值、类型倍率、取整和定点化顺序。
    stage = run_path(str(ROOT / '03关卡/生成.py'))
    attrs, hurts = ({k: {c: loads(v) for c, v in r.items()} for k, r in raw(table).items()}
                    for table in ('entity_attribute', 'skill_hurt'))
    rates = [1] * len(stage['ATTRS'])
    curves = defaultdict(dict)
    for typ, name in ((2, '怪物血量基准'), (3, '精英DB血量'), (4, 'BossDB血量')):
        role = {'role_type': typ, 'attribute_rate': rates}
        for k in range(1, 2001):
            info = stage['derive'](role, k, attrs, hurts)
            curves[name][k] = info['取整HP']
            if typ == 2:
                curves['普通DB基础伤害'][k] = Decimal(str(info['角色倍率前伤害']))
                curves['怪物标伤'][k] = Decimal(str(info['标准伤害']))
    assert curves['BossDB血量'][190] == 246532
    return curves


def source_values():
    curves, composition, gains = monster_curves(), {}, {}
    for table, fields in (
        ('other_exp', {'经验条': 'exp'}),
        ('entity_fight_value', {'标准战力': 'fight_value', '标准攻': 'atk', '标准防': 'def', '标准生命': 'hp'}),
        ('skill_hurt', {'怪物血量加项': 'hurt', '怪物标伤加项': 'monster_hurt'}),
    ):
        data = raw(table)
        for name, field in fields.items():
            curves[name] = {k: Decimal(r[field]) for k, r in data.items()}

    # 成本按出发级，属性按到达级；八件同步不含独立的全身档。
    def steps(system, part, costs, attrs):
        total = 0
        for level in sorted(costs):
            total += costs[level]
            delta = tuple(b - a for a, b in zip(attrs[level], attrs[level+1], strict=True))
            gains[system, part, level+1] = dict(本级金币=costs[level], 累计金币=total,
                                               新增攻击=delta[0], 新增防御=delta[1], 新增生命=delta[2])

    parts, levels = range(1, 9), range(400)
    costs = {p: {} for p in parts}
    factors = defaultdict(Counter)
    attrs = {p: {0: (0, 0, 0)} for p in parts}
    for r in raw('item_equip_intensify').values():
        p = int(r['part'])
        lo, hi = loads(r['intensify_level'])
        assert lo == hi and lo not in costs[p], (p, lo, hi)
        price = amounts(r, 'item_id', 'item_num')
        costs[p][lo] = price[18000]
        factors[lo].update(price)
        attrs[p][lo+1] = stats(amounts(r, 'intensify_attribute_type', 'intensify_attribute_value'))
    for p in parts:
        assert costs[p].keys() == set(levels), p
        steps('装备强化', p, costs[p], attrs[p])
    curves['部位1金币'] = {k+1: n for k, n in costs[1].items()}
    combined = {k: tuple(map(sum, zip(*(attrs[p][k] for p in parts)))) for k in range(401)}
    steps('八件同步', None, {k: sum(costs[p][k] for p in parts) for k in levels}, combined)
    composition['装备强化'] = {k: combined[k] for k in range(1, 401)}

    # 突破只在越过门槛时计材料；末档之后仅核算表内假设路径。
    breaches = keyed(DETAIL / 'item_equip_breach.csv', 'breach')
    assert set(breaches) == set(range(20, 381, 20))
    paid = Counter()
    for k in levels:
        paid.update(factors[k])
        if k in breaches:
            paid.update(amounts(breaches[k], 'material', 'material_num'))
        gains['八件同步', None, k+1].update(累计攻击因子=paid[10010], 累计防御因子=paid[10011],
                                          累计突破装置=8*paid[10020], 累计强化突破石=8*paid[11271])
    for target, anchor in ((380, (289511400, 2400, 144)), (400, (362452200, 2840, 176))):
        step = gains['八件同步', None, target]
        assert (step['累计金币'], step['累计突破装置'], step['累计强化突破石']) == anchor, target

    body = composition['全身强化'] = {}
    for r in raw('item_equip_intensify_body').values():
        k, value = int(r['level']), stats(amounts(r, 'attribute_type', 'value'))
        assert k not in body or body[k] == value, k
        body[k] = value
    assert set(body) == set(range(0, 401, 10))

    weapon = keyed(DETAIL / 'item_artifact_level.csv', 'level')
    assert set(weapon) == set(range(1, 281))
    composition['武装升级'] = {k: stats(amounts(r, 'attribute_type', 'attribute_num')) for k, r in weapon.items()}
    prices = {k: amounts(weapon[k], 'cost_item_base', 'cost_num_base')[18000] for k in range(1, 280)}
    steps('武装升级', None, prices, composition['武装升级'])
    for k, total in ((10, 720), (100, 214270), (180, 2887170), (280, 20641170)):
        assert gains['武装升级', None, k]['累计金币'] == total, k

    progress = keyed(DETAIL / 'item_artifact_progress.csv', 'progress_level')
    assert set(progress) == set(range(28))
    materials = raw('item_progress_material')
    installed, extra, history = Counter(), Counter(), {}
    pieces = base_pieces = 0
    composition['武装进阶'] = {}
    for grade in range(28):
        # 当前阶空装：只计此前各阶已消耗的成品，重复材料按槽逐件计。
        if grade:
            for item in loads(progress[grade-1]['progress_material']):
                material = materials[item]
                installed.update(amounts(material, 'attr_promote_type', 'attr_promote_value'))
                recipe = amounts(material, 'update_cost_material', 'update_cost_material_num')
                pieces += 1
                base_pieces += 1 if 0 in recipe else sum(recipe.values())
        extra.update(amounts(progress[grade], 'progress_extra_attributes_type', 'progress_extra_attributes_value'))
        composition['武装进阶'][grade] = stats(installed + extra)
        history[grade] = dict(所需武装阶=grade, 历阶安装件数=pieces, 历阶全折基础材料件数=base_pieces,
                              历阶材料攻=installed[6], 历阶材料防=installed[7], 历阶材料血=installed[5],
                              至本阶额外攻=extra[6], 至本阶额外防=extra[7], 至本阶额外血=extra[5])
    assert (pieces, base_pieces) == (158, 49580)
    assert composition['武装进阶'][27] == (321900, 322040, 3222200)
    for k in prices:
        gains['武装升级', None, k+1].update(history[int(weapon[k]['step_level'])])
    return curves, composition, gains


# 逐点、误差和单位收益保留六位；斜率、截距十二位。省略末尾零不降低精度。
HALF_MICRO = Decimal('5e-7')


def formulas(curves):
    points = defaultdict(dict)
    for r in rows('15数值公式/逐点.csv'):
        name, k = r['曲线'], int(r['键'])
        assert k not in points[name], (name, k)
        value, fit, residual = (Decimal(r[c]) for c in ('原值', '拟合值', '残差'))
        assert abs(value - fit - residual) <= 3*HALF_MICRO, (name, k)
        points[name][k] = value, fit, residual
    for name, expected in curves.items():
        assert points[name].keys() == expected.keys(), name
        for k, value in expected.items():
            # derive 的倍率前伤害保留九位，较大数值的双精度末位也会影响舍入。
            tolerance = HALF_MICRO + Decimal('5e-10') + Decimal(ulp(value)) if name == '普通DB基础伤害' else 0
            assert abs(points[name][k][0] - value) <= tolerance, (name, k)

    covered = defaultdict(set)
    for r in rows('15数值公式/分段.csv'):
        name, start, end = r['曲线'], int(r['起键']), int(r['止键'])
        data = points[name]
        assert start <= end and start in data and end in data, (name, start, end)
        slope, offset, error = (Decimal(r[c]) for c in ('斜率', '截距', '最大绝对误差'))
        peak = Decimal(0)
        for k, (_, fit, residual) in data.items():
            if start <= k <= end:
                assert k not in covered[name], (name, k)
                covered[name].add(k)
                # 千亿级截距与斜率项相消，按参与运算的双精度数各留一个 ULP。
                tolerance = HALF_MICRO + (abs(k)+1)*Decimal('5e-13') + Decimal(ulp(offset) + ulp(slope*k) + ulp(fit))
                assert abs(slope*k + offset - fit) <= tolerance, (name, k)
                peak = max(peak, abs(residual))
        assert error >= 0 and abs(peak-error) <= 2*HALF_MICRO, (name, start, end)
    for name, data in points.items():
        assert covered[name] == data.keys(), name
    print(f'公式：{len(curves)} 条原表曲线；{len(points)} 条曲线共 {sum(map(len, points.values()))} 点分段覆盖')


def progression(composition, gains):
    seen = set()
    for r in rows('16属性构成/构成.csv'):
        name = r['来源']
        if name not in composition:
            continue
        k = int(r['档位'])
        assert (name, k) not in seen, (name, k)
        seen.add((name, k))
        assert tuple(int(r[c]) for c in ('攻击', '防御', '生命')) == composition[name][k], (name, k)
    required = {(name, k) for name, data in composition.items() for k in data}
    assert seen == required, required - seen

    checked = set()
    for r in rows('17养成收益/逐级收益.csv'):
        system = r['系统']
        if system not in ('八件同步', '装备强化', '武装升级'):
            continue
        target = int(r['目标级'])
        if target == (1 if system == '武装升级' else 0):
            assert int(r['本级金币']) == int(r['累计金币']) == 0
            assert all(int(r['新增' + s]) == 0 and not r['每万金币新增' + s] for s in ('攻击', '防御', '生命'))
            continue
        key = system, int(r['部位']) if system == '装备强化' else None, target
        assert key not in checked, key
        checked.add(key)
        expected = gains[key]
        for column, value in expected.items():
            assert int(r[column]) == value, (key, column, r[column], value)
        for stat in ('攻击', '防御', '生命'):
            if expected['本级金币'] == 0:
                assert not r['每万金币新增' + stat], (key, stat)
                continue
            rate = Decimal(r['每万金币新增' + stat])
            assert abs(rate - Decimal(expected['新增' + stat]*10000)/expected['本级金币']) <= HALF_MICRO, (key, stat)
    assert checked == gains.keys(), gains.keys() - checked
    print(f'养成：属性构成 {len(seen)} 档，非基线逐级成本、增量与局部收益 {len(checked)} 行')


def check_fields(key, row, expected):
    for column, value in expected.items():
        assert row[column] == str(value), (key, column, row[column], value)


def resource_budgets():
    tasks = raw('other_task')
    rewards = [amounts(tasks[int(r['task_id'])], 'task_gift', 'task_gift_num') for r in raw('other_dailytask').values()]
    assert all(r == rewards[0] for r in rewards)
    count = int(raw('other_level_guide')[1]['up_ceil'])
    daily_exp, daily_gold = (count * rewards[0][i] for i in (18003, 18000))
    active = sum(int(r['award_count']) for r in raw('other_daily_liveness_reward').values()
                 if int(r['locate_point']) <= 160 and r['award_id'] == '18003')
    online = Counter()
    for r in raw('other_everyday_online_task').values():
        if int(r['online_time']) <= 60:
            online[int(r['award_id'])] += int(r['award_count'])
    assert (count, daily_exp, daily_gold, active, online[18000], online[18002]) == (10, 16000, 10000, 16000, 10000, 1000)

    world = {k: loads(r['value']) for k, r in raw('world_config').items() if k in (108, 187, 188, 326, 328)}
    meals, interval = len(world[187]) // 2, world[326][0]
    limit = amounts(raw('other_limit')[100], 'afk_gains', 'afk_gains_num')
    times, tree, vips = raw('config_system_times'), raw('other_coin_tree'), raw('other_vip')
    panel, = {int(r['power_maxnum']) for r in raw('other_exp').values()}
    budgets = keyed('09经济/VIP资源预算.csv', 'VIP')
    assert set(budgets) == set(range(16))
    buy_prices = loads(times[12]['buy_count_consume_count'])
    quick_prices = loads(times[6]['count_consume_count'])
    ledger = {}
    for vip, ref in budgets.items():
        cap = panel + int(vips[vip]['power'])
        bonus = int(vips[vip]['limit_profit'])
        buys, shakes, quick = (loads(times[k][c])[vip] for k, c in ((12, 'buy_count'), (14, 'count'), (6, 'count')))
        prices = [loads(tree[k]['diamond'])[vip] for k in range(1, shakes+1)]
        coins = [int(tree[k]['coin']) for k in range(1, shakes+1)]
        free = next((i for i, price in enumerate(prices) if price), shakes)
        check_fields(vip, ref, {'体力面板上限': cap, '93可购次数': buys, '93购满成本18002': sum(buy_prices[:buys]),
                               '93购满毛体力': buys*world[108][0], '123次数上限': shakes, '123前缀免费次数': free,
                               '123用满标价和diamond': sum(prices), '123用满基础金币不含暴击': sum(coins),
                               '182基础快挂次数': quick, '182用满基础次数成本18002': sum(quick_prices[:quick]),
                               '182金币额外展示百分比': bonus})
        for scene, n, s, q in (('日常', 0, free, 0), ('挂机', 0, free, 1), ('购满', buys, shakes, quick)):
            idle = 12*3600 // interval if q else 0
            fast = q * (world[328][0]*3600 // interval)
            buy_cost, quick_cost = sum(buy_prices[:n]), sum(quick_prices[:q])
            income, spent = online[18002] + (idle+fast)*limit[18002], buy_cost + quick_cost
            bank, fast_gold = sum(coins[:s]), fast*limit[18000]
            ledger[scene, vip] = dict(
                界限层=100 if q else 0, 面板上限=cap, 餐数=meals, 购体次数=n, 购体支出18002=buy_cost, 补餐支出18002=0,
                毛体力=meals*world[188][1] + n*world[108][0], 日常次数=count, 日常经验=daily_exp, 活跃分=160,
                活跃经验=active, 经验合计=daily_exp+active, 在线金币=online[18000], 日常金币=daily_gold,
                存钱罐次数=s, 存钱罐金币=bank, 存钱罐标价diamond=sum(prices[:s]), 挂机段数=idle, 快挂次数=q,
                快挂支出18002=quick_cost, 挂机金币=idle*limit[18000], 快挂金币=fast_gold, 快挂额外金币预览=(fast_gold*bonus+99)//100,
                基础金币合计=online[18000]+daily_gold+bank+(idle+fast)*limit[18000], 攻击因子=(idle+fast)*limit[10010],
                防御因子=(idle+fast)*limit[10011], 收入18002=income, 支出18002=spent, 净额18002=income-spent)
    return ledger


def rounds(need, supply):
    if need <= 0:
        return 0
    return (need + supply - 1) // supply if supply else ''


def experience_budget(budget, gap):
    exp, stamina = budget['经验合计'], budget['毛体力']
    return dict(gap, 界限层=budget['界限层'], 毛体力=stamina, 体力缺口=max(0, gap['体力']-stamina),
                经验合计=exp, 经验缺口=max(0, gap['差额']-exp), 补差轮数=rounds(gap['差额'], exp),
                体力轮数=rounds(gap['体力'], stamina))


def upgrade_budget(budget, system, step):
    need, gold = step['累计金币'], budget['基础金币合计']
    result = dict(界限层=budget['界限层'], 累计金币=need, 基础金币合计=gold, 金币缺口=max(0, need-gold),
                  金币轮数=rounds(need, gold), 因子轮数='')
    for c in ('累计突破装置', '累计强化突破石', '所需武装阶', '历阶安装件数', '历阶全折基础材料件数'):
        result[c] = step.get(c, '')
    for factor in ('攻击因子', '防御因子'):
        demand, supply = step.get('累计' + factor, ''), budget[factor]
        result[factor] = '' if demand == '' else supply
        result['累计' + factor] = demand
        result[factor + '缺口'] = '' if demand == '' else max(0, demand-supply)
        result[factor + '轮数'] = '' if demand == '' else rounds(demand, supply)
    modeled = [result['金币轮数']]
    if system == '八件同步':
        factors = [result['攻击因子轮数'], result['防御因子轮数']]
        result['因子轮数'] = '' if '' in factors else max(factors)
        modeled.append(result['因子轮数'])
    result['已建模资源轮数'] = '' if '' in modeled else max(modeled)
    return result


def shop_values():
    paths, shelves = defaultdict(set), raw('other_shop_shelf')
    for shop, r in raw('other_shop').items():
        for shelf in loads(r['shelf_id']):
            if shelf in shelves:
                for goods in loads(shelves[shelf]['goods_id']):
                    paths[goods].add(f'{shop}/{shelf}')
    expected = {}
    for key, r in raw('other_shop_goods').items():
        item = int(r['item_id'])
        if item not in (10010, 10011, 10020, 11271, 11318, 18000, 18003, 18006):
            continue
        size, price, limit = (int(r[c]) for c in ('item_num', 'pay_num', 'limit_num'))
        expected[key] = dict(物品ID=item, 每份数量=size, 支付ID=r['pay_type'], 每份标价=price, 单次上限=r['pay_once_max'],
                             限购类型=r['limit_type'], 限购份数=limit, 限满数量=size*limit if limit else '',
                             限满标价=price*limit if limit else '')
    return expected, paths


def resource_checks(gaps, gains):
    ledger = resource_budgets()
    levels = (('八件同步', range(1, 381)), ('武装升级', range(2, 281)))
    steps = {(s, k): gains[s, None, k] for s, targets in levels for k in targets}
    for name, targets, columns in (('收支账本', {(): {}}, ()), ('经验覆盖', gaps, ('起级', '终级')),
                                   ('养成覆盖', steps, ('系统', '目标级'))):
        pending = {(scene, vip, *target) for scene, vip in ledger for target in targets}
        for r in rows(f'18资源循环/{name}.csv'):
            scene = r['场景'], int(r['VIP'])
            target = tuple(r[c] if c == '系统' else int(r[c]) for c in columns)
            key = scene + target
            assert key in pending, (name, key)
            pending.remove(key)
            expected = ledger[scene]
            if name == '经验覆盖':
                expected = experience_budget(expected, targets[target])
            elif name == '养成覆盖':
                expected = upgrade_budget(expected, target[0], targets[target])
            check_fields(key, r, expected)
        assert not pending, (name, len(pending), next(iter(pending)))

    goods, paths = shop_values()
    shop = keyed('18资源循环/商店兑换.csv', '商品键')
    assert shop.keys() == goods.keys(), shop.keys() ^ goods.keys()
    for key, expected in goods.items():
        check_fields(key, shop[key], expected)
        path = shop[key]['店架路径']
        assert sorted(path.split('|') if path else []) == sorted(paths[key]), (key, path)
    print(f'资源循环：{len(ledger)} 组预算 × {len(gaps)} 段经验、{len(steps)} 档养成；{len(goods)} 个商品键')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    files()
    power, cumulative = growth()
    main, stages = entries(power)
    gaps = chapters(main, stages, power, cumulative)
    compare(main, stages)
    curves, composition, gains = source_values()
    formulas(curves)
    progression(composition, gains)
    resource_checks(gaps, gains)
