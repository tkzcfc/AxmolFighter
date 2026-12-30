"""同级裸装、无属性、非暴击单段对照；只生成同目录的怪物成长试算.csv。"""

import csv
from decimal import Decimal
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path


ROOT = Path(__file__).resolve().parent
JOBS = {10000: ("剑士", "物理"), 20000: ("游侠", "物理"), 40000: ("法师", "魔法")}
HERO_LEVELS = (1, 5, *range(10, 111, 10))
HERO_FIELDS = (
    "strength", "intelligence", "vitality", "spirit", "physicalAttack", "magicalAttack",
    "independentAttack", "baseHp", "baseMp", "basePhysicalDefense", "baseMagicalDefense",
)
# 职业成长 v1 的公共换算：每点体力加生命、物防；每点精神加魔法、魔防。
HP_PER_VIT, DEF_PER_VIT, MP_PER_SPI, MDEF_PER_SPI = 4, 1, F(1, 5), 1

# 本轮仅在这里维护怪物节点及分档倍率；不由玩家属性或期望击数倒推。
MONSTER_FIELDS = ("hp", "physicalAttack", "magicalAttack", "independentAttack", "physicalDefense", "magicalDefense")
# 等级：生命、物攻、魔攻、独立攻击、物防、魔防（点）。
MONSTER_NODES = {
    1:   (180, 60, 60, 40, 21, 21),
    10:  (288, 96, 96, 58, 30, 30),
    50:  (720, 240, 240, 180, 60, 60),
    110: (1560, 600, 600, 420, 120, 120),
}
# 每档：生命倍率、三攻共用倍率。外部两项在本对照中均显式取中性值。
RANKS = {"普通": (1, 1), "精英": (3, F(3, 2)), "首领": (10, 2)}
DIFFICULTY = (1, 1)
PARTY = (1, 1)
# 双方共用的标准命中：对应攻击系数、独立系数；不代表任何正式技能。
ATTACK_RATE, INDEPENDENT_RATE = 1, F(1, 2)
MAIN_SCALE, DEFENSE_SCALE = 250, 100


