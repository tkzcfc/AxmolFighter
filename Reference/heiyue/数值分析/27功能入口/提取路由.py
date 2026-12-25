"""python3 -B 提取路由.py > 路由底表.csv

只解析本地快照 EnterQuickEntry 的静态分发。目标以落点通过等级锁为前提，
不执行 Lua、不推断调用来源，也不把请求当作已打开的界面。
"""

import bisect
import csv
import json
import re
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
SRC = HERE.parents[3] / 'heiyue/src'
BASE = HERE.parent / '00数据/明细/other_openfunction.csv'
FACTORY = 'ui/XViewFactory.lua'
SYSTEM = 'imports/table/other_openfunction.lua'
TEXT = 'imports/table/text_name.lua'
CONST = 'imports/ConstUI.lua'
BT = 'cache/CacheBTGM.lua'
HEADER = '系统ID,系统名,路由链,落点ID,分发,快捷目标,路由证据'.split(',')


def lines(path):
    # 下标即源码行号。
    return [''] + (SRC / path).read_text(encoding='utf-8').splitlines()


def cite(start, end=None, path=FACTORY):
    return f'{path}:{start}' + (f'-{end}' if end and end != start else '')


def load_systems():
    with BASE.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    systems = {int(row['原行键']): row for row in rows}
    if len(systems) != 288 or list(systems) != [int(row['id']) for row in rows]:
        raise ValueError('Unexpected system keys')

    # 行号来自原表，首子等值取已展开默认值和共享数组的明细。
    source = lines(SYSTEM)
    for n, line in enumerate(source):
        key = re.fullmatch(r'\t\[(\d+)\] = \{', line)
        if key:
            row = systems[int(key[1])]
            end = source.index('\t},', n)
            row['ref'] = cite(n, end, SYSTEM)
            if not any('name_id =' in field for field in source[n:end]):
                row['ref'] += ';' + cite(2226, path=SYSTEM)
            if '\t\tsubsystem = __rt4,' in source[n:end]:
                row['ref'] += ';' + cite(11, 13, SYSTEM)

    # 只取所需文本键。缺行时列出相邻原键，不把默认字段或枚举注释当作名称。
    text = lines(TEXT)
    index = {int(m[1]): n for n, line in enumerate(text)
             if (m := re.fullmatch(r'\t\[(\d+)\] = \{', line))}
    keys = list(index)
    if keys != sorted(keys):
        raise ValueError('Unsorted text keys')
    for row in systems.values():
        key = int(row['name_id'])
        if key not in index:
            i = bisect.bisect_left(keys, key)
            row['name'] = f'缺名（text_name[{key}]无行）'
            row['name_ref'] = cite(index[keys[i-1]], index[keys[i]], TEXT)
        else:
            n = index[key]
            end = text.index('\t},', n)
            name, = [m[1] for line in text[n:end]
                     if (m := re.fullmatch(r"\s*zhcn = '([^'\\]+)',", line))]
            row['name'] = name
            row['name_ref'] = cite(n, end, TEXT)
    return systems


def numbers(source, start, end):
    return {m[1]: (int(m[2]), n) for n in range(start, end)
            if (m := re.match(r'\s*(\w+)\s*=\s*(\d+),', source[n]))}


def function_target(key, body, system_id):
    # 仅保留分发动作。分支互斥时不能把多个目标写成顺序调用。
    if key == 'Handbox':
        return '空函数（无调用）'
    if key == 'BlockRock':
        return ('已解锁且任务10059为TS_NOT_ACCEPT：UiBattleStarNPCTip；'
                '否则须已解锁且在活动期，首个附加参数为真：UiBattleStarActivity，否则：UiBattleStarCopyMain')
    if key == 'GodWeapon':
        return 'UiGodWeaponUtil.pushView（首个附加参数为真：EnumArmUpMenuTag.UpGrade，否则：EnumArmUpMenuTag.UpDetail）'

    calls = []
    for line in body:
        call = re.sub(r'^(?:local )?view = ', '', line.strip())
        if not re.match(r'(Cache|UiGodWeaponUtil\.|XPushView|SceneManager:|ShowMessage|view:(requestNavigate|setType))', call):
            continue
        if call.startswith('CacheRole:setNodeInitPos'):
            continue
        if call.startswith('CacheDimensionDoor:setDimensionType'):
            kind = 'Door' if key == 'DimensionDoor' else 'Dimension'
            call = f'CacheDimensionDoor:setDimensionType(EnumDimensionType.{kind})'
        if key in ('OddsWorldDevice', 'LivenessActivity'):
            index = 'EnumDailyLivenessIndex.DimesionDoor' if key == 'OddsWorldDevice' else 'nil'
            call = call.replace(', index)', f', {index})')
        call = call.replace('funcID', str(system_id))
        if call not in calls:
            calls.append(call)
    if not calls:
        raise ValueError(f'Unparsed function: {key}')
    condition = {
        'Equip_Intensify': '有装备', 'Stage': '未找到UiStageMainNew',
        'StageMain': '未找到UiStageMainNew', 'Team': '自身有队伍',
        'FashionLottery': '限时活动开放', 'JokeBox': '限时活动开放',
        'Limitless': '对应特殊活动为DA_OPEN', 'FirstCharge': 'CacheFirstCharge:getIsOpen()',
        'SideTask': '跟踪任务非0', 'ShopOtherMall': '其他商店列表有首项',
        'UnionCompetition': '达到竞赛开放等级', 'SchoolBuildMainShow': 'getNoticeOpen()',
        'LimitSupplies': 'getSuppliesOpen()', 'LimitSign': 'isOpen()',
        'ExchangeShop': 'isOpen()', 'LuckTurnCards': 'isOpen()',
        'DimensionChallenge': '未到closeTime', 'LimitTimeShop': 'isOpen()',
        'BlockRockGift': '已解锁且在活动期', 'LuckEggBattleStarGift': '已解锁且在活动期',
        'LuckEggBattleStarExchange': '已解锁且在活动期',
        'LuckEggBattleStar': '已解锁且在活动期并达到配置527首项天数',
        'YearCelebrate': '限时活动开放', 'NianDungeon': 'isOpen()',
    }.get(key)
    return (f'{condition}：' if condition else '') + ' → '.join(calls)


