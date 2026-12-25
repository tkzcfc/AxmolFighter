"""可选的阶段 19 配置核对；不读取游戏、C++ 实现或生成报表作为期望值。Python 3.10+。"""

import argparse
import csv
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from functools import cache
from io import StringIO
from json import loads
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent
CHECK = run_path(str(ROOT / '核对.py'))
raw = cache(CHECK['raw'])
amounts = CHECK['amounts']
stats = CHECK['stats']

GOLD, ATTACK, DEFENSE, DEVICE, STONE = EQUIPMENT_ITEMS = (18000, 10010, 10011, 10020, 11271)
WALLET, XP = 18002, 18003
MAX_ENHANCEMENT = 380
DEFAULT_LEVEL_CAP, = loads(raw('world_config')[223]['value'])
MAX_INPUT = 10**12
MILESTONE_DAYS = {1, 3, 7, 15, 30}
RESOURCE_NAMES = ('金币', '攻击因子', '防御因子', '突破装置', '强化突破石')


@dataclass(frozen=True)
class Economy:
    vip: int = 0
    floor: int = 0
    gm: int = 1
    minutes: int = 0
    quick: int = 0
    meals: int = 0
    makeup: int = 0
    buys: int = 0
    regen: int = 0
    tasks: int = 0
    points: int = 0
    cap: int | None = None
    online: int = 0
    shakes: int = 0


@dataclass(frozen=True)
class Scenario:
    name: str
    economy: Economy
    days: int = 30
    levelcap: int = DEFAULT_LEVEL_CAP
    extraexp: int = 0
    devices: int = 0
    stones: int = 0
    wallet: int = 0


DAILY = dict(meals=2, tasks=10, points=160, online=60, shakes=1)
AFK = dict(DAILY, floor=100, minutes=720, quick=1)


def profiles(days=30):
    return (Scenario('仅主线', Economy(meals=2), days),
            Scenario('日常', Economy(**DAILY), days),
            Scenario('挂机', Economy(**AFK), days),
            Scenario('挂机＋材料', Economy(**AFK), days, devices=8))


def custom(days=1, **options):
    economy = {f.name: options.pop(f.name) for f in fields(Economy) if f.name in options}
    return Scenario('自定义', Economy(**economy), days, **options)


@dataclass(frozen=True)
class Budget:
    panel: int
    stamina: int
    daily_xp: int
    active_xp: int
    gold: int
    atk: int
    defense: int
    income: int
    spend: int
    diamond: int
    breakdown: tuple = ()


class Rejected(ValueError):
    pass


def bound(name, n, low, high):
    if not low <= n <= high:
        raise Rejected(f'{name} must be in [{low}, {high}]: {n}')


