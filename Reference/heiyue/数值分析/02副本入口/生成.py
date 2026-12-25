"""按入口原键、难度档和关卡槽展开四张 map 入口表，保留脱链项。"""

import argparse
import csv
import io
import json
import re
import runpy
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent.parent.parent / 'heiyue/src/imports/table'
MAIN, EXPLORE, ACTIVITY, PARTNER = 'map_copy_main', 'map_copy', 'map_activity_copy', 'map_copy_partner'
SYSTEM = {MAIN: 151, EXPLORE: 152, ACTIVITY: 250, PARTNER: 243}
DIFFICULTY = {1: '普通', 2: '困难', 3: '地狱'}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def load_tables(directory):
    parse = None if directory else runpy.run_path(str(HERE.parent / '00数据/提取.py'))['parse']
    tables = {}
    for name in (*SYSTEM, 'map_province', 'map_chapter', 'map_activity_chapter', 'map_stage',
                 'map_camp', 'text_name', 'entity_fight_value', 'other_task', 'other_openfunction',
                 'config_system_times', 'world_config', 'item_partner_story'):
        if directory:
            data = json.loads((directory / f'{name}.json').read_text(encoding='utf-8-sig'))
        else:
            data = parse(SOURCE / f'{name}.lua')[2]
        tables[name] = {int(key): row for key, row in data.items()}
        check(all(key == row['id'] for key, row in tables[name].items()), f'{name}: key/id mismatch')
    return tables


def source_fields(name, rows):
    # 只索引原行与显式字段，数值始终取统一提取器的归一化结果。相等不代表继承。
    lines = (SOURCE / f'{name}.lua').read_text(encoding='utf-8-sig').splitlines()
    start = lines.index(f'local {name} = {{') + 1
    end = lines.index('local __default_table = {')
    depth = 3 if lines[start].strip() == '__real_value = {' else 2
    field = re.compile(r'\t{' + str(depth) + r'}(\w+) = ')
    info = {}
    for i in range(start, end):
        if match := re.fullmatch(r'\t\[(\d+)\] = \{', lines[i]):
            key = int(match[1])
            info[key] = (i + 1, set())
        elif match := field.match(lines[i]):
            info[key][1].add(match[1])
    check(info.keys() == rows.keys(), f'{name}: source key mismatch')
    return info


def indexes(t):
    slots = {name: {} for name in SYSTEM}
    chapters, provinces = {}, {}
    for province, data in t['map_province'].items():
        for diff, ids in enumerate(data['stage_chapter_id'], 1):
            for chapter in filter(None, ids):
                check(chapter not in chapters, f'duplicate chapter: {chapter}')
                chapters[chapter] = (province, diff)
        for key in filter(None, data['copy_id']):
            check(key not in provinces, f'duplicate exploration: {key}')
            provinces[key] = province
    check(chapters.keys() == t['map_chapter'].keys(), 'province/chapter mismatch')
    for table, book, field in [(MAIN, 'map_chapter', 'main_copys'), (EXPLORE, 'map_chapter', 'copys'),
                               (ACTIVITY, 'map_activity_chapter', 'main_copys')]:
        for chapter, data in t[book].items():
            for pos, key in enumerate(data[field], 1):
                if not key:
                    continue
                check(key in t[table] and key not in slots[table], f'{book}[{chapter}].{field}: {key}')
                slots[table][key] = (chapter, pos)
    check(provinces.keys() == slots[EXPLORE].keys(), 'province/chapter exploration mismatch')
    check(not any('copy_id' in story for story in t['item_partner_story'].values()), 'recheck partner link')
    return slots, chapters, provinces


def unlock(table, row, t):
    # 伙伴没有可验证的前置入口，不套用主线的任务解释。
    if table not in (MAIN, EXPLORE):
        return {}
    types, values = row['unlock_type'], row['unlock_value']
    if table == EXPLORE:
        types, values = [types], [values]
    check(len(types) == len(values) == len(set(types)), f'unlock pairs: {table}[{row["id"]}]')
    pairs = dict(zip(types, values))
    check(pairs.keys() <= {1, 2, 4, 5}, 'unknown unlock type')
    task = t['other_task'][pairs[1]] if 1 in pairs else {}
    missing = [v for k, v in pairs.items() if k in (4, 5) and v not in t[MAIN]]
    return {'开放等级': pairs.get(2), '任务键': pairs.get(1), '任务开放等级': task.get('task_open_level'),
            '缺失前置副本': missing or None}


