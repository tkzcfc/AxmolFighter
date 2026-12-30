"""普通 PvE 共用随机装备池的离线概率账；--check 只读复算同名 CSV。"""

import argparse
import csv
import io
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

import 满级节奏对照 as pace
from 逐级经验与双路线试算 import CAP, Progress, check


OUTPUT = Path(__file__).with_suffix('.csv')
DRAWS = 3                          # 最终判胜后全队共用的有放回抽数，非每人抽数。
RATES = (F(15, 100), F(25, 100), F(35, 100))  # 单抽生成一件的低、中、高敏感性样本。
TIERS = (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)  # 含下界，末档含 110。
CURRENT = F(80, 100)                # 非首档本档权重；另一个结果只能是直接前档。
SLOTS = {'武器': F(40, 100), '防具': F(35, 100), '首饰': F(25, 100)}  # 单件部位互斥。
QUALITY = {'普通': F(80, 100), '精良': F(17, 100), '稀有': F(3, 100)}  # 单件品质互斥。
COUNTS = (1, 5, 9, 15)             # 分别观察从起点起连续多少场胜局，含末场。


@dataclass(frozen=True)
class Case:
    """合成观察条件。概率系数是条件对照，不是拾取规则或配表字段。"""
    name: str                  # 结果中的唯一场景名。
    size: int                  # 建局真人数，全程不换人。
    share: F                   # 每件生成后本人取得拾取机会的假设概率，含竞争及容量。
    pickup: F = F(1)           # 有机会后实际捡回的条件概率。
    fit: F = F(1)              # 实取后适合本人职业的概率，不含穿戴等级检查。
    wear: bool = False         # 仅压力样本另验穿戴级；不改变生成或得主。
    companion: int = 0         # 混级同队的另一人等级，仅展示；零表示不另列。


@dataclass(frozen=True)
class Entry:
    """一胜的两个独立输入：玩家等级只作穿戴和本人需求对照。"""
    player: int                # 当局入场本人等级，在本局结算升级前记录。
    challenge: int             # 玩法指定的挑战等级，唯一选池档输入。

    def __post_init__(self):
        check(type(self.player) is int and 1 <= self.player <= CAP, 'Invalid player level')
        tier(self.challenge)


CASES = (
    *(Case(f'{n}人等机会', n, F(1, n)) for n in (1, 2, 4)),
    Case('单人漏捡一半', 1, F(1), pickup=F(1, 2)),
    Case('两人仅三分之一适配', 2, F(1, 2), fit=F(1, 3)),
    Case('单人满包', 1, F(0)),
    Case('四人总被抢先', 4, F(0)),
    Case('单人全不适配', 1, F(1), fit=F(0)),
)
WEAR = {1: 1, 10: 10, 90: 90, 100: 100}  # 反例假定这四档定义的 wear 最低等级，不由档号推算。


def tier(level):
    check(type(level) is int and 1 <= level <= CAP, 'Invalid tier input')
    return max(t for t in TIERS if t <= level)


def distribution(challenge):
    """只按挑战等级查相邻档，不读取玩家、队长、队伍、图号或装备需求。"""
    current = tier(challenge)
    if current == TIERS[0]:
        return {current: F(1)}
    return {current: CURRENT, TIERS[TIERS.index(current) - 1]: 1 - CURRENT}


def route(source, strategy):
    """逐步显式试填挑战级 L，重刷沿用同一步；玩家等级只按实际副本经验结转。"""
    steps, rows, _ = source
    plan = {s.level: s.level for s in steps.values()}
    check(set(plan) == set(range(1, CAP)), 'Incomplete challenge plan')
    checkpoints = {}
    with pace.OUTPUT.open(encoding='utf-8', newline='') as stream:
        for r in csv.DictReader(stream):
            if r['节奏'] == '中' and r['路线'] == strategy:
                level = int(r['到达级'])
                check(level not in checkpoints, 'Duplicate duration checkpoint')
                checkpoints[level] = r
    check(tuple(checkpoints) == pace.TARGETS, 'Unexpected duration milestones')
    p = Progress()
    entries, reached = [], {p.level: 0}
    for row in rows:
        node = row['起始级']
        challenge = plan[node]
        count = row['纯刷本步总局数'] if strategy == pace.GRIND else row['不同关数']
        while count > 0 or (strategy == pace.PUSH and node == CAP - 1 and p.level < CAP):
            check(p.level < CAP, 'Route continues after level cap')
            entries.append(Entry(p.level, challenge))
            count -= 1
            p.gold += row['每局固定金币']
            p.dungeon += row['每局经验']
            p.grant(steps, row['每局经验'])
            if p.level not in reached:
                reached[p.level] = len(entries)
                if p.level in checkpoints:
                    cp = checkpoints[p.level]
                    keys = ('成功局', '累计秒', '本级余量', '满级未计', '副本应发经验', '固定金币')
                    check(tuple(int(cp[k]) for k in keys) == (len(entries), elapsed(len(entries)),
                          p.carry, p.excess, p.dungeon, p.gold), f'Checkpoint mismatch at {p.level}')
        if strategy == pace.GRIND:
            check((p.level, p.carry, len(entries)) == (row['到达级'], row['纯刷本步末余量'],
                  row['纯刷累计局数']), 'Grind level mismatch')
    check(len(reached) == CAP, 'Missing entry levels')
    if strategy == pace.GRIND:
        with OUTPUT.with_name('分段用时与转职窗口.csv').open(encoding='utf-8', newline='') as stream:
            segments = [r for r in csv.DictReader(stream) if r['路线'] == strategy and r['用途'] == '分段']
        previous = 1
        for r in segments:
            level = int(r['首次到达级'])
            check(int(r['起始级']) == previous and reached[level] == int(r['累计成功局']) and
                  elapsed(reached[level]) == int(r['累计秒']) and
                  elapsed(reached[level]) - elapsed(reached[previous]) == int(r['本段秒']),
                  f'Segment mismatch at {level}')
            previous = level
        check(previous == CAP and len(segments) == 11, 'Missing grind segments')
    return tuple(entries), reached


