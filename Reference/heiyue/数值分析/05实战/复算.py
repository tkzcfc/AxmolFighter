"""离线 PVE 截面。只取样本涉及的表，不执行游戏代码。"""
import argparse
import csv
import json
import math
import re
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent.parent.parent / 'heiyue/src/imports/table'
parser = argparse.ArgumentParser(description=__doc__)
inputs = parser.add_mutually_exclusive_group()
inputs.add_argument('--json', type=Path, help='00数据的补默认值 JSON')
inputs.add_argument('--lua', action='store_true', help='用相邻的提取.py直接解析本地原表；默认读00数据/明细')
parser.add_argument('--out', type=Path, default=HERE)
args = parser.parse_args()
if args.lua:
    sys.path.insert(0, str(HERE.parent / '00数据'))
    from 提取 import parse


@cache
def table(name):
    if args.json:
        rows = json.loads((args.json / f'{name}.json').read_text(encoding='utf-8'))
    elif args.lua:
        rows = parse(SRC / f'{name}.lua')[2]
    else:
        rows = {}
        with (HERE.parent / '00数据/明细' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                key = row.pop('原行键')
                # 规则类名等非数值列不参与计算。
                rows[key] = {k: json.loads(v) if v and v[0] in '0123456789-[{' else v for k, v in row.items()}
    return {int(k): v for k, v in rows.items()}


@cache
def line_index(name):
    # 顶层原键行；跳过共享数组声明，字段缺省时另列默认块。
    result = {}
    if not SRC.is_dir():
        # 无本地参考源码时沿用随报告发布的定位索引，不反推行号。
        with (HERE / '原键定位.csv').open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                if row['表'] == name:
                    result[int(row['原键'])] = int(row['文件行'].split(':')[-1])
                    result['default'] = row['默认块行']
        return result
    with (SRC / f'{name}.lua').open(encoding='utf-8-sig') as f:
        start = False
        for n, line in enumerate(f, 1):
            if line.startswith(f'local {name} = '):
                start = True
            if line.startswith('local __default_table = '):
                result['default'] = n
                break
            if start and (m := re.match(r'^\t\[(-?\d+)\] = \{', line)):
                result[int(m[1])] = n
    return result


sources = {}
sample_types = {'主角': '主角共用'}
exploration = {1: '普通', 3: '地狱', 2: '困难（仅配置核验）'}


def get(name, key):
    idx = line_index(name)
    sources[name, key] = {'表': name, '原键': key, '文件行': f'imports/table/{name}.lua:{idx[key]}',
                          '默认块行': idx.get('default', '')}
    return table(name)[key]


def write(name, rows):
    args.out.mkdir(parents=True, exist_ok=True)
    key = next(iter(rows[0]))
    if key in ('样本', '组'):
        rows = [{key: r[key], '取样口径': sample_types[r[key]], **r} for r in rows]
    with (args.out / f'{name}.csv').open('w', encoding='utf-8-sig', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else
                             json.dumps(v, separators=(',', ':')) if isinstance(v, list) else v
                             for k, v in row.items()})
    print(name, len(rows))


def room(key):
    name = next(n for n in ('map_room', 'map_room2', 'map_room3') if key in table(n))
    return name, get(name, key)


ATTRS = ('source_force agility habitus spirit hp atk def matk mdef crit crit_resist '
         'crit_damage crit_damage_resist dodge hit base_damage').split()


def fix(x):
    # util/engine/AEUtilEx.lua:88–109：向零取整数部分，仅有符号小数部分 >= 0.5 才进一。
    frac, integer = math.modf(x * 100000)
    return (integer + (frac >= .5)) / 100000


def curve(level):
    """DBEntity:55-136。先保留 hp 与 base_damage 交换前的曲线。"""
    assert 0 < level <= 2000
    q, r = divmod(level, 100)
    base = get('entity_attribute', 140000)
    curr = get('entity_attribute', 140000 + q)
    band = get('entity_attribute', 140000 + q + bool(r))
    raw = {}
    for key in ATTRS:
        left = curr[key] if q else 0
        raw[key] = base[key] + left + (band[key] - left) / 100 * r
    return raw, band


