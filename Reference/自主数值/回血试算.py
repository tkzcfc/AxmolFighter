"""50 级裸装离线对照，非实装或定案。python3 -B 回血试算.py > 回血试算.csv

仅算自然回复与受击后半血手动喝药，不含护盾、吸血、掉落、复活或其他效果。
"""

import csv
from fractions import Fraction
from pathlib import Path
import sys


JOBS = {10000: "剑士", 20000: "游侠", 40000: "法师"}
# 每秒自然回复（上限千分数）、每瓶回复（上限百分数）、可用次数、冷却秒数。
CASES = (
    (0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0),
    (1, 20, 1, 30), (1, 15, 2, 30), (1, 20, 2, 30), (1, 25, 2, 30), (1, 20, 2, 15),
)


def stats():
    result = {}
    with Path(__file__).with_name("职业成长节点.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if int(row["level"]) != 50:
                continue
            profile = int(row["profileId"])
            if profile in result:
                raise ValueError(f"Duplicate level 50 profile: {profile}")
            vitality = int(row["vitality"])
            result[profile] = (int(row["baseHp"]) + 4 * vitality,
                               int(row["basePhysicalDefense"]) + vitality,
                               int(row["baseMagicalDefense"]) + int(row["spirit"]))
    if result.keys() != JOBS.keys():
        raise ValueError("Missing or unexpected level 50 profiles")
    return result


def simulate(cap, damage, interval, rate, dose, limit, cd):
    hp, natural, medicine = cap, 0, 0
    regen = Fraction(cap * rate * interval, 1000)
    potion = Fraction(cap * dose, 100)
    used = []
    survived, death = 0, ""
    for i in range(20):
        t = i * interval
        if i:
            gain = min(cap - hp, regen)
            hp += gain
            natural += gain
        hp = max(0, hp - damage)
        if hp == 0:
            death = t
            break
        survived += 1
        if i < 19 and 2 * hp <= cap and len(used) < limit and (not used or t - used[-1] >= cd):
            gain = min(cap - hp, potion)
            hp += gain
            medicine += gain
            used.append(t)
    return ";".join(map(str, used)), survived, death, natural, medicine, hp


def decimal(value):
    # 整数上限配合千分比，实回和剩余最多三位小数，不经浮点数。
    whole, part = divmod(value * 1000, 1000)
    return f"{whole}.{int(part):03d}".rstrip("0").rstrip(".")


def main():
    attributes = stats()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("职业,等级,通道,受击间隔秒,HP上限,防御,单击伤害,每秒自然回复率,单瓶百分比,可用次数,冷却秒,实际喝药秒,不倒次数,致死秒,自然实回,药实回,剩余HP".split(","))
    for profile, job in JOBS.items():
        cap, physical, magical = attributes[profile]
        for channel, defense in (("物理", physical), ("魔法", magical)):
            damage = 400 * 100 // (100 + defense)
            for interval in (4, 2):
                for rate, dose, limit, cd in CASES:
                    used, count, death, *amounts = simulate(cap, damage, interval, rate, dose, limit, cd)
                    out.writerow((job, 50, channel, interval, cap, defense, damage, decimal(Fraction(rate, 10)) + "%",
                                  f"{dose}%", limit, cd, used, count, death, *map(decimal, amounts)))


if __name__ == "__main__":
    main()