@lru_cache(None)
def elapsed(wins):
    """沿用中档纯刷现实时间，整串累计插入失败，起点不是零时用前后差。"""
    if not wins:
        return 0
    ledger = {'成功局': wins, '路线': pace.GRIND}
    return pace.timed(['胜局'] * wins, ledger, '中', pace.PACES['中'])['累计秒']


@lru_cache(None)
def all_slots(chances):
    """逐抽部位互斥，按缺少的部位集合容斥。chances 按相同单抽概率合并抽数。"""
    weights = tuple(SLOTS.values())
    result = F(0)
    for mask in range(1 << len(weights)):
        absent = [w for i, w in enumerate(weights) if mask & (1 << i)]
        term = F((-1) ** len(absent))
        for chance, count in chances:
            term *= (1 - chance * sum(absent)) ** count
        result += term
    check(0 <= result <= 1, 'Invalid joint probability')
    return result


def groups(chances):
    counts = {}
    for chance in chances:
        counts[chance] = counts.get(chance, 0) + DRAWS
    return tuple(counts.items())


def miss(chances, weight):
    result = F(1)
    for chance, count in chances:
        result *= (1 - chance * weight) ** count
    return result


def weapon_stats(row, label, chances, start):
    """按实际顺序累计；只报告窗口内首次命中分位，零机会和不足分位分开。"""
    survival = F(1)
    thresholds = {}
    for n, chance in enumerate(chances, 1):
        previous = survival
        survival *= (1 - chance * SLOTS['武器']) ** DRAWS
        for percent in (50, 90):
            if percent not in thresholds and survival <= 1 - F(percent, 100):
                check(previous > 1 - F(percent, 100), 'Invalid first quantile')
                thresholds[percent] = n
    row[f'个人{label}可穿武器%'] = pct(1 - survival)
    for percent in (50, 90):
        wins = thresholds.get(percent)
        key = f'{label}武器P{percent}'
        row[key + '胜局'] = wins or ('窗口无机会' if survival == 1 else '窗口未达')
        row[key + '中档秒'] = elapsed(start + wins) - elapsed(start) if wins else ''
    return survival


def pct(value):
    with localcontext() as ctx:
        ctx.prec = 14
        return format(Decimal(100 * value.numerator) / Decimal(value.denominator), '.10g')


def sample(case, rate, label, start, entries, goal):
    """固定目标、随挑战本档和随本人需求档分开，穿戴压力只过滤本人可穿事件。"""
    wins = len(entries)
    draws = DRAWS * wins
    collected = rate * case.share * case.pickup
    applicable = collected * case.fit
    pools = [distribution(e.challenge) for e in entries]
    weights = [pool.get(goal, F(0)) for pool in pools]
    eligible = [{t: applicable * w for t, w in pool.items() if not case.wear or e.player >= WEAR[t]}
                for e, pool in zip(entries, pools)]
    any_chance = [sum(pool.values(), F(0)) for pool in eligible]
    fixed = [pool.get(goal, F(0)) for pool in eligible]
    current = [pool.get(tier(e.challenge), F(0)) for e, pool in zip(entries, eligible)]
    personal = [pool.get(tier(e.player), F(0)) for e, pool in zip(entries, eligible)]
    any_group, goal_group = groups(any_chance), groups(fixed)
    weapon = SLOTS['武器']
    row = {
        '场景': case.name, '建局真人': case.size, '单抽生成率%': pct(rate), '窗口': label,
        '起点累计胜局': start, '窗口胜局': wins, '中档累计增量秒': elapsed(start + wins) - elapsed(start),
        '本人首局入场级': entries[0].player, '本人末局入场级': entries[-1].player,
        '首局挑战级': entries[0].challenge, '末局挑战级': entries[-1].challenge,
        '同行对照级': case.companion or '', '另验穿戴级': '是' if case.wear else '否',
        '目标档': goal, '目标档有权重胜局': sum(w > 0 for w in weights),
        '个人机会%': pct(case.share), '有机会后实取%': pct(case.pickup), '实取后职业适配%': pct(case.fit),
        '团队生成期望件': str(draws * rate), '团队零生成%': pct((1 - rate) ** draws),
        '团队至少一武器%': pct(1 - (1 - rate * weapon) ** draws),
        '团队目标档武器%': pct(1 - miss(groups(rate * w for w in weights), weapon)),
        '个人零实取%': pct((1 - collected) ** draws), '个人零可穿件%': pct(miss(any_group, 1)),
        '个人实取武器%': pct(1 - (1 - collected * weapon) ** draws),
        '个人职业适配武器%': pct(1 - (1 - applicable * weapon) ** draws),
        '个人实取目标档武器%': pct(1 - miss(groups(collected * w for w in weights), weapon)),
        '个人任意档三部位齐%': pct(all_slots(any_group)), '个人目标档三部位齐%': pct(all_slots(goal_group)),
        '个人任意档稀有可穿武器%': pct(1 - miss(any_group, weapon * QUALITY['稀有'])),
    }
    any_miss = weapon_stats(row, '任意档', any_chance, start)
    goal_miss = weapon_stats(row, '目标档', fixed, start)
    weapon_stats(row, '随挑战本档', current, start)
    weapon_stats(row, '随本人需求档', personal, start)
    check(any_miss == miss(any_group, weapon) <= goal_miss == miss(goal_group, weapon), 'Weapon mismatch')
    row['个人无可穿武器%'] = pct(any_miss)
    row['仅有错档可穿武器%'] = pct(goal_miss - any_miss)
    return row


