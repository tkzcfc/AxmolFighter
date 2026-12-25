"""从 00数据/提取.py 的展开 JSON 生成关卡、房间、传送、波次、出生位和属性明细。"""
import argparse
import csv
import json
import math
from collections import Counter, defaultdict, deque
from pathlib import Path


ROOM_TABLES = ('map_room', 'map_room2', 'map_room3')
ROLE_TYPES = '无 英雄 普通 精英 Boss 召唤 机关 铜矿 银矿 金矿 守护对象 怪物机关 水晶'.split()
RULES = {0: '无', 1: '清怪', 2: '防守', 3: '生存', 4: '深渊'}
LIMITS = '无 待开 已开 等级 职业 关闭 难度 钥匙 任务'.split()
TARGETS = '无 功能 房间 关卡 营地 城市 省 安全屋'.split()
ATTRS = ('source_force agility habitus spirit hp atk def matk mdef crit crit_resist '
         'crit_damage crit_damage_resist dodge hit base_damage').split()


def cell(v):
    if isinstance(v, (list, dict)):
        return json.dumps(v, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def write(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open('w', newline='', encoding='utf-8') as f:
        out = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k: cell(v) for k, v in row.items()})


def at(items, index):
    return items[index-1] if items and 1 <= index <= len(items) else None


def fix(x):
    # AEUtilEx.lua:88-109。math.modf 取向零整数部分，不是 Python 的 round-to-even。
    frac, integer = math.modf(x * 100000)
    return (integer + (frac >= .5)) / 100000


def derive(role, level, attrs, hurts):
    """DBEntity:getAttributeData → loadAttribute → getStandardHurt，保留运算顺序。"""
    typ = role['role_type']
    if typ in (1, 5):
        return {'状态': '需玩家或主人属性'}
    if level <= 0:
        return {'状态': '非正等级；待增级或玩法覆盖'}
    key = {3: 150000, 4: 160000}.get(typ, 140000) + level
    lv = key % 10000
    cur, u = 140000 + lv // 100, lv % 100
    upper = cur + bool(u)
    hp_key, dmg_key = (lv + 9) // 10, max(1, level // 10)
    info = dict(属性请求键=key, 下行=cur, 系数行=upper, 余量=u, HP伤害键=hp_key, 标伤键=dmg_key)
    if not lv or cur not in attrs or upper not in attrs or hp_key not in hurts:
        return dict(info, 状态='插值行或HP伤害键不可用')
    coeff = attrs[upper]
    if not coeff['player_hit_number']:
        return dict(info, 状态='player_hit_number为0')
    tier = 'boss' if key > 160000 else 'elite' if key > 150000 else ''
    hp_mul = coeff[tier + '_hp_rate'] if tier else 1
    dmg_mul = coeff[tier + '_hurt_rate'] if tier else 1

    def interpolate(name):
        v = attrs[140000][name]
        if cur == 140000:
            return v + coeff[name] / 100 * u
        v += attrs[cur][name]
        if u:
            v += (coeff[name] - attrs[cur][name]) / 100 * u
        return v

    base = {name: interpolate(name) for name in ATTRS}
    hp = math.floor((base['base_damage'] + hurts[hp_key]['hurt']) * coeff['monster_hit_number'] * hp_mul)
    damage = base['hp'] / coeff['player_hit_number'] * dmg_mul
    # 仅在导出中清理中间值的浮点尾数；取整、角色倍率始终使用未格式化的值。
    info.update(插值base_damage=round(base['base_damage'], 5), 插值hp=round(base['hp'], 5), hurt=hurts[hp_key]['hurt'],
                monster_hit_number=coeff['monster_hit_number'], player_hit_number=coeff['player_hit_number'],
                层级HP倍率=hp_mul, 层级伤害倍率=dmg_mul, 取整HP=hp, 角色倍率前伤害=round(damage, 9),
                attribute_rate=role['attribute_rate'])
    base.update(hp=hp, base_damage=damage)
    assert len(role['attribute_rate']) == len(ATTRS)
    for name, rate in zip(ATTRS, role['attribute_rate']):
        info[name] = fix(base[name] * rate)
    if dmg_key not in hurts:
        return dict(info, 状态='标伤键缺失')
    extra = hurts[dmg_key]['monster_hurt']
    return dict(info, monster_hurt=extra, 标准伤害=round(info['base_damage'] + extra, 5), 状态='已算')


