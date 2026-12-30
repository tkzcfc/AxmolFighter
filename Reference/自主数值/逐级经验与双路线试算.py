"""普通 PvE 离线样本。无参数重算同名 CSV；--check 只比对，不写文件。"""

import argparse
import csv
import io
from dataclasses import dataclass
from pathlib import Path


# 试算输入。金额仅从已有金币样本取；时间和任务扰动不重定价、不重算升级线。
CAP = 110                         # 角色暂定上限，含本级；没有上限到下一级的步骤。
STARTS = (1, *range(10, CAP, 10))  # 各段首任务最低等级，最后一段通向上限。
WIDTH = 30                        # 每经过多少个升级步骤，各步再多一张不同的图。
FIRST_XP = 100                    # 第一步每局有效通关的整数经验点。
XP_RISE = 10                      # 每向后一步，关卡固定经验增加的点数。
TARGET_PCT = 160                  # 阈值占本步不同图各打一遍所得经验的百分数。
TASK_PCT = 60                     # 一次交付额外给上述通关经验的百分数，独立于阈值。
STRESS_PCT = 56                   # 压力样本只降任务占比；检验补图经验能否掩盖缺口。
PRICE_SECONDS = 180               # 关卡定价的标准整轮秒数，对应金币表已有列。
RUN_SECONDS = 180                 # 实际一轮假设秒数，含进出、战斗、过门、拾取和回城。
ACCEPT = 10                       # 每步额外接取、出发准备秒数。
SUBMIT = 20                       # 末关回城后往返与交付额外秒数。
HANDOFF = ACCEPT + SUBMIT         # 每步的实际交接成本，非每局收取。
DAILY = (30, 60, 90)              # 每日可用分钟，整局与整次交接分别不可拆。
JUMP_FROM = 8                     # 跳级样本的起点，未接任务、未通任何图、本级余量零。
JUMP_TO = 32                      # 一笔假设经验到账的目标级，升完余量零。
GOLD = Path(__file__).with_name('金币与基础强化试算.csv')
OUTPUT = Path(__file__).with_suffix('.csv')


