"""离线 MP 算例：python3 -B MP循环试算.py > MP循环试算.csv。首次缺蓝留空表示全程付清。"""

import csv
from fractions import Fraction
from pathlib import Path
import re
import sys


TABLE = Path(__file__).resolve().parents[2] / "AxmolFighter-Config" / "table"
NODES = Path(__file__).with_name("职业成长节点.csv")
MP_PER_SPIRIT = Fraction(1, 5)  # v1 试算，不是正式换算系数。
# 职业 → 爆发前三招的技能叶；其余招式直接用该职业默认栏的前三格。
BURST = {
    1: (10110, 10100, 10080), 2: (20110, 20100, 20080), 4: (40110, 40100, 40080),
    11: (11050, 11040, 11010), 12: (12050, 12040, 12010),
    21: (21050, 21040, 21010), 22: (22050, 22040, 22010),
    41: (41050, 41040, 41010), 42: (42050, 42040, 42010),
}


def growth_caps(source):
    # 三职业共用同级裸装上限；先核对全部节点，再取循环对照所需的等级。
    profiles = (10000, 20000, 40000)
    levels = (1, 5, *range(10, 111, 10))
    expected = {(profile, level) for profile in profiles for level in levels}
    caps = {}
    for row in csv.DictReader(source):
        key = int(row["profileId"]), int(row["level"])
        if key not in expected:
            raise ValueError(f"Duplicate or unexpected growth node: {key}")
        expected.remove(key)
        level = key[1]
        cap = Fraction(row["baseMp"]) + Fraction(row["spirit"]) * MP_PER_SPIRIT
        if level in caps and caps[level] != cap:
            raise ValueError(f"MP caps differ at level {level}")
        caps[level] = cap
    if expected:
        raise ValueError(f"Missing growth nodes: {sorted(expected)}")
    return caps


def rows(name):
    # 只读当前 Lua 表中按缩进分隔的静态记录，不执行 Lua。
    text = (TABLE / f"{name}.lua").read_text(encoding="utf-8")
    result = {}
    for row in re.findall(r"^    \{\n(.*?)^    \},?$", text, re.M | re.S):
        fields = {k: int(v) for k, v in re.findall(r"^        (\w+) = (-?\d+),?$", row, re.M)}
        key = fields["id"]
        if key in result:
            raise ValueError(f"Duplicate {name} id: {key}")
        if name == "default_loadout":
            slots = re.search(r"hotbarLeafIds = \{([^{}]+)\}", row)[1]
            result[key] = tuple(map(int, slots.split(",")))
        else:
            result[key] = fields
    return result


def plans(job, slots, leaves, skills):
    a, b, c = slots[:3]
    normal = (a, b, c, a, b)
    burst = BURST[job] + (a, b, c, a)
    for style, sequence, step in (("常规", normal, 4), ("爆发", burst, 2)):
        costs, last = [], {}
        # 校验整个计划而非仅校验付得起的施放；同根不同叶也共用冷却。
        for start in (0, 20, 40):
            for i, leaf in enumerate(sequence):
                if not leaf or leaf not in slots:
                    raise ValueError(f"Job {job}: leaf {leaf} not equipped")
                root = leaves[leaf]["skillId"]
                skill = skills[root]
                if skill["mp"] < 0 or skill["ep"] != 0 or skill["cd"] < 0 or skill["cdCount"] != -1:
                    raise ValueError(f"Unexpected cost or cooldown: {root}")
                t = start + step * i
                if root in last and (t - last[root]) * 1000 < skill["cd"]:
                    raise ValueError(f"Job {job}: skill {root} still cooling at {t}s")
                last[root] = t
                costs.append((t, skill["mp"]))
        yield style, costs


def simulate(events, cap, scale, limit):
    regen = 5 * scale
    planned = sum(cost for t, cost in events if t < 20) * scale
    mp, prev, used = cap, 0, 0
    missed = []
    for t, base in events:
        mp = min(cap, mp + (t - prev) * regen)
        prev = t
        cost = base * scale
        if mp < cost and used < limit:
            mp = min(cap, mp + cap * Fraction(3, 10))
            used += 1
        if mp < cost:
            missed.append(t)
        else:
            mp -= cost
    mp = min(cap, mp + (60 - prev) * regen)
    return (regen, planned, missed[0] if missed else "", len(missed), len(events) - len(missed), used, mp)


def display(value):
    # 本轮所有分数均可精确写成两位以内的小数，不通过浮点数或舍入输出。
    if not isinstance(value, Fraction):
        return value
    cents = value * 100
    if cents.denominator != 1:
        raise ValueError(f"Not an exact hundredth: {value}")
    whole, part = divmod(cents.numerator, 100)
    return f"{whole}.{part:02d}".rstrip("0").rstrip(".")


def main():
    with NODES.open(encoding="utf-8", newline="") as source:
        caps = growth_caps(source)
    bars, leaves, skills = map(rows, ("default_loadout", "skill_leaf", "skill"))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("职业,方案,等级,打法,药限制,蓝池,回蓝每秒,20秒计划费用,首次缺蓝秒,缺蓝次数,成功次数,实际喝药次数,60秒剩余".split(","))
    for job in BURST:
        rotations = list(plans(job, bars[job], leaves, skills))
        for scheme in ("A", "B"):
            for level in (1, 50, 110):
                # A 只复现 v0 历史对照；已选的 B 从 v1 节点取值。
                cap = 375 + 13 * level if scheme == "A" else caps[level]
                scale = Fraction(cap, 100) if scheme == "A" else Fraction(1)
                for style, events in rotations:
                    for limit in (0, 1):
                        result = simulate(events, cap, scale, limit)
                        writer.writerow((job, scheme, level, style, limit, display(cap), *map(display, result)))


if __name__ == "__main__":
    main()
