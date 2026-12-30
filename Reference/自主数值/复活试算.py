"""50 级裸装复活离线算例。python3 -B 复活试算.py > 复活试算.csv

只算 HP、红药与起身保护。倒地当击起身，不补瓶；历史组保留药品冷却、无保护。
A、B 起身均清红药冷却。A 是无保护的反事实对照，不是进攻取消保护；
B 起身后固定保护 3 秒，期间可攻击，任何操作均不中断保护。
最多 100 次计划攻击，拦截不改变后续节拍，不计入非致死受击，也不触发喝药。
空白时间表示事件未发生。不计己方输出、MP、技能刷新、控制、掉落或其他效果。
各组都不是完整复活流程、实装或通关结果。
"""

import csv
from fractions import Fraction
import sys

from 回血试算 import JOBS, decimal, stats


POTION_PERCENT = 20
POTION_CD = 30
REVIVE_PROTECTION_SECONDS = 3
# 方案、复活次数、起身 HP 百分比、瓶数、起身清药品冷却、固定保护秒数。
HISTORY = tuple(("历史对照", limit, percent, bottles, False, 0)
                for limit, percent in ((0, 0), (1, 50), (1, 100), (3, 100))
                for bottles in (0, 2))
COMPARISONS = (("A无保护对照", 1, 100, 2, True, 0),
               ("B固定保护", 1, 100, 2, True, REVIVE_PROTECTION_SECONDS))


def simulate(cap, damage, interval, revive_limit, revive_percent, potion_limit, reset_cd, protection):
    hp = cap
    healing = Fraction(cap * interval, 1000)
    revive_hp = Fraction(cap * revive_percent, 100)
    potion_hp = Fraction(cap * POTION_PERCENT, 100)
    first_death = failure = None
    survived = deaths = revives = blocked = 0
    ready_at = protected_until = 0
    used = []
    for hit in range(100):
        t = hit * interval
        if hit:
            hp = min(cap, hp + healing)
        if t < protected_until:
            blocked += 1
            continue
        hp -= damage
        if hp <= 0:
            deaths += 1
            if first_death is None:
                first_death = t
            if revives == revive_limit:
                failure = t
                hp = 0
                break
            revives += 1
            hp = revive_hp
            protected_until = t + protection
            if reset_cd:
                ready_at = t  # 只清等待时间；已喝记录仍占用配给。
            continue  # 倒地击不计入不倒次数，也不触发喝药。
        survived += 1
        if 2 * hp <= cap and len(used) < potion_limit and t >= ready_at:
            hp = min(cap, hp + potion_hp)
            used.append(t)
            ready_at = t + POTION_CD
    return (first_death, failure, survived, deaths, revives, ";".join(map(str, used)),
            potion_limit - len(used), decimal(hp), blocked)


def main():
    attributes = stats()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("职业", "等级", "通道", "受击间隔秒", "HP上限", "防御", "单击伤害", "每秒自然回复率",
                  "可复活次数", "起身HP百分比", "红药配给瓶数", "单瓶百分比", "红药冷却秒",
                  "首次倒地秒", "最终失败秒", "累计非致死受击次数", "总死亡次数", "实际复活次数",
                  "实际喝药秒", "剩余红药瓶数", "剩余HP", "成功拦截数", "方案", "起身清红药冷却", "保留保护秒数"))
    # 保持原表列名和行序：先输出 96 行历史样本，再输出 24 行 A、B 对照。
    for batch in (HISTORY, COMPARISONS):
        for profile, job in JOBS.items():
            cap, physical, magical = attributes[profile]
            for channel, defense in (("物理", physical), ("魔法", magical)):
                damage = 400 * 100 // (100 + defense)
                for interval in (2, 4):
                    for label, limit, percent, bottles, reset_cd, protection in batch:
                        result = simulate(cap, damage, interval, limit, percent, bottles, reset_cd, protection)
                        out.writerow((job, 50, channel, interval, cap, defense, damage, "0.1%",
                                      limit, f"{percent}%", bottles, f"{POTION_PERCENT if bottles else 0}%",
                                      POTION_CD if bottles else 0, *result, label, "是" if reset_cd else "否", protection))


if __name__ == "__main__":
    main()