def select_ai(ids, difficulty):
    """EntityRole:getAIData：传入的难度由场景决定，只有下标不存在才回退末项。"""
    chosen = at(ids, difficulty)
    return (ids[-1], 1) if chosen is None else (chosen, 0)


def portals(rid, room, rooms, camps):
    slots = room['portal_slots']
    last = {slots[i]: i for i, pid in enumerate(room['portal_ids']) if pid > 0}
    for i, targets in enumerate(room['portal_dest_room_ids']):
        pid, slot = room['portal_ids'][i], slots[i]
        kind, limit = room['portal_dest_type'][i], room['portal_limit_type'][i]
        for j, dest in enumerate(targets, 1):
            def val(name):
                return at(at(room['portal_dest_' + name], i+1), j)
            valid = pid > 0 and dest > 0
            status = '占位' if not valid else ('命中' if dest in {2: rooms, 4: camps}[kind] else '缺目标')
            mode = ('占位' if not valid else '同槽被覆盖' if last[slot] != i else
                    '非首列' if j != 1 else '首列')
            yield dict(room_id=rid, 门序=i+1, 列=j, portal_id=pid, slot=slot, 目标类型=kind,
                       目标类别=TARGETS[kind], 目标ID=dest, 目标状态=status, 通用构造=mode,
                       限制类型=limit, 限制=LIMITS[limit], 限制值=room['portal_limit_value'][i],
                       配置权重=val('room_weight'), 落点X=val('pos_x'), 落点Z=val('pos_z'), 朝向=val('vector_x'))


def paths(graph, start, skip=None):
    # 每个节点只入队一次。记录路径供查阅，不把广度优先发现顺序当作一条路线。
    result = {}
    queue = deque([(start, [start])])
    while queue:
        rid, path = queue.popleft()
        if rid == skip or rid in result or rid not in graph:
            continue
        result[rid] = path
        queue.extend((dst, path + [dst]) for dst in graph[rid] if dst not in result)
    return result


def summary(rows):
    enemies = [x for x in rows if x['敌方']]
    def total(name):
        if all(x[name] is not None for x in enemies):
            return round(math.fsum(x[name] for x in enemies), 5)
    levels = [x['等级'] for x in enemies if x['等级'] > 0]
    typ = Counter(x['role_type'] for x in enemies)
    pressure = total('标准伤害')
    return dict(出生位数=len(rows), 敌方数=len(enemies), 清场检查数=sum(x['清场检查'] for x in enemies),
                敌普通=typ[2], 敌精英=typ[3], 敌Boss=typ[4], 已知最低等级=min(levels, default=None),
                已知最高等级=max(levels, default=None), 未解敌数=sum(x['状态'] != '已算' for x in enemies),
                敌HP合计=total('hp'), 敌标准伤害合计=pressure,
                敌单体最高标伤=max((x['标准伤害'] for x in enemies), default=0) if pressure is not None else None)


def verdict(room, stage, mode):
    rule = room['battle_rule_type']
    if mode != '主线':
        return '场景决定；基类默认查清场', '场景决定；基类死亡不可复活或超时', None
    if rule == 4:
        return '主线未定义深渊', '待场景', None
    timer = stage['open_time'] if rule == 1 else room['battle_rule_param'][0] if rule == 3 else None
    victory = {0: '清场', 1: '清场', 2: '初始及所有波清场', 3: '到时或清场'}[rule]
    failure = '死亡未复活'
    if rule == 2:
        failure += '或守护对象全灭'
    if rule == 1 and timer > 0:
        failure += '或超时'
    return victory, failure, timer


