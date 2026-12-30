"""Generate or check the offline equipment resale comparison; standard library only."""

import argparse
import csv
import io
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BANDS = (1, *range(10, 101, 10))
CHALLENGES = (1, 10, 50, 100)
QUALITIES = ('普通', '精良', '稀有')
QUALITY_SHARES = (F(4, 5), F(17, 100), F(3, 100))
PRICES = {'低价': (5, 7, 10), '中价': (8, 11, 16), '上沿': (12, 17, 25)}
DRAWS = 3
GENERATE_PERCENTS = (25, 30)
PARTY_SIZES = (1, 4)
SALE_PERCENTS = (100, 50, 25)
FIELDS = (
    '记录', '价案', '装备基础档', '品质', '分钟价比例%', '每件回收金币', '同档强化至+3金币',
    '挑战等级', '本档', '前档', '单抽生成%', '人数', '实取后成交%', '经济档', '定价标准秒',
    '固定金币每胜每人', '本档每件期望价', '前档每件期望价', '混档每件期望价',
    '全队每胜期望生成件', '个人每胜期望实售件', '个人每胜期望回收金币', '回收占固定%',
    '低档挑战与经济档', '高档挑战与经济档', '低档周转秒', '高档周转秒', '低档固定金币每小时', '高档固定金币每小时',
    '低档回收金币每小时', '高档回收金币每小时', '低档合计金币每小时', '高档合计金币每小时',
    '低档固定反超', '低档回收反超', '低档合计反超',
)


def minute_gold(level):
    return 100 + F(900 * (level - 1), 109)


def round_gold(value):
    assert value >= 0
    return int(value + F(1, 2))


def read_gold():
    gold = {}
    with (ROOT / '金币与基础强化试算.csv').open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            level = int(row['level'])
            if level in gold or not 1 <= level <= 110:
                raise ValueError(f'Invalid economy level: {level}')
            rate = minute_gold(level)
            for seconds in (60, 90, 120, 180, 210):
                if int(row[f'gold{seconds}s']) != round_gold(rate * F(seconds, 60)):
                    raise ValueError(f'Fixed gold mismatch: {level}, {seconds}s')
            cost = int(row['costToPlus3'])
            first, second, third = (int(row[f'costPlus{step}']) for step in (1, 2, 3))
            if (cost, first, second, third) != (
                round_gold(rate), round_gold(F(cost, 5)), round_gold(F(3 * cost, 10)), cost - first - second,
            ):
                raise ValueError(f'Enhancement cost mismatch: {level}')
            gold[level] = int(row['gold180s']), cost
    if set(gold) != set(range(1, 111)):
        raise ValueError('Incomplete economy input')
    return gold


def quote(level, ratio_percent):
    return round_gold(minute_gold(level) * ratio_percent / 100)


def expected_quote(level, price):
    return sum(p * quote(level, ratio) for p, ratio in zip(QUALITY_SHARES, PRICES[price]))


def supply(level, price, pct, party, sale_pct):
    index = BANDS.index(level)
    prior = BANDS[index - 1] if index else None
    current_quote = expected_quote(level, price)
    prior_quote = expected_quote(prior, price) if prior is not None else None
    average = current_quote if prior_quote is None else F(4, 5) * current_quote + F(1, 5) * prior_quote
    generated = F(DRAWS * pct, 100)
    sold = generated * F(sale_pct, 100 * party)
    return prior, current_quote, prior_quote, average, generated, sold, sold * average


def verdict(low, high):
    return '反超' if low > high else '持平' if low == high else '未反超'


