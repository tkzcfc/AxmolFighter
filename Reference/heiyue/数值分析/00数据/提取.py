"""只解析生成表的数据声明；不调用 Lua、eval 或游戏运行时。"""

import argparse
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent.parent.parent / 'heiyue/src/imports/table'

# 校验生成器尾块。规则改变时中止，不把任意脚本当作数据跳过。
PLAIN = '''do
local base = {__index = __default_table, __newindex = function() error("Attempt to modify read-only table") end}
for k, v in pairs(TABLE) do
setmetatable(v, base)
end
base.__metatable = __default_table
end
return TABLE'''
WRAPPED = '''do
for k, v in pairs(TABLE) do
HACKER_SET_MT(v)
for key, value in pairs(__default_table) do
if not v.isHack and v[key] == nil then
v[key] = __default_table[key]
HACKER_SET_MT(v[key])
end
end
end
setmetatable(TABLE, HACKER_MT)
end
return TABLE'''
MODES = {PLAIN: '元表继承', WRAPPED: '包装补缺', 'return TABLE': '无默认'}
NUMBER = re.compile(r'-?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?')
QUOTED = re.compile(r"'(?:[^'\\]|\\n)*'")
REFERENCE = re.compile(r'__rt(?:\d+|\[\d+\])')
FIELD = re.compile(r'[a-zA-Z_][a-zA-Z_0-9]*')
INDEX = re.compile(r'\[(-?\d+)\]')
ALLOC = re.compile(r'createtable and createtable\(\d+, 0\) or \{\}')
TIME = re.compile(r'(?:\d{4}-\d{2}-\d{2} )?\d{2}:\d{2}(?::\d{2})?')
NUMBER_PAIR = re.compile(r'\d+(?:\*\d*|[`~]\d+)')
ROW_LINE = re.compile(r'^\t(?:\[(-?\d+)\]|(\w+)) = ', re.M)


def atom(token, env):
    if token.startswith('HACKER_DATA_INIT(') and token.endswith(')'):
        token = token.removeprefix('HACKER_DATA_INIT(')[:-1]
    if NUMBER.fullmatch(token):
        value = float(token) if any(c in token for c in '.eE') else int(token)
        if not math.isfinite(value):
            raise ValueError('non-finite number')
        return value
    if QUOTED.fullmatch(token):
        return token[1:-1].replace('\\n', '\n')
    if REFERENCE.fullmatch(token):
        return env[token]
    if token in ('false', 'true'):
        return token == 'true'
    if token == '{}' or ALLOC.fullmatch(token):
        return {}
    raise ValueError('unsupported literal')


