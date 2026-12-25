"""回读本域 CSV；不调用生成模块。样本断言对应本次参考快照。"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def check(src, directory, details):
    def table(name):
        rows = {int(k): v for k, v in json.loads((src / (name+'.json')).read_text(encoding='utf-8')).items()}
        if details:
            with (details / (name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
                keys = set()
                for record in csv.DictReader(f):
                    key = int(record.pop('原行键'))
                    assert key not in keys
                    keys.add(key)
                    for field, text in record.items():
                        val = rows[key][field]
                        assert (json.loads(text) if isinstance(val,list) else text) == (val if isinstance(val,list) else str(val)), (name,key,field)
                assert keys == rows.keys()
        return rows

    def read(name):
        with (directory / (name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))

    stages = table('map_stage')
    rooms = table('map_room3') | table('map_room2') | table('map_room')
    roles, ai = table('entity_role'), table('entity_ai')
    increments = {v['stage_id']: v['add_level'] for v in table('map_copy_main').values()}
    dungeon = {sid for row in table('map_copy').values() for sid in row['contain_stage_camp'][0]}
    if details:
        for name in ('map_camp','skill_hurt','entity_attribute'):
            table(name)
    stage_rows, room_rows, doors, waves, slots, attrs = map(read, ('关卡','房间','传送','防守波次','怪物','属性'))
    s = {int(x['stage_id']): x for x in stage_rows}
    assert len(stage_rows) == len(s) == 1100 and s.keys() == stages.keys()
    assert {int(x['room_id']) for x in room_rows} == rooms.keys() and len(rooms) == 4415
    assert all(x['来源表'] == 'map_room2' for x in room_rows if x['room_id'] == '100000')
    assert [k for k in s if s[k]['缺房'] != '[]'] == [1000, 5021, 5022, 5023]
    assert all(s[k]['缺房'] == '[948010]' and not s[k]['并集敌HP合计'] for k in (1000,5021,5022,5023))
    expected_doors = {(rid,i,j): d for rid,r in rooms.items() for i,ids in enumerate(r['portal_dest_room_ids'],1)
                      for j,d in enumerate(ids,1)}
    assert len(doors) == len(expected_doors)
    for x in doors:
        assert expected_doors.pop((int(x['room_id']),int(x['门序']),int(x['列']))) == int(x['目标ID'])

    # 独立枚举主线所有无环终房路径，用路径交集对照生成端的逐房删点法。
    stage_rooms = defaultdict(set)
    expected_slots, expected_waves = {}, {}
    for x in room_rows:
        sid, rid = int(x['stage_id'] or 0), int(x['room_id'])
        assert rid not in stage_rooms[sid]
        stage_rooms[sid].add(rid)
        r = rooms[rid]
        defense = sid and r['battle_rule_type'] == 2
        for turn, source in enumerate([rid] + (r['battle_rule_param'] if defense else [])):
            if defense:
                expected_waves[sid,rid,turn] = source
            for pos, mid in enumerate(rooms[source]['monster_ids'], 1):
                if mid > 0:
                    expected_slots[sid,rid,turn,pos] = (source,mid)

    for sid, stage in stages.items():
        row = s[sid]
        for k,v in stage.items():
            if k != 'id':
                assert (json.loads(row[k]) if isinstance(v,list) else row[k]) == (v if isinstance(v,list) else str(v))
        assert set(json.loads(row['房间集合'])) == stage_rooms[sid]
        pending, seen, solutions = [[stage['room_id']]], set(), []
        while pending:
            path = pending.pop()
            rid = path[-1]
            if rid not in rooms or (sid not in increments and rid in seen):
                continue
            seen.add(rid)
            r = rooms[rid]
            if sid in increments and r['room_type'] == 2:
                solutions.append(set(path))
                continue
            for i, portal in enumerate(r['portal_ids']):
                if portal <= 0 or r['portal_dest_type'][i] != 2:
                    continue
                targets = r['portal_dest_room_ids'][i]
                if sid in increments:
                    assert r['portal_limit_type'][i] in (1,7) and len(set(r['portal_slots'])) == len(r['portal_slots'])
                    targets = targets[:1]
                pending.extend(path+[d] for d in targets if d > 0 and d not in path)
        assert seen == stage_rooms[sid], sid
        if sid in increments:
            common = set.intersection(*solutions)
            assert common == set(json.loads(row['图必经房'])) and seen-common == set(json.loads(row['图可选房']))
        else:
            assert not row['图必经房'] and not row['图必经房敌HP']
    for row in waves:
        key = tuple(int(row[k]) for k in ('stage_id','room_id','波次'))
        assert expected_waves.pop(key) == int(row['来源房间'])
    assert not expected_waves

    facts = {(int(x['monster_id']),int(x['等级'])):x for x in attrs}
    assert len(facts) == len(attrs)
    by_stage, by_room = defaultdict(list), defaultdict(list)
    dungeon_columns = ['探索各档AI', '探索各档技能间隔', '探索各档回退末项']
    assert list(slots[0])[-3:] == dungeon_columns
    dungeon_count = 0
    for x in slots:
        sid, rid, turn, pos = (int(x[k] or 0) for k in ('stage_id','room_id','波次','槽位'))
        source, mid = expected_slots.pop((sid,rid,turn,pos))
        assert (source,mid) == (int(x['来源房间']),int(x['monster_id']))
        assert int(x['X']) == rooms[source]['monster_pos_x'][pos-1] and int(x['Z']) == rooms[source]['monster_pos_z'][pos-1]
        r, role = rooms[rid], roles[mid]
        levels = dict(enumerate(r['monster_levels'], 2))
        levels.update(dict.fromkeys((6,10,12), levels[2]))
        lv = levels.get(role['role_type'], 0) + increments.get(sid,0)
        assert lv == int(x['等级'])
        ids = dict(enumerate(role['ai_id'],1))
        # 通用房间单值与探索场景覆盖分开核对，前者不代表后者的请求档。
        difficulty = r['monster_ai_difficulty']
        chosen = ids.get(difficulty, ids[len(ids)])
        assert int(x['AI难度']) == difficulty and int(x['回退末项']) == (difficulty not in ids)
        assert int(x['ai_id']) == chosen and (chosen in ai or not sid)
        assert x['AI状态'] == ('命中' if chosen in ai else '缺行')
        assert x['技能间隔'] == (str(ai[chosen]['skill_interval']) if chosen in ai else '')
        if sid in dungeon:
            dungeon_count += 1
            selected, intervals, fallback = (json.loads(x[k]) for k in dungeon_columns)
            assert len(selected) == len(intervals) == len(fallback) == len(json.loads(x['探索各档等级'])) == 3
            for d, value in enumerate(selected, 1):
                assert value == ids.get(d, ids[len(ids)]) and fallback[d-1] == int(d not in ids)
                assert intervals[d-1] == ai[value]['skill_interval']
        else:
            assert all(x[k] == '' for k in dungeon_columns)
        assert int(x['敌方']) == (role['monster_camps'] in (8,16))
        for name in ('hp','atk','base_damage','标准伤害','状态'):
            assert x[name] == facts[mid,lv][name]
        if sid:
            by_stage[sid].append(x)
        by_room[sid,rid].append(x)
    assert not expected_slots
    assert dungeon_count == 1492
    boss, = [x for x in by_room[30220,1021000] if x['monster_id'] == '60101']
    assert [boss[k] for k in ('AI难度','ai_id','回退末项','技能间隔')] == ['0','70006','1','2000']
    assert [json.loads(boss[k]) for k in dungeon_columns] == [[60006,70006,70006],[3000,2000,2000],[0,0,0]]

    def sums(record, batch, prefix):
        enemies = [x for x in batch if x['敌方']=='1']
        assert int(record[prefix+'出生位数']) == len(batch) and int(record[prefix+'敌方数']) == len(enemies)
        for field, target in [('hp','敌HP合计'),('标准伤害','敌标准伤害合计')]:
            value = record[prefix+target]
            if any(not x[field] for x in enemies):
                assert not value
            else:
                assert Decimal(value) == sum(Decimal(x[field]) for x in enemies)
    for row in room_rows:
        sums(row, by_room[int(row['stage_id'] or 0), int(row['room_id'])], '')
    for sid,row in s.items():
        if stage_rooms[sid]:
            sums(row, by_stage[sid], '并集')
    # 低段、增级跨段、整百 Boss、精英，以及不可解、同模板重复计数和支线。
    for key, hp, dmg in [((21881,14),'18540.6','132.8864'), ((21881,304),'1545970.4','22249.38444'),
                         ((62340,100),'72064','732.416'), ((40780,408),'3805814.4','70472.624')]:
        assert (facts[key]['hp'], facts[key]['标准伤害']) == (hp,dmg)
    assert not s[5002]['并集敌HP合计'] and s[5002]['并集未解敌数'] == '10'
    assert s[40308]['房间数']=='1' and s[40308]['并集敌方数']=='17'
    assert s[40213]['并集敌HP合计']=='1005525' and s[40213]['并集敌方数']=='12'
    assert s[40214]['图必经房敌HP']=='1608840' and s[40214]['并集敌HP合计']=='2312707.5'
    print('OK:', len(s), 'stages;', len(rooms), 'rooms;', len(doors), 'portal cells;', len(waves), 'waves;', len(slots), 'spawns;', len(facts), 'attribute pairs')
    print('stage-bound:', Counter(x['状态'] for x in slots if x['stage_id']))
    print('Dungeon AI:', dungeon_count, 'spawns checked at D1/D2/D3')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, required=True)
    parser.add_argument('--details', type=Path, help='另核对 00数据/明细 中的原行键及已导出列')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    check(args.json, args.out, args.details)
