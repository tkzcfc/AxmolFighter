"""比较九部位三套 +0 品质上限；只生成同目录装备品质换代试算.csv。"""

import argparse
import csv
import io
from collections import Counter
from pathlib import Path

import 九部位预算试算 as nine
import 装备换代试算 as gear


PLANS = {'A': (100, 105, 108), 'B': (100, 106, 112), 'C': (100, 108, 115)}
NORMAL, FINE, RARE = nine.QUALITY
SLOTS = {slot: fields for group, fields in zip(nine.GROUPS, nine.FIELDS) for slot in group}
OUTCOMES = ('新优', '相同', '老优', '混合')
PAIRS = ((NORMAL, FINE), (FINE, RARE), (NORMAL, RARE))


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def allocate(base, percent, weights):
    """逐属性先取整类上限，按原固定顺序拆点，不对单件乘品质比例。"""
    normal = gear.equipment_bonus(base, base, base)
    cap = {field: value * percent // 100 for field, value in normal.items()}
    slots = {slot: {} for slot in SLOTS}
    for group, names, ratio in zip(nine.GROUPS, nine.FIELDS, weights):
        for name in names:
            field = gear.STATS[name]
            for slot, points in zip(group, nine.split(cap[field], ratio)):
                slots[slot][field] = points
    if nine.collect({base: slots}, (base,) * 3) != cap:
        raise ValueError(f'Budget not conserved at {base}, {percent}%')
    return slots


def check_original(table):
    """由 A 的计算结果还原旧表全部列，包括九件与仅穿三件的合计。"""
    rows = []
    for base in gear.BANDS:
        for quality, percent in zip(nine.QUALITY, PLANS['A']):
            slots = table[base, quality]
            row = {'基础档': base, '品质': quality, '整类上限百分比': percent}
            for slot, fields in SLOTS.items():
                for name in fields:
                    row[slot + name] = slots[slot][gear.STATS[name]]
            for prefix, partial in [('九件全齐', False), ('仅武器衣服项链', True)]:
                bonus = nine.collect({base: slots}, (base,) * 3, partial=partial)
                row.update({prefix + name: bonus[field] for name, field in gear.STATS.items()})
            rows.append(row)
    if len(rows) != 33 or csv_bytes(rows) != Path(nine.__file__).with_suffix('.csv').read_bytes():
        raise ValueError('Plan A differs from the original nine-slot CSV')


def relation(old, new):
    """只比较同槽同维属性，不给混合向量指定折算权重。"""
    if old.keys() != new.keys() or not old:
        raise ValueError('Incompatible slot vectors')
    better = any(new[k] > old[k] for k in old)
    worse = any(new[k] < old[k] for k in old)
    if better and worse:
        return '混合'
    if better:
        return '新优'
    return '老优' if worse else '相同'


def replacement(old, later, table, slot, quality):
    """穷举所有后档；不把首个新优后的结果外推，也不补造下一档。"""
    groups = {result: [] for result in OUTCOMES}
    outcomes = []
    for base in later:
        result = relation(old, table[base, NORMAL][slot])
        outcomes.append(result)
        groups[result].append(base)
    first = groups['新优'][0] if groups['新优'] else None
    row = {quality + '对下档普通': outcomes[0] if outcomes else '无后档',
           quality + '首次被替代档': first,
           quality + '首次替代档距': later.index(first) + 1 if first is not None else None,
           quality + '右删失': '是' if first is None else '否'}
    for result, bases in groups.items():
        row[quality + result + '档列表'] = '/'.join(map(str, bases))
    return row


def generate():
    if gear.BANDS != (1, *range(10, 101, 10)) or len(SLOTS) != 9:
        raise ValueError('Unexpected sample bands or slots')
    weights = nine.reference_weights()
    for plan, rates in PLANS.items():
        table = {(base, quality): allocate(base, percent, weights)
                 for base in gear.BANDS for quality, percent in zip(nine.QUALITY, rates)}
        if plan == 'A':
            check_original(table)
        for index, base in enumerate(gear.BANDS):
            later = gear.BANDS[index + 1:]
            for slot, names in SLOTS.items():
                row = {'方案': plan, '基础档': base, '部位': slot, '属性顺序': '/'.join(names)}
                vectors = {q: table[base, q][slot] for q in nine.QUALITY}
                for quality, percent in zip(nine.QUALITY, rates):
                    row[quality + '整类上限百分比'] = percent
                    row[quality + '点数'] = '/'.join(str(vectors[quality][gear.STATS[n]]) for n in names)
                for low, high in PAIRS:
                    verdict = relation(vectors[low], vectors[high])
                    if verdict not in ('新优', '相同'):
                        raise ValueError(f'Quality regression: {plan}, {base}, {slot}, {low}, {high}')
                    row[low + '到' + high] = verdict
                row['三品质全同'] = '是' if vectors[NORMAL] == vectors[FINE] == vectors[RARE] else '否'
                row['下档'] = later[0] if later else None
                for quality in (FINE, RARE):
                    row.update(replacement(vectors[quality], later, table, slot, quality))
                yield row


def summarize(rows):
    for plan in PLANS:
        part = [r for r in rows if r['方案'] == plan]
        for column in [a + '到' + b for a, b in PAIRS] + ['三品质全同']:
            ties = Counter(r['部位'] for r in part if r[column] in ('相同', '是'))
            print(plan, column, sum(ties.values()), dict(ties))
        for q in (FINE, RARE):
            next_counts = Counter(r[q + '对下档普通'] for r in part)
            distances = Counter(r[q + '首次替代档距'] for r in part)
            totals = {result: sum(len(r[q + result + '档列表'].split('/')) for r in part
                                  if r[q + result + '档列表']) for result in OUTCOMES}
            if sum(totals.values()) != 495 or next_counts['无后档'] != 9:
                raise ValueError(f'Incomplete comparisons: {plan}, {q}')
            print(plan, q, 'next:', dict(next_counts), 'steps:', dict(distances), 'all:', totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare without writing')
    args = parser.parse_args()
    rows = list(generate())
    keys = {(r['方案'], r['基础档'], r['部位']) for r in rows}
    if len(rows) != 297 or len(keys) != len(rows):
        raise ValueError('Missing or duplicate comparison rows')
    summarize(rows)
    content = csv_bytes(rows)
    path = Path(__file__).with_suffix('.csv')
    if args.check:
        if path.read_bytes() != content:
            raise ValueError('Quality comparison CSV differs')
    else:
        path.write_bytes(content)
    print('OK: 297 slot comparisons, 33 original rows matched byte for byte')


if __name__ == '__main__':
    main()
