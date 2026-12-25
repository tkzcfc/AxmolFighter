"""从七份路径表和路由底表生成手册八页。--check 只读比对字节并核对首页路径链接。Python 3.10+。"""

import argparse
import csv
import re
from collections import defaultdict
from html import escape
from itertools import groupby
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / '手册'
# 每段只标末号，按实际存在的编号分组；新增、缺号或整段缺失都不产生空标题。
CHAPTERS = {
    '主城': ('M', {
        16: '主城动态按钮', 34: '限时活动与特权图标', 53: '展开菜单与角色养成',
        67: '公会社交与资源栏', 81: '日常玩法与旧版按钮', 96: '公告消息与养成提示',
        822: '时钟与消息栏提醒', 832: '限时玩法与赛事提醒',
    }),
    '活动': ('A', {
        20: '开服签到与消费活动', 40: '限时运营与节庆活动', 56: '公告与活动中心推荐',
        67: '通行证与日常福利入口', 83: '登录签到与七日任务', 91: '资源找回与次元馈赠',
        106: '培训计划与全民神选', 122: '回归福利', 134: '学院任务与建设', 147: '次元挑战',
        163: '周年庆与联动副本', 175: '联动周任务与兑换', 192: '年兽与消费奖励',
        203: '开服比拼与学院挑战', 206: '主城活动小闹钟',
    }),
    '弹窗': ('P', {
        16: '登录公告与选服排队', 31: '进城与回城自动弹窗', 46: '神选提示与限购礼包',
        68: '副本与养成触发的礼包', 84: '首章首充与特权奖励', 99: '充值月卡与支付确认',
        110: '会员特权与资源礼包', 123: '背包开包与钥匙', 139: '材料体力与次数补给',
        156: '武装采购与转盘', 173: '魔盒与限时补给', 186: '翻牌与抽取礼包',
        200: '商店购买与购后开包', 217: '寄售拍卖与分红', 226: '弹窗续行与领取提示',
    }),
    '玩法': ('D', {
        25: '日常列表与玩法跳转', 34: '主线选关与扫荡', 45: '异界与探索副本',
        60: '狩猎组队与次元之门', 72: '试炼塔与扫荡', 81: '界限挑战与挂机',
        89: '世界首领与强敌入侵', 96: '矿区星座与领主试炼', 113: '资源本与限时挑战', 124: '联动副本与虚无之塔',
        141: '主城时钟与消息提醒', 145: '狩猎入队与全明星提醒', 157: '本服与跨服竞技场',
        168: '天梯决斗与巅峰联赛', 182: '练习与自由对战房间', 194: '战绩录像与战报提醒',
        205: '矿车开采与组队', 209: '排行榜与公会入口', 220: '全明星与入会',
        241: '公会福利与成员管理', 251: '公会活动与首领战', 267: '基地争霸与旧王城战',
        272: '传送门与社交菜单', 275: '组队设置', 278: '探索节点与矿区安全屋',
    }),
    '交互': ('N', {
        7: '营地与未放置角色的对话入口', 14: '神秘商人与商店参数',
        19: '副本与狩猎功能门', 24: '前往商人营地与探索任务',
    }),
    '养成': ('Y', {
        12: '装备查看与穿卸', 28: '强化重塑与洗练', 43: '精炼制作与分解',
        63: '道具背包与碎片合成', 78: '角色资料称号与立绘', 94: '衣柜与时装收藏',
        102: '时装升星与分解', 113: '潜能研究与装配', 130: '异能石与异核',
        151: '武装装配与图鉴', 167: '武装槽与进阶材料', 180: '武装升星与武装姬',
        196: '技能学习与槽位配置', 206: '技能方案与改造', 226: '奥义上阵研习与升星',
        250: '创角转职与觉醒应援', 266: '伙伴解锁出战与等级奖励', 283: '伙伴升星专武与时装',
        304: '宠物属性升级与进阶', 317: '宠物升星复生与进化', 328: '宠物上阵与外观',
        336: '快捷养成', 348: '材料使用与武装之路', 365: '个人展示与时装操作', 379: '装备附魔与旧宝石系统',
    }),
    '引导': ('G', {
        14: '变强导航与奖励', 28: '卡级贴士与升级攻略', 43: '攻略推荐的资源途径',
        54: '任务栏与自动寻路', 69: '养成任务跳转', 80: '玩法与学院任务跳转',
        90: '物品来源追踪', 105: '好友与友情点', 121: '其他玩家资料与赠花',
        135: '聊天频道与发言', 143: '邮件表情与招募消息', 154: '寻找队伍与邀请',
        163: '队伍管理与开战准备', 179: '设置反馈与快捷跳转',
    }),
}