def read_factory():
    lua = [line.partition('--')[0].rstrip() for line in lines(FACTORY)]
    ids = numbers(lua, 391, 895)
    tags = numbers(lua, 1521, 1598)
    bt = numbers(lines(BT), 1, 18)
    bounds = numbers(lines(CONST), 6412, 6414)
    mall = (bounds['MALL_ORDINARY_MIN'][0], bounds['MALL_ORDINARY_MAX'][0])
    special, views, functions = {}, {}, {}
    for n, line in enumerate(lua):
        match = re.fullmatch(r'\s*\[EnumQuickEntryID\.(\w+)\]\s*=\s*(.+)', line)
        if not match or not 924 <= n <= 1701:
            continue
        key, rhs = match.groups()
        system_id, declaration = ids[key]
        refs = [cite(declaration), cite(n)]
        if rhs == 'true,':
            special[system_id] = cite(n)
        elif rhs.startswith('function'):
            end = lua.index('    end,', n)
            target = function_target(key, lua[n+1:end], system_id)
            functions[system_id] = (target, [cite(declaration), cite(n, end)])
        else:
            view, owner, field = re.fullmatch(
                r'\{\s*"(\w+)"(?:,\s*(EnumMenuViewTag|CacheBTGM)\.(\w+))?\s*\},', rhs).groups()
            if field:
                table = tags if owner == 'EnumMenuViewTag' else bt
                if field in table:
                    tag, row = table[field]
                    refs.append(cite(row, path=FACTORY if table is tags else BT))
                    view += f' → requestNavigate({tag})（{owner}.{field}）'
                else:
                    refs.append(cite(1521, 1597))
                    view += f'（{owner}.{field}未定义，不调用requestNavigate）'
            views[system_id] = (view, refs)
    if tuple(map(len, (special, views, functions))) != (6, 97, 108):
        raise ValueError('Unexpected registration counts')
    return ids, special, views, functions, mall


def routes():
    systems = load_systems()
    ids, special, views, functions, (low, high) = read_factory()
    partner, partner_line = ids['PartnerTower']
    block, block_line = ids['BlockRock']
    for start, row in systems.items():
        chain = [start]
        refs = [row['ref'], row['name_ref'], cite(1705, 1715)]
        while True:
            dest = chain[-1]
            if dest == partner:
                refs.extend([cite(partner_line), cite(block_line)])
                dest = block
                chain.append(dest)
            if dest != start:
                refs.append(systems[dest]['ref'])
            if dest in special:
                refs.append(special[dest])
                break
            child = json.loads(systems[dest]['subsystem'])[0]
            if child <= 0:
                break
            if child in chain:
                raise ValueError(f'Cycle: {chain} > {child}')
            chain.append(child)

        if dest in views:
            mode = 'ToViewArr'
            target, evidence = views[dest]
            refs.extend([cite(1732, 1740), *evidence])
        elif low <= dest <= high:
            mode = '商城请求'
            target = f'CacheShop:getShoppingMallInfoReqBody({dest-1000}, shopLevel)（shopLevel取首个附加参数或0）'
            refs.extend([cite(1732, 1745), cite(892, 893), cite(6412, 6413, CONST)])
        elif dest in functions:
            mode = '函数'
            target, evidence = functions[dest]
            refs.extend([cite(1732, 1749), *evidence])
        else:
            mode = target = '未匹配'
            refs.extend([cite(1732, 1752), cite(391, 894), cite(1602, 1701),
                         cite(6412, 6413, CONST), cite(934, 1519)])
        yield (start, row['name'], '>'.join(map(str, chain)), dest, mode, target,
               ';'.join(dict.fromkeys(refs)))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', newline='')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(HEADER)
    writer.writerows(routes())
