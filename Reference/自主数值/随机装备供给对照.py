"""随机地面装备供给、跨级留包与空格压力。只写同名 CSV；--check 只读逐字节比对。"""

import argparse
import csv
import io
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path

import 满级节奏对照 as pace
from 随机装备取得试算 import DRAWS, QUALITY, SLOTS, TIERS, distribution, pct, route
from 逐级经验与双路线试算 import CAP, check


OUTPUT = Path(__file__).with_suffix('.csv')
# 单抽全队生成率与三类份额，单位为百分数。建议只作待选对照。
PLANS = (('原基线', 25, (40, 35, 25)), ('控生成率', 30, (40, 35, 25)),
         ('建议案', 30, (40, 30, 30)), ('上探案', 35, (40, 30, 30)))
# 指定玩家在每件生成后的实际机会；压力不改队伍抽数或候选。
CASES = (('单人', 1, F(1)), ('两人', 2, F(1, 2)), ('四人', 4, F(1, 4)),
         ('四人机会减半', 4, F(1, 8)), ('四人零机会', 4, F(0)))
FIRST, LAST, SPACE = 217, 240, 8


@lru_cache(None)
def complete(draws, chance, weights, sizes):
    """精确容斥：把同类缺同样数量的槽合并，组合数还原具体子集数。"""
    result = F(0)
    for missing in product(*(range(size + 1) for size in sizes)):
        mass, count = F(0), (-1) ** sum(missing)
        for absent, weight, size in zip(missing, weights, sizes):
            mass += weight * absent / size
            count *= comb(size, absent)
        result += count * (1 - chance * mass) ** draws
    return result


@lru_cache(None)
def coverage(draws, chance, weights):
    """每窗重新计数。重复款只在假设的逐品质族数和等权划分下可算。"""
    sizes = (1, 4, 4)
    slots = sum(n * (1 - (1 - chance * w / n) ** draws) for n, w in zip(sizes, weights))
    classes = complete(draws, chance, weights, (1, 1, 1))
    full = complete(draws, chance, weights, sizes)
    weapon = chance * weights[0]
    missing = (1 - weapon) ** draws
    rare = 1 - (1 - weapon * QUALITY['稀有']) ** draws
    total = draws * chance
    duplicates = []
    for counts in ((2, 4, 4), (2, 8, 8)):
        families = sum(n * (1 - (1 - chance * q * w / n) ** draws)
                       for q in QUALITY.values() for n, w in zip(counts, weights))
        duplicates.append(total - families)
    check(0 <= full <= classes <= 1 - missing <= 1 and 0 <= rare <= 1 - missing,
          'Invalid coverage probabilities')
    check(0 <= duplicates[1] <= duplicates[0] <= total - slots and 0 <= slots <= 9,
          'Invalid duplicate count')
    return {'个人目标档零实取%': pct((1 - chance) ** draws), '个人目标档无武器%': pct(missing),
            '目标档不同槽期望': slots, '目标档三类齐%': pct(classes), '目标档九槽齐%': pct(full),
            '目标档至少一稀有武器%': pct(rare), '目标档重复部位期望件': total - slots,
            '假设每品质2/4/4族重复款期望件': duplicates[0], '假设每品质2/8/8族重复款期望件': duplicates[1]}


def windows(entries, reached, rate, share, weights):
    for target, stop in zip(TIERS, (*TIERS[1:], CAP)):
        start, end = reached[target], reached[stop]
        pools = [distribution(e.challenge) for e in entries[start:end]]
        part = pools[0][target]
        check(all(max(pool) == target and pool[target] == part for pool in pools), 'Window drift')
        draws = DRAWS * (end - start)
        team = rate * part
        yield {'统计': '目标档独立窗', '路线': pace.GRIND, '起胜': start + 1, '止胜': end,
               '目标档': target, '本档份额%': pct(part), '团队目标档零生成%': pct((1 - team) ** draws),
               '团队目标档期望件': draws * team, '个人目标档期望件': draws * team * share,
               **coverage(draws, team * share, weights)}


