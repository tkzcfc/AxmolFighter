"""比较 B 案固定点数的分摊精度；仅生成同目录九槽分摊精度试算.csv。"""

import argparse
import csv
from collections import Counter
from fractions import Fraction
from pathlib import Path

import 九部位预算试算 as nine
import 装备品质换代试算 as quality
import 装备换代试算 as gear


NORMAL, FINE, RARE = nine.QUALITY
RATES = dict(zip(nine.QUALITY, (100, 106, 112)))
ORIGINAL, TENTHS, COVER = '原整点', '增量十分点', '整点覆盖'
PLANS = (ORIGINAL, TENTHS, COVER)
SCALE = 10  # 只在内存中用十分点整数，输出统一用点。


def read_original(weights):
    """只取 B 的 99 行，同时按原整类分摊复核每个数。"""
    source = {}
    with Path(quality.__file__).with_suffix('.csv').open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            if row['方案'] != 'B':
                continue
            base, slot = int(row['基础档']), row['部位']
            fields = quality.SLOTS[slot]
            if (base not in gear.BANDS or (base, slot) in source
                    or row['属性顺序'] != '/'.join(fields)):
                raise ValueError(f'Invalid B row at {base}, {slot}')
            vectors = {}
            for q, rate in RATES.items():
                points = row[q + '点数'].split('/')
                if int(row[q + '整类上限百分比']) != rate or len(points) != len(fields):
                    raise ValueError(f'Invalid B vector at {base}, {slot}, {q}')
                vectors[q] = dict(zip(fields, (int(p) * SCALE for p in points)))
            source[base, slot] = vectors
    if len(source) != 99 or gear.BANDS != (1, *range(10, 101, 10)):
        raise ValueError('Unexpected B coverage')
    for base in gear.BANDS:
        for q, rate in RATES.items():
            expected = quality.allocate(base, rate, weights)
            for slot, names in quality.SLOTS.items():
                if source[base, slot][q] != {n: SCALE * expected[slot][gear.STATS[n]] for n in names}:
                    raise ValueError(f'B reference mismatch at {base}, {slot}, {q}')
    return source


def cover(normal, previous, amount, weights):
    """每一步先铺开，再优先照顾从普通起仍未增加的槽；其余按整件当前点数续分。"""
    result = previous.copy()
    for _ in range(amount):
        index = max(range(len(weights)), key=lambda i: (
            result[i] == previous[i], result[i] == normal[i],
            Fraction(weights[i], 2 * (result[i] // SCALE) + 1)))
        result[index] += SCALE
    return result


def distribute(plan, base, source, weights):
    """武器照抄 B。增量十分点只拆当前品质相对普通的总差，绝不叠加前一档品质的余数。"""
    slots = {slot: {q: vector.copy() for q, vector in source[base, slot].items()}
             for slot in quality.SLOTS}
    normal_budget = gear.equipment_bonus(base, base, base)
    for group, names, ratio in zip(nine.GROUPS, nine.FIELDS, weights):
        for name in names:
            budget = normal_budget[gear.STATS[name]]
            normal = [slots[s][NORMAL][name] for s in group]
            previous = normal
            for q, rate in RATES.items():
                cap = budget * rate // 100
                if q != NORMAL and len(group) > 1:
                    if plan == TENTHS:
                        delta = nine.split((cap - budget) * SCALE, ratio)
                        for s, n, extra in zip(group, normal, delta):
                            slots[s][q][name] = n + extra
                    elif plan == COVER:
                        amount = cap - sum(previous) // SCALE
                        for s, value in zip(group, cover(normal, previous, amount, ratio)):
                            slots[s][q][name] = value
                current = [slots[s][q][name] for s in group]
                if sum(current) != cap * SCALE or any(x < y for x, y in zip(current, previous)):
                    raise ValueError(f'Budget or monotonicity failure: {plan}, {base}, {q}, {name}')
                if plan == COVER:
                    for start in (normal, previous):
                        changed = sum(x > y for x, y in zip(current, start))
                        if changed != min(len(group), cap - sum(start) // SCALE):
                            raise ValueError(f'Incomplete integer coverage: {base}, {q}, {name}')
                previous = current
    return slots


def points(value):
    return str(value // SCALE) if value % SCALE == 0 else f'{value // SCALE}.{value % SCALE}'


def generate():
    weights = nine.reference_weights()
    source = read_original(weights)
    for plan in PLANS:
        previous_band = None
        for index, base in enumerate(gear.BANDS):
            following = gear.BANDS[index + 1] if index + 1 < len(gear.BANDS) else None
            slots = distribute(plan, base, source, weights)
            for slot, names in quality.SLOTS.items():
                vectors = slots[slot]
                original = source[base, slot]
                if vectors[NORMAL] != original[NORMAL] or (slot == '武器' and vectors != original):
                    raise ValueError(f'Changed baseline: {plan}, {base}, {slot}')
                if previous_band is not None:
                    for q in RATES:
                        if quality.relation(previous_band[slot][q], vectors[q]) in ('老优', '混合'):
                            raise ValueError(f'Same-quality regression: {plan}, {base}, {slot}, {q}')
                row = {'分摊方案': plan, '基础档': base, '部位': slot, '属性顺序': '/'.join(names)}
                for q in RATES:
                    row[q + '点数'] = '/'.join(points(vectors[q][n]) for n in names)
                for low, high in quality.PAIRS:
                    row[low + '到' + high] = quality.relation(vectors[low], vectors[high])
                row['不同向量数'] = len({tuple(v[n] for n in names) for v in vectors.values()})
                row['逐件截整后不同向量数'] = len({tuple(v[n] // SCALE for n in names)
                                                       for v in vectors.values()})
                row['下一普通档'] = following
                for q in (FINE, RARE):
                    row[q + '对下一普通'] = (quality.relation(vectors[q], source[following, slot][NORMAL])
                                               if following else '无后档')
                yield row
            previous_band = slots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare without writing')
    args = parser.parse_args()
    rows = list(generate())
    if len(rows) != 297 or len({(r['分摊方案'], r['基础档'], r['部位']) for r in rows}) != 297:
        raise ValueError('Incomplete slot comparison')
    for plan in PLANS:
        part = [r for r in rows if r['分摊方案'] == plan]
        for field in ('不同向量数', '逐件截整后不同向量数', '精良对下一普通', '稀有对下一普通'):
            print(plan, field, dict(Counter(r[field] for r in part)))
        for low, high in quality.PAIRS:
            ties = Counter(r['部位'] for r in part if r[low + '到' + high] == '相同')
            print(plan, low, high, sum(ties.values()), dict(ties))
    content = quality.csv_bytes(rows)
    path = Path(__file__).with_suffix('.csv')
    if args.check:
        if path.read_bytes() != content:
            raise ValueError('Slot precision CSV differs')
    else:
        path.write_bytes(content)
    print('OK: 99 B reference rows, 297 slot comparisons')


if __name__ == '__main__':
    main()