def read(name):
    with (ROOT / f'{name}.csv').open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def text(value):
    plain = escape(' '.join(value.splitlines()).strip(), quote=False)
    return re.sub(r'([\\`*_\[\]~|])', r'\\\1', plain)


def entry(row):
    title = f"**{text(row['功能'])}** · **{text(row['入口类型'])}** · 证据：{text(row['证据级别'])}"
    if row['系统ID']:
        title += f" · 系统号：{row['系统ID']}"
    lines = [f"### {row['路径ID']}", '', title, '']
    for field, label in [('起点', '起点'), ('操作路径', '**操作**'), ('条件', '条件'), ('目标', '目标'), ('边界', '边界')]:
        if row[field]:
            lines.append(f'- {label}：{text(row[field])}')
    return '\n'.join(lines)


def page(name, sections):
    nav = '[手册首页](README.md)'
    if name != '系统索引':
        nav += ' · [系统索引](系统索引.md)'
    blocks = [f'# {name}', nav, '\n'.join(f'- [{title}](#{title})' for title in sections)]
    for title, items in sections.items():
        blocks.extend([f'## {title}', *items])
    return ('\n\n'.join(blocks) + '\n').encode('utf-8')


def documents():
    systems = {r['系统ID']: r['系统名'] for r in read('路由底表')}
    links = {sid: [] for sid in systems}
    result = {}
    seen = set()
    for name, (prefix, ends) in CHAPTERS.items():
        sections = defaultdict(list)
        for row in sorted(read(name + '路径'), key=lambda r: r['路径ID']):
            code, sid = row['路径ID'], row['系统ID']
            if not re.fullmatch(prefix + '[0-9]{3}', code) or code in seen:
                raise ValueError(f'Invalid or duplicate path in {name}: {code}')
            seen.add(code)
            title = next((t for end, t in ends.items() if int(code[1:]) <= end), '其他入口')
            sections[title].append(entry(row))
            if sid:
                links[sid].append(f"[{code}]({name}.md#{code.lower()}) {text(row['功能'])}")
        result[name] = page(name, sections)

    sections = {}
    for _, group in groupby(sorted(systems, key=int), key=lambda sid: (int(sid) - 1) // 50):
        ids = list(group)
        title = '系统' + (ids[0] if len(ids) == 1 else f'{ids[0]}至{ids[-1]}')
        lines = [f"- **{sid} · {text(systems[sid])}**：{'；'.join(links[sid]) or '暂无关联路径'}" for sid in ids]
        sections[title] = ['\n'.join(lines)]
    result['系统索引'] = page('系统索引', sections)
    return result


def check_readme(docs):
    readme = OUT / 'README.md'
    if not readme.is_file():
        return
    # 各分册已经逐字节比对通过，只取实际生成的三级标题，不按分段边界推算编号。
    anchors = {name: set(re.findall(r'^### ([a-z][0-9]{3})$', docs[name].decode().lower(), re.M))
               for name in CHAPTERS}
    link = re.compile(r'\](?:\(|:)\s*<?(?:\./)?([^/\s#<>]+?)\.md#([A-Za-z][0-9]+)(?=[>\s)]|$)')
    broken = []
    for number, line in enumerate(readme.read_text(encoding='utf-8-sig').splitlines(), 1):
        for name, anchor in link.findall(line):
            if name in anchors and anchor not in anchors[name]:
                broken.append(f'README.md:{number}: {name}.md#{anchor}')
    if broken:
        raise SystemExit('Invalid path links:\n' + '\n'.join(broken))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读检查手册是否缺失或过期，以及首页路径链接是否有效')
    args = parser.parse_args()
    docs = documents()
    if not args.check:
        OUT.mkdir(exist_ok=True)
    stale = []
    for name, content in docs.items():
        path = OUT / f'{name}.md'
        if not args.check:
            path.write_bytes(content)
        elif not path.is_file() or path.read_bytes() != content:
            stale.append(path.name)
    if stale:
        raise SystemExit('Missing or outdated: ' + ', '.join(stale))
    if args.check:
        check_readme(docs)
    print(f"{'Checked' if args.check else 'Generated'} {len(docs)} files in {OUT}")


if __name__ == '__main__':
    main()