def generate(t):
    slots, chapters, provinces = indexes(t)
    src = {name: source_fields(name, t[name]) for name in (*SYSTEM, 'map_stage')}
    levels = {1: 1, 2: t['world_config'][315]['value'][0], 3: t['world_config'][316]['value'][0]}
    times = t['config_system_times'][1]
    check(times['system_id'] == SYSTEM[EXPLORE] and times['type'] == 1 and len(set(times['count'])) == 1,
          'recheck exploration times')
    for table, system in SYSTEM.items():
        book = 'map_activity_chapter' if table == ACTIVITY else 'map_chapter'
        for key, row in t[table].items():
            chapter, pos = slots[table].get(key, (None, None))
            ch = t[book].get(chapter, {})
            line, fields = src[table][key]
            common = dict(入口表=table, 原键=key, 入口名=t['text_name'].get(row['name_id'], {}).get('zhcn'),
                          name_id=row['name_id'], 章节键=chapter, 章内序号=pos,
                          章节名=t['text_name'].get(ch.get('name_id'), {}).get('zhcn'),
                          系统键=system, 系统开放等级=t['other_openfunction'][system]['open_lv'],
                          入口行=line, **unlock(table, row, t))
            for col in ('copy_type', 'unlock_type', 'unlock_value', 'open_prev_id', 'open_after_id', 'position',
                        'partner_id', 'max_enter', 'max_revive', 'item_revive', 'item_revive_cost', 'ticket_id',
                        'ticket_count', 'mop_up_consume_id', 'mop_up_consume_count', 'mop_up_time', 'unlock_mop_up_time',
                        'allstar_time', 'return_camp_num', 'new_recommend_level', 'node_type', 'node_id', 'star_task_id'):
                common[col] = row.get(col)
            if table == EXPLORE:
                stages, camps = row['contain_stage_camp']
                diffs = list(enumerate(row['difficult_level_improve'], 1))
                check(len(diffs) == 3 and len(row['recommend_fighting']) == 2, 'exploration slot mismatch')
                common.update(省键=provinces.get(key), 营地键=camps, 缺失营地=[v for v in camps if v not in t['map_camp']] or None,
                              系统基础挑战次数=times['count'][0])
                status = '省列表' if key in provinces else '省列表外'
            else:
                stages = [row['stage_id']]
                if table == MAIN:
                    province, diff = chapters.get(chapter, (None, None))
                    common.update(省键=province, 难度开放等级=levels.get(diff))
                    status = '章节外' if not chapter else ('章节内' if diff == 1 else '章节内·高档限制')
                elif table == ACTIVITY:
                    diff = None
                    common.update(unlock_day=ch.get('unlock_day'), 请求显示等级=t['world_config'][528]['value'][0])
                    status = '活动章内' if chapter else '活动章外'
                else:
                    diff, status = 1, '故事缺copy_id'
                diffs = [(diff, row['add_level'])]
            for diff, add in diffs:
                label = DIFFICULTY.get(diff, '动态' if table == ACTIVITY else '未归档')
                power_id, kind = row['recommend_fighting'], '界面取值' if table == MAIN else '仅按表换算'
                selection = '仅配置'
                if table == MAIN and chapter and diff == 1:
                    selection = '服务端line_copys'
                elif table == ACTIVITY and chapter:
                    selection = '活动期与服务端进度'
                if table == EXPLORE:
                    # 两个界面按钮分别取推荐槽 1、2，协议档却是 1、3。
                    power_id = {1: power_id[0], 3: power_id[1]}.get(diff)
                    kind = '无按钮' if diff == 2 else '界面取值'
                    if key in provinces and diff != 2:
                        selection = '服务端copy_open' if diff == 1 else '服务端passed_status≥1·含竞速'
                power = t['entity_fight_value'][power_id]['fight_value'] if power_id is not None else None
                for index, stage_id in enumerate(stages, 1):
                    stage = t['map_stage'].get(stage_id, {})
                    stage_line, stage_fields = src['map_stage'].get(stage_id, (None, set()))
                    inherited = [c for c in ('stage_id', 'contain_stage_camp', 'add_level', 'difficult_level_improve',
                                             'recommend_fighting', 'unlock_type', 'unlock_value', 'max_enter',
                                             'max_revive', 'item_revive', 'item_revive_cost', 'ticket_id', 'ticket_count',
                                             'mop_up_consume_id', 'mop_up_consume_count', 'mop_up_time', 'unlock_mop_up_time')
                                 if c in row and c not in fields]
                    if stage and 'cost_strength' not in stage_fields:
                        inherited.append('map_stage.cost_strength')
                    yield dict(common, 归属=status, 选关口径=selection, 难度档=diff, 难度=label, 关卡序号=index, stage_id=stage_id,
                               stage状态='已关联' if stage else '缺表键', room_id=stage.get('room_id'), add_level=add,
                               recommend_fighting=power_id, 推荐战力=power, 战力口径=kind,
                               cost_strength=stage.get('cost_strength'), stage_pass_time=stage.get('stage_pass_time'),
                               stage行=stage_line, 默认字段=';'.join(inherited))