def check(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Step:
    """一条候选升级步骤。关序只用于本次普通难度样本，非 Copy 编号。"""
    level: int       # 步骤起始级；作为预算索引，不是入图门槛。
    segment: int     # 所属主线段的最低等级；同段内只串联该段任务。
    first: int       # 本步首个不同关卡的全程序号，从 1 起。
    count: int       # 依次要过的不同关数，至少一关。
    xp: int          # 该组任一图首过和复刷的每局应发经验点。
    task: int        # 本步末关后成功交付的一次性额外经验点。
    need: int        # 从本级升一级要消耗的完整点数，不扣结转。
    tier: int        # 离线给这组图指定的经济档，不按实际角色等级选。
    gold: int        # 查表得出的每次合格通关固定金币，假设全到账。

    @property
    def last(self):
        return self.first + self.count - 1


def task_points(count, xp, percent):
    return count * xp * percent // 100


def make_steps():
    prices = {}
    with GOLD.open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            tier, amount = int(row['level']), int(row[f'gold{PRICE_SECONDS}s'])
            check(tier not in prices and amount > 0, f'Invalid gold tier {tier}')
            prices[tier] = amount
    check(set(prices) == set(range(1, CAP + 1)), 'Incomplete gold tiers')
    steps = {}
    first = 1
    for level in range(1, CAP):
        count = 1 + (level - 1) // WIDTH
        xp = FIRST_XP + XP_RISE * (level - 1)
        need = count * xp * TARGET_PCT // 100
        task = task_points(count, xp, TASK_PCT)
        check(min(xp, need, task) > 0, f'Invalid experience at {level}')
        tier = level  # 明确配对的是样本步骤和档位；跳级后仍读原关档位。
        steps[level] = Step(level, max(s for s in STARTS if s <= level), first,
                            count, xp, task, need, tier, prices[tier])
        first += count
    return steps


@dataclass
class Progress:
    """某一角色的独立试算账；未通图时不得凭等级推进关序。"""
    level: int = 1      # 当前已达等级。
    carry: int = 0      # 本级余量，满级为零。
    excess: int = 0     # 满级未计点数累计，不折换、不储备。
    cleared: int = 0    # 本人同难度从首关起连续通关的末序，零表示没通图。
    runs: int = 0       # 有效通关总局数，含重玩。
    gold: int = 0       # 只含实际通关的累计固定金币。
    dungeon: int = 0    # 副本累计应发点数，含满级未计部分。
    quests: int = 0     # 成功交付累计应发点数，不含跳级输入。

    def grant(self, steps, points):
        check(points > 0, 'Expected positive experience')
        self.carry += points
        while self.level < CAP and self.carry >= steps[self.level].need:
            self.carry -= steps[self.level].need
            self.level += 1
        if self.level == CAP:
            self.excess += self.carry
            self.carry = 0

    def clear(self, steps, step, number):
        check(step.first <= number <= step.last and number <= self.cleared + 1,
              f'Cannot enter map {number} after {self.cleared}')
        self.cleared = max(self.cleared, number)
        self.runs += 1
        self.gold += step.gold
        self.dungeon += step.xp
        self.grant(steps, step.xp)

    def advance(self, steps, step, quest):
        check(self.cleared + 1 == step.first, 'Missing or repeated map')
        if quest:
            check(self.level >= step.segment, f'Locked segment {step.segment}')
        for number in range(step.first, step.last + 1):
            self.clear(steps, step, number)
        if quest:
            self.quests += step.task
            self.grant(steps, step.task)


def days(blocks, minutes):
    """按实际顺序装入每天，放不下的完整动作挪到次日，余时不用。"""
    budget = minutes * 60
    day, used = 1, 0
    for seconds in blocks:
        check(0 <= seconds <= budget, 'Action exceeds daily time budget')
        if used + seconds > budget:
            day, used = day + 1, 0
        used += seconds
    return day


def compare(steps):
    main, grind = Progress(), Progress()
    blocks = []
    total = 0
    rows = []
    for level, step in steps.items():
        before = grind.carry
        check(main.level == grind.level == level, f'Unexpected starting level {level}')
        main.advance(steps, step, True)
        gap = step.need - step.count * step.xp - step.task
        check(gap == 0, f'Level {level}: one-pass deficit (+) or surplus (-) {gap} XP')
        blocks.extend([ACCEPT] + [RUN_SECONDS] * step.count + [SUBMIT])
        grind.advance(steps, step, False)
        repeats = 0
        while grind.level == level:
            grind.clear(steps, step, step.last)
            repeats += 1
        runs = step.count + repeats
        check(runs == (step.need - before + step.xp - 1) // step.xp,
              f'Unexpected run count at {level}')
        total += step.need
        for p in (main, grind):
            check(p.level == level + 1 and p.cleared == step.last and
                  p.dungeon + p.quests == total + p.carry + p.excess,
                  f'Ledger mismatch at {level}')
        row = {
            '起始级': level, '到达级': level + 1, '段首级': step.segment,
            '升级所需': step.need, '到达起始级累计所需': total - step.need, '到达级累计所需': total,
            '首关序': step.first, '末关序': step.last, '不同关数': step.count,
            '每局经验': step.xp, '每步任务额外经验': step.task, '经济档': step.tier,
            '定价标准秒': PRICE_SECONDS, '每局固定金币': step.gold, '每局实际秒': RUN_SECONDS,
            '交接秒': HANDOFF, '主线本步局数': step.count, '主线本步副本经验': step.count * step.xp,
            '主线本步秒': step.count * RUN_SECONDS + HANDOFF, '主线本步金币': step.count * step.gold,
            '主线累计局数': main.runs, '主线累计副本经验': main.dungeon, '主线累计任务经验': main.quests,
            '主线累计秒': sum(blocks), '主线累计金币': main.gold, '主线累计打造预算上界': main.gold * 4 // 5,
            '纯刷上步结转': before, '纯刷本步重刷局数': repeats, '纯刷本步总局数': runs,
            '纯刷本步应发经验': runs * step.xp, '纯刷本步实计经验': step.need + grind.carry - before,
            '纯刷本步末余量': grind.carry, '纯刷满级未计': grind.excess,
            '纯刷本步秒': runs * RUN_SECONDS, '纯刷本步金币': runs * step.gold,
            '纯刷累计局数': grind.runs, '纯刷累计应发经验': grind.dungeon,
            '纯刷累计秒': grind.runs * RUN_SECONDS, '纯刷累计金币': grind.gold,
        }
        for minutes in DAILY:
            row[f'主线每日{minutes}分到达日'] = days(blocks, minutes)
            row[f'纯刷每日{minutes}分到达日'] = days([RUN_SECONDS] * grind.runs, minutes)
        rows.append(row)
    return rows


def jump_trial(steps):
    p = Progress(level=JUMP_FROM)
    jump = sum(steps[i].need for i in range(JUMP_FROM, JUMP_TO))
    p.grant(steps, jump)
    start = steps[p.level].segment
    check((p.level, p.carry, p.cleared) == (JUMP_TO, 0, 0), 'Invalid jump')
    try:
        p.clear(steps, steps[start], steps[start].first)
    except ValueError as e:
        print('Expected rejection:', e)
    else:
        raise ValueError('Expected locked target map')
    print('Jump XP:', jump, 'entry map:', steps[start].first)
    for level in range(1, start):
        p.advance(steps, steps[level], False)
    check(p.quests == 0 and p.cleared == steps[start].first - 1, 'Invalid catch-up')
    print('Catch-up:', p, 'seconds:', p.runs * RUN_SECONDS)
    catch_up = p.dungeon
    # 独立压力账：不把补图经验用于预算；不改真实到账、不设第二份通关记录。
    budget = stress = 0
    first_gap = None
    capped = False
    for level in range(start, CAP):
        step = steps[level]
        cost = step.need if level >= JUMP_TO else 0
        budget += step.count * step.xp + step.task - cost
        stress += step.count * step.xp + task_points(step.count, step.xp, STRESS_PCT) - cost
        check(budget >= 0, f'Shortfall without catch-up XP at {level}: {-budget}')
        if first_gap is None and stress < 0:
            first_gap = (level + 1, -stress)
        if level + 1 in STARTS or level + 1 == CAP:
            print('Stress target:', level + 1, 'no catch-up:', stress, 'with catch-up:', stress + catch_up)
        if capped:
            continue
        p.advance(steps, step, True)
        if level == start or level == JUMP_TO - 1 or level + 1 in STARTS or p.level == CAP:
            print('After step', level, p, 'margin without catch-up:', budget)
        if p.level == CAP:
            capped = True
            print('First cap after step:', level, 'seconds:',
                  p.runs * RUN_SECONDS + (level - start + 1) * HANDOFF)
            check(p.quests == sum(s.task for s in steps.values() if start <= s.level <= level),
                  'Invalid jump tasks')
    print('First stressed miss (target, deficit):', first_gap, 'base cap margin:', budget)
    check(capped and p.dungeon + p.quests - p.excess == sum(steps[i].need for i in range(JUMP_TO, CAP)),
          'Invalid jump ledger')


def self_test(steps, rows):
    check(len(rows) == CAP - 1 and rows[-1]['到达级'] == CAP, 'Incomplete curve')
    full = rows[-1]['到达级累计所需']
    p = Progress()
    p.grant(steps, full - 1)
    check((p.level, p.carry) == (CAP - 1, steps[CAP - 1].need - 1), 'Invalid pre-cap')
    p.grant(steps, 1)
    check((p.level, p.carry, p.excess) == (CAP, 0, 0), 'Invalid exact cap')
    p.grant(steps, 7)
    check((p.level, p.carry, p.excess) == (CAP, 0, 7), 'Invalid capped grant')
    # 推图优先的纯刷反例：无新增等级门槛时，不必每步停在末图刷级。
    fast = Progress()
    for step in steps.values():
        fast.advance(steps, step, False)
    while fast.level < CAP:
        fast.clear(steps, step, step.last)
    print('Push first:', fast, 'seconds:', fast.runs * RUN_SECONDS)
    stress = sum(s.count * s.xp + task_points(s.count, s.xp, STRESS_PCT) - s.need
                 for s in steps.values() if s.segment == STARTS[0])
    print('First segment stressed margin:', stress)
    jump_trial(steps)
    print('Level, required XP, runs (main/grind), seconds (main/grind), gold (main/grind), grind carry, excess')
    for row in rows:
        if row['到达级'] in (*STARTS, CAP):
            print(row['到达级'], *(row[k] for k in ('到达级累计所需', '主线累计局数', '纯刷累计局数',
                  '主线累计秒', '纯刷累计秒', '主线累计金币', '纯刷累计金币', '纯刷本步末余量', '纯刷满级未计')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify existing CSV without writing')
    args = parser.parse_args()
    steps = make_steps()
    rows = compare(steps)
    self_test(steps, rows)
    text = io.StringIO(newline='')
    writer = csv.DictWriter(text, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = text.getvalue().encode('utf-8')
    if args.check:
        check(OUTPUT.read_bytes() == data, 'CSV differs from calculated rows')
    else:
        OUTPUT.write_bytes(data)
    print(f'OK: {len(rows)} steps')


if __name__ == '__main__':
    main()