def enemy(level, role, scale):
    raw, band = curve(level)
    kind = role['role_type']
    prefix = {2: '', 3: 'elite', 4: 'boss'}[kind]
    hp_rate = band[prefix + '_hp_rate'] if prefix else 1
    hurt_rate = band[prefix + '_hurt_rate'] if prefix else 1
    hp_row = get('skill_hurt', math.ceil(level / 10))
    dmg_row = get('skill_hurt', max(1, level // 10))
    hp = math.floor((raw['base_damage'] + hp_row['hurt']) * band['monster_hit_number'] * hp_rate)
    basic = raw['hp'] / band['player_hit_number'] * hurt_rate
    rates = role['attribute_rate']
    # EntityAttribute.lua:136–138：只在怪物基础属性加载时逐列量化，场景倍率在其后。
    assert len(rates) == len(ATTRS)
    db = dict(raw, hp=hp, base_damage=basic)
    loaded = {k: fix(db[k] * rate) for k, rate in zip(ATTRS, rates)}
    final = loaded['hp']
    if scale is not None:
        final = math.floor(final * scale)
    assert all(loaded[k] == 0 for k in ('crit', 'crit_damage', 'hit', 'dodge', 'crit_resist', 'crit_damage_resist'))
    assert role['hit_restrain'] == [-1] and role['buff_ids'] == [-1]
    return {'类型': kind, '等级': level, 'DB入参': {2: 140000, 3: 150000, 4: 160000}[kind] + level,
            '左键': 140000 + level // 100, '余数': level % 100, '取系数键': band['id'],
            '插值base_damage': raw['base_damage'], '插值hp': raw['hp'], '插值atk': raw['atk'], '插值def': raw['def'],
            'HP用hurt键': hp_row['id'], 'hurt': hp_row['hurt'], 'monster_hit_number': band['monster_hit_number'],
            '类型血倍率': hp_rate, 'DB层HP取整': hp, 'player_hit_number': band['player_hit_number'],
            '类型伤倍率': hurt_rate, '角色倍率5至7及16': rates[4:7] + [rates[15]], '场景HP倍率': scale or 1,
            'HP': final, 'ATK': loaded['atk'], 'DEF': loaded['def'], 'BasicHurt': loaded['base_damage'],
            '伤害用键': dmg_row['id'], 'monster_hurt': dmg_row['monster_hurt'],
            '标准伤害': loaded['base_damage'] + dmg_row['monster_hurt']}


def hit_rows(label, skill, leaf='', follow=False):
    """按方向 1、动作数组与特效顺序，取可结算直接段或指定的第一跳接续段。"""
    a = get('skill_attack', skill)
    assert len(a['action_ids']) == 1 and a['skill_type'] == 0
    for action in a['action_ids'][0]:
        act = get('action_attack', action)
        for j, effect in enumerate(act['effect_ids']):
            if effect <= 0:
                continue
            name = 'entity_effect2' if effect >= 2000000 else 'entity_effect'
            e = get(name, effect)
            if follow and e['next_effect_id'] > 0:
                e = get('entity_effect', e['next_effect_id'])
            if e['hit_id'] <= 0:
                continue
            h = get('skill_hit', e['hit_id'])
            if h['hit_type'] == -1 or h['hurt_rate'] <= 0:
                continue
            assert h['hurt_type'] == h['hit_must'] == 0 and e['hit_target'] != 1
            yield {'组': label, 'skill_leaf': leaf, 'skill_attack': skill, 'CD毫秒': a['cd'],
                   'MP': a['mp'], 'EP': a['ep'], '晶体': a['crystal'], 'action_attack': action,
                   '出效帧': act['effect_frames'][j], '初始特效表': name, '初始特效': effect, '结算特效': e['id'],
                   'skill_hit': h['id'], 'hit_type': h['hit_type'], 'hit_condition': h['hit_condition'],
                   'hit_counts': h['hit_counts'], 'hit_interval毫秒': h['hit_interval'],
                   'hurt_type': h['hurt_type'], 'hurt_rate': h['hurt_rate'], 'energy': e['energy']}


def player_chain(leaf):
    skill = get('skill_leaf', leaf)['skill_id']
    seen = set()
    while skill > 0:
        assert skill not in seen
        seen.add(skill)
        yield from hit_rows('主角', skill, leaf)
        skill = get('skill_attack', skill)['next_skill']


def mean_floor(x):
    # 连续均匀浮动假设下，分段积分 floor(t)；避免两个大平方相减。
    if x <= 0:
        return 0
    a, b = (x * .99) % 1, (x * 1.01) % 1
    return x - .5 + (b * (1 - b) - a * (1 - a)) / (.04 * x)


def damage(standard, atk, defense, rate, add=0, avoid=0, crit=0, bonus=0, dodge=0):
    ratio = atk / (atk + defense) if atk + defense else 0
    p = min(1, max(.01, crit / 100))
    c = min(2.5, max(1.5, 1.5 + bonus / 100))
    evade = min(.5, max(0, dodge / 100))
    x = standard * ratio * rate
    y = max(0, x * (1 + add) * (1 - avoid))
    z = max(0, x * c * (1 + add) * (1 - avoid))
    expected = (1 - evade) * ((1 - p) * mean_floor(y) + p * mean_floor(z))
    return math.floor(y * 100 / 100), math.floor(z * 101 / 100), expected


def sample_cases():
    for chapter, slot in [(1, 2), (19, 3), (36, 8), (37, 7)]:
        key = get('map_chapter', chapter)['main_copys'][-1]
        row = get('map_copy_main', key)
        yield '主线', chapter, key, row['stage_id'], [], 1, row['add_level'], slot
    # 显式选一条局部连线；不合并可达分支，不假设服务器一定分配此段。
    for chapter, part, via, slots in [(1, 2, [1022030, 1021000], [3, 3, 3]),
                                      (6, 1, [1081040, 1081050, 1081060], [1, 1, 1]),
                                      (6, 3, [1083020, 1083060, 1081000], [8, 10, 10])]:
        key = get('map_chapter', chapter)['copys'][0]
        row = get('map_copy', key)
        stage = row['contain_stage_camp'][0][part - 1]
        # 常规按钮比较普通与地狱；困难槽保留在最后，仅核验当前样本的配置同值。
        for d in exploration:
            yield '探索', chapter, key, stage, via, d, row['difficult_level_improve'][d - 1], slots[d - 1]
    trial = get('other_activity_trial', 3)
    yield '试炼', '', 3, trial['stage_id'], [], 1, (fair + trial['boss_level']) * 10, 2


def panels(mode, level):
    if mode != '试炼':
        raw, _ = curve(level)
        yield '同标尺假设', math.ceil(level / 10), raw['hp'], raw['atk'], raw['atk']
        if level <= 100:
            row = get('entity_attribute', 10000)
            yield '初始行固定对照', 1, row['hp'], row['atk'], row['def']
    row = get('entity_attribute', 10001)
    yield '试炼公平模板' if mode == '试炼' else '公平行固定对照', fair, row['hp'], row['atk'], row['def']


fair = get('world_config', 402)['value'][0]
tree = get('skill_tree', 1)
assert tree['profession_type'] == 1 and {10010, 10050} <= set(tree['leaf_ids'])
assert get('entity_role', 1)['hit_restrain'] == [-1]
basic = list(player_chain(10010))
special = list(player_chain(10050))
assert [x['hurt_rate'] for x in basic] == [.3, .3, .3, .3, .4, .6]
assert [x['hurt_rate'] for x in special] == [.4] * 3
assert all(x['EP'] == x['晶体'] == 0 for x in basic + special)
assert all(x['MP'] == x['CD毫秒'] == 0 for x in basic)
assert special[0]['MP'] <= 4 * 5 and special[0]['CD毫秒'] <= 4000
effects = basic + special
monsters, pressures, results, tests, budgets = [], [], [], [], []
buffs = {i: get('buff_base', i) for i in [4, 111, 11301, 15301, 25041, 25042, 25043, 30000040, 30000041, 30000042]}
for b in buffs.values():
    get('buff_rule', b['rule_id'])
get('specialability_base', 35040)
get('world_config', 533)
assert buffs[30000040]['param_value'] == [30000041] and buffs[30000041]['param_value'] == [30000042]
assert buffs[30000041]['began'] == 16 and buffs[30000041]['condition'] == [155]
assert special[0]['MP'] >= buffs[30000041]['condition_param'][0][0] > 0
assert buffs[30000042]['rule_id'] == 2000 and buffs[30000042]['times'] == 1
for mode, chapter, key, sid, via, d, inc, slot in sample_cases():
    stage = get('map_stage', sid)
    path = [stage['room_id']] + via
    for src, dst in zip(path, path[1:]):
        _, origin = room(src)
        assert any(t == 2 and dest == [dst] and limit == 1 and w == [100]
                   for t, dest, limit, w in zip(origin['portal_dest_type'], origin['portal_dest_room_ids'],
                                                origin['portal_limit_type'], origin['portal_dest_room_weight']))
    name, r = room(path[-1])
    code = f'{mode}{key}-{sid}-D{d}'
    sample_types[code] = exploration[d] if mode == '探索' else mode
    scale = get('other_exp', fair)['gppve_hp'] if mode == '试炼' else None
    limit = stage['stage_pass_time'] if mode == '试炼' else stage['open_time'] if mode == '主线' else ''
    assert r['room_type'] in (1, 2) and r['battle_rule_type'] in (0, 1)
    assert r['actor_buff_ids'] == ([30000040] if mode == '试炼' else [-1])
    ai_d = r['monster_ai_difficulty'] if mode == '主线' else d
    bosses = []
    for mid in dict.fromkeys(r['monster_ids']):
        if mid <= 0:
            continue
        role = get('entity_role', mid)
        start = r['monster_levels'][role['role_type'] - 2]
        stats = enemy(start + inc, role, scale)
        positions = [i for i, v in enumerate(r['monster_ids'], 1) if v == mid]
        ai_id = role['ai_id'][min(ai_d, len(role['ai_id'])) - 1]
        monsters.append({'样本': code, '章': chapter, '入口键': key, 'stage': sid, '局部路径': path,
                         '房间表': name, '房间键': path[-1], '房型': r['room_type'], '规则': r['battle_rule_type'],
                         '玩家房间Buff': r['actor_buff_ids'], 'monster_ids下标': positions, '只数': len(positions),
                         'entity_role': mid, '原等级': start, '增级': inc, 'AI下标': ai_d, 'entity_ai': ai_id, **stats})
        if stats['类型'] == 4:
            bosses.append((mid, stats, get('entity_ai', ai_id)))
    [(mid, m, ai)] = bosses
    i = slot - 1
    skill = ai['skill_ids'][i][0]
    gate = get('skill_ai', ai['skill_ai_ids'][i][0])
    assert gate['composition'] == [[1, 2], [-1]] and gate['use_count'] == -1
    hits = list(hit_rows(code, skill, follow=(chapter == 37)))
    effects.extend(hits)
    first = hits[0]
    interval = ai['skill_priority_level_cd'][i][0]
    group = [j for j, v in enumerate(ai['skill_priority_level']) if v[0] == ai['skill_priority_level'][i][0]]
    assert all(ai['skill_priority_level_cd'][j][0] == interval for j in group)
    assert first['MP'] == first['EP'] == first['晶体'] == 0 and get('skill_attack', skill)['cd_count'] == -1
    pressures.append({'样本': code, 'Boss': mid, 'entity_ai': ai['id'], '槽序': slot, '优先级': ai['skill_priority_level'][i][0],
                      '同权槽数': len(group), '同权间隔ms': interval, 'skill_attack': skill, '技能CDms': first['CD毫秒'],
                      'skill_ai': gate['id'], '装载ms': gate['load_cd'], '检查ms': gate['check_cd'],
                      '条件': gate['composition'], 'X区间': gate['opp_dis_x'], 'Z区间': gate['opp_dis_z'],
                      '概率百分数': gate['prob'], '次数': gate['use_count'], '选段倍率列表': [x['hurt_rate'] for x in hits],
                      '单槽名义间隔下界ms': max(interval, first['CD毫秒'], gate['check_cd']),
                      '同权组每分钟名义机会': 60000 / interval if interval else '无组间隔',
                      '孤立槽60秒最多启动': 1 + (59999 - max(interval, gate['load_cd'])) //
                                            max(interval, first['CD毫秒'], gate['check_cd'])})
    for label, lv, hp, atk, defense in panels(mode, m['等级'] - inc):
        std = atk + get('skill_hurt', lv)['hurt']
        def outgoing(row, **mods):
            return damage(std, atk, m['DEF'], row['hurt_rate'], **mods)

        def incoming(row, **mods):
            return damage(m['标准伤害'], m['ATK'], defense, row['hurt_rate'], **mods)

        b0 = sum(outgoing(x)[0] for x in basic)
        s0 = sum(outgoing(x)[0] for x in special)
        e = sum(outgoing(x)[2] for x in basic + special)
        per, worst, avg = incoming(first)
        dps = e / 4 * .65
        tt = m['HP'] / dps
        tax = -buffs[30000042]['param_value'][0] if mode == '试炼' else 0
        if tax:
            # 条件推算：每次正耗蓝技能都成功触发一次扣血，留足指定承伤后还能用几次？
            for window in (.4, .65, .85):
                cycles = math.floor(limit * window / 4)
                for contacts in (0, 10, 30):
                    allowance = max(0, math.ceil((hp - per * contacts) / (hp * tax)) - 1)
                    for n in (1, 2):
                        need = max(0, math.ceil((m['HP'] - cycles * b0) / (s0 * n)))
                        count = min(allowance, cycles)
                        capacity = cycles * b0 + count * n * s0
                        budgets.append({'样本': code, '限时秒': limit, '窗口比': window, '完整四秒轮': cycles,
                                        '预留敌首击数': contacts, '每技能段次数': n, '单次自损': hp * tax,
                                        '血量允许施技数': allowance, '按窗口最多施技数': count,
                                        '补足BossHP所需施技数': need, '可输出中值': capacity,
                                        '对BossHP余缺': capacity - m['HP'], '预算足够': '是' if need <= count else '否'})
        burst = sum(incoming(x)[0] for x in hits)
        results.append({'样本': code, '人物模型': label, '人物等级': lv, '人物HP': hp, '人物ATK': atk, '人物DEF': defense,
                        '人物标准伤害': std, 'Boss': mid, 'BossHP': m['HP'], 'BossDEF': m['DEF'],
                        '普攻首击中值': outgoing(basic[0])[0], '普攻六击中值': b0, '技能三击中值': s0,
                        '九击期望': e, '有效秒DPS': e / 4, '65%折算DPS': dps, '60秒有效秒': 39,
                        '60秒等价伤害': dps * 60, '等价击杀秒': tt, '场景限时秒': limit,
                        '限时所需DPS': m['HP'] / limit if limit else '', '限时所需窗口比': 4 * m['HP'] / e / limit if limit else '',
                        '敌技能': skill, '敌首击hit': first['skill_hit'], '敌首击倍率': first['hurt_rate'],
                        '敌防御系数': m['ATK'] / (m['ATK'] + defense), '敌首击中值': per, '敌首击期望': avg,
                        '敌首击暴击上沿': worst, '可承中值击': math.ceil(hp / per) - 1, '可承上沿击': math.ceil(hp / worst) - 1,
                        '敌选段各中一次中值': burst, '可承该组合次数': math.ceil(hp / burst) - 1,
                        '击杀前每分钟可承等价首击': (math.ceil(hp / per) - 1) * 60 / tt,
                        '每次触发房间自损': hp * tax,
                        '先触发十次后可承中值击': math.ceil(hp * (1 - 10 * tax) / per) - 1 if tax else ''})
        if label.endswith('对照'):
            continue
        for tag, window, repeats, mods, dr in [
                ('基准', .65, 1, {}, 0), ('低窗口', .4, 1, {}, 0), ('高窗口', .85, 1, {}, 0),
                ('仅普攻仍占4秒', .65, 0, {}, 0), ('技能各中两次', .65, 2, {}, 0),
                ('施加4与15301且持有11301', .65, 1, {'add': buffs[4]['param_value'][0],
                    'avoid': buffs[15301]['param_value'][0]}, buffs[11301]['param_value'][0]),
                ('净暴击30净爆伤50', .65, 1, {'crit': 30, 'bonus': 50}, 0),
                ('净闪避20', .65, 1, {'dodge': 20}, 0)]:
            cycle = sum(outgoing(x, **mods)[2] for x in basic + special * repeats)
            dealt = cycle * window / 4
            taken = incoming(first, avoid=dr)[0]
            tests.append({'样本': code, '人物模型': label, '情景': tag, '窗口比': window, '技能各段次数': repeats,
                          '每轮期望': cycle, '折算DPS': dealt, '等价击杀秒': m['HP'] / dealt,
                          '敌首击中值': taken, '可承中值击': math.ceil(hp / taken) - 1})

def exploration_data(rows, d):
    # 同房同怪、同技能段、同面板比较实际计算值，不比较请求档号本身。
    key = next(iter(rows[0]))
    return [{k: v for k, v in row.items() if k not in (key, 'AI下标')}
            for row in rows if sample_types[row[key]] == exploration[d]]


assert len(pressures) == 14 and len(monsters) == 20 and len(tests) == 112 and len(budgets) == 18
assert fix(.000005) == .00001 and fix(-.000009) == 0 and fix(-.000019) == -.00001
for rows in (monsters, effects, pressures, results, tests):
    assert exploration_data(rows, 2) == exploration_data(rows, 3)
assert abs(mean_floor(100) - 99.5) < 1e-9 and damage(100, 0, 0, 1) == (0, 0, 0)
assert all(row['可承中值击'] * row['敌首击中值'] < row['人物HP'] <=
           (row['可承中值击'] + 1) * row['敌首击中值'] for row in results)
for name, rows in [('房间怪物', monsters), ('命中链', effects), ('AI压力', pressures), ('攻防窗口', results),
                   ('敏感性', tests), ('试炼血量预算', budgets), ('原键定位', [sources[k] for k in sorted(sources)])]:
    write(name, rows)