COLUMNS = '''入口表 原键 归属 选关口径 省键 章节键 章节名 章内序号 入口名 name_id 难度档 难度 关卡序号 stage_id stage状态 room_id add_level
recommend_fighting 推荐战力 战力口径 new_recommend_level 系统键 系统开放等级 难度开放等级 请求显示等级 开放等级 任务键 任务开放等级
unlock_type unlock_value 缺失前置副本 unlock_day position open_prev_id open_after_id partner_id copy_type cost_strength
系统基础挑战次数 ticket_id ticket_count max_enter max_revive item_revive item_revive_cost mop_up_consume_id mop_up_consume_count
mop_up_time unlock_mop_up_time allstar_time return_camp_num stage_pass_time node_type node_id 营地键 缺失营地 star_task_id 入口行 stage行 默认字段'''.split()


def verify(t, rows):
    expected = Counter((name, key, None, 1, row['stage_id'], row['add_level'])
                       for name in (MAIN, ACTIVITY, PARTNER) for key, row in t[name].items())
    expected.update((EXPLORE, key, diff, i, stage, data['difficult_level_improve'][diff - 1])
                    for key, data in t[EXPLORE].items() for i, stage in enumerate(data['contain_stage_camp'][0], 1)
                    for diff in (1, 2, 3))
    check(expected == Counter((r['入口表'], r['原键'], r['难度档'] if r['入口表'] == EXPLORE else None,
                               r['关卡序号'], r['stage_id'], r['add_level']) for r in rows), 'coverage mismatch')
    indexed = {(r['入口表'], r['原键'], r['难度档'], r['关卡序号']): r for r in rows}
    check(len(indexed) == len(rows) == 949, 'entry count or duplicate')
    for tag, sample in [((MAIN, 101, 1, 1), (40101, 0, 2567, 5)), ((MAIN, 106, None, 1), (40106, 0, 5968, 5)),
                        ((MAIN, 10101, 2, 1), (50101, 290, 115576, 5)), ((MAIN, 20101, 3, 1), (60101, 440, 343876, 5)),
                        ((EXPLORE, 2, 1, 1), (30210, 0, 7669, 0)), ((EXPLORE, 2, 2, 1), (30210, 100, None, 0)),
                        ((EXPLORE, 2, 3, 2), (30220, 100, 48825, 0)), ((EXPLORE, 12, 3, 5), (31250, 100, 15451272, None)),
                        ((ACTIVITY, 2047, None, 1), (36047, 0, 115576, 0)), ((PARTNER, 101, 1, 1), (70001, 250, 2567, None))]:
        check(tuple(indexed[tag][k] for k in ('stage_id', 'add_level', '推荐战力', 'cost_strength')) == sample, str(tag))
    for name in SYSTEM:
        group = [r for r in rows if r['入口表'] == name]
        stages = {r['stage_id'] for r in group}
        print(name, 'keys', len(t[name]), 'rows', len(group), 'stages', len(stages),
              'missing', sorted(stages - t['map_stage'].keys()))
    check(sum(r['stage状态'] == '缺表键' for r in rows) == 25, 'missing stage count')
    check(sum(bool(r.get('缺失前置副本')) for r in rows) == 66, 'missing prerequisite count')
    selectable = [r for r in rows if r['选关口径'] != '仅配置']
    check(Counter(r['入口表'] for r in selectable) == {MAIN: 362, EXPLORE: 100, ACTIVITY: 45}, 'selection mismatch')
    check(all(r['stage状态'] == '已关联' and not r.get('缺失营地') for r in selectable), 'selection link mismatch')
    check(all(r['任务开放等级'] == r['开放等级'] for r in rows if r['unlock_type'] == [1, 2]), 'task level mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, help='00数据提取器的中间目录；缺省直接读原 Lua 表')
    parser.add_argument('--check', action='store_true', help='核对已交付 CSV，不改文件')
    args = parser.parse_args()
    tables = load_tables(args.json)
    rows = list(generate(tables))
    verify(tables, rows)
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: json.dumps(v, separators=(',', ':')) if isinstance(v, list) else v for k, v in row.items()})
    path = HERE / '入口.csv'
    content = buf.getvalue().encode('utf-8-sig')
    if args.check:
        check(content == path.read_bytes(), 'CSV differs from regenerated data')
    else:
        path.write_bytes(content)


if __name__ == '__main__':
    main()
