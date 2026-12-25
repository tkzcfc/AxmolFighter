"""从本地生成表重建特殊副本索引。默认用 00数据 的只读解析器；--json 可复用中间数据。"""

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent.parent.parent / 'heiyue/src'
TABLE = SRC / 'imports/table'
OUT = HERE / '入口.csv'
sys.path.insert(0, str(HERE.parent / '00数据'))
from 提取 import parse


def require(test, error):
    if not test:
        raise ValueError(error)


def arr(values):
    return json.dumps(values, ensure_ascii=False, separators=(',', ':'))


def fields(row, names):
    return '；'.join(f'{field}={arr(row[field])}' for field in names.split())


def items(ids, nums):
    ids = ids if isinstance(ids, list) else [ids]
    nums = nums if isinstance(nums, list) else [nums]
    require(len(ids) == len(nums), f'Unpaired reward: {ids}, {nums}')
    return '+'.join(f'{i}×{n}' for i, n in zip(ids, nums))


def awards(row, names):
    return '；'.join(f'{key}={items(row[key], row[key + "_num"])}'
                    for key in names.split() if key in row)


@lru_cache(None)
def source_lines(table):
    # 只提取表本身的一层键，不让 __rt 引用、内嵌数组及默认值覆盖原键行号。
    lines = (TABLE / f'{table}.lua').read_text(encoding='utf-8-sig').splitlines()
    start = lines.index(f'local {table} = {{') + 1
    positions = {}
    for n, line in enumerate(lines[start:], start + 1):
        if line.startswith('}'):
            break
        match = re.match(r'^\t\[(-?\d+)\] = ', line)
        if match:
            positions[int(match[1])] = n
    return positions


