"""读取怪物成长试算.csv，对照三件普通 +0 的换代节奏。只写同目录装备换代试算.csv。"""

import argparse
import csv
import io
from fractions import Fraction as F
from pathlib import Path

from 怪物成长试算 import DEFENSE_SCALE, JOBS, RANKS, display, sample


ROOT = Path(__file__).resolve().parent
LEVELS = range(1, 111)
BANDS = (1, *range(10, 101, 10))  # 仅属性预算使用的装备基础等级样本。
TRIAL_RANKS = ("普通", "首领")
# 仅用于主线交付试算：基础等级 → 武器、防具、首饰对应的任务进度。不是地图、等级或掉落输入。
SOURCES = {
    1: (5, 6, 7), 10: (10, 11, 12), 20: (20, 21, 22), 30: (30, 31, 32),
    40: (40, 41, 42), 50: (50, 51, 52), 60: (60, 61, 62), 70: (70, 71, 72),
    80: (80, 81, 82), 90: (90, 91, 92), 100: (100, 101, 102),
}
TASK_COUNT = 109  # 末行只取完成全部任务后的面板，不虚构第 110 个经验任务。
TASK_PLAN = '主线逐项交付前'
SLOTS = ("武器", "防具", "首饰")
EMPTY = (None, None, None)
# 只供配表时审核各项固定点数上限（百分数），不在装备入战时按品质乘算。
QUALITY_LIMITS = {"普通": 100, "精良": 105, "稀有": 108}
# CSV 列名到既有离线标准段字段；职业生命和双防已派生，不再从体力、精神换算。
STATS = {"物攻": "physicalAttack", "魔攻": "magicalAttack", "独立": "independentAttack",
         "生命": "hp", "物防": "physicalDefense", "魔防": "magicalDefense"}
HERO = dict(STATS, 力量="strength", 智力="intelligence", 魔法上限="mp")
RESULTS = ("玩家物理单击", "玩家魔法单击", "玩家主通道单击", "主通道击杀次数含致死击",
           "怪物物理单击", "物理不倒次数", "怪物魔法单击", "魔法不倒次数")


def equipment_bonus(weapon, armor, accessory):
    """各参数为该件的基础等级，None 表示空位。返回普通 +0 固定增量（点），不含职业值。"""
    if any(base is not None and base not in BANDS for base in (weapon, armor, accessory)):
        raise ValueError("Unknown equipment level")
    attack = 0 if weapon is None else 42 + 2 * weapon
    independent = 0 if weapon is None else 12 + weapon // 2
    defense = 0 if armor is None else 10 + armor // 2
    hp = 0 if accessory is None else 60 + 3 * accessory
    return dict(physicalAttack=attack, magicalAttack=attack, independentAttack=independent,
                hp=hp, physicalDefense=defense, magicalDefense=defense)


def budget_cap(base, quality):
    """同基础等级三个部位各项的设计上限；只用于对比款式，不给普通样本再加品质点。"""
    if base not in BANDS or quality not in QUALITY_LIMITS:
        raise ValueError("Unknown budget level or quality")
    return {field: points * QUALITY_LIMITS[quality] // 100
            for field, points in equipment_bonus(base, base, base).items()}


def entry_gear(node):
    """仅限逐项交付且已换上的主线对照：本任务之前的实装，不用于纯刷或跳段。"""
    if not 1 <= node <= TASK_COUNT + 1:
        raise ValueError("Unexpected progression node")
    return tuple(max((base for base, sources in SOURCES.items() if sources[i] < node), default=None)
                 for i in range(len(SLOTS)))