def calculate():
    check(sum(SLOTS.values()) == sum(QUALITY.values()) == 1, 'Invalid weights')
    for level in range(1, CAP + 1):
        check(sum(distribution(level).values()) == 1, 'Tier weights must sum to one')
    check(distribution(9) == {1: 1} and distribution(10)[1] == 1 - CURRENT and
          distribution(100) == distribution(CAP), 'Tier boundary error')
    for rate in RATES:
        # 一胜恰好三抽，三类都拿到只能是三个部位的六种排列。
        check(all_slots(((rate, DRAWS),)) == 6 * rate**3 * SLOTS['武器'] * SLOTS['防具'] * SLOTS['首饰'],
              'Single-win joint probability mismatch')
    source = pace.inputs()
    entries, reached = route(source, pace.GRIND)
    push, push_reached = route(source, pace.PUSH)
    check(push[9] == Entry(player=7, challenge=10) and push_reached[10] == 13,
          'Expected challenge ahead of player on tenth win')
    print('Push win 10:', push[9], 'Grind 10/20/100/cap:', [reached[i] for i in (10, 20, 100, CAP)])
    rows = []
    for case in CASES:
        for rate in RATES:
            for goal, stop in ((1, 10), (10, 20), (20, 30), (100, CAP)):
                start = reached[goal]
                window = reached[stop] - start
                check(all(tier(e.challenge) == goal for e in entries[start:reached[stop]]), 'Tier drift')
                for wins in sorted(set((*COUNTS, window))):
                    check(wins <= window, 'Requested observation exceeds tier')
                    rows.append(sample(case, rate, f'{goal}级起', start, entries[start:start + wins], goal))
            for level in (10, 20, 100, CAP):
                rows.append(sample(case, rate, f'建角至{level}级', 0, entries[:reached[level]], tier(level)))
            for goal in (1, 10):
                rows.append(sample(case, rate, f'建角至20级看{goal}档', 0, entries[:reached[20]], goal))
    for rate in RATES:
        for wins in COUNTS:
            back = sample(Case('100级回刷挑战1', 1, F(1)), rate, '固定压力', 0, (Entry(100, 1),) * wins, 100)
            high = sample(Case('混队看100级', 2, F(1, 2), wear=True, companion=9), rate,
                          '固定压力', 0, (Entry(100, 100),) * wins, 100)
            low = sample(Case('混队看9级', 2, F(1, 2), wear=True, companion=100), rate,
                         '固定压力', 0, (Entry(9, 100),) * wins, 100)
            check(high['团队目标档武器%'] == low['团队目标档武器%'] and
                  high['个人实取目标档武器%'] == low['个人实取目标档武器%'] and
                  low['个人任意档可穿武器%'] == back['团队目标档武器%'] == '0', 'Mixed party mismatch')
            rows.extend((back, high, low))
        for wear in (False, True):
            case = Case('推图另验穿戴' if wear else '推图不设穿戴级', 1, F(1), wear=wear)
            rows.append(sample(case, rate, '单看第10胜', 9, push[9:10], 10))
            rows.append(sample(case, rate, '推图至10级', 0, push[:push_reached[10]], 10))
    check(len({(r['场景'], r['单抽生成率%'], r['窗口'], r['窗口胜局']) for r in rows}) == len(rows) == 648,
          'Duplicate result key')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing')
    args = parser.parse_args()
    rows = calculate()
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = buf.getvalue().encode('utf-8')
    if args.check:
        check(data == OUTPUT.read_bytes(), 'Equipment probability CSV differs')
    else:
        OUTPUT.write_bytes(data)
    print('OK:', len(rows), 'equipment probability samples')


if __name__ == '__main__':
    main()