def parse(path):
    name = path.stem
    text = path.read_text(encoding='utf-8-sig')
    body, sep, tail = text.partition('\ndo\n')
    if not sep:
        body, sep, tail = text.partition('\nreturn ')
    suffix = ' '.join((sep + tail).split())
    mode = next((v for k, v in MODES.items() if suffix == ' '.join(k.replace('TABLE', name).split())), None)
    if not mode:
        raise ValueError(f'{name}: unknown table initializer')
    env = {}
    stack = [env]
    for line_no, line in enumerate(body.splitlines(), 1):
        line = line.strip().removesuffix(',')
        if not line:
            continue
        try:
            if line == '}':
                stack.pop()
                continue
            key, token = line.split(' = ', 1)
            if len(stack) == 1:
                key = key.removeprefix('local ')
                if key not in (name, '__rt', '__default_table') and not REFERENCE.fullmatch(key):
                    raise ValueError('unsupported declaration')
            elif match := INDEX.fullmatch(key):
                key = int(match[1])
            elif not FIELD.fullmatch(key):
                raise ValueError('unsupported field name')
            if key in stack[-1]:
                raise ValueError(f'duplicate key {key}')
            if token == '{':
                child = {}
                stack[-1][key] = child
                stack.append(child)
            else:
                stack[-1][key] = atom(token, env)
        except (KeyError, ValueError, IndexError) as exc:
            raise ValueError(f'{name}:{line_no}: {exc}') from exc
    if len(stack) != 1 or ('__default_table' in env) != (mode != '无默认'):
        raise ValueError(f'{name}: incomplete declarations')
    def unwrap(d):
        if '__real_value' in d:
            if len(d) != 1:
                raise ValueError(f'{name}: mixed wrapper')
            return d['__real_value']
        return d

    def normalize(value):
        if not isinstance(value, dict):
            return value
        value = unwrap(value)
        if all(i in value for i in range(1, len(value) + 1)):
            return [normalize(value[i]) for i in range(1, len(value) + 1)]
        return {str(k): normalize(v) for k, v in value.items()}

    defaults = {k: normalize(v) for k, v in env.get('__default_table', {}).items()}
    rows = {}
    filled = 0
    for key, raw in unwrap(env[name]).items():
        fields = unwrap(raw)
        if 'isHack' in fields or not all(isinstance(k, str) for k in fields):
            raise ValueError(f'{name}:{key}: unexpected row shape')
        row = defaults.copy()
        row.update((k, normalize(v)) for k, v in fields.items())
        filled += len(row) - len(fields)
        rows[str(key)] = row
    # 另一条独立路径仅按生成器的行首缩进取键，不依赖栈、引用与默认值。
    block = body.split('local ' + name + ' = {', 1)[1].split('\nlocal __default_table')[0]
    if [a or b for a, b in ROW_LINE.findall(block)] != list(rows):
        raise ValueError(f'{name}: row count or key mismatch')
    schema = defaults if mode != '无默认' else next(iter(rows.values()))
    if any(schema.keys() != row.keys() for row in rows.values()):
        raise ValueError(f'{name}: inconsistent field set')
    return mode, list(schema), rows, filled


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def private_export(name, rows, directory):
    # 临时跨表分析也不需要登录、问卷地址或世界杂项中的非时间字符串。
    if name == 'server_enterkey':
        rows = {k: {'id': r['id']} for k, r in rows.items()}
    elif name == 'other_questionnaire':
        rows = {k: {col: v for col, v in r.items() if col != 'Webpage'} for k, r in rows.items()}
    elif name == 'world_config':
        rows = {k: dict(r, value=filter_text(r['value'])) for k, r in rows.items()}
    dest = directory / (name + '.json')
    pending = dest.with_suffix('.part')
    pending.write_text(compact(rows) + '\n', encoding='utf-8')
    pending.replace(dest)


def filter_text(v, allow_pairs=False):
    if isinstance(v, list):
        return [filter_text(x, allow_pairs) for x in v]
    if isinstance(v, dict):
        return {k: filter_text(x, allow_pairs) for k, x in v.items()}
    if isinstance(v, str) and not TIME.fullmatch(v) and not (allow_pairs and NUMBER_PAIR.fullmatch(v)):
        return None
    return v


