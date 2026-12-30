"""装备包压力与手动腾位走账。默认只写同名 CSV；--check 只读逐字节核对。"""

import argparse
import csv
import io
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path

from 随机装备供给对照 import DRAWS, FIRST, LAST, check, distribution, pace, pct, pressure, route


OUTPUT = Path(__file__).with_suffix('.csv')
CAPACITIES = (24, 32, 40)
STARTING_OCCUPIED = (16, 23)
RATES = (25, 30, 35)
BLOCK = 6  # 217～222、223～228、229～234、235～240。
CLEAN_COUNT = 2  # 每个中途返城点只移走两件事先核准的原有闲置件。


@lru_cache(None)
def binomial(n, p):
    weights = tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))
    check(sum(weights) == 1 and sum(k * w for k, w in enumerate(weights)) == n * p,
          'Incorrect demand distribution')
    return weights


def turnover(total, occupied, kept, p, cleaning):
    """状态是现占格及是否曾有需求未入包；自留时未入包是主动放弃。"""
    wins = LAST - FIRST + 1
    capacity = total - kept
    check(0 <= occupied <= capacity and wins % BLOCK == 0, 'Invalid capacity or period')
    segment = BLOCK if cleaning else wins
    pool = binomial(segment * DRAWS, p)
    state = {(occupied, False): F(1)}
    rejected = F(0)
    removed = 0
    for offset in range(segment, wins + 1, segment):
        take_out = CLEAN_COUNT if cleaning and offset < wins else 0
        next_state = defaultdict(F)
        for (count, had_rejected), prob in state.items():
            free = capacity - count
            for n, weight in enumerate(pool):
                accepted = min(n, free)
                mass = prob * weight
                unaccepted = n - accepted
                rejected += mass * unaccepted
                next_state[count + accepted - take_out, had_rejected or unaccepted > 0] += mass
        removed += take_out
        state = next_state
        check(removed <= occupied and sum(state.values()) == 1 and
              all(occupied - removed <= count <= capacity for count, _ in state), 'Invalid inventory')
    risk = sum(prob for (_, had_rejected), prob in state.items() if had_rejected)
    end = sum(prob * count for (count, _), prob in state.items())
    demand = wins * DRAWS * p
    accepted = end - occupied + removed
    check(demand == accepted + rejected and 0 <= risk <= 1, 'Lost demand or occupancy')
    return risk, demand, rejected, accepted, end, removed


@dataclass(frozen=True)
class Gear:
    kind: str
    slot: str
    min_level: int = 1
    locked: bool = False
    branch: bool = False
    sale_allowed: bool = True


def walkthrough():
    """人工事件序列：仅模拟账面验收，不调用或代替现有库存、出售或任务实现。"""
    shoe_80 = Gear('鞋乙', '鞋', min_level=80)
    bag = {f'旧{i:02d}': Gear(f'旧款{i:02d}', '手套', sale_allowed=False) for i in range(1, 11)}
    bag.update({'锁件': Gear('护手甲', '手套', locked=True), '乙引用': Gear('项链甲', '项链', branch=True),
                '禁售件': Gear('腰封样件', '衣服', sale_allowed=False),
                '闲置件': Gear('鞋甲', '鞋'), '可穿鞋': shoe_80,
                '包内同款': Gear('鞋乙', '鞋', min_level=80)})
    worn = {'衣服': ('现穿衣', Gear('衣甲', '衣服'))}
    total, level, limit = 24, 84, 2  # 只有「鞋乙」使用试填持有上限 2，不是容量值。
    task_gear = Gear('任务戒', '戒指', min_level=80)
    task_pending = True
    confirmed_drops = set()
    user_removed = 0
    step = 0

    def kind_count(kind):
        return sum(gear.kind == kind for gear in bag.values()) + sum(
            gear.kind == kind for _, gear in worn.values())

    def record(action, result):
        nonlocal step
        step += 1
        check(len(bag) <= total and not set(bag) & {item for item, _ in worn.values()}
              and len(bag) + len(worn) == 17 + len(confirmed_drops) + (not task_pending) - user_removed,
              'Invalid fixture balance')
        return {'统计': '逐件走账', '总格': total, '期初原占用格': 16,
                '步骤': step, '操作': action, '结果': result, '当前包占格': len(bag),
                '当前空格': total - len(bag), '已穿件数': len(worn), '鞋乙持有数': kind_count('鞋乙'),
                '给装任务状态': '可交' if task_pending else '已交', '地面已确认件数': len(confirmed_drops)}

    def loot(identity, gear):
        if identity in confirmed_drops:
            return '重报只查原确认'
        if len(bag) >= total:
            return '满包未确认'
        if gear.kind == '鞋乙' and kind_count(gear.kind) >= limit:
            return '同款持有上限未确认'
        bag[identity] = gear
        confirmed_drops.add(identity)
        return '确认一次'

    def sell(identity):
        if any(item == identity for item, _ in worn.values()):
            return '已穿拒绝'
        gear = bag[identity]
        if gear.locked:
            return '锁定拒绝'
        if gear.branch:
            return '其他分支引用拒绝'
        if not gear.sale_allowed:
            return '配置禁售拒绝'
        del bag[identity]
        return '本人确认出售，空一格'

    def task():
        nonlocal task_pending
        if not task_pending:
            return '重送只查原交付'
        if len(bag) >= total:
            return '整笔拒绝，不交不发'
        bag['任务实例'] = task_gear
        task_pending = False
        return '人工重交一次，入包不自动穿'

    yield record('进入样本：包内16件，衣服在身', '本人84级；给装任务前置满足')
    for i in range(1, 9):
        result = loot(f'地面{i}', Gear(f'高档款{i}', '鞋', min_level=90))
        check(result == '确认一次', 'Fixture admission failed')
        yield record(f'按序拾取第{i}件实物', result)
    for i, result in [(8, '重报只查原确认'), (9, '满包未确认')]:
        item = f'地面{i}'
        actual = loot(item, Gear(f'高档款{i}', '鞋', min_level=90))
        check(actual == result, 'Unexpected duplicate or capacity result')
        yield record(f'提交{item}的拾取确认', actual)
    actual = task()
    check(actual == '整笔拒绝，不交不发', 'Premature task reward')
    yield record('回城交给装任务', actual)
    for item, result in [('现穿衣', '已穿拒绝'), ('锁件', '锁定拒绝'),
                         ('乙引用', '其他分支引用拒绝'), ('禁售件', '配置禁售拒绝')]:
        actual = sell(item)
        check(actual == result, 'Protected item removed')
        yield record(f'假设出售入口就绪，本人尝试处理{item}', actual)
    shoe = bag['可穿鞋']
    check('鞋' not in worn and level >= shoe.min_level and kind_count('鞋乙') == limit, 'Invalid wear fixture')
    worn['鞋'] = ('可穿鞋', bag.pop('可穿鞋'))
    yield record('本人手动穿上可穿鞋，原鞋位为空', '已穿离包，只释放一格；仍计持有')
    actual = task()
    check(actual == '人工重交一次，入包不自动穿', 'Task retry failed')
    yield record('不再入本，立即另交原任务', actual)
    actual = task()
    check(actual == '重送只查原交付', 'Duplicate task reward')
    yield record('提交后丢回复，按原交付重送', actual)
    # 只有已接通且本人确认的合法手动操作才可走到这里，不靠此步骤保证任务可交。
    actual = sell('闲置件')
    check(actual == '本人确认出售，空一格', 'Unconfirmed sale')
    user_removed += 1
    yield record('假设出售入口就绪，本人确认出售闲置鞋甲', actual)
    actual = loot('新局地面1', shoe_80)
    check(actual == '同款持有上限未确认', 'Exceeded item holding limit')
    yield record('另开80级挑战，先触碰同款鞋乙', actual)
    actual = loot('新局地面2', Gear('新局另一款', '耳环', min_level=80))
    check(actual == '确认一次' and len(bag) == total, 'Final space reused twice')
    yield record('同帧下一件为另一款，重新预查容量', actual)
    yield record('按原角色重登核对同一资产版本', '只回读原确认；实例、引用、占用与任务进度不变')