def replay(strategy, entries, reached):
    """以每胜必出一件、本人必得为单位，分解各档的最早可穿时点，再按抽数和机会缩放。"""
    total = len(entries)
    releases = [F(0)] * (total + 1)
    direct = pending = peak = F(0)
    both = before = peak_win = 0
    ranges = []
    checkpoints = {}
    for win, entry in enumerate(entries, 1):
        after = entries[win].player if win < total else CAP
        pool = distribution(entry.challenge)
        before += min(pool) > entry.player
        both += min(pool) > after
        if min(pool) > after:
            if not ranges or ranges[-1][1] + 1 != win:
                ranges.append([win, win])
            ranges[-1][1] = win
        for base, part in pool.items():
            # 结算后本人到达基础档才可穿；当胜的掉落不能倒灌当胜入场。
            check((base <= after) == (reached[base] <= win), 'Wear timing mismatch')
            if base <= after:
                direct += part
            else:
                pending += part
                releases[reached[base]] += part
        pending -= releases[win]
        if pending > peak:
            peak, peak_win = pending, win
        check(pending >= 0, 'Negative locked inventory')
        if win in (FIRST, LAST, reached[90], reached[100]):
            checkpoints[f'第{win}胜结算后待穿期望件'] = pending
        if strategy == pace.PUSH and FIRST <= win <= LAST:
            check(after < 90 and pool == {100: F(4, 5), 90: F(1, 5)}, 'Pressure window changed')
    delayed = sum(releases)
    check(pending == 0 and direct + delayed == total, 'Unreleased gear at route end')
    if strategy == pace.PUSH:
        check((total, before, both, reached[90], reached[100]) == (358, 69, 64, 241, 296)
              and (entries[216].player, entries[216].challenge, entries[217].player) == (84, 100, 84),
              'Push boundary changed')
    else:
        check((total, reached[10], reached[100], delayed) == (411, 15, 347, 0), 'Grind boundary changed')
    # 末胜取得和末胜才解锁的旧件均无样本内下一场；两条路线末胜新件都达级。
    check(all(base <= entries[-1].player for base in distribution(entries[-1].challenge)),
          'Recheck final win eligibility')
    return {'统计': '全程穿戴', '路线': strategy, '起胜': 1, '止胜': total,
            '入场两档均未达胜数': before, '结算后两档均未达胜数': both,
            '结算后两档均未达区间': '、'.join(f'{a}～{b}' for a, b in ranges) or '无',
            '第217胜挑战级': entries[216].challenge, '第217胜入场级': entries[216].player,
            '第217胜结算级': entries[217].player, '达90级胜序': reached[90], '达100级胜序': reached[100],
            **checkpoints,
            '待穿期望峰值首胜': peak_win or '', '当胜结算即达级期望件': direct,
            '留包后续达级期望件': delayed, '结算后待穿峰值期望件': peak,
            '有下一场即达级期望件': direct - 1, '有下一场延后达级期望件': delayed - releases[-1],
            '无后续入场期望件': 1 + releases[-1]}


def pressure(chance):
    """只数 217～240 胜新增、期末仍未达级的需求；尾概率不改变实取规则。"""
    draws = DRAWS * (LAST - FIRST + 1)
    tail = sum(comb(draws, k) * chance**k * (1 - chance)**(draws - k)
               for k in range(SPACE + 1, draws + 1))
    expected = chance * draws
    return {'统计': '新增待穿压力', '路线': pace.PUSH, '起胜': FIRST, '止胜': LAST,
            '假设期初空格': SPACE, '期末新增待穿需求期望件': expected,
            '其中90档期望件': expected / 5, '其中100档期望件': expected * 4 / 5,
            '新增需求超过空格%': pct(tail)}


def calculate():
    check(TIERS == (1, *range(10, 101, 10)) and DRAWS == 3 and
          SLOTS == {'武器': F(2, 5), '防具': F(7, 20), '首饰': F(1, 4)} and
          QUALITY == {'普通': F(4, 5), '精良': F(17, 100), '稀有': F(3, 100)}, 'Baseline changed')
    for i, base in enumerate(TIERS):
        pool = {base: F(4, 5), TIERS[i - 1]: F(1, 5)} if i else {1: F(1)}
        end = TIERS[i + 1] if i + 1 < len(TIERS) else CAP + 1
        check(all(distribution(c) == pool for c in range(base, end)), 'Distribution changed')
    source = pace.inputs()
    routes = {key: route(source, key) for key in (pace.GRIND, pace.PUSH)}
    summaries = [replay(key, *data) for key, data in routes.items()]
    for name, percent, split in PLANS:
        rate = F(percent, 100)
        weights = tuple(F(w, 100) for w in split)
        check(sum(weights) == 1 and min(weights) > 0, 'Invalid class shares')
        for case, size, share in CASES:
            chance = rate * share
            lines = list(windows(*routes[pace.GRIND], rate, share, weights))
            for summary in summaries:
                lines.append({k: v * DRAWS * chance if isinstance(v, F) else v
                              for k, v in summary.items()})
                if not chance:
                    lines[-1]['待穿期望峰值首胜'] = ''
            lines.append(pressure(chance))
            for line in lines:
                wins = line['止胜'] - line['起胜'] + 1
                draws = DRAWS * wins
                yield {'方案': name, '全队单抽生成率%': percent, '武防饰份额%': '/'.join(map(str, split)),
                       '场景': case, '人数': size, '本人每件实取机会%': pct(share), **line,
                       '胜数': wins, '全队抽数': draws, '团队全档零生成%': pct((1 - rate) ** draws),
                       '团队全档期望件': rate * draws, '个人全档需求期望件': chance * draws}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读复算并比对同名 CSV')
    args = parser.parse_args()
    rows = list(calculate())
    keys = {(r['方案'], r['场景'], r['统计'], r['路线'], r['起胜']) for r in rows}
    check(len(rows) == len(keys) == 280, 'Missing or duplicate report rows')
    fields = list(dict.fromkeys(k for r in rows for k in r))
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: format(float(v), '.10g') if isinstance(v, F) else v for k, v in row.items()})
    data = stream.getvalue().encode('utf-8')
    if args.check:
        check(OUTPUT.read_bytes() == data, 'Supply CSV differs')
    else:
        OUTPUT.write_bytes(data)
    print(f'OK: {len(rows)} rows x {len(fields)} fields; grind 411, push 358')


if __name__ == '__main__':
    main()