# 非数值用途的表仍进索引，不导出其行键、正文和资源值。
INDEX_ONLY = {
    '文本与表现': ('text_', 'name_', 'res_', 'sound_', 'tutor_', 'other_story',
               'other_sound_talk', 'other_chat_', 'item_profile_role', 'item_fashion_phantom',
               'config_banner', 'config_color', 'config_quality', 'config_head', 'map_data'),
    '界面与导航': ('other_maincitybutton', 'other_system_menu', 'other_system_new_menu',
                'other_commonfunction', 'push_system_massage', 'config_activity_find'),
    '非玩法数据': ('other_data_collect', 'other_across_server_group'),
    '敏感配置': ('server_enterkey',),
}
GROUPS = {
    '战斗动作与技能': ('action_', 'skill_', 'buff_', 'specialability_', 'other_boss_skills'),
    '实体与属性': ('entity_', 'attribute_change', 'detection_third_party'),
    '公会': ('union_',),
    '地图与关卡': ('map_', 'other_Infinite', 'other_limit', 'other_constellation', 'other_trial',
               'other_bossrush', 'other_worldboss', 'other_enemyattack', 'other_expedition',
               'other_nest', 'other_dimension', 'other_tower', 'other_money_tower', 'other_gemstone_tower',
               'other_resource_stage', 'other_rapidlychallenge'),
    '竞技与匹配': ('pvp_', 'config_pvp_', 'other_pvp_', 'other_arena', 'other_across_server_arena',
               'other_topleague'),
    '抽取与掉落': ('lottery_', 'config_lottery', 'other_drop', 'item_gashapon', 'other_gashapon'),
    '装备与装扮': ('item_equip', 'item_gem', 'item_crest', 'item_enchant', 'item_fashion', 'item_make',
               'item_forge', 'item_refined', 'item_suit', 'item_title', 'other_fashion', 'other_ranktitle'),
    '神器与技能养成': ('item_artifact', 'other_artifact', 'item_superskill', 'other_superskill', 'other_transfer'),
    '伙伴与宠物': ('item_partner', 'other_partner', 'item_spirit', 'item_sprite', 'other_spirit'),
    '物品与材料': ('item_', 'other_formula_config'),
    '商店与交易': ('other_shop', 'other_bourse', 'other_auction', 'other_buy_popup', 'other_exchange',
               'config_auto_bourse', 'config_common_dialog'),
    '付费与返利': ('bt_', 'recharge_', 'other_vip', 'other_backflow_recharge', 'other_battlepass'),
    '成长与系统': ('world_', 'other_exp', 'other_powers', 'other_openfunction', 'other_get_stronger',
               'other_level', 'other_awake_road', 'config_system_times', 'config_team', 'other_resource_retrieval'),
}

# 不因字符串与数值混用而丢掉整列的战斗数据或改变数组下标。
MIXED = {
    'action_attack': {'action', 'effect_ids'},
    'action_attack_effect': {'action', 'aciton_scale_time'},
    'action_attack_effect2': {'control', 'sound_id2'},
    'item_gift': {'item_id', 'preview_item_id', 'preview_item_num'},
    'other_superskill_studybuff': {'buff_id'},
}
RULES = {'buff_rule': 'class_name', 'item_base': 'table_name', 'config_agility_task': 'param_type'}
MASK = {('world_config', 'value'), ('config_operating_activity', 'system_defined')}
KEY_FIELDS = {
    'config_activity_find': 'system_id', 'detection_third_party': 'level',
    'item_artifact_star': 'ID', 'item_update_material': 'material_id', 'other_exp': 'level',
    'other_superskill_star': 'ID', 'skill_change_system': 'skill_id', 'sound_sendmessage': 'sendmessage_id',
    'sound_spine': 'spine_id', 'sound_spine_bgm': 'spine_id', 'union_salary': 'union_lv',
}


def leaves(value):
    if isinstance(value, (dict, list)):
        for part in value.values() if isinstance(value, dict) else value:
            yield from leaves(part)
    else:
        yield value


def export_fields(name, fields, rows):
    strings = defaultdict(set)
    for row in rows.values():
        for k, v in row.items():
            for x in leaves(v):
                if isinstance(x, str) and not TIME.fullmatch(x):
                    strings[k].add(x)
    keep = []
    for col in fields:
        if col not in strings or (name, col) in MASK:
            keep.append(col)
        elif col == RULES.get(name):
            if not all(re.fullmatch(r' ?[A-Za-z_][A-Za-z_0-9]*(?:\(-\d+\))?', s) for s in strings[col]):
                raise ValueError(f'{name}.{col}: unexpected rule name')
            keep.append(col)
        elif col in MIXED.get(name, set()):
            if not strings[col] <= {'stand', 'stand1', 'siwang', '`-20', '1,7', ' ', 'e', ''}:
                raise ValueError(f'{name}.{col}: unexpected mixed value')
            keep.append(col)
    return keep