def generate(json_dir):
    @lru_cache(None)
    def data(table):
        if json_dir:
            raw = json.loads((json_dir / f'{table}.json').read_text(encoding='utf-8'))
        else:
            raw = parse(TABLE / f'{table}.lua')[2]
        return {int(k): raw[k] for k in sorted(raw, key=int)}

    def other(short):
        return data('other_' + short)

    def cfg(key):
        return data('world_config')[key]['value'][0]

    def name(key):
        return data('text_name')[key]['zhcn']

    stages = data('map_stage')
    rooms = {}
    for source in ['map_room', 'map_room2', 'map_room3']:
        for key, info in data(source).items():
            rooms.setdefault(key, info)  # DBMap:getRoomData 按顺序取第一个命中者
    system = other('openfunction')
    times = defaultdict(list)
    for key, row in data('config_system_times').items():
        times[row['system_id']].append(key)

    def sys_name(key):
        return name(system[key]['name_id'])

    def fight(level):
        return data('entity_fight_value')[level]['fight_value']

    def star_tasks(row):
        conditions = {1: '限时', 5: '主角受伤', 9: '奥义次数', 10: '受击次数', 11: 'TP消耗'}
        result = []
        for key in row['star_task_id']:
            task = data('map_copy_main_task')[key]
            result.append(f"{key}:{conditions[task['type']]}={task['value']}")
        return '星条件键/参数 ' + '、'.join(result)

    rows = []
    covered = defaultdict(set)
    scaled_hp = {'bossrush', 'constellation_stage', 'Infinite', 'enemyattack', 'partnertower_tier',
                 'activity_dimension_trial', 'task'}

    def emit(mode, table, key, sys_id, *, chapter='', diff='', floor='', relation='',
             stage='', room='', add='', replace='', formula='', unlock='', rec='', power_key='',
             rule='', reward='', cost='', dynamic='', kind='直读', timer='', times_id=None):
        origin = table if table == 'config_system_times' else 'other_' + table
        require(key in data(origin), f'Missing source: {origin}:{key}')
        covered[table].add(key)
        path = f'imports/table/{origin}.lua:{source_lines(origin)[key]}'
        if stage != '':
            root = stages[stage]['room_id']
            require(root in rooms, f'Missing stage root: {stage}:{root}')
            if room == '':
                room = root
            if timer in ('stage_pass_time', 'open_time'):
                timer = stages[stage][timer]
        else:
            root = ''
        if key == 0 and table != 'Infinite_car':
            kind, add, formula = '零键/非正式关', '', ''
            unlock = '保留配置；不计为可挑战层'
        require(add == '' or replace == '', f'Conflicting level rules: {origin}:{key}')
        base = rooms[room]['monster_levels'] if room != '' else None
        levels = ''
        if base is not None and add != '':
            levels = arr([v + add for v in base])
        elif base is not None and replace != '':
            levels = arr([replace] * len(base))
        hp = ''
        if room != '' and key != 0:
            if table in scaled_hp:
                hp = 'other_exp[实际角色等级].gppve_hp'
            elif table == 'activity_trial':
                hp = f"other_exp[{cfg(402)}].gppve_hp={other('exp')[cfg(402)]['gppve_hp']}"
            elif table == 'nest':
                hp = '人数1/2/3→1/1.8/2.5；另有血条倍率'
        tc = times[sys_id if times_id is None else times_id]
        rows.append(dict(玩法=mode, 原表=origin, 原键=key, 关卡=chapter, 难度=diff, 层级=floor,
                         口径=kind, 关联键=relation, stage_id=stage, stage首房=root, room_id=room,
                         add_level=add, 覆盖等级=replace, 等级规则=formula,
                         本房原等级=arr(base) if base is not None else '', 本房固定等级=levels, 怪物HP倍率=hp,
                         系统ID=sys_id, open_lv=system[sys_id]['open_lv'] if sys_id != '' else '',
                         解锁=unlock, 推荐=rec, 战力表键=power_key,
                         推荐战力=fight(power_key) if power_key != '' else '',
                         时限配置=timer, stage体力字段=stages[stage]['cost_strength'] if stage != '' else '',
                         机制=rule, 奖励配置=reward, 消耗与次数=cost,
                         次数表键=arr(tc) if tc else '', 动态项=dynamic, 原表位置=path))

    # 三塔的 recommend_fighting 既是角色等级门槛，也是战力曲线键。
    for t, mode, sid in [('tower', '宠物试炼塔', 15), ('gemstone_tower', '异能试炼塔', 199),
                         ('money_tower', '金币试炼塔', 240)]:
        for k, r in other(t).items():
            lv = r['recommend_fighting']
            emit(mode, t, k, sid, floor=k, room=r['room_id'], add=0, timer=r['pass_time'],
                 relation='other_openfunction[206]总入口', unlock=f'逐层；角色等级≥{lv}',
                 rec=f'recommend_fighting={lv}', power_key=lv,
                 rule='请求指定层；入场房间及时间读已过层+1；可扫荡',
                 reward=awards(r, 'pass_award first_award first_gift_award'),
                 cost='扫荡看本塔type=1余次', dynamic='通过层、可扫荡层、次数、实发')

    for k, r in other('limit').items():
        # 当前已过层才是限时的取值键；本版全部相同。
        timer = other('limit')[max(0, k-1)]['limit_pass_time']
        emit('界限挑战', 'limit', k, 182, floor=k, room=r['room_id'], add=0, timer=timer,
             unlock='当前已过层+1；状态判定差幅≥-20%', power_key=r['level'],
             rec=fields(r, 'level recommend_fighting recom_combat'),
             rule=f"special={r['special']}；已过≥10且差幅≥30%可一键；挂机每{cfg(326)}秒"+('；第1关预览置零' if k==1 else ''),
             reward=awards(r, 'pass_award special_award afk_gains'),
             cost='次数表对应快速挂机，非逐关扣次', dynamic='已过层、实战力、特殊领奖、累计离线收益、GM档')

    for k, r in other('trial').items():
        emit('试炼之地', 'trial', k, 170, chapter={1:'历史伤害', 2:'结算伤害'}[r['type']],
             floor=r['hurt'] * 10000, kind='共用战场/奖励档', stage=6000, timer='open_time',
             formula='房间+角色等级×10', unlock='快捷入口关闭；非独立关',
             rule=f"type={r['type']}；hurt={r['hurt']}万", reward=fields(r, 'award_item award_num award_bind'),
             cost='挑战与结算奖励次数分开；可购挑战次数', dynamic='伤害、已领ID、结算奖励、排行')
    for k, r in other('trial_rank').items():
        emit('试炼之地', 'trial_rank', k, 170, chapter='名次', floor=arr(r['rank']), stage=6000,
             timer='open_time', kind='共用战场/奖励档', formula='房间+角色等级×10',
             unlock='快捷入口关闭；非独立关', rule='排名闭区间', reward=fields(r, 'rank_award rank_award_num rank_award_bind'),
             cost='非额外入场', dynamic='个人名次、发奖')

    for k, r in other('worldboss').items():
        common = dict(room=r['bossroom_id'], timer=r['duration_time'], formula='房间+角色等级×10')
        emit('世界Boss', 'worldboss', k, 36, chapter=sys_name(36), **common,
             unlock=fields(r, 'open_week open_time close_time'), rule=fields(r, 'inspire_act inspire_limit relive_wait relive_act robot_num'),
             reward=fields(r, 'participation_award participation_award_id rank_personage rank_union')+'；另见伤害档、other_worldboss_auction',
             cost=fields(r, 'fight_times inspire_cost relive_cost'), dynamic='系统ID、剩余挑战、鼓舞、伤害、排行、领奖状态')
        for j, x in other('trial_worldboss').items():
            emit('世界Boss', 'trial_worldboss', j, 36, chapter='历史伤害', floor=x['hurt']*10000,
                 kind='共用战场/奖励档', relation=f'other_worldboss[{k}]', **common,
                 unlock=f"历史伤害≥{x['hurt']}万且未领取", rule='按award_ids排除已领',
                 reward=fields(x, 'award_item award_num award_bind'), cost='非额外入场', dynamic='历史最高、已领ID')
        for field, title in [('rank_personage','个人榜'), ('rank_union','公会榜')]:
            for j in r[field]:
                x = other('worldboss_rank')[j]
                emit('世界Boss', 'worldboss_rank', j, 36, chapter=title, floor=arr(x['rank']),
                     kind='共用战场/奖励档', relation=f'other_worldboss[{k}].{field}', **common,
                     rule='排名区间；公会档仅列配置' if field == 'rank_union' else '个人排名区间',
                     reward=fields(x, 'award_id award_num award_binding'), cost='非额外入场', dynamic='对应榜名次、结算')

    # 服务器传 room_id 和 difficulty；配置没有“某房必开某难度”的外键。
    for j, a in other('bossrush_award').items():
        if a['difficulty'] == 0:
            emit('领主试炼', 'bossrush_award', j, 16, diff=0, rule='奖表零档，非UI难度',
                 reward=fields(a, 'award_id award_num random_award_id random_award_num'), dynamic='是否使用未证')
    for k, r in other('bossrush').items():
        monster = rooms[r['room_id']]['monster_ids'][0]
        boss = name(data('entity_role')[monster]['name_id'])
        for j, a in other('bossrush_award').items():
            if not a['difficulty']:
                continue
            covered['bossrush_award'].add(j)
            emit('领主试炼', 'bossrush', k, 16, chapter=boss, diff=a['difficulty'], room=r['room_id'],
                 relation=f'other_bossrush_award[{j}]；other_bossrush_buff按回包', kind='房间×难度候选',
                 formula='房间+(role_init_level+boss_change_level)×10',
                 unlock=f"房表level={arr(r['level'])}；奖表level_scope={arr(a['level_scope'])}（配置范围）",
                 rule=f"AI取回包难度；续血、选Buff；attribute_star={arr(r['attribute_star'])}",
                 reward=fields(a, 'award_id award_num random_award_id random_award_num'),
                 cost='刷新：world_config[38,39]按余次和refresh_times取档',
                 dynamic='房间、难度、初始等级及增量、HP、刷新、Buff、已过房、基础及随机奖')

    for k, r in other('nest').items():
        emit('巢穴·狩猎行动', 'nest', k, 19, chapter=f"{r['type_id']}:{name(r['name_id'])}",
             diff=r['difficulty'], stage=r['stage_id'], add=0, relation='other_openfunction[191]详情；other_boss_skills见技能键',
             unlock=f"unlock_level={r['unlock_level']}；锁定看服务端status", rec=f"推荐等级={r['recommend_level']}",
             power_key=r['recommend_fighting'], rule=fields(r, 'room_num boss1_skill boss2_skill boss3_skill solo_allstar_time solo_allstar_time_limit team_allstar_time team_allstar_time_limit'),
             reward=f"首通={items(r['first_pass_award'],r['first_pass_num'])}；"+awards(r,'pass_rewards assist_rewards'),
             cost='挑战type=1；助战另看回包', dynamic='可用难度、单人通关状态、队伍、联机种子、奖励、翻牌')

    # 先按缓存的 floor[选择序号] 联奖励，再按配置范围列候选。没有从 stage_id 逆推层号。
    used_floors = set()
    for cid, c in other('constellation_reincarnation').items():
        require(len(c['floor']) == len(c['up_level']), 'Inconsistent constellation arrays')
        for slot, f in enumerate(c['floor'], 1):
            used_floors.add(f)
            x = other('constellation_floor')[f]
            buffs = [b for b, row in other('constellation_buff_random').items() if row['floor'] == f]
            for k, r in other('constellation_stage').items():
                if not r['floor_limit'][0] <= f <= r['floor_limit'][1]:
                    continue
                emit('星座传说', 'constellation_stage', k, 124, chapter=f"{name(c['name_id'])}/{name(x['name_id'])}",
                     floor=slot, kind='分层候选', stage=r['stage_id'], timer='open_time',
                     relation=f'other_constellation_reincarnation[{cid}].floor[{slot}]→other_constellation_floor[{f}]；other_constellation_buff_random{arr(buffs)}',
                     replace=cfg(398)*10+c['up_level'][slot-1], formula=f"覆盖全类型=398号值×10+{c['up_level'][slot-1]}",
                     unlock='星痕开放、前星通过；'+fields(r,'lv_limit floor_limit'),
                     rule=f"room_rate={r['room_rate']}；累积Buff、续血、Boss Buff；附加496050",
                     reward=fields(x,'pass_award_id pass_award_num best_pass_award_id best_pass_award_num')+'；'+awards(c,'box_gift'),
                     cost='选Buff后入场或扫荡；未见固定扣费', dynamic='stage_id、星痕状态、HP、Boss及玩家Buff、扫荡、结算'+('；零权重，未证可抽中' if not r['room_rate'] else ''))
    for k, r in other('constellation_floor').items():
        if k not in used_floors:
            emit('星座传说', 'constellation_floor', k, 124, chapter=name(r['name_id']), floor=k,
                 kind='无轮回引用', unlock='未被当前floor数组引用', rule='仅奖励配置，未关联关卡',
                 reward=fields(r, 'pass_award_id pass_award_num best_pass_award_id best_pass_award_num'), dynamic='可达性未证')

    for k, r in other('dimension_copy').items():
        sid = {1:237, 2:239}[r['type']]
        difficulty = r['difficulty']
        require(len(r['stage']) == len(r['stage_probability']) == len(r['reward_drop']), 'Unpaired door data')
        for n, stage in enumerate(r['stage'], 1):
            emit(sys_name(sid), 'dimension_copy', k, sid, chapter=f"type={r['type']}/槽{n}", diff=difficulty,
                 kind='分难度候选', stage=stage, add=r['add_monster_level'], formula='房间+add_monster_level',
                 relation=f'stage[{n}]；other_dimension_drop→other_dimension_reward（配置）',
                 unlock=fields(r, 'open_level open_difficult')+'；最多已过难度+1，封顶4',
                 rec=f"推荐等级={r['recommend_level']}", power_key=r['recommend_fighting'],
                 rule=f"stage_probability={r['stage_probability'][n-1]}；AI按难度；"+fields(r,'end_times end_times_must'),
                 reward=f"同槽reward_drop={r['reward_drop'][n-1]}；"+fields(r,'reward_drop_first reward_end_times reward_end_times_must')+'；预览见show_item/show_num',
                 cost=f"{items(r['challenge_item'],r['challenge_num'])}；共用237挑战次数；"+fields(r, 'max_revive item_revive item_revive_cost'),
                 times_id=237, dynamic='章节进度、stage_id、剩余次数、入场已带rewards、保底及发奖算法未见')
    for k, r in other('dimension_task').items():
        emit('异界之门', 'dimension_task', k, 237, chapter='活跃补给', floor=r['liveness'], kind='奖励档',
             unlock=f"活跃度≥{r['liveness']}且未领", rule='非独立关', reward=items(r['award_id'],r['award_count']),
             dynamic='当日活跃、active_awards')

    for k, r in other('activity_trial').items():
        emit('活动·试炼挑战', 'activity_trial', k, 209, chapter=name(r['name_id']), floor=k,
             stage=r['stage_id'], timer='stage_pass_time', add=(cfg(402)+r['boss_level'])*10,
             formula=f"房间+(402号值+{r['boss_level']})×10", unlock=f"current_day≥{r['open_day']}且活动有效",
             rec=fields(r, 'recommended_weapon recommended_text'), rule='公平等级30；AI=1；'+star_tasks(r),
             reward=f"首杀={items(r['fristkill_rewards'],r['rewards_num'])}；每日预览={items(*data('world_config')[404]['value'])}；星奖见other_activity_trial_rewards",
             cost='未见逐关固定扣费', dynamic='活动开闭、星状态、总星、每日领取、实发')
    for k, r in other('activity_trial_rewards').items():
        emit('活动·试炼挑战', 'activity_trial_rewards', k, 209, chapter='累计星奖', floor=r['star_num'],
             kind='奖励档', unlock=f"总星≥{r['star_num']}", rule='非独立关', reward=fields(r,'rewards_item rewards_num'), dynamic='已领、总星来源')

    season = other('activity_trial_config')[1]
    for group, ids in enumerate(season['stage_group'], 1):
        for slot, k in enumerate(ids, 1):
            r = other('activity_dimension_trial')[k]
            for diff, stage in enumerate(r['stage_id'], 1):
                emit('活动·次元试炼', 'activity_dimension_trial', k, 228, chapter=name(r['name_id']), diff=diff,
                     floor=group, stage=stage, timer='stage_pass_time', relation=f'other_activity_trial_config[1].stage_group[{group}][{slot}]',
                     formula='房间+回包boss_level×10', unlock=f"⌊current_day/{season['stage_refresh_time']}⌋+1={group}；活动有效",
                     rec=fields(r, 'recommended_weapon recommended_text'),
                     rule=f"协议难度={diff-1}；AI=1；base_score={r['base_score'][diff-1]}；star_score={r['star_score']}；"+star_tasks(r),
                     reward=f"drop_id={arr(r['drop_id'][diff-1])}；预览={items(r['drop_rewards'][diff-1],r['rewards_num'][diff-1])}；选择={arr(r['choose_rewards'])}",
                     cost=f"{cfg(444)}×1；通关对应难度后显示扫荡", dynamic='boss_level、轮换、星、积分、耗券、掉落与结算')
    for k in season['box_rewards']:
        r = other('activity_dimensiontrial_rewards')[k]
        emit('活动·次元试炼', 'activity_dimensiontrial_rewards', k, 228, chapter='耗券宝箱', floor=r['cost_num'],
             kind='奖励档', relation='other_activity_trial_config[1].box_rewards', unlock=f"累计耗券≥{r['cost_num']}",
             rule='非独立关', reward=fields(r,'rewards_item rewards_num'), dynamic='累计耗券、已领ID')

    for a, activity in other('rapidlychallenge').items():
        for k in activity['task_group']:
            r = other('rapidlychallenge_task')[k]
            emit('疾速挑战', 'rapidlychallenge_task', k, 210, chapter='界限进度任务', floor=r['pass_count'],
                 relation=f"other_rapidlychallenge[{a}]→系统{activity['jump_id']}", kind='跳转任务',
                 unlock=fields(activity,'open_type open_time close_time'), rule=fields(r,'task_event task_param pass_count challenge_days'),
                 reward=awards(r,'task_rewards'), cost=f"完成日超期领取价={items(*r['rewards_price'])}",
                 dynamic='活动、进度、完成天数、已领；不单开战场')

    for k, r in other('resource_stage').items():
        sid = {1:82, 2:83, 3:84}[r['type']]
        stage = stages[r['stage_id']]
        root = rooms[stage['room_id']]
        dest, weights = root['portal_dest_room_ids'], root['portal_dest_room_weight']
        require(len(dest) == len(weights), 'Unpaired resource portal weights')
        for slot, branch in enumerate(dest, 1):
            emit('资源本', 'resource_stage', k, sid, chapter=f'{sys_name(sid)}/分支{slot}', stage=r['stage_id'],
                 room=branch[0], timer=r['time_limit'], kind='首房门随机', unlock='快捷入口关闭；本表无level',
                 formula=f"覆盖全类型=角色等级+{r['monster_config']}（同类首行）",
                 rule=f"type={r['type']}；首房第{slot}组首目标；门权重={weights[slot-1][0]}",
                 reward=fields(r,'drop_id open_rate best_drop best_drop_num'), cost=f"检查体力={stage['cost_strength']}；次数另计",
                 dynamic='角色等级、客户端抽房、挑战/购买次数、购买价、实发')
    emit('资源本', 'openfunction', 84, 84, chapter=sys_name(84), kind='空入口',
         unlock='快捷入口关闭', rule='type=3映射到84，但other_resource_stage无此类型', dynamic='无可定位的关卡')

    pools = other('enemyattack_random')
    offsets = {1:0, 2:10, 3:20, 4:150}
    for k, r in other('enemyattack').items():
        indices = [p for p, x in pools.items() if k in x['boss_id']]
        positions = {x['boss_id'].index(k)+1 for x in pools.values() if k in x['boss_id']}
        second = positions and min(positions) > 7
        diff = r['difficulty']
        emit('强敌入侵', 'enemyattack', k, 184, chapter=name(r['boss_name']), diff=diff, stage=r['stage_id'],
             relation=f'other_enemyattack_random{arr(indices)}', timer='open_time', add=cfg(395)*10+offsets[diff],
             formula=f'房间+395号值×10+{offsets[diff]}',
             unlock=f"池槽{arr(sorted(positions))}；回包若列第二世界需{cfg(549)}级" if second else f'池槽{arr(sorted(positions))}；按当期boss_infos',
             rule=f"AI按难度；剩余={r['boss_num']}-fighted_cnt；日上限显示{cfg(332)}",
             reward=fields(r,'drop_id open_rate best_drop best_drop_num'), cost='挑战余次；'+fields(r,'max_revive item_revive item_revive_cost'),
             dynamic='阶段ID、起止、Boss序列、占用和挑战余量、复活次数、奖励')
    for k, r in pools.items():
        emit('强敌入侵', 'enemyattack_random', k, 184, chapter='阶段候选池', kind='池配置',
             relation=f"other_enemyattack按槽{arr(r['boss_id'])}", unlock=fields(r, 'average_role_lv open_time close_time'),
             rule='1–6副位、7主位、8–11第二世界（回包顺序）', dynamic='回包const_id、open_time、close_time及boss_infos为准')

    lv = other('Infinite_lv')[1]
    for k, r in other('Infinite').items():
        for floor in range(r['floor_limit'][0], r['floor_limit'][1]+1):
            group = (floor-1)//5 + 1
            diff = 1 if floor <= cfg(191)//2 else 2
            delta = lv['up_level'][group-1]
            drops = [j for j, x in other('Infinite_drop').items() if x['floor_line'][0] <= floor <= x['floor_line'][1]]
            gifts = [j for j, x in other('Infinite_gift').items() if floor == x['floor']]
            emit('无限·十三号矿区', 'Infinite', k, 52, chapter=f'安全段{group}', floor=floor, diff=diff,
                 room=r['room_id'], kind='分层候选', add=cfg(396)*10+delta, formula=f'房间+396号值×10+({delta})',
                 relation=f'other_Infinite_lv[1].up_level[{group}]', unlock=fields(r,'lv_limit floor_limit')+('；历史<15，宝石背包有空间' if diff==1 else '；15≤历史<30且type=3有余次'),
                 rule=f"room_rate={r['room_rate']}；每5战斗房一段；安全屋另计",
                 reward=f'候选other_Infinite_drop{arr(drops)}；层礼other_Infinite_gift{arr(gifts)}；矿车另表',
                 cost='见系统52分类型次数；非每层独立扣次', dynamic='服务器房间序列、安全屋、HP/EP、掉落/损失、矿车收益')
    for k, r in other('Infinite_car').items():
        emit('无限·十三号矿区', 'Infinite_car', k, 52, chapter='矿车', floor=k, kind='矿车档',
             unlock='非战斗层；按回包level取键', rule=f"exp={r['exp']}；满级不再提示升级",
             reward=awards(r, 'sweep_gift level_gift'), cost=f"矿车钥匙{cfg(337)}；提前完成按world_config[339]折算",
             dynamic='矿车等级、类型、结束时间、领取状态及VIP免费资格')

    for k, r in other('expedition').items():
        emit('次元远征', 'expedition', k, 17, chapter=r['chapter_id'], floor=r['order_id'], room=r['room_id'],
             kind='仅配置', unlock='同名系统快捷入口关闭；无装载证据',
             rule=fields(r, 'stage_type open_time level_up attack_attribute_room attack_attribute_forboss attack_attribute_Buff'),
             reward=awards(r,'participation_award pass_award')+'；'+fields(r,'clearance_prize clearance_num'),
             dynamic='未见入场、增级或扣费调用')

    event = other('partner_activity')[1]
    for k, r in other('partnertower_tier').items():
        emit('伙伴·虚无之塔', 'partnertower_tier', k, 270, chapter=name(r['boss_name']), floor=k, room=r['room_id'],
             timer=r['pass_time'], relation='系统270→250；other_partner_activity[1]',
             unlock=f"活动起+{r['limite_day']}天；等级≥{r['limite_level']}；层≤已过+1",
             add=cfg(395)*10+r['add_monster_level'], formula=f"房间+395号值×10+{r['add_monster_level']}",
             rule='首房公平等级30；主角'+fields(r,'buff_id buff_desc_id'), reward=awards(r,'first_award pass_award'),
             cost=f"入场={items(*r['price'])}；活动配置"+fields(event,'revive_item revive_nums'),
             dynamic='实际活动期、系统解锁、前置任务、已过层、复活及实发')

    for mission, k in enumerate([48,50,52], 1):
        r = other('task')[k]
        active = r['task_event'] == 69
        for slot, stage in enumerate(r['task_param'][0] if active else [''], 1):
            emit('觉醒之路', 'task', k, 132, chapter=f'任务{mission}'+(f'/参数槽{slot}' if active else ''),
                 kind='任务参数候选' if active else '常量与任务冲突', stage=stage, add=cfg(399)*10 if active else '',
                 formula='房间+399号值×10' if active else '', unlock=fields(r,'task_event task_open_level task_open_prev_id task_open_type'),
                 rule=r['description']+'；task_param='+arr(r['task_param']), reward=awards(r,'task_gift'),
                 cost='任务入口，非转职道具消耗', dynamic='请求只传task_id，stage_id由服回传' if active else '非觉醒副本事件，不将30当stage')
    for k, r in other('awake_road').items():
        emit('觉醒之路', 'awake_road', k, 132, chapter=f"转职{r['occupation']}", kind='职业奖励',
             unlock='非关卡；领奖红点检查已转职和30级', rule='按occupation索引，非任务槽映射',
             reward=fields(r,'fashion_item fashion_num pet_item pet_num artifact_item artifact_num'), dynamic='奖励可见性、已领ID')

    emit('年兽', 'config_system_times', 26, 272, chapter='新春年兽', kind='场景内置', stage=32100, timer='open_time',
         diff=1, add=0, relation='other_drop[52,53,54]', unlock='另需canJoin', rule='首房主角公平等级30；AI=1；怪物增级行已注释',
         reward='预览：'+'、'.join(items(other('drop')[i]['drop_item_id'],other('drop')[i]['drop_max_num']) for i in [52,53,54]),
         cost='按VIP次数；场景配复活3次，每次18002×20',
         dynamic='回包map_stage_id另传入；场景initData另固定32100；实际活动、剩余次数与实发')

    # 对全部主表逐键对账；原表0键和奖励表并不一定代表进场。
    for table, keys in covered.items():
        if table not in ('openfunction','task','config_system_times','constellation_floor'):
            require(keys == set(other(table)), f'Uncovered keys in {table}: {keys ^ set(other(table))}')
    # 仅检查 other_* 配置声明中的直连字段，不扫描运行时代码。
    links = re.compile(r'^\s*(stage_id|room_id|bossroom_id|stage) = ', re.MULTILINE)
    linked = {p.stem.removeprefix('other_') for p in TABLE.glob('other_*.lua')
              if links.search(p.read_text(encoding='utf-8-sig'))}
    require(len(linked) == 16 and linked <= set(covered), f'Recheck direct entry tables: {linked}')
    require({k for k,r in other('task').items() if r['task_event']==69} <= covered['task'], 'Missing awake stage task')
    require(set(other('enemyattack')) == {k for x in pools.values() for k in x['boss_id']}, 'Enemy pool mismatch')
    require({g for x in other('dimension_drop').values() for group in x['reward_group'] for g in group}
            <= set(other('dimension_reward')), 'Missing dimension reward group')
    require({b for x in other('constellation_buff_random').values() for group in x['buff_id'] for b in group}
            <= set(other('constellation_buff_base')), 'Missing constellation buff')
    require({b for k,x in other('nest').items() if k for i in range(1,4) for b in x[f'boss{i}_skill']}
            <= set(other('boss_skills')), 'Missing nest skill')
    require(set(other('constellation_floor')) == covered['constellation_floor'] | used_floors,
            'Missing constellation floors')
    for table in ['resource_stage','enemyattack','activity_dimension_trial','Infinite_drop','Infinite_fast_drop']:
        for row in other(table).values():
            for group in row['drop_id']:
                ids = group if isinstance(group, list) else [group]
                require(all(k in other('drop') for k in ids), f'Missing drop: {table}:{row["id"]}')
    for r in other('dimension_copy').values():
        ids = [*r['reward_drop'],r['reward_end_times'],r['reward_end_times_must']]
        if r['reward_drop_first'] != 0:  # 非首个难度为0，无对应掉落键
            ids.append(r['reward_drop_first'])
        require(all(k in other('dimension_drop') for k in ids), f'Missing dimension drop: {r["id"]}')
    print('direct tables:', len(linked), 'original keys:', sum(len(other(t)) for t in linked))
    return rows


