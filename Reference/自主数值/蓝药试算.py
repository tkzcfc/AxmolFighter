"""离线试算 B 的即时救急策略，非最优解或实装规则。python3 -B 蓝药试算.py > 蓝药试算.csv"""

import csv
from fractions import Fraction
import sys

from MP循环试算 import BURST, NODES, display, growth_caps, plans, rows, simulate


def rescue(events, cap, regen, dose, limit, cd):
    mp, prev, ready = cap, 0, 0
    used, missed = [], []
    for t, cost in events:
        mp = min(cap, mp + (t - prev) * regen)
        prev = t
        # 只在原计划付不起时喝一瓶。即使仍不足，也消耗次数并开始冷却。
        if mp < cost and len(used) < limit and t >= ready:
            mp = min(cap, mp + dose)
            used.append(t)
            ready = t + cd
        if mp < cost:
            missed.append(t)
        else:
            mp -= cost
    mp = min(cap, mp + (60 - prev) * regen)
    return (";".join(map(str, used)), len(used), missed[0] if missed else "",
            len(events) - len(missed), len(missed), display(mp))


def main():
    with NODES.open(encoding="utf-8", newline="") as source:
        caps = growth_caps(source)
    bars, leaves, skills = map(rows, ("default_loadout", "skill_leaf", "skill"))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("职业,等级,打法,药型,上限瓶数,CD,实际用药秒序列,实际瓶数,首次仍缺蓝秒,成功数,缺蓝次数,60秒剩余".split(","))
    for job in BURST:
        rotations = list(plans(job, bars[job], leaves, skills))
        for level in (1, 50, 110):
            cap = caps[level]
            percent = cap * Fraction(3, 10)
            # CD 单位为秒；无药和限一瓶时不涉及再次用药，记 0。
            cases = (("无药", 0, 0, 0), ("固定40", 40, 1, 0), ("上限30%", percent, 1, 0),
                     ("固定40", 40, 2, 15), ("固定40", 40, 2, 20), ("固定40", 40, 2, 30),
                     ("上限30%", percent, 2, 20))
            for style, events in rotations:
                # 复用 B 无药基准的自然回复，计划直接使用源费用。
                regen = simulate(events, cap, Fraction(1), 0)[0]
                for kind, dose, limit, cd in cases:
                    result = rescue(events, cap, regen, dose, limit, cd)
                    writer.writerow((job, level, style, kind, limit, cd, *result))


if __name__ == "__main__":
    main()