def overview(rows, columns, key_field):
    # 数值是原字段的观测范围，不混算 ID 和计数，也不将数组元素解释成标量。
    samples = []
    for col in columns:
        if col == key_field or re.search(r'id$|name|desc|icon|text|image|spine|sound|show|tips', col, re.I):
            continue
        values = [row[col] for row in rows.values()]
        if all(isinstance(v, (int, float)) for v in values):
            unit = ''
        elif all(isinstance(v, list) for v in values):
            unit = '长度'
            values = [len(v) for v in values]
        else:
            continue
        low, high = min(values), max(values)
        spread = str(low) if low == high else f'{low}～{high}'
        samples.append((low == high, bool(unit), f'{col}{unit}={spread}'))
    samples.sort(key=lambda x: x[:2])
    return '；'.join(s for _, _, s in samples[:3]) or '关联字段：' + '、'.join(columns[:4])


def details(path, name, rows, columns):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['原行键', *columns])
        for key, row in rows.items():
            record = [key]
            for col in columns:
                v = row[col]
                if (name, col) in MASK:
                    v = filter_text(v, allow_pairs=(name == 'config_operating_activity'))
                record.append(compact(v) if isinstance(v, (list, dict)) else v)
            writer.writerow(record)


def entry(path, out, directory):
    name = path.stem
    mode, fields, rows, filled = parse(path)
    if directory:
        private_export(name, rows, directory)
    key_field = KEY_FIELDS.get(name, 'id') if rows else ''
    if name == 'sound_ui':
        key_field = ''
    if key_field and any(str(r[key_field]) != k for k, r in rows.items()):
        raise ValueError(f'{name}: invalid key field {key_field}')
    key_type = ''
    if rows:
        if name == 'sound_ui':
            key_type = '字符串'
        else:
            keys = [int(k) for k in rows]
            key_type = f'{min(keys)}～{max(keys)}'
    excluded = next((g for g, prefixes in INDEX_ONLY.items() if name.startswith(prefixes)), None)
    group = excluded or next((g for g, prefixes in GROUPS.items() if name.startswith(prefixes)), '活动、任务与奖励')
    columns = []
    if not rows:
        status, summary = '空表', '源文件没有数据行'
    elif excluded:
        status, summary = '仅索引', excluded + '，不导出明细'
    else:
        status = '明细'
        columns = export_fields(name, fields, rows)
        summary = overview(rows, columns, key_field)
        details(out / (name + '.csv'), name, rows, columns)
    omitted = [k for k in fields if k not in columns] if columns else []
    masked = [k for k in columns if (name, k) in MASK]
    record = [name, group, status, len(rows), key_type, key_field, mode, filled, len(fields),
              len(columns), summary, '|'.join(fields), '|'.join(omitted), '|'.join(masked)]
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, help='本地临时分析目录，不入库')
    parser.add_argument('--out', type=Path, default=HERE, help='输出 CSV 的目录，默认脚本所在目录')
    args = parser.parse_args()
    if any(p and p.resolve().is_relative_to(SOURCE.parents[2].resolve()) for p in (args.json, args.out)):
        parser.error('Output inside reference source is not allowed')
    files = sorted(SOURCE.glob('*.lua'))
    if len(files) != 420:
        raise ValueError(f'Expected 420 tables, got {len(files)}')
    if args.json:
        args.json.mkdir(parents=True, exist_ok=True)
    out = args.out / '明细'
    out.mkdir(parents=True, exist_ok=True)
    records = [entry(path, out, args.json) for path in files]
    with (args.out / '表索引.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['表名', '分类', '收录', '行数', '行键范围或类型', '对应字段', '补值方式', '补值数',
                         '字段数', '导出字段数', '摘要', '原字段', '明细排除字段', '脱敏字段'])
        writer.writerows(records)
    for status in ('明细', '仅索引', '空表'):
        counts = [record[3] for record in records if record[2] == status]
        print(f'{status}: {len(counts)} tables, {sum(counts)} rows')


if __name__ == '__main__':
    main()