def read_heroes():
    """按显式曲线键收集节点；不能用缺失行、重复行或未知职业补齐。"""
    curves = {profile: {} for profile in JOBS}
    with (ROOT / "职业成长节点.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["profileId", "level", *HERO_FIELDS]:
            raise ValueError("Unexpected hero node header")
        for row in reader:
            profile, level = int(row["profileId"]), int(row["level"])
            if None in row or profile not in curves or level in curves[profile]:
                raise ValueError(f"Invalid or duplicate hero node at line {reader.line_num}")
            curves[profile][level] = tuple(F(row[key]) for key in HERO_FIELDS)
    for profile, nodes in curves.items():
        if tuple(sorted(nodes)) != HERO_LEVELS:
            raise ValueError(f"Unexpected level coverage for profile {profile}")
    return curves


def expand(fields, nodes):
    """从相邻原节点直接线性插值，不累加取整后的逐级增量。"""
    levels = sorted(nodes)
    if (levels[0], levels[-1]) != (HERO_LEVELS[0], HERO_LEVELS[-1]):
        raise ValueError("Invalid curve endpoints")
    for level, values in nodes.items():
        if len(values) != len(fields) or min(values) < 0:
            raise ValueError(f"Invalid node values at level {level}")
    result = {}
    for left, right in zip(levels, levels[1:]):
        for level in range(left, right):
            t = F(level - left, right - left)
            result[level] = {key: a + (b - a) * t for key, a, b in zip(fields, nodes[left], nodes[right])}
    result[levels[-1]] = dict(zip(fields, map(F, nodes[levels[-1]])))
    for level, values in nodes.items():
        if tuple(result[level].values()) != values:
            raise ValueError(f"Interpolation changed node at level {level}")
    return result


def hero_stats(node):
    """只对英雄执行一次职业派生。"""
    return dict(node,
                hp=node["baseHp"] + node["vitality"] * HP_PER_VIT,
                mp=node["baseMp"] + node["spirit"] * MP_PER_SPI,
                physicalDefense=node["basePhysicalDefense"] + node["vitality"] * DEF_PER_VIT,
                magicalDefense=node["baseMagicalDefense"] + node["spirit"] * MDEF_PER_SPI)


def spawn(node, rank):
    """从未缩放的怪物节点生成一次出生值，双防直取，基础力量和智力均为零。"""
    hp_scale, attack_scale = RANKS[rank]
    for hp_factor, attack_factor in (DIFFICULTY, PARTY):
        if min(hp_factor, attack_factor) <= 0:
            raise ValueError("Invalid external multiplier")
        hp_scale *= hp_factor
        attack_scale *= attack_factor
    monster = dict(node, strength=0, intelligence=0, hp=floor(node["hp"] * hp_scale))
    for field in ("physicalAttack", "magicalAttack", "independentAttack"):
        monster[field] *= attack_scale
    if monster["hp"] < 1 or attack_scale <= 0:
        raise ValueError("Invalid monster spawn")
    return monster


def hit(attacker, target, channel):
    """一次标准直接命中的未裁血伤害。无元素、不破招，不模拟命中概率。"""
    attack, main, defense = {
        "物理": ("physicalAttack", "strength", "physicalDefense"),
        "魔法": ("magicalAttack", "intelligence", "magicalDefense"),
    }[channel]
    mixed = attacker[attack] * ATTACK_RATE + attacker["independentAttack"] * INDEPENDENT_RATE
    raw = mixed * (1 + F(attacker[main], MAIN_SCALE)) * F(DEFENSE_SCALE, DEFENSE_SCALE + target[defense])
    return max(1, floor(raw)) if raw > 0 else 0


def hits_to_kill(hp, damage):
    """满血至倒下含最后一击；不能击杀的锚点不产出虚假次数。"""
    if hp <= 0 or damage <= 0:
        raise ValueError("Nonpositive HP or standard damage in trial")
    count = ceil(F(hp, damage))
    if not (count - 1) * damage < hp <= count * damage:
        raise ArithmeticError("Lethal hit boundary mismatch")
    return count


def sample(level, profile, hero, rank, monster):
    job, main = JOBS[profile]
    physical = hit(hero, monster, "物理")
    magical = hit(hero, monster, "魔法")
    primary = {"物理": physical, "魔法": magical}[main]
    incoming_p = hit(monster, hero, "物理")
    incoming_m = hit(monster, hero, "魔法")
    return {
        "等级": level, "职业曲线": profile, "职业": job, "主通道": main, "怪物档位": rank,
        "玩家力量": hero["strength"], "玩家智力": hero["intelligence"],
        "玩家物攻": hero["physicalAttack"], "玩家魔攻": hero["magicalAttack"], "玩家独立": hero["independentAttack"],
        "玩家生命": hero["hp"], "玩家魔法上限": hero["mp"],
        "玩家物防": hero["physicalDefense"], "玩家魔防": hero["magicalDefense"],
        "怪物生命": monster["hp"], "怪物物攻": monster["physicalAttack"], "怪物魔攻": monster["magicalAttack"],
        "怪物独立": monster["independentAttack"], "怪物物防": monster["physicalDefense"], "怪物魔防": monster["magicalDefense"],
        "玩家物理单击": physical, "玩家魔法单击": magical, "玩家主通道单击": primary,
        "主通道击杀次数含致死击": hits_to_kill(monster["hp"], primary),
        "怪物物理单击": incoming_p, "物理不倒次数": hits_to_kill(hero["hp"], incoming_p) - 1,
        "怪物魔法单击": incoming_m, "魔法不倒次数": hits_to_kill(hero["hp"], incoming_m) - 1,
    }


def display(value):
    """有限小数原样输出；若新节点产生循环小数则保留分数，不四舍五入后参与运算。"""
    if not isinstance(value, F):
        return value
    decimal = Decimal(value.numerator) / Decimal(value.denominator)
    return format(decimal, "f") if F(decimal) == value else str(value)


def main():
    heroes = {profile: expand(HERO_FIELDS, nodes) for profile, nodes in read_heroes().items()}
    monsters = expand(MONSTER_FIELDS, MONSTER_NODES)
    rows = []
    for level, base in monsters.items():
        enemies = {rank: spawn(base, rank) for rank in RANKS}
        for profile, curve in heroes.items():
            hero = hero_stats(curve[level])
            for rank, enemy in enemies.items():
                rows.append(sample(level, profile, hero, rank, enemy))
    keys = {(row["等级"], row["职业曲线"], row["怪物档位"]) for row in rows}
    if len(rows) != len(keys) or len(keys) != 110 * 3 * 3:
        raise ValueError("Incomplete or duplicate trial rows")
    with (ROOT / "怪物成长试算.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(rows[0].keys())
        writer.writerows(map(display, row.values()) for row in rows)


if __name__ == "__main__":
    main()