@cache
def economy_budget(e):
    for key, high in dict(vip=15, floor=1500, minutes=10080, online=1440, points=10000,
                          regen=1000000, tasks=int(raw('other_level_guide')[1]['up_ceil'])).items():
        bound(key, getattr(e, key), 0, high)
    bound('gm', e.gm, 1, 4)
    if e.cap is not None:
        bound('cap', e.cap, 0, 1000000000)
    if (e.minutes or e.quick) and not e.floor:
        raise Rejected('positive floor required for idle or quick earnings')

    world = {k: loads(raw('world_config')[k]['value']) for k in (108, 187, 188, 189, 326, 327, 328)}
    meal_limit = len(world[187]) // 2
    bound('meals', e.meals, 0, meal_limit)
    bound('makeup', e.makeup, 0, meal_limit - e.meals)
    times = raw('config_system_times')
    for name, key, column in (('buys', 12, 'buy_count'), ('quick', 6, 'count'), ('shakes', 14, 'count')):
        bound(name, getattr(e, name), 0, loads(times[key][column])[e.vip])

    assert (world[188][0], world[189][0]) == (18006, WALLET)
    assert set(loads(times[12]['buy_count_consume_id'])[:e.buys]) <= {WALLET}
    assert set(loads(times[6]['count_consume_id'])[:e.quick]) <= {WALLET}
    makeup_cost = e.makeup * world[189][1]
    buy_cost = sum(loads(times[12]['buy_count_consume_count'])[:e.buys])
    quick_cost = sum(loads(times[6]['count_consume_count'])[:e.quick])
    spend = makeup_cost + buy_cost + quick_cost
    stamina = (e.meals + e.makeup) * world[188][1] + e.buys * world[108][0] + e.regen
    panel_base, = {int(r['power_maxnum']) for r in raw('other_exp').values()}
    panel = panel_base + int(raw('other_vip')[e.vip]['power'])

    tasks = [amounts(raw('other_task')[int(r['task_id'])], 'task_gift', 'task_gift_num')
             for r in raw('other_dailytask').values()]
    assert all(t == tasks[0] for t in tasks)
    daily_xp = e.tasks * tasks[0][XP]
    activity_preview = sum(int(r['award_count']) for r in raw('other_daily_liveness_reward').values()
                           if int(r['locate_point']) <= e.points and int(r['award_id']) == XP)
    active_xp = activity_preview if e.cap is None else min(activity_preview, e.cap)
    income = Counter()
    for r in raw('other_everyday_online_task').values():
        if int(r['online_time']) <= e.online:
            income[int(r['award_id'])] += int(r['award_count'])
    online_gold, online_wallet = income[GOLD], income[WALLET]
    daily_gold = e.tasks * tasks[0][GOLD]
    shakes = [raw('other_coin_tree')[i] for i in range(1, e.shakes + 1)]
    shake_gold = sum(int(r['coin']) for r in shakes)
    diamond = sum(loads(r['diamond'])[e.vip] for r in shakes)
    interval = world[326][0]
    idle = min(e.minutes * 60, world[327][e.gm-1] * 3600) // interval
    one_quick = world[328][0] * 3600 // interval
    fast = e.quick * one_quick
    per_segment = amounts(raw('other_limit')[e.floor], 'afk_gains', 'afk_gains_num')
    afk_gold, quick_gold = idle * per_segment[GOLD], fast * per_segment[GOLD]
    afk_wallet, quick_wallet = idle * per_segment[WALLET], fast * per_segment[WALLET]
    bonus = int(raw('other_vip')[e.vip]['limit_profit'])
    quick_preview = e.quick * ((one_quick * per_segment[GOLD] * bonus + 99) // 100)
    breakdown = (
        ('购体支出18002', buy_cost), ('补餐支出18002', makeup_cost), ('在线金币', online_gold),
        ('日常金币', daily_gold), ('存钱罐金币', shake_gold), ('挂机段数', idle),
        ('快挂支出18002', quick_cost), ('挂机金币', afk_gold), ('快挂金币', quick_gold),
        ('快挂额外金币预览', quick_preview), ('快挂段数', fast), ('活跃经验预览', activity_preview),
        ('在线18002', online_wallet), ('挂机18002', afk_wallet), ('快挂18002', quick_wallet),
    )
    return Budget(panel, stamina, daily_xp, active_xp, online_gold + daily_gold + shake_gold + afk_gold + quick_gold,
                  (idle + fast) * per_segment[ATTACK], (idle + fast) * per_segment[DEFENSE],
                  online_wallet + afk_wallet + quick_wallet, spend, diamond, breakdown)


@dataclass(frozen=True)
class Stage:
    copy: int
    stage: int
    gates: dict
    stamina: int
    xp: int
    coin: int
    level: int
    recommend: int


@dataclass(frozen=True)
class Task:
    key: int
    level: int
    target: int | None
    xp: int
    wallet: int


@cache
def story():
    copies, stages = raw('map_copy_main'), raw('map_stage')
    # 系统 151 的开放级来自配置；主线普通档按入口说明不设难度锁。
    system_level = int(raw('other_openfunction')[151]['open_lv'])
    route = []
    for chapter in loads(raw('map_province')[1]['stage_chapter_id'])[0]:
        for copy in loads(raw('map_chapter')[chapter]['main_copys']):
            c = copies[copy]
            sid = int(c['stage_id'])
            s = stages[sid]
            gates = dict(zip(loads(c['unlock_type']), loads(c['unlock_value']), strict=True))
            assert gates.keys() <= {1, 2, 4}, (copy, gates)
            route.append(Stage(copy, sid, gates, int(s['cost_strength']), int(s['exp']), int(s['coin']),
                               max(system_level, gates.get(2, 1)), int(c['recommend_fighting'])))
    assert len({s.copy for s in route}) == len({s.stage for s in route}) == len(route) == 362
    assert all((s.stamina, s.xp, s.coin) == (5, 400, 0) for s in route)
    prior = set()
    exceptions = []
    for previous, s in zip([None] + route, route):
        if 4 in s.gates:
            assert s.gates[4] in prior, s
            if s.gates[4] != previous.copy:
                exceptions.append((s.copy, s.gates[4]))
        prior.add(s.copy)
    assert exceptions == [(1406, 805)]

    task_rows = {k: r for k, r in raw('other_task').items() if int(r['task_type']) == 1}
    successor = {int(r['task_open_prev_id']): k for k, r in task_rows.items()}
    assert len(successor) == len(task_rows)
    chain = []
    task_keys = set()
    k = 0
    while k in successor:
        k = successor[k]
        assert k not in task_keys, k
        task_keys.add(k)
        r = task_rows[k]
        target = None
        if (int(r['end_type']) == 3 and int(r['task_param_special']) in (109, 110, 111)
                and int(r['pass_count']) == 1):
            [(target, required)] = loads(r['task_param'])
            assert required == 1, k
        rewards = amounts(r, 'task_gift', 'task_gift_num')
        chain.append(Task(k, int(r['task_open_level']), target, rewards[XP], rewards[WALLET]))
    assert task_keys == task_rows.keys()
    refs = {s.gates[1] for s in route if 1 in s.gates}
    assert refs <= task_keys
    last = max(i for i, t in enumerate(chain) if t.key in refs)
    in_scope, out_of_scope = chain[:last+1], chain[last+1:]
    assert len(refs) == 75 and (in_scope[-1].key, out_of_scope[0].key) == (117, 36)
    assert all(t.target is None or t.target in {s.stage for s in route} for t in in_scope)
    return route, in_scope, out_of_scope


@cache
def equipment():
    costs = defaultdict(Counter)
    attrs = defaultdict(Counter)
    parts = defaultdict(set)
    for r in raw('item_equip_intensify').values():
        lo, hi = loads(r['intensify_level'])
        if lo >= MAX_ENHANCEMENT:
            continue
        p = int(r['part'])
        assert lo == hi and p not in parts[lo], (lo, p)
        parts[lo].add(p)
        costs[lo+1].update(amounts(r, 'item_id', 'item_num'))
        attrs[lo+1].update(amounts(r, 'intensify_attribute_type', 'intensify_attribute_value'))
    for level in range(MAX_ENHANCEMENT):
        assert parts[level] == set(range(1, 9)), level
    for r in raw('item_equip_breach').values():
        lo = int(r['breach'])
        if lo < MAX_ENHANCEMENT:
            for item, qty in amounts(r, 'material', 'material_num').items():
                costs[lo+1][item] += len(parts[lo]) * qty
    result = [(Counter(), (0, 0, 0))]
    for level in range(1, MAX_ENHANCEMENT+1):
        assert costs[level].keys() <= set(EQUIPMENT_ITEMS), (level, costs[level])
        result.append((costs[level], stats(attrs[level])))
    assert tuple(sum(cost[item] for cost, _ in result) for item in (GOLD, DEVICE, STONE)) == (289511400, 2400, 144)
    return result


@cache
def experience():
    bars = {k: int(r['exp']) for k, r in raw('other_exp').items()}
    cumulative = {1: 0}
    for k in range(1, len(bars)):
        cumulative[k+1] = cumulative[k] + bars[k]
    return bars, cumulative


@dataclass(frozen=True)
class Day:
    profile: str
    number: int
    level: int
    xp: int
    xp_bar: int
    discarded_xp: int
    extra_xp: int
    stage_xp: int
    task_xp: int
    stage_coin: int
    task_wallet: int
    wallet: int
    stamina: int
    spent_stamina: int
    discarded_stamina: int
    cleared: int
    last_copy: int | None
    next_stage: Stage | None
    last_task: int | None
    active_task: int | None
    stage_blocks: frozenset
    enhancement: int
    enhancement_blocks: frozenset
    resources: Counter
    spent: Counter
    standard: tuple
    enhancement_stats: tuple
    budget: Budget
    events: tuple


def simulation(scenario):
    route, chain, _ = story()
    equip = equipment()
    bars, cumulative = experience()
    standard = raw('entity_fight_value')
    bound('days', scenario.days, 1, 365)
    bound('levelcap', scenario.levelcap, 1, DEFAULT_LEVEL_CAP)
    for key in ('extraexp', 'devices', 'stones', 'wallet'):
        bound(key, getattr(scenario, key), 0, MAX_INPUT)
    budget = economy_budget(scenario.economy)
    if budget.diamond:
        raise Rejected('diamond-priced shakes are not modeled')

    stamina = xp = cleared = task_index = enhancement = 0
    level, wallet = 1, scenario.wallet
    resources = Counter({item: 0 for item in EQUIPMENT_ITEMS})
    cleared_copies, cleared_stages, completed_tasks = set(), set(), set()
    daily_items = Counter({GOLD: budget.gold, ATTACK: budget.atk, DEFENSE: budget.defense,
                           DEVICE: scenario.devices, STONE: scenario.stones})
    for day in range(1, scenario.days+1):
        if wallet < budget.spend:
            raise Rejected(f'day {day}: closing 18002 balance {wallet} cannot cover {budget.spend}')
        old_stamina, old_wallet, old_resources = stamina, wallet, resources.copy()
        old_xp = cumulative[level] + xp
        wallet += budget.income - budget.spend
        stamina += budget.stamina
        resources.update(daily_items)
        discarded_xp = spent_stamina = stage_xp = stage_coin = task_xp = task_wallet = 0
        events = []

        def gain_xp(n):
            nonlocal xp, level, discarded_xp
            xp += n
            while level < scenario.levelcap and xp >= bars[level]:
                xp -= bars[level]
                level += 1
                events.append(('level', level))
            if xp > bars[level]:
                assert level == scenario.levelcap
                discarded_xp += xp - bars[level]
                xp = bars[level]

        def redeem_reachable():
            nonlocal task_index, task_xp, task_wallet, wallet
            while task_index < len(chain):
                t = chain[task_index]
                if level < t.level or (t.target is not None and t.target not in cleared_stages):
                    break
                assert t.key not in completed_tasks
                completed_tasks.add(t.key)
                events.append(('task', t.key, t.xp, t.wallet))
                task_xp += t.xp
                task_wallet += t.wallet
                wallet += t.wallet
                gain_xp(t.xp)
                task_index += 1

        def active_task():
            if task_index < len(chain) and level >= chain[task_index].level:
                return chain[task_index].key
            return None

        def blocked(stage):
            if stage is None:
                return frozenset()
            gates = stage.gates
            return frozenset(k for k, unmet in (
                ('task', 1 in gates and gates[1] != active_task() and gates[1] not in completed_tasks),
                ('level', level < stage.level),
                ('copy', 4 in gates and gates[4] not in cleared_copies),
                ('stamina', stamina < stage.stamina),
            ) if unmet)

        gain_xp(budget.daily_xp + budget.active_xp + scenario.extraexp)
        redeem_reachable()
        while cleared < len(route):
            stage = route[cleared]
            if blocked(stage):
                break
            events.append(('clear', stage.copy, stage.stage))
            assert stage.copy not in cleared_copies and stage.stage not in cleared_stages
            cleared_copies.add(stage.copy)
            cleared_stages.add(stage.stage)
            cleared += 1
            stamina -= stage.stamina
            spent_stamina += stage.stamina
            stage_xp += stage.xp
            stage_coin += stage.coin
            resources[GOLD] += stage.coin
            gain_xp(stage.xp)
            redeem_reachable()

        next_stage = route[cleared] if cleared < len(route) else None
        stage_blocks = blocked(next_stage)
        discarded_stamina = max(0, stamina - budget.panel)
        stamina -= discarded_stamina
        spent = Counter({item: 0 for item in EQUIPMENT_ITEMS})
        enhancement_blocks = frozenset()
        while enhancement < MAX_ENHANCEMENT:
            price, _ = equip[enhancement+1]
            enhancement_blocks = frozenset(item for item, n in price.items() if resources[item] < n)
            if enhancement_blocks:
                break
            spent.update(price)
            resources.subtract(price)
            enhancement += 1

        assert old_xp + budget.daily_xp + budget.active_xp + scenario.extraexp + stage_xp + task_xp == (
            cumulative[level] + xp + discarded_xp)
        assert old_wallet + budget.income + task_wallet == wallet + budget.spend
        assert old_stamina + budget.stamina == stamina + spent_stamina + discarded_stamina
        for item in EQUIPMENT_ITEMS:
            stage_income = stage_coin if item == GOLD else 0
            assert old_resources[item] + daily_items[item] + stage_income == resources[item] + spent[item]
            assert resources[item] >= 0

        yield Day(scenario.name, day, level, xp, bars[level], discarded_xp, scenario.extraexp,
                  stage_xp, task_xp, stage_coin, task_wallet, wallet, stamina, spent_stamina,
                  discarded_stamina, cleared, route[cleared-1].copy if cleared else None, next_stage,
                  chain[task_index-1].key if task_index else None, active_task(), stage_blocks,
                  enhancement, enhancement_blocks, resources.copy(), spent,
                  tuple(int(standard[level][c]) for c in ('atk', 'def', 'hp', 'fight_value')),
                  equip[enhancement][1], budget, tuple(events))


def expect_rejected(scenario, reason):
    count = 0
    try:
        for _ in simulation(scenario):
            count += 1
    except Rejected as exc:
        assert reason in str(exc), (scenario, str(exc), reason)
        return count
    raise AssertionError((scenario, 'accepted unexpectedly'))


def default_checks():
    # 与阶段 18 的独立默认预算互证；不从其生成收支账本读取期望。
    baseline = CHECK['resource_budgets']()
    for scene, config in (('日常', DAILY), ('挂机', AFK)):
        row = baseline[scene, 0]
        b = economy_budget(Economy(**config))
        assert tuple(getattr(b, f.name) for f in fields(Budget) if f.name != 'breakdown') == tuple(row[k] for k in (
            '面板上限', '毛体力', '日常经验', '活跃经验', '基础金币合计', '攻击因子', '防御因子',
            '收入18002', '支出18002', '存钱罐标价diamond'))

    expected = ((19, 13610, 42, 510, 0, 24588), (48, 32860, 122, 1310, 0, 62588),
                (48, 32860, 122, 1310, 20, 112988), (48, 32860, 122, 1310, 100, 112988))
    traces = tuple(list(simulation(s)) for s in profiles())
    for trace, end in zip(traces, expected, strict=True):
        assert [d.number for d in trace] == list(range(1, 31))
        d = trace[-1]
        assert (d.level, d.xp, d.cleared, d.last_copy, d.enhancement, d.wallet) == end, d
        assert (d.stamina, d.discarded_stamina) == (150, 200), d
    gate_stage = next(s.stage for s in story()[0] if s.copy == 601)
    for trace, first in zip(traces, (None, 8, 8, 8), strict=True):
        assert next((d.number for d in trace if ('level', 30) in d.events), None) == first
        assert next((d.number for d in trace if ('clear', 601, gate_stage) in d.events), None) == first
    return traces


def controlled_checks():
    cases = {}

    def run(**options):
        trace = list(simulation(custom(**options)))
        cases[tuple(options.items())] = trace
        return trace

    a, b, c, d, e, f, *_ = run(days=8, regen=5)
    assert a.events == (('task', 1, 0, 0), ('clear', 101, 40101), ('level', 2))
    assert (a.active_task, a.last_task, a.task_wallet, a.wallet) == (2, 1, 0, 0)
    assert b.events == (('clear', 102, 40102), ('level', 3), ('task', 2, 0, 18888))
    assert (b.task_xp, b.task_wallet, b.wallet) == (0, 18888, 18888)
    assert (c.last_copy, c.task_xp, c.task_wallet, c.wallet) == (103, 0, 0, 18888)
    assert d.events == (('clear', 104, 40104), ('level', 5), ('task', 3, 1000, 500), ('level', 6))
    assert (d.task_xp, d.task_wallet, d.wallet) == (1000, 500, 19388)
    assert (e.last_copy, e.task_xp, e.task_wallet, e.wallet) == (105, 0, 0, 19388)
    assert (f.last_copy, f.task_xp, f.task_wallet, f.wallet) == (107, 6000, 1000, 20388)

    before, = run(days=1, regen=400, extraexp=238069)
    exact, = run(days=1, regen=400, extraexp=238070)
    assert (before.level, before.xp, before.xp_bar, before.cleared, before.next_stage.copy,
            before.stage_blocks, before.stamina, before.discarded_stamina) == (
                29, 30029, 30030, 42, 601, {'task', 'level'}, 150, 40)
    assert (exact.level, exact.xp, exact.cleared, exact.last_copy, exact.stamina, exact.discarded_stamina) == (
        30, 12000, 52, 610, 140, 0)
    assert exact.events.index(('level', 30)) < exact.events.index(('clear', 601, before.next_stage.stage))

    a, b = run(days=2, levelcap=2, regen=20, extraexp=10000)
    assert [(d.level, d.xp, d.xp_bar, d.discarded_xp) for d in (a, b)] == [(2, 370, 370, 11900), (2, 370, 370, 17600)]
    a, b = run(days=2, levelcap=29, regen=1000000, extraexp=1000000)
    assert [(d.stamina, d.spent_stamina, d.discarded_stamina) for d in (a, b)] == [
        (150, 210, 999640), (150, 0, 1000000)]
    assert a.next_stage.copy == b.next_stage.copy == 601
    d, = run(days=1, tasks=10, points=160, cap=0)
    assert (d.budget.daily_xp, d.budget.active_xp, d.level, d.xp) == (16000, 0, 12, 3880)

    a, b = run(days=2, levelcap=150, regen=1000000, extraexp=20000000)
    assert (a.level, a.xp, a.discarded_xp, a.last_copy, a.last_task, a.active_task) == (150, 203060, 6517470, 3710, 117, None)
    assert (a.cleared, a.spent_stamina, a.stage_xp, a.stage_coin, a.task_xp, a.task_wallet, a.discarded_stamina) == (
        362, 1810, 144800, 0, 895000, 56588, 998040)
    assert (b.cleared, b.last_task, b.active_task, b.stage_xp, b.task_xp, b.task_wallet, b.wallet) == (
        362, 117, None, 0, 0, 0, 56588)
    route, in_scope, out_of_scope = story()
    assert [(e[1], e[2]) for e in a.events if e[0] == 'clear'] == [(s.copy, s.stage) for s in route]
    assert [e[1] for e in a.events if e[0] == 'task'] == [t.key for t in in_scope]
    assert len(in_scope) == 89 and len(out_of_scope) == 12
    assert out_of_scope[0].level == DEFAULT_LEVEL_CAP + 1

    afk = dict(floor=1500, minutes=1440, gm=4)
    d, = run(days=1, **afk)
    assert (d.enhancement, d.enhancement_blocks) == (20, {DEVICE})
    blocked = run(days=93, **afk, devices=300)[-1]
    supplied = run(days=93, **afk, devices=300, stones=8)[-1]
    assert (blocked.enhancement, blocked.enhancement_blocks) == (200, {STONE})
    assert (supplied.enhancement, supplied.spent[STONE], supplied.resources[STONE]) == (201, 8, 736)

    d, = run(days=1, buys=1, online=60, wallet=50)
    assert (d.budget.spend, d.budget.income, d.task_wallet, d.wallet) == (50, 1000, 21988, 22988)
    assert expect_rejected(custom(buys=1, online=60), 'day 1: closing 18002 balance 0 cannot cover 50') == 0
    assert expect_rejected(custom(days=63, vip=4, buys=4, wallet=400),
                           'day 63: closing 18002 balance 188 cannot cover 400') == 62
    assert expect_rejected(custom(shakes=2, wallet=100000), 'diamond') == 0
    run(days=3, vip=4, floor=104, minutes=10080, quick=2, meals=1, makeup=1,
        buys=2, regen=11, tasks=7, points=120, cap=6000, online=120, shakes=3,
        wallet=170, extraexp=42, devices=8, stones=1)
    before_1406 = sum(s.stamina for s in route[:next(i for i, s in enumerate(route) if s.copy == 1406)])
    d, = run(days=1, regen=before_1406, extraexp=20000000)
    assert (d.last_copy, d.next_stage.copy, d.next_stage.gates[4], d.stage_blocks) == (1405, 1406, 805, {'stamina'})
    for option in (dict(days=0), dict(days=366), dict(levelcap=0), dict(extraexp=-1), dict(devices=-1),
                   dict(stones=-1), dict(wallet=-1), dict(vip=16), dict(gm=0), dict(floor=1501),
                   dict(minutes=5), dict(meals=2, makeup=1), dict(cap=-1)):
        assert expect_rejected(custom(**option), '') == 0
    return cases


def ledger_projection(scenario, b):
    e = scenario.economy
    parts = dict(b.breakdown)
    return {
        '场景': scenario.name, 'VIP': e.vip, '界限层': e.floor, '面板上限': b.panel, '餐数': e.meals,
        '购体次数': e.buys, '购体支出18002': parts['购体支出18002'], '补餐支出18002': parts['补餐支出18002'],
        '毛体力': b.stamina, '日常次数': e.tasks, '日常经验': b.daily_xp, '活跃分': e.points,
        '活跃经验': b.active_xp, '经验合计': b.daily_xp + b.active_xp, '在线金币': parts['在线金币'],
        '日常金币': parts['日常金币'], '存钱罐次数': e.shakes, '存钱罐金币': parts['存钱罐金币'],
        '存钱罐标价diamond': b.diamond, '挂机段数': parts['挂机段数'], '快挂次数': e.quick,
        '快挂支出18002': parts['快挂支出18002'], '挂机金币': parts['挂机金币'], '快挂金币': parts['快挂金币'],
        '快挂额外金币预览': parts['快挂额外金币预览'], '基础金币合计': b.gold, '攻击因子': b.atk,
        '防御因子': b.defense, '收入18002': b.income, '支出18002': b.spend, '净额18002': b.income - b.spend,
        'GM': e.gm, '挂机分钟': e.minutes, '快挂段数': parts['快挂段数'], '补餐数': e.makeup,
        '显式恢复': e.regen, '在线分钟': e.online, '活跃经验剩余额度': e.cap, '活跃经验预览': parts['活跃经验预览'],
        '在线18002': parts['在线18002'], '挂机18002': parts['挂机18002'], '快挂18002': parts['快挂18002'],
    }


def route_projection(scenario, d, total_xp, redeemed):
    route, chain, _ = story()
    _, cumulative = experience()
    c = d.next_stage
    result = dict.fromkeys(('下关副本', '下关stage_id', '下关推荐键', '下关推荐战力', '下关阻塞', '下关所需等级',
                            '下关差等级', '下关差到级经验', '下关等级超上限', '下关所需体力', '下关差体力',
                            '下关所需任务', '下关缺任务', '下关缺任务数', '下关所需前置副本',
                            '下关缺前置副本', '下关缺前置副本数'))
    if c:
        task, copy = c.gates.get(1), c.gates.get(4)
        task_missing = 'task' in d.stage_blocks
        copy_missing = 'copy' in d.stage_blocks
        blockers = '|'.join(label for key, label in (('level', '等级'), ('task', '任务'),
                                                    ('copy', '前置副本'), ('stamina', '体力')) if key in d.stage_blocks)
        result.update({
            '下关副本': c.copy, '下关stage_id': c.stage, '下关推荐键': c.recommend,
            '下关推荐战力': int(raw('entity_fight_value')[c.recommend]['fight_value']), '下关阻塞': blockers,
            '下关所需等级': c.level, '下关差等级': max(0, c.level - d.level),
            '下关差到级经验': max(0, cumulative[c.level] - total_xp), '下关等级超上限': c.level > scenario.levelcap,
            '下关所需体力': c.stamina, '下关差体力': max(0, c.stamina - d.stamina - d.discarded_stamina),
            '下关所需任务': task, '下关缺任务': task if task_missing else None, '下关缺任务数': task_missing,
            '下关所需前置副本': copy, '下关缺前置副本': copy if copy_missing else None, '下关缺前置副本数': copy_missing,
        })
    result['当前任务状态'] = '已结束'
    result.update(dict.fromkeys(('当前任务', '当前任务开放等级', '当前任务差等级', '当前任务差到级经验',
                                 '当前任务等级超上限', '当前任务目标副本', '当前任务目标stage_id', '当前任务目标差次数')))
    if redeemed < len(chain):
        t = chain[redeemed]
        result.update({
            '当前任务状态': '已接取' if d.active_task == t.key else '未开放', '当前任务': t.key,
            '当前任务开放等级': t.level, '当前任务差等级': max(0, t.level - d.level),
            '当前任务差到级经验': max(0, cumulative[t.level] - total_xp), '当前任务等级超上限': t.level > scenario.levelcap,
        })
        if t.target is not None:
            index, target = next((i, s) for i, s in enumerate(route) if s.stage == t.target)
            result.update({'当前任务目标副本': target.copy, '当前任务目标stage_id': t.target,
                           '当前任务目标差次数': index >= d.cleared})
    return result


def csv_cell(value):
    if value is None:
        return ''
    return str(int(value) if isinstance(value, bool) else value)


def daily_projection(scenario, trace):
    _, cumulative = experience()
    automatic_tasks = {t.key for t in story()[1] if t.target is None}
    redeemed = automatic = 0
    previous = None
    for d in trace:
        task_keys = [event[1] for event in d.events if event[0] == 'task']
        auto_today = sum(k in automatic_tasks for k in task_keys)
        redeemed += len(task_keys)
        automatic += auto_today
        total_xp = cumulative[d.level] + d.xp
        next_step = d.enhancement + 1 if d.enhancement < MAX_ENHANCEMENT else None
        a, defense, hp, fight = d.standard
        da, dd, dh = d.enhancement_stats
        row = ledger_projection(scenario, d.budget)
        row.update({
            '天': d.number, '模拟天数': scenario.days, '等级上限': scenario.levelcap, '初始18002': scenario.wallet,
            '每日额外经验': scenario.extraexp, '每日突破装置': scenario.devices, '每日强化突破石': scenario.stones,
            '期初等级': previous.level if previous else 1,
            '期初累计经验': cumulative[previous.level] + previous.xp if previous else 0,
            '期末等级': d.level, '期末本级经验': d.xp, '期末本级经验条': d.xp_bar, '期末累计经验': total_xp,
            '关卡经验': d.stage_xp, '任务经验': d.task_xp, '弃置经验': d.discarded_xp,
            '期初体力': previous.stamina if previous else 0, '主线体力支出': d.spent_stamina,
            '主线后体力': d.stamina + d.discarded_stamina, '期末体力': d.stamina, '弃置体力': d.discarded_stamina,
            '期初18002': previous.wallet if previous else scenario.wallet, '任务18002': d.task_wallet, '期末18002': d.wallet,
            '关卡金币': d.stage_coin, '当日通关': d.cleared - (previous.cleared if previous else 0),
            '累计通关': d.cleared, '当日交任务': len(task_keys), '累计交任务': redeemed, '当日假设自动任务': auto_today,
            '累计假设自动任务': automatic, '主线状态': '受阻' if d.next_stage else '已完成',
        })
        row.update(route_projection(scenario, d, total_xp, redeemed))
        row.update({
            '八件同步强化级': d.enhancement, '当日同步强化步数': d.enhancement - (previous.enhancement if previous else 0),
            '强化状态': '资源不足' if next_step is not None else '已达模拟上限', '下步强化目标': next_step,
            '标准攻': a, '标准防': defense, '标准生命': hp, '标准战力': fight,
            '强化增攻': da, '强化增防': dd, '强化增生命': dh,
        })
        demand = equipment()[next_step][0] if next_step is not None else None
        for item, name in zip(EQUIPMENT_ITEMS, RESOURCE_NAMES, strict=True):
            row.update({
                '期初' + name: previous.resources[item] if previous else 0, '强化支出' + name: d.spent[item],
                '期末' + name: d.resources[item], '下步所需' + name: None if demand is None else demand[item],
                '下步缺' + name: None if demand is None else max(0, demand[item] - d.resources[item]),
            })
        yield {k: csv_cell(v) for k, v in row.items()}
        previous = d


def cli_call(bin_path, *args):
    return subprocess.run([str(bin_path), 'simulation', *args], cwd=ROOT, encoding='utf-8',
                          capture_output=True, timeout=60)


def cli_csv(bin_path, *args):
    proc = cli_call(bin_path, *args)
    assert proc.returncode == 0 and not proc.stderr, (args, proc.returncode, proc.stderr)
    reader = csv.DictReader(StringIO(proc.stdout), strict=True)
    header = reader.fieldnames
    assert header and all(header) and len(set(header)) == len(header), (args, header)
    rows = list(reader)
    assert all(r.keys() == set(header) and None not in r.values() for r in rows), args
    return header, rows


def compare_csv(bin_path, options, traces):
    expected = [row for s, trace in traces for row in daily_projection(s, trace)]
    header, actual = cli_csv(bin_path, 'daily', *options)
    assert header == list(expected[0]), (options, header, list(expected[0]))
    assert len(actual) == len(expected), (options, len(actual), len(expected))
    for got, want in zip(actual, expected, strict=True):
        for col in header:
            assert got[col] == want[col], (options, want['场景'], want['天'], col, got[col], want[col])
    milestone_header, milestones = cli_csv(bin_path, 'milestones', *options)
    assert milestone_header == header, (options, 'milestones header')
    assert milestones == [r for r in actual if int(r['天']) in MILESTONE_DAYS], (options, 'milestones are not the exact daily subset')
    return len(actual), len(milestones), len(header)


def cli_checks(bin_path, traces, cases):
    base, milestone, columns = compare_csv(bin_path, (), zip(profiles(), traces, strict=True))
    assert base == 120 and milestone == 20 and columns == 136
    assert cli_csv(bin_path) == cli_csv(bin_path, 'daily'), 'default mode must be daily'
    day_override = ('days=5',)
    short = profiles(5)
    daily, milestones, _ = compare_csv(bin_path, day_override, ((s, list(simulation(s))) for s in short))
    assert (daily, milestones) == (20, 8)
    for options, trace in cases.items():
        args = tuple(f'{k}={v}' for k, v in options)
        n, m, _ = compare_csv(bin_path, args, [(custom(**dict(options)), trace)])
        daily += n
        milestones += m

    invalid = (
        (('buys=1', 'online=60'), 'day 1: insufficient opening 18002 (need 50, have 0)'),
        (('days=63', 'vip=4', 'buys=4', 'wallet=400'), 'day 63: insufficient opening 18002 (need 400, have 188)'),
        (('shakes=2', 'wallet=100000'), 'day 1: diamond costs are outside the model'),
        (('days=0',), 'days=1..365'), (('days=366',), 'days=1..365'),
        (('levelcap=0',), f'levelcap=1..{DEFAULT_LEVEL_CAP}'),
        ((f'levelcap={DEFAULT_LEVEL_CAP+1}',), f'levelcap=1..{DEFAULT_LEVEL_CAP}'),
        (('extraexp=-1',), 'Expected key=N'), (('devices=-1',), 'Expected key=N'),
        (('stones=-1',), 'Expected key=N'), (('wallet=-1',), 'Expected key=N'),
        ((f'extraexp={MAX_INPUT+1}',), f'extraexp=0..{MAX_INPUT}'),
        (('vip=16',), 'vip exceeds 15'), (('gm=0',), 'gm=1..4'), (('floor=1501',), 'floor exceeds 1500'),
        (('minutes=5',), 'AFK requires floor > 0'), (('meals=2', 'makeup=1'), 'meals + makeup exceeds 2'),
        (('cap=-1',), 'Expected key=N'), (('unknown=1',), 'Unknown or repeated economy option: unknown=1'),
        (('days=1', 'days=2'), 'Repeated simulation option: days'), (('tasks=1.5',), 'Expected key=N'),
    )
    for args, fragment in invalid:
        proc = cli_call(bin_path, 'daily', *args)
        assert proc.returncode != 0 and not proc.stdout and fragment in proc.stderr, (
            args, proc.returncode, proc.stdout, proc.stderr, fragment)
    print(f'CLI 核对：{base + daily} 条日轨迹、{milestone + milestones} 条精确里程碑子集；'
          f'每行 {columns} 列（含经济账本），{len(invalid)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='可选：与指定的分析器可执行文件逐单元格比较')
    args = parser.parse_args()
    traces = default_checks()
    cases = controlled_checks()
    for trace in traces:
        for day in (trace[0], trace[-1]):
            print(f'{day.profile} 日{day.number}: Lv{day.level} {day.xp}/{day.xp_bar}, '
                  f'主线 {day.cleared}关 / {day.last_copy}, +{day.enhancement}, '
                  f'18002={day.wallet}, 体力={day.stamina}, 弃体={day.discarded_stamina}')
    print(f'原表核对：{sum(map(len, traces))} 条默认日轨迹、{len(cases)} 组对照；'
          '经验、18002、体力与五种强化资源全量守恒，拒绝场景通过。')
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), traces, cases)


if __name__ == '__main__':
    main()