def check_examples(rows):
    # 以本地快照的手工复算锚点捕捉错位、倍率重复和意外改键。
    samples = [
        ('other_tower', 1, 61000, '', 0, '[330,330,330]', 155924),
        ('other_limit', 11, 100011, '', 0, '[175,175,175]', 32363),
        ('other_nest', 1, 48001, 3011, 0, '[470,470,470]', 381399),
        ('other_constellation_stage', 1111, 49111, 4111, '', '[380,380,380]', ''),
        ('other_activity_trial', 1, 51030, 5100, 310, '[311,311,311]', ''),
        ('other_activity_dimension_trial', 1, 51030, 5100, '', '', ''),
        ('other_dimension_copy', 1, 70500, 33001, 600, '[600,600,600]', 1297452),
        ('other_enemyattack', 3004, 50206, 6403, 450, '[451,451,451]', ''),
        ('other_partnertower_tier', 30, 76030, '', 400, '[401,401,401]', ''),
        ('other_Infinite', 4001, 44301, '', 300, '[301,301,301]', ''),
        ('other_resource_stage', 1, 45401, 2300, '', '', ''),
        ('other_expedition', 1, 6666, '', '', '', ''),
    ]
    actual = {(r['原表'],r['原键'],r['room_id'],r['stage_id'],r['add_level'],r['本房固定等级'],r['推荐战力'])
              for r in rows}
    for expected in samples:
        require(expected in actual, f'Recheck example: {expected}')
    print('example checks:', len(samples))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, help='00数据/提取.py 生成的 JSON 目录')
    parser.add_argument('--check', action='store_true', help='不写文件；检查已提交 CSV 是否与复算相同')
    args = parser.parse_args()
    rows = generate(args.json)
    check_examples(rows)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    result = stream.getvalue().encode('utf-8-sig')
    if args.check:
        require(OUT.read_bytes() == result, 'CSV does not match the regenerated data')
    else:
        OUT.write_bytes(result)
    print('rows:', len(rows), 'unique stages:', len({r['stage_id'] for r in rows} - {''}),
          'unique rooms:', len({r['room_id'] for r in rows} - {''}))
    for key in ['玩法','口径','原表']:
        print(key, dict(Counter(r[key] for r in rows)))


if __name__ == '__main__':
    main()
