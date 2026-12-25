"""按 02 的联合键联查成长、推荐、首房实际配置的敌方出生位及关卡静态收益。"""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, groupby, pairwise
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
KEY = '入口表 原键 难度档 关卡序号'.split()
ENTRY = KEY + '''难度 归属 选关口径 章节键 章内序号 入口名 stage_id stage状态 room_id add_level
系统开放等级 难度开放等级 请求显示等级 开放等级 任务键 任务开放等级 unlock_type unlock_value
recommend_fighting 推荐战力 战力口径 cost_strength stage_pass_time 入口行 stage行'''.split()
FIELDS = ENTRY + '''直接级到级经验 直接级标准战力 推荐除直接级标准 任务级到级经验 任务级标准战力 推荐除任务级标准
标准HP 标准攻 标准防 参照标伤 exp coin skill_p 首房来源表 首房规则 首房怪级原数组 首房状态
初始敌数 追加波数 首房敌数 首房敌普通 首房敌精英 首房敌Boss 首房敌级 敌级减十倍推荐键 首房敌HP
首房单敌最高标伤 首房血量指数 首房峰值标伤占比 按直接级首房血量指数 按直接级首房峰值标伤占比
样本波次 样本来源房 样本槽位 monster_id 样本名称 样本类型 样本AI 样本实体HP倍率 样本HP 样本攻 样本防 样本标伤
主线图必经房数 主线图必经敌HP 主线图必经血量指数'''.split()
MAIN, EXPLORE = 'map_copy_main', 'map_copy'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (HERE.parent / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def index(name, *fields):
    result = {}
    for row in read(name):
        if not row[fields[0]]:  # 独立房不在任何 stage 的统计内
            continue
        key = tuple(row[col] for col in fields) if len(fields) > 1 else row[fields[0]]
        check(key not in result, f'{name}: duplicate {key}')
        result[key] = row
    return result


def ratio(n, d):
    return round(D(n) / D(d), 8)


def growth(r, levels, fights, skills):
    key = r['recommend_fighting']
    if key:
        stat = fights[key]
        check(stat['fight_value'] == r['推荐战力'] == levels[key]['战力'], f'power: {key}')
        check(skills[key]['hurt'] == '800', f'recheck damage baseline: {key}')
        r.update(标准HP=stat['hp'], 标准攻=stat['atk'], 标准防=stat['def'],
                 参照标伤=int(stat['atk']) + int(skills[key]['hurt']))
    else:
        check(r['战力口径'] == '无按钮' and not r['推荐战力'], 'unexplained missing power')
    # 只对明确给出的等级做同比，不将系统、任务或上一关等级补成直接门槛。
    for field, label in [('开放等级', '直接'), ('任务开放等级', '任务')]:
        level = r[field]
        if not level or level == '999':
            continue
        base = levels[level]
        r[label + '级到级经验'] = base['到级累计经验']
        r[label + '级标准战力'] = base['战力']
        if key:
            r['推荐除' + label + '级标准'] = ratio(r['推荐战力'], base['战力'])


def sample_ai(r, room, ids):
    # DungeonScene 覆盖了房间 AI 难度；PlotScene 和活动子类仍取战斗房（非波次来源房）。
    difficulty = int(r['难度档'] if r['入口表'] == EXPLORE else room['monster_ai_difficulty'])
    return ids[difficulty - 1] if 1 <= difficulty <= len(ids) else ids[-1]


def first_room(r, stage, room, slots, attrs, role_ai):
    tag = (r['stage_id'], r['room_id'])
    add = int(r['add_level'])
    explore = r['入口表'] == EXPLORE
    if explore:
        slot = int(r['难度档']) - 1
        check(json.loads(stage['探索各档增级'])[slot] == add, f'wrong exploration tier: {tag}')
    elif r['入口表'] == MAIN:
        check(stage['主线增级'] == r['add_level'], f'wrong main tier: {tag}')
        total = stage['图必经房敌HP']
        r.update(主线图必经房数=len(json.loads(stage['图必经房'])), 主线图必经敌HP=total,
                 主线图必经血量指数=ratio(total, r['参照标伤']))
    else:
        check(r['入口表'] == 'map_activity_copy' and add == 0, f'unknown scene: {tag}')

    monsters = sorted((m for m in slots if m['敌方'] == '1'), key=lambda m: (int(m['波次']), int(m['槽位'])))
    initial = sum(m['波次'] == '0' for m in monsters)
    waves = len(json.loads(room['后续波次模板']))
    check(len(slots) == int(room['出生位数']) and len(monsters) == int(room['敌方数']), f'count: {tag}')
    check(len({(m['波次'], m['槽位']) for m in slots}) == len(slots), f'duplicate spawn: {tag}')
    r.update(首房来源表=room['来源表'], 首房规则=room['规则'], 首房怪级原数组=room['monster_levels'],
             初始敌数=initial, 追加波数=waves, 首房敌数=len(monsters), 首房敌普通=room['敌普通'],
             首房敌精英=room['敌精英'], 首房敌Boss=room['敌Boss'])
    if not monsters:
        check(not slots and json.loads(room['初始怪物']) == [-1] and not waves, f'review empty: {tag}')
        r.update(首房状态='无正数出生位', 首房敌HP=0)
        return

    r['首房状态'] = '含追加波' if waves else '仅初始阵容'
    levels, hp, damage = set(), D(0), []
    raw = json.loads(room['monster_levels'])
    for m in monsters:
        role = int(m['role_type'])
        check(role in (2, 3, 4), f'recheck level mapping: {tag}')
        level = raw[role - 2] + add  # Lua 的 role_type-1 转 Python 下标
        a = attrs[m['monster_id'], str(level)]
        check(a['状态'] == '已算' and a['role_type'] == m['role_type'], f'attribute: {tag}')
        if explore:
            # 03 的探索主列不含增级；用协议档检查三列数组，最终从属性表按新等级取数。
            values = [json.loads(m['探索各档' + field], parse_float=D)[slot] for field in ('等级', 'HP', '标伤')]
        else:
            values = [D(m[field]) for field in ('等级', 'hp', '标准伤害')]
        check(values == [level, D(a['hp']), D(a['标准伤害'])], f'spawn: {tag} {m["槽位"]}')
        levels.add(level)
        hp += D(a['hp'])
        damage.append(D(a['标准伤害']))
        if m is monsters[0]:
            r.update(样本波次=m['波次'], 样本来源房=m['来源房间'], 样本槽位=m['槽位'], monster_id=m['monster_id'],
                     样本名称=m['名称'], 样本类型=m['类型'], 样本AI=sample_ai(r, room, role_ai[m['monster_id']]),
                     样本实体HP倍率=json.loads(a['attribute_rate'], parse_float=D)[4], 样本HP=a['hp'], 样本攻=a['atk'],
                     样本防=a['def'], 样本标伤=a['标准伤害'])
    check(len(levels) == 1, f'mixed enemy levels: {tag}')
    if not explore or not add:
        check(hp == D(room['敌HP合计']) and max(damage) == D(room['敌单体最高标伤']), f'room sum: {tag}')
    r.update(首房敌级=levels.pop(), 首房敌HP=hp, 首房单敌最高标伤=max(damage))
    if r['recommend_fighting']:
        r.update(敌级减十倍推荐键=r['首房敌级'] - 10 * int(r['recommend_fighting']),
                 首房血量指数=ratio(hp, r['参照标伤']), 首房峰值标伤占比=ratio(max(damage), r['标准HP']))


def generate(entries):
    levels = index('01成长/等级战力对照', '键')
    fights = index('00数据/明细/entity_fight_value', '原行键')
    skills = index('00数据/明细/skill_hurt', '原行键')
    role_ai = {r['原行键']: json.loads(r['ai_id']) for r in read('00数据/明细/entity_role')}
    stages = index('03关卡/关卡', 'stage_id')
    rooms = index('03关卡/房间', 'stage_id', 'room_id')
    attrs = index('03关卡/属性', 'monster_id', '等级')
    starts = defaultdict(list)
    for m in read('03关卡/怪物'):
        sid = m['stage_id']
        if sid and stages[sid]['room_id'] == m['room_id']:
            starts[sid, m['room_id']].append(m)
    for e in entries:
        r = {field: e[field] for field in ENTRY}
        growth(r, levels, fights, skills)
        sid, rid = r['stage_id'], r['room_id']
        if sid not in stages:
            check(r['stage状态'] == '缺表键' and not rid, f'missing: {sid}')
            r['首房状态'] = '缺stage'
        else:
            stage = stages[sid]
            check(all(r[k] == stage[k] for k in ('room_id', 'cost_strength', 'stage_pass_time')), f'stage: {sid}')
            r.update({k: stage[k] for k in ('exp', 'coin', 'skill_p')})
            first_room(r, stage, rooms[sid, rid], starts[sid, rid], attrs, role_ai)
            if '直接级标准战力' in r and r['首房敌数']:
                level = r['开放等级']
                base = fights[level]
                r.update(按直接级首房血量指数=ratio(r['首房敌HP'], int(base['atk']) + int(skills[level]['hurt'])),
                         按直接级首房峰值标伤占比=ratio(r['首房单敌最高标伤'], base['hp']))
        yield r


def anchors():
    # 拆掉编队与实体倍率，比较整百档的普通怪基准和推荐表；不是额外生成的怪物样本。
    data = index('00数据/明细/entity_attribute', '原行键')
    fights = index('00数据/明细/entity_fight_value', '原行键')
    skills = index('00数据/明细/skill_hurt', '原行键')
    init = data['140000']
    for k in range(10, 121, 10):
        t = data[str(140000 + k // 10)]
        base = fights[str(k)]
        hurt = D(skills[str(k)]['hurt'])
        x = D(init['base_damage']) + D(t['base_damage']) + hurt
        y = D(init['hp']) + D(t['hp'])
        hp = int(x * D(t['monster_hit_number']))
        damage = y / D(t['player_hit_number'])
        print('anchor', k, ratio(x, base['atk']), ratio(y, base['hp']),
              ratio(hp, D(base['atk']) + hurt), ratio(damage, base['hp']))


def verify_ai(rows):
    # 03 的 ai_id 仅作房间基线对照，不参与场景 AI 取值。
    baseline = {(m['stage_id'], m['room_id'], m['波次'], m['槽位']): int(m['ai_id'])
                for m in read('03关卡/怪物') if m['stage_id'] and m['敌方'] == '1'}
    valid = {int(a['原行键']) for a in read('00数据/明细/entity_ai')}
    samples, changed = Counter(), Counter()
    for r in rows:
        if '样本AI' not in r:
            check(not r.get('首房敌数'), 'missing AI sample')
            continue
        key = (r['stage_id'], r['room_id'], r['样本波次'], r['样本槽位'])
        check(r['样本AI'] in valid, f'unknown AI: {key}')
        samples[r['入口表']] += 1
        if r['样本AI'] != baseline[key]:
            changed[r['入口表'], r['难度档'], r['选关口径']] += 1
    check(samples == {MAIN: 641, EXPLORE: 228, 'map_activity_copy': 45}, 'AI coverage')
    check(changed == {(EXPLORE, '1', '服务端copy_open'): 44, (EXPLORE, '1', '仅配置'): 12}, 'AI baseline delta')
    print('AI samples', samples, 'different from room baseline', changed)


def verify(entries, rows):
    keys = [tuple(r[k] for k in KEY) for r in rows]
    check(len(set(keys)) == len(rows) == 949 and keys == [tuple(e[k] for k in KEY) for e in entries], 'coverage')
    status = Counter(r['首房状态'] for r in rows)
    check(status == {'缺stage': 25, '无正数出生位': 10, '含追加波': 41, '仅初始阵容': 873}, 'room coverage')
    check(sum(bool(r['recommend_fighting']) for r in rows) == 867, 'power coverage')
    check(sum('首房血量指数' in r for r in rows) == 838 and sum(r.get('首房敌数', 0) for r in rows) == 4401,
          'enemy and index coverage')
    verify_ai(rows)
    selected = [r for r in rows if r['选关口径'] != '仅配置']
    main = sorted((r for r in selected if r['入口表'] == MAIN), key=lambda r: (int(r['章节键']), int(r['章内序号'])))
    maps = [r for r in selected if r['入口表'] == EXPLORE]
    check((len(selected), len(main), len(maps)) == (507, 362, 100), 'selection')
    chapters = index('01成长/普通主线章节对照', '章')
    for key, group in groupby(main, lambda r: r['章节键']):
        items = list(group)
        c = chapters[key]
        check((items[0]['原键'], items[-1]['原键'], len(items)) == (c['首副本'], c['末副本'], int(c['本章关数'])), key)
    gates = [r for r in main if r['开放等级']]
    check(len(gates) == 16 and all(r['开放等级'] == r['任务开放等级'] for r in gates), 'gates')
    check(all((r['cost_strength'], r['exp']) == ('5', '400') for r in main), 'main rewards')
    print('coverage', status, 'gates', [(r['原键'], str(round(r['推荐除直接级标准'], 3))) for r in gates])
    diff = Counter(r['敌级减十倍推荐键'] for r in main)
    print('M-10k', sorted(diff.items()))
    adjacent = list(pairwise(main))
    same = [(a, b) for a, b in combinations(main, 2) if a['recommend_fighting'] == b['recommend_fighting']
            and a['首房敌级'] == b['首房敌级']]
    def spread(pair):
        hp = [r['首房敌HP'] for r in pair]
        return max(hp) / min(hp)

    worst = max(same, key=spread)
    print('same k and M', len(same), [r['原键'] for r in worst], round(spread(worst), 4))
    print('same k but M up', sum(a['recommend_fighting'] == b['recommend_fighting'] and a['首房敌级'] < b['首房敌级']
                               for a, b in adjacent))
    print('k up but first HP down', sum(int(a['推荐战力']) < int(b['推荐战力']) and a['首房敌HP'] > b['首房敌HP']
                                        for a, b in adjacent))
    for col in ('推荐战力', '首房敌级', '首房敌HP', '主线图必经敌HP'):
        print(col, 'up/equal/down', [sum((D(b[col]) - D(a[col])).compare(0) == sign for a, b in adjacent)
                                   for sign in (1, 0, -1)])
    for start, end in [(1, 5), (6, 13), (14, 21), (22, 23), (24, 29), (30, 37)]:
        group = [r for r in main if start <= int(r['章节键']) <= end]
        print(start, end, len(group), *[(r['recommend_fighting'], r['推荐战力'], r['首房敌级']) for r in (group[0], group[-1])],
              *(round(median(r[k] for r in group), 4) for k in ('首房血量指数', '主线图必经血量指数', '首房峰值标伤占比')))

    check(all((r['cost_strength'], r['exp'], r['敌级减十倍推荐键']) == ('0', '0', 0) for r in maps), 'exploration')
    tiers = {(r['原键'], r['关卡序号'], r['难度档']): r for r in maps}
    pairs = [(r, tiers[r['原键'], r['关卡序号'], '3']) for r in maps if r['难度档'] == '1']
    check(len(pairs) == 50 and len({a['原键'] for a, b in pairs}) == 11, 'pairs')
    check(sum(a['样本AI'] != b['样本AI'] for a, b in pairs) == 44, 'exploration AI pairs')
    for a, b in pairs:
        check(a['stage_id'] == b['stage_id'] and a['首房敌级'] + 100 == b['首房敌级'] and
              a['首房敌数'] == b['首房敌数'] and int(a['recommend_fighting']) + 10 == int(b['recommend_fighting']), 'tier')
    metrics = ('推荐战力', '首房敌HP', '首房单敌最高标伤', '首房血量指数', '首房峰值标伤占比')
    groups = {key: list(group) for key, group in groupby(sorted(pairs, key=lambda p: int(p[0]['章节键'])),
                                                         lambda p: p[0]['原键'])}
    for key, items in [*groups.items(), ('all', pairs)]:
        print('explore', key, len(items), *(round(median(D(b[k]) / D(a[k]) for a, b in items), 4) for k in metrics))
    print('explore increases', [sum(D(b[k]) > D(a[k]) for a, b in pairs) for k in metrics])
    anchors()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='仅复算与逐字节检查，不覆盖文件')
    args = parser.parse_args()
    entries = list(read('02副本入口/入口'))
    rows = list(generate(entries))
    verify(entries, rows)
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = HERE / '成长难度对照.csv'
    data = out.getvalue().encode('utf-8-sig')
    if args.check:
        check(path.read_bytes() == data, 'CSV differs from regenerated data')
    else:
        path.write_bytes(data)


if __name__ == '__main__':
    main()