def rows(gold):
    for level, (price, ratios) in product(BANDS, PRICES.items()):
        for quality, ratio in zip(QUALITIES, ratios):
            yield {
                '记录': '价档', '价案': price, '装备基础档': level, '品质': quality,
                '分钟价比例%': ratio, '每件回收金币': quote(level, ratio), '同档强化至+3金币': gold[level][1],
            }
    for level, price, pct, party, sale_pct in product(
        CHALLENGES, PRICES, GENERATE_PERCENTS, PARTY_SIZES, SALE_PERCENTS
    ):
        prior, current, previous, average, generated, sold, revenue = supply(level, price, pct, party, sale_pct)
        fixed = gold[level][0]
        yield {
            '记录': '每胜', '价案': price, '挑战等级': level, '本档': level, '前档': prior,
            '单抽生成%': pct, '人数': party, '实取后成交%': sale_pct, '经济档': level, '定价标准秒': 180,
            '固定金币每胜每人': fixed, '本档每件期望价': current, '前档每件期望价': previous,
            '混档每件期望价': average, '全队每胜期望生成件': generated, '个人每胜期望实售件': sold,
            '个人每胜期望回收金币': revenue, '回收占固定%': 100 * revenue / fixed,
        }
    for low_level, price, pct, party, fast in product((1, 10), PRICES, GENERATE_PERCENTS, PARTY_SIZES, (30, 60)):
        high_level = 100
        high_seconds = 180
        low_runs, high_runs = F(3600, fast), F(3600, high_seconds)
        fixed_low, fixed_high = gold[low_level][0] * low_runs, gold[high_level][0] * high_runs
        sale_low = supply(low_level, price, pct, party, 100)[-1] * low_runs
        sale_high = supply(high_level, price, pct, party, 100)[-1] * high_runs
        low, high = fixed_low + sale_low, fixed_high + sale_high
        yield {
            '记录': '速刷', '价案': price, '单抽生成%': pct, '人数': party, '实取后成交%': 100,
            '定价标准秒': 180, '低档挑战与经济档': low_level, '高档挑战与经济档': high_level,
            '低档周转秒': fast, '高档周转秒': high_seconds,
            '低档固定金币每小时': fixed_low, '高档固定金币每小时': fixed_high,
            '低档回收金币每小时': sale_low, '高档回收金币每小时': sale_high,
            '低档合计金币每小时': low, '高档合计金币每小时': high,
            '低档固定反超': verdict(fixed_low, fixed_high), '低档回收反超': verdict(sale_low, sale_high),
            '低档合计反超': verdict(low, high),
        }


def verify(data, gold):
    assert sum(QUALITY_SHARES) == 1 and len(data) == 99 + 144 + 48
    keys = (
        '记录', '价案', '装备基础档', '品质', '挑战等级', '单抽生成%', '人数', '实取后成交%',
        '低档挑战与经济档', '低档周转秒',
    )
    assert len({tuple(row.get(key) for key in keys) for row in data}) == len(data)
    for level in BANDS:
        for ratios in PRICES.values():
            amounts = [quote(level, p) for p in ratios]
            assert 0 < amounts[0] < amounts[1] < amounts[2] < gold[level][1]
        for low, middle, high in zip(*PRICES.values()):
            assert quote(level, low) < quote(level, middle) < quote(level, high)
    assert supply(1, '低价', 25, 1, 100)[-1] == F(1647, 400)
    assert supply(10, '中价', 30, 1, 100)[-1] == F(62847, 5000)
    for level, price in product(CHALLENGES, PRICES):
        upper = supply(level, price, 25, 1, 100)[-1]
        assert supply(level, price, 30, 1, 100)[-1] == upper * F(6, 5)
        assert supply(level, price, 25, 4, 50)[-1] == upper / 8
        assert supply(level, price, 25, 1, 25)[-1] == upper / 4
    upper_rows = [row for row in data if row['记录'] == '每胜' and row['人数'] == 1 and row['实取后成交%'] == 100]
    assert all(0 < row['回收占固定%'] < 4 for row in upper_rows)
    stress = [row for row in data if row['记录'] == '速刷' and row['低档周转秒'] == 30]
    for row in stress:
        assert row['低档固定反超'] == ('反超' if row['低档挑战与经济档'] == 10 else '未反超')


def display(value):
    if not isinstance(value, F):
        return value
    with localcontext() as ctx:
        ctx.prec = 36
        rounded = (Decimal(value.numerator) / value.denominator).quantize(Decimal('0.000001'), ROUND_HALF_UP)
    return format(rounded, 'f').rstrip('0').rstrip('.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare the existing CSV without writing')
    args = parser.parse_args()
    gold = read_gold()
    data = list(rows(gold))
    verify(data, gold)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows({key: display(value) for key, value in row.items()} for row in data)
    content = stream.getvalue().encode('utf-8')
    output = Path(__file__).with_suffix('.csv')
    if args.check:
        if output.read_bytes() != content:
            raise ValueError('Equipment resale CSV differs')
    else:
        output.write_bytes(content)
    print(f'OK: {len(data)} equipment resale rows')


if __name__ == '__main__':
    main()
