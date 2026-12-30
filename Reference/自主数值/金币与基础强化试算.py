"""离线试算。python3 -B 金币与基础强化试算.py > 金币与基础强化试算.csv

同一数轴分别表示关卡经济档位和装备自身基础等级，仅作同档对照。
各行独立，不代表已有副本、正式装备配置或实装规则。
"""

import csv
import sys


SECONDS = (60, 90, 120, 180, 210)


def round_half_up(numerator, denominator):
    return (2 * numerator + denominator) // (2 * denominator)


def reward(level, seconds):
    if type(level) is not int or not 1 <= level <= 110:
        raise ValueError("Level must be an integer from 1 to 110")
    if type(seconds) is not int or seconds <= 0:
        raise ValueError("Standard round duration must be a positive integer in seconds")
    # 每标准分钟的金币保留分母 109，按整轮时长折算后才取整。
    rate_numerator = 100 * 109 + 900 * (level - 1)
    return round_half_up(rate_numerator * seconds, 109 * 60)


def simulate(level):
    gold = {seconds: reward(level, seconds) for seconds in SECONDS}
    total = gold[60]
    # 前两笔分别按总价取整，不取累计价差；第三笔补足总价。
    first = round_half_up(total * 20, 100)
    second = round_half_up(total * 30, 100)
    third = total - first - second

    # 从零起只通一关且全额到账。余额含预留金币，不是预算余量。
    income = gold[180]
    budget = income * 80 // 100
    items = budget // total
    if not 0 < first < second < third or items != 2:
        raise AssertionError(f"Unexpected upgrade costs or affordability at level {level}")
    return (level, *gold.values(), first, second, third, total, budget, items, income - 2 * total)


def main():
    rows = [simulate(level) for level in range(1, 111)]
    if rows[0][1] != 100 or rows[-1][1] != 1000:
        raise AssertionError("Unexpected reward endpoints")
    if rows[49] != (50, 505, 757, 1009, 1514, 1766, 101, 152, 252, 505, 1211, 2, 504):
        raise AssertionError("Unexpected level 50 rounding or budget")

    sys.stdout.reconfigure(encoding="utf-8", newline="")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("level", *(f"gold{s}s" for s in SECONDS), "costPlus1", "costPlus2", "costPlus3",
                  "costToPlus3", "budget80Pct180s", "fullItemsInBudget", "goldLeftAfterTwoItems"))
    out.writerows(rows)


if __name__ == "__main__":
    main()