def generate(src, output):
    def load(name):
        data = json.loads((src / (name + '.json')).read_text(encoding='utf-8'))
        rows = {int(k): v for k, v in data.items()}
        assert len(rows) == len(data) and all(row['id'] == k for k, row in rows.items()), name
        return rows

    stages, roles, ais, attrs, hurts, names, maps, camps = map(load, (
        'map_stage', 'entity_role', 'entity_ai', 'entity_attribute', 'skill_hurt', 'text_name', 'map_data', 'map_camp'))
    sources = defaultdict(list)
    rooms = {}
    for name in ROOM_TABLES:
        for rid, row in load(name).items():
            sources[rid].append(name)
            rooms.setdefault(rid, row)
    main = {}
    for row in load('map_copy_main').values():
        sid = row['stage_id']
        assert sid in stages and sid not in main
        main[sid] = row['add_level']
    dungeon = {}
    for row in load('map_copy').values():
        for sid in row['contain_stage_camp'][0]:
            assert sid not in main and sid not in dungeon
            dungeon[sid] = row['difficult_level_improve']

    links, graph, plot_graph, models = {}, {}, {}, {}
    for rid, r in sorted(rooms.items()):
        links[rid] = list(portals(rid, r, rooms, camps))
        graph[rid] = [x['目标ID'] for x in links[rid] if x['目标类型'] == 2 and x['目标状态'] != '占位']
        plot_graph[rid] = [x['目标ID'] for x in links[rid] if x['目标类型'] == 2 and x['通用构造'] == '首列'
                           and r['room_type'] != 2 and x['限制类型'] != 5]
        models[rid] = [x['目标ID'] for x in links[rid] if x['目标类型'] == 2 and x['列'] == 1 and x['目标ID'] > 0]

    stage_rows, room_rows, wave_rows, monster_rows = [], [], [], []
    facts, visited, templates = {}, set(), set()

    def attribute(mid, lv):
        if (mid, lv) not in facts:
            data = derive(roles[mid], lv, attrs, hurts)
            facts[mid, lv] = dict(monster_id=mid, 等级=lv, role_type=roles[mid]['role_type'], 状态=data['状态'])
            facts[mid, lv].update(data)
        return facts[mid, lv]

    def process_room(sid, rid, mode, path, route, edges):
        r = rooms[rid]
        stage = stages.get(sid)
        delta = main.get(sid, 0)
        extras = dungeon.get(sid, [])
        rule = r['battle_rule_type']
        turns = r['battle_rule_param'] if rule == 2 and sid is not None else []
        victory, loss, timer = verdict(r, stage, mode)
        room_monsters = []
        wave_ids = [rid] + turns
        for wave, wid in enumerate(wave_ids):
            source = rooms[wid]
            if wave:
                templates.add(wid)
            batch = []
            for pos, mid in enumerate(source['monster_ids'], 1):
                if mid <= 0:
                    continue
                role = roles[mid]
                typ, camp = role['role_type'], role['monster_camps']
                index = 1 if typ in (6, 10, 12) else typ - 1
                lv_field = at(r['monster_levels'], index)
                base = lv_field or 0
                lv = base + delta
                stats = attribute(mid, lv)
                baseline = attribute(mid, base)
                # 原单值列始终表示 FightScene 房间基线；DungeonScene 使用请求档作为下标。
                difficulty = r['monster_ai_difficulty']
                ai, fallback = select_ai(role['ai_id'], difficulty)
                dungeon_ai = [select_ai(role['ai_id'], d) for d in (1, 2, 3)] if sid in dungeon else []
                enemy = camp in (8, 16)
                row = dict(stage_id=sid, room_id=rid, 波次=wave, 来源房间=wid, 来源表=sources[wid][0],
                           槽位=pos, 模型序号=len(room_monsters)+pos, monster_id=mid, name_id=role['name_id'],
                           名称=names.get(role['name_id'], {}).get('zhcn'), role_type=typ, 类型=ROLE_TYPES[typ],
                           阵营=camp, 敌方=int(enemy), 清场检查=int(enemy and typ in (2, 3, 4, 7, 8, 9)),
                           路径性质=route, 口径=mode, 等级下标=index, 房间值=lv_field, 计算增级=delta, 等级=lv,
                           状态=stats['状态'], hp=stats.get('hp'), atk=stats.get('atk'), base_damage=stats.get('base_damage'),
                           标准伤害=stats.get('标准伤害'), 零增级HP=baseline.get('hp'), 零增级标伤=baseline.get('标准伤害'),
                           探索各档等级=[base+x for x in extras] or None,
                           探索各档HP=[attribute(mid, base+x).get('hp') for x in extras] or None,
                           探索各档标伤=[attribute(mid, base+x).get('标准伤害') for x in extras] or None,
                           AI难度=difficulty, ai_id=ai, 回退末项=int(fallback), AI状态='命中' if ai in ais else '缺行',
                           技能间隔=ais.get(ai, {}).get('skill_interval'), buff_ids=role['buff_ids'],
                           X=at(source['monster_pos_x'], pos), Z=at(source['monster_pos_z'], pos), 朝向=at(source['monster_vector_x'], pos),
                           血条参数=at(r['monster_hp_bar'], typ-1), HP药参数=at(r['monster_drop_goods'][0], typ-1),
                           EP药参数=at(r['monster_drop_goods'][1], typ-1),
                           探索各档AI=[a for a, _ in dungeon_ai] or None,
                           探索各档技能间隔=[ais[a]['skill_interval'] for a, _ in dungeon_ai] or None,
                           探索各档回退末项=[flag for _, flag in dungeon_ai] or None)
                batch.append(row)
            room_monsters.extend(batch)
            monster_rows.extend(batch)
            if rule == 2 and sid is not None:
                wave_rows.append(dict(stage_id=sid, room_id=rid, 波次=wave, 来源房间=wid, 来源表=sources[wid][0],
                                      口径='主线' if mode == '主线' else '防守模型候选', 怪物=[x['monster_id'] for x in batch],
                                      **summary(batch)))
        events = []
        if rule == 3:
            events.append('生存参数；非必清')
        if r['room_type'] != 0 and rule not in (2, 3) and any(x['role_type'] == 4 for x in room_monsters):
            events.append('主线可KO清残敌')
        if rule == 4:
            events.append('深渊规则待场景')
        if any(x['通用构造'] == '同槽被覆盖' for x in links[rid]):
            events.append('同槽多门')
        if any(x['列'] > 1 for x in links[rid]):
            events.append('多列待选')
        if mode == '主线' and r['room_type'] == 2 and graph[rid]:
            events.append('终房不再传送')
        if mode == '主线' and not set(edges).issubset(models[rid]):
            raise ValueError('Plot edge outside room model')
        room_rows.append(dict(stage_id=sid, room_id=rid, 来源表=sources[rid][0], 遮蔽表=sources[rid][1:], 口径=mode,
                              路径性质=route, 最少门路径示例=path, 下一房=edges, room_type=r['room_type'],
                              battle_rule_type=rule, 规则=RULES[rule], battle_rule_param=r['battle_rule_param'],
                              胜判=victory, 负判=loss, 主线时限秒=timer, 备注='；'.join(events),
                              **summary(room_monsters), 初始怪物=r['monster_ids'], 后续波次模板=turns,
                              monster_levels=r['monster_levels'], monster_ai_difficulty=r['monster_ai_difficulty'],
                              map_data_id=r['map_data_id'], map_key=maps[r['map_data_id']]['map_key'],
                              minimap_slot=r['minimap_slot'], actor_buff_ids=r['actor_buff_ids'],
                              obstacle_ids=r['obstacle_ids'], good_ids=r['good_ids'], victory_cond=r['victory_cond']))
        return room_monsters

    for sid, s in sorted(stages.items()):
        root = s['room_id']
        plot = sid in main
        mode = '主线' if plot else '探索零增级' if sid in dungeon else '场景待定零增级'
        net = plot_graph if plot else graph
        routes = paths(net, root)
        visited.update(routes)
        missing = sorted(({root} | {d for r in routes for d in net[r]}) - rooms.keys())
        finals = [r for r in routes if rooms[r]['room_type'] == 2]
        required = set()
        if plot and finals and not missing:
            required = {r for r in routes if not set(finals).intersection(paths(net, root, r))}
        model = paths(models, root) if plot else {}
        flags = []
        if missing:
            flags.append('缺房')
        if not plot:
            flags.append('服务器选房/档位' if sid in dungeon else '需场景确认增级/胜负/刷怪')
        if len(finals) != 1:
            flags.append('无终房标志' if not finals else '多终房标志')
        if set(model) - routes.keys():
            flags.append('建模含非传送房')
        if any(len(net[r]) > 1 for r in routes):
            flags.append('多出口或回边')
        if any(x['限制类型'] in (3, 4, 5, 6, 7, 8) and x['目标状态'] != '占位' for r in routes for x in links[r]):
            flags.append('条件门')
        if any(x['列'] > 1 or x['通用构造'] == '同槽被覆盖' for r in routes for x in links[r]):
            flags.append('非唯一传送')
        stage_spawns, core = [], []
        for rid, path in routes.items():
            route = ('图必经' if rid in required else '图可选') if required else ('配置起点' if rid == root else '候选')
            batch = process_room(sid, rid, mode, path, route, net[rid])
            stage_spawns.extend(batch)
            if rid in required:
                core.extend(batch)
        metrics = summary(stage_spawns) if routes else {}
        if metrics.get('未解敌数'):
            flags.append('敌属性未解')
        if routes and not stage_spawns:
            flags.append('无正数出生位')
        core_stats = summary(core) if required else {}
        assert len(s['drop_id']) == len(s['drop_type'])
        stage_rows.append(dict(stage_id=sid, room_id=root, 口径=mode, 主线增级=main.get(sid), 探索各档增级=dungeon.get(sid),
                               标识='；'.join(flags), 缺房=missing, 房间数=len(routes), 房间集合=list(routes), 终房标志=finals,
                               图必经房=[r for r in routes if r in required] if required else None,
                               图可选房=[r for r in routes if r not in required] if required else None,
                               主线仅建模房=sorted(set(model)-routes.keys()) if plot else None,
                               各房规则=[RULES[rooms[r]['battle_rule_type']] for r in routes],
                               生存参数秒=[rooms[r]['battle_rule_param'][0] for r in routes if rooms[r]['battle_rule_type']==3],
                               防守追加波数=sum(len(rooms[r]['battle_rule_param']) for r in routes if rooms[r]['battle_rule_type']==2),
                               图必经房敌HP=core_stats.get('敌HP合计'), 图必经房敌标伤和=core_stats.get('敌标准伤害合计'),
                               **{'并集'+k: v for k,v in metrics.items()},
                               **{k:s[k] for k in ('open_time','stage_pass_time','cost_strength','exp','coin','skill_p',
                                                   'drop_type','drop_id','name_id','scene_name','next_node','contain_index',
                                                   'index_visible','show_hidden','map_csb','explore_schedule','desc_id')}))

    # 不把仅被引用为波次的模板，或无主的地图，强行关联到任意关卡。
    for rid in sorted(rooms.keys() - visited):
        process_room(None, rid, '独立房零增级', None, '波次模板裸行' if rid in templates else '未连到stage', graph[rid])

    files = {'关卡': stage_rows, '房间': room_rows, '传送': [x for v in links.values() for x in v],
             '防守波次': wave_rows, '怪物': monster_rows, '属性': [facts[k] for k in sorted(facts)]}
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in files.items():
        write(output / (name + '.csv'), rows)
        print(name, len(rows))
    print('stage覆盖 / 波次来源 / 两者交集 / 有效房', len(visited), len(templates), len(visited & templates), len(rooms))
    print('缺stage的探索引用', sorted(dungeon.keys()-stages.keys()))
    print('重号', {k:v for k,v in sources.items() if len(v)>1})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, required=True, help='展开后的 JSON 目录')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    generate(args.json, args.out)