def read_samples():
    """按等级、职业曲线、怪物档位校验原表；返回普通和首领的裸装面板、怪物面板。"""
    rows, seen = {}, set()
    with (ROOT / "怪物成长试算.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Missing or duplicate input columns")
        for row in reader:
            level, profile, rank = int(row["等级"]), int(row["职业曲线"]), row["怪物档位"]
            key = level, profile, rank
            if (key in seen or level not in LEVELS or rank not in RANKS or None in row
                    or JOBS.get(profile) != (row["职业"], row["主通道"])):
                raise ValueError(f"Unexpected or duplicate sample at line {reader.line_num}")
            seen.add(key)
            if rank not in TRIAL_RANKS:
                continue
            hero = {field: F(row["玩家" + name]) for name, field in HERO.items()}
            monster = {field: F(row["怪物" + name]) for name, field in STATS.items()}
            monster.update(strength=0, intelligence=0)
            if min(*hero.values(), *monster.values()) < 0:
                raise ValueError(f"Negative input at {key}")
            baseline = sample(level, profile, hero, rank, monster)
            for column in RESULTS:
                if baseline[column] != int(row[column]):
                    raise ValueError(f"Baseline mismatch at {key}: {column}")
            rows[key] = hero, monster
    for level in LEVELS:
        for profile in JOBS:
            for rank in RANKS:
                if (level, profile, rank) not in seen:
                    raise ValueError(f"Missing input: {level}, {profile}, {rank}")
            if rows[level, profile, "普通"][0] != rows[level, profile, "首领"][0]:
                raise ValueError(f"Hero changed with rank: {level}, {profile}")
    return rows


def compare(level, profile, rank, hero, monster, scenario, gear, offer, task=None):
    """同一对手只替换三件的点数；耐久为不截整单击时折算的防御前伤害量。"""
    bonus = equipment_bonus(*gear)
    equipped = {field: value + bonus.get(field, 0) for field, value in hero.items()}
    fight = sample(level, profile, equipped, rank, monster)
    row = {"等级": level, "职业曲线": profile, "职业": fight["职业"], "主通道": fight["主通道"],
           "怪物档位": rank, "方案": scenario, "假设主线任务进度": task,
           "本次另交给装任务部位": offer[0], "任务装基础等级": offer[1]}
    row.update({slot + "基础等级": base for slot, base in zip(SLOTS, gear)})
    for name, field in STATS.items():
        row["装备加" + name] = bonus[field]
        row["实装" + name] = equipped[field]
    row["怪物生命"] = monster["hp"]
    row.update({field: fight[field] for field in RESULTS})
    for channel, defense in (("物理", "physicalDefense"), ("魔法", "magicalDefense")):
        row[channel + "等效耐久"] = equipped["hp"] * (1 + equipped[defense] / DEFENSE_SCALE)
    return row


def generate():
    """每个同级锚点给三个静态对照和一个假设按序交任务的对照。"""
    data = read_samples()
    offers = {}
    old = None
    for base, sources in sorted(SOURCES.items()):
        if len(sources) != len(SLOTS) or tuple(sorted(sources)) != sources:
            raise ValueError(f"Invalid schedule for {base}")
        for index, node in enumerate(sources):
            expected = (base,) * index + (old,) * (len(SLOTS) - index)
            if node in offers or not 1 <= node <= TASK_COUNT or entry_gear(node) != expected:
                raise ValueError(f"Invalid task position at {node}")
            offers[node] = SLOTS[index], base
        old = base
    for position, level in enumerate(LEVELS, 1):
        # 只为对照将等级与任务进度对齐；不按角色等级解锁或发放装备。
        bands = sorted(base for base in BANDS if base <= level)
        current = (bands[-1],) * 3
        previous = (bands[-2],) * 3 if len(bands) > 1 else EMPTY
        entry = entry_gear(position)
        plans = {"裸装": EMPTY, "上档+0": previous, "当档+0": current, TASK_PLAN: entry}
        for profile in JOBS:
            for rank in TRIAL_RANKS:
                hero, monster = data[level, profile, rank]
                for scenario, gear in plans.items():
                    task = position if scenario == TASK_PLAN and position <= TASK_COUNT else None
                    yield compare(level, profile, rank, hero, monster, scenario, gear,
                                  offers.get(task, (None, None)), task)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare without writing')
    args = parser.parse_args()
    rows = list(generate())
    keys = {(r["等级"], r["职业曲线"], r["怪物档位"], r["方案"]) for r in rows}
    if len(rows) != len(keys) or len(rows) != 110 * 3 * 2 * 4:
        raise ValueError("Incomplete equipment comparison")
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: display(v) for k, v in row.items()} for row in rows)
    output = Path(__file__).with_suffix('.csv')
    content = stream.getvalue().encode('utf-8')
    if args.check:
        if content != output.read_bytes():
            raise ValueError('Gear CSV differs')
    else:
        output.write_bytes(content)
    print('OK:', len(rows), 'equipment samples')


if __name__ == "__main__":
    main()