def calculate():
    entries, reached = route(pace.inputs(), pace.PUSH)
    check((FIRST, LAST, DRAWS, reached[90], reached[100]) == (217, 240, 3, 241, 296) and
          all(entries[w].player < min(distribution(entries[w - 1].challenge)) and
              distribution(entries[w - 1].challenge) == {90: F(1, 5), 100: F(4, 5)}
              for w in range(FIRST, LAST + 1)), 'Window no longer all pending')
    for rate in RATES:
        for size in (1, 4):
            p = F(rate, 100 * size)
            baseline = pressure(p)
            for total in CAPACITIES:
                for occupied in STARTING_OCCUPIED:
                    for cleaning in (False, True):
                        for kept in (0, 1):
                            risk, demand, rejected, accepted, end, removed = turnover(total, occupied, kept, p, cleaning)
                            usable = total - occupied - kept
                            if not cleaning and usable == 8:
                                check(pct(risk) == baseline['新增需求超过空格%'] and
                                      demand == baseline['期末新增待穿需求期望件'], 'Supply stress differs')
                            yield {'统计': '窗口压力', '单抽生成率%': rate, '队伍人数': size,
                                   '起胜': FIRST, '止胜': LAST, '全队抽数': DRAWS * (LAST - FIRST + 1),
                                   '总格': total, '期初原占用格': occupied, '期初空格': total - occupied,
                                   '玩家自留任务格': kept, '期初供随机空格': usable,
                                   '整理假设': '每6胜手动移出2件' if cleaning else '不整理', '移出的原有闲置件': removed,
                                   '本人潜在需求期望件': demand, '至少一件需求未入包%': pct(risk),
                                   '本人需求未入包期望件': rejected, '本人入包模型期望件': accepted,
                                   '期末包占用期望格': end, '期末空格期望': total - end}
    yield from walkthrough()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读复算并比对同名 CSV')
    args = parser.parse_args()
    rows = list(calculate())
    pressure_keys = {(r['单抽生成率%'], r['队伍人数'], r['总格'], r['期初原占用格'],
                      r['整理假设'], r['玩家自留任务格']) for r in rows if r['统计'] == '窗口压力'}
    steps = [r['步骤'] for r in rows if r['统计'] == '逐件走账']
    check(len(pressure_keys) == 144 and steps == list(range(1, 24)) and len(rows) == 167,
          'Missing or duplicate report rows')
    fields = list(dict.fromkeys(k for row in rows for k in row))
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: format(float(v), '.10g') if isinstance(v, F) else v for k, v in row.items()})
    data = stream.getvalue().encode('utf-8')
    if args.check:
        check(OUTPUT.read_bytes() == data, 'Inventory turnover CSV differs')
    else:
        OUTPUT.write_bytes(data)
    print(f'OK: {len(rows)} rows x {len(fields)} fields')


if __name__ == '__main__':
    main()
