"""将三类 +0 预算拆为九个部位；只生成同目录九部位预算试算.csv。"""

import argparse
import csv
import io
import json
from fractions import Fraction
from itertools import zip_longest
from math import gcd
from pathlib import Path

import 装备换代试算 as gear


ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.parent / 'heiyue/数值分析/00数据/明细/item_equip_role_type1.csv'
GROUPS = (('武器',), ('衣服', '裤子', '手套', '鞋'), ('手环', '项链', '耳环', '戒指'))
FIELDS = (('物攻', '魔攻', '独立'), ('物防', '魔防'), ('生命',))
PARTIAL = ('武器', '衣服', '项链')
QUALITY = ('普通', '精良', '稀有')


def reference_weights():
    """只从指定切片取比例，位置是标签，不从物品编号推断。"""
    positions = {}
    with REFERENCE.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            if (row['level'], row['quality']) != ('50', '200'):
                continue
            pos = int(row['position'])
            types = json.loads(row['attribute_type'])
            values = json.loads(row['attribute_value'])
            if (pos in positions or len(types) != len(values) or len(set(types)) != len(types)
                    or any(type(v) is not int or v <= 0 for v in values)):
                raise ValueError(f'Invalid reference at position {pos}')
            positions[pos] = dict(zip(types, values))
    if set(positions) != set(range(1, 9)):
        raise ValueError('Incomplete reference positions')

    def ratio(group, key):
        values = [positions[pos][key] for pos in group]
        factor = gcd(*values)
        return tuple(v // factor for v in values)

    # 武器独立，不占参考位置。参考位 1 是手环，只参与首饰生命分摊。
    weights = ((1,), ratio((2, 3, 4, 5), 7), ratio((1, 6, 7, 8), 5))
    if weights != ((1,), (6, 4, 3, 3), (2, 4, 1, 1)):
        raise ValueError('Reference proportions changed')
    return weights


def split(total, weights):
    """奇数除数最高均数法。比值相同取排在前面的位置，增加预算只追加点数。"""
    points = [0] * len(weights)
    for _ in range(total):
        index = max(range(len(weights)), key=lambda i: Fraction(weights[i], 2 * points[i] + 1))
        points[index] += 1
    return points


def collect(table, bases, partial=False):
    """每类独立取档；空位不占点，也不改变已穿件的固定数值。"""
    bonus = dict.fromkeys(gear.STATS.values(), 0)
    for base, group in zip(bases, GROUPS):
        if base is None:
            continue
        for pos in group:
            if partial and pos not in PARTIAL:
                continue
            for field, count in table[base][pos].items():
                bonus[field] += count
    return bonus


def budgets():
    weights = reference_weights()
    if tuple(gear.QUALITY_LIMITS[q] for q in QUALITY) != (100, 105, 108) or len(gear.BANDS) != 11:
        raise ValueError('Unexpected budget assumptions')
    tables = {q: {} for q in QUALITY}
    rows = []
    for base in gear.BANDS:
        for quality in QUALITY:
            cap = gear.budget_cap(base, quality)
            slots = {pos: {} for group in GROUPS for pos in group}
            for positions, names, ratio in zip(GROUPS, FIELDS, weights):
                for name in names:
                    field = gear.STATS[name]
                    for pos, value in zip(positions, split(cap[field], ratio)):
                        slots[pos][field] = value
            table = tables[quality]
            table[base] = slots
            full = collect(table, (base,) * 3)
            partial = collect(table, (base,) * 3, partial=True)
            if full != cap:
                raise ValueError(f'Budget mismatch at {base}, {quality}')
            row = {'基础档': base, '品质': quality, '整类上限百分比': gear.QUALITY_LIMITS[quality]}
            for pos, stats in slots.items():
                for name, field in gear.STATS.items():
                    if field in stats:
                        row[pos + name] = stats[field]
            for label, bonus in [('九件全齐', full), ('仅武器衣服项链', partial)]:
                row.update({label + name: bonus[field] for name, field in gear.STATS.items()})
            rows.append(row)
    # 按档内品质再跨到下一档普通，连上档稀有→下档普通也检查。
    for before, after in zip(rows, rows[1:]):
        for name in before:
            if name not in ('基础档', '品质', '整类上限百分比') and before[name] > after[name]:
                raise ValueError(f'Decreasing {name} at {after["基础档"]}, {after["品质"]}')
    return rows, tables['普通']


def evaluate(key, hero, monster, bonus):
    level, profile, rank = key
    equipped = {field: value + bonus.get(field, 0) for field, value in hero.items()}
    fight = gear.sample(level, profile, equipped, rank, monster)
    result = {name: fight[name] for name in (*gear.RESULTS, '怪物生命')}
    for name, field in gear.STATS.items():
        result['装备加' + name] = bonus[field]
        result['实装' + name] = equipped[field]
    for channel, defense in [('物理', 'physicalDefense'), ('魔法', 'magicalDefense')]:
        result[channel + '等效耐久'] = equipped['hp'] * (1 + equipped[defense] / gear.DEFENSE_SCALE)
    return result


def compare(table):
    """逐行对照旧试算与落盘结果；混档按各类原有档位展开，不把齐装当成发放。"""
    samples = gear.read_samples()
    first = {}
    count = 0
    with (ROOT / '装备换代试算.csv').open(encoding='utf-8-sig', newline='') as stream:
        for original, saved in zip_longest(gear.generate(), csv.DictReader(stream)):
            if original is None or saved is None:
                raise ValueError('Unexpected baseline length')
            key = original['等级'], original['职业曲线'], original['怪物档位']
            scenario = original['方案']
            bases = tuple(original[name + '基础等级'] for name in gear.SLOTS)
            hero, monster = samples[key]
            full = evaluate(key, hero, monster, collect(table, bases))
            if any(original[name] != value for name, value in full.items()):
                raise ValueError(f'Full panel mismatch: {key}, {scenario}')
            if saved != {k: '' if v is None else str(gear.display(v)) for k, v in original.items()}:
                raise ValueError(f'Baseline CSV mismatch: {key}, {scenario}')
            count += 1
            if scenario not in (gear.TASK_PLAN, '当档+0'):
                continue
            part = evaluate(key, hero, monster, collect(table, bases, partial=True))
            level, profile, rank = key
            if any(part[name] != full[name] for name in gear.RESULTS[:4]):
                raise ValueError(f'Unexpected outgoing damage change: {key}, {scenario}')
            if rank != '首领':
                continue
            job = gear.JOBS[profile][0]
            if scenario == gear.TASK_PLAN:
                for name in ('实装物防', '实装生命', '怪物物理单击', '怪物魔法单击', '物理不倒次数', '魔法不倒次数'):
                    if part[name] != full[name]:
                        first.setdefault((job, name), (level, full[name], part[name]))
            if level == 50:
                names = ('实装生命', '实装物防', '实装魔防', '玩家主通道单击', '主通道击杀次数含致死击',
                         '怪物物理单击', '怪物魔法单击', '物理不倒次数', '魔法不倒次数')
                print(scenario, bases, job, 'full -> partial:',
                      ' -> '.join('/'.join(str(gear.display(r[n])) for n in names) for r in (full, part)))
    if count != 2640:
        raise ValueError('Incomplete baseline comparison')
    for (job, name), (level, full, part) in first.items():
        print('First boss change:', job, name, level, full, '->', part)
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare without writing')
    args = parser.parse_args()
    rows, table = budgets()
    count = compare(table)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content = stream.getvalue().encode('utf-8')
    output = Path(__file__).with_suffix('.csv')
    if args.check:
        if output.read_bytes() != content:
            raise ValueError('Nine-slot budget CSV differs')
    else:
        output.write_bytes(content)
    print('OK:', len(rows), 'budgets,', count, 'baseline comparisons')


if __name__ == '__main__':
    main()
