"""用四份手写 CSV 生成取舍清单与反查表；--check 仅核对。Python 3.10+。"""

import argparse
import csv
import io
import re
from collections import defaultdict
from functools import cache
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / 'heiyue' / '数值分析'
TOPIC = DATA / '27功能入口'
MANUAL = TOPIC / '手册'
LEDGER = DATA / '缺陷与不合理记录.md'
BASE = '../heiyue/数值分析/'
FIELDS = '功能ID 业务功能 玩家需求 原版机制 原版依据 建议 并入 首版 核心关系 数值经济影响 玩家负担 开发成本 维护成本 理由与范围 验收或重启条件'
# 仅用于索引和正文的排版顺序，不决定功能归属、取舍或优先级。
GROUP_ORDER = {group: rank for rank, group in enumerate('BDYEASX')}
CHOICES = '保留 简化 重构 合并 延期 删除'.split()
EVIDENCE = '调用已核 条件分支 仅配置 未确认'.split()
LEVELS = '已证实缺陷 确定的逻辑风险 证据冲突 待验证疑点'.split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cover(source, actual, expected):
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    require(not missing and not extra, f'{source}: missing IDs {missing}; unexpected IDs {extra}')


def table(path, fields, optional=()):
    keys = fields.split()
    result = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        valid = header == keys if path.parent == ROOT else set(keys) <= set(header)
        require(valid and len(set(header)) == len(header), f'{path}:1: invalid columns, expected {fields}')
        for cells in reader:
            where = f'{path.name}:{reader.line_num}'
            require(len(cells) == len(header), f'{where}: incorrect column count')
            row = dict(zip(header, cells))
            for k in keys:
                require(row[k].strip() or k in optional, f'{where}: empty {k}')
            key = row[keys[0]]
            require(key not in result, f'{where}: duplicate ID {key}')
            result[key] = row
    require(result, f'{path}: empty table')
    return result


def slug(title):
    title = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', title)
    return re.sub(r'[^\w -]', '', title.strip().lower()).replace(' ', '-')


@cache
def headings(path):
    # 与手册相同的中文标题、重复标题后缀；代码块内的示例不算标题。
    found = {}
    fence = ''
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if fence:
            if line.strip() == fence:
                fence = ''
        elif marker := re.match(r'\s*(`{3,}|~{3,})', line):
            fence = marker[1]
        elif match := re.match(r'^ {0,3}#{1,6}\s+(.+)', line):
            title = re.sub(r'\s+#+$', '', match[1].strip())
            base = anchor = slug(title)
            n = 0
            while anchor in found:
                n += 1
                anchor = f'{base}-{n}'
            found[anchor] = title
    return found


def check_evidence(fid, link):
    name, sep, anchor = link.partition('#')
    path = (DATA / unquote(name)).resolve()
    require(not re.search(r'[\s<>()\[\]\\?]', link) and not Path(unquote(name)).is_absolute()
            and path.is_relative_to(DATA) and path.is_file(), f'{fid}: invalid evidence file: {link}')
    if sep:
        require(anchor and path.suffix == '.md' and unquote(anchor) in headings(path),
                f'{fid}: invalid evidence anchor: {link}')


def assessments():
    rows = table(ROOT / '功能评估.csv', FIELDS, {'并入'})
    enums = {'建议': CHOICES, '首版': ('是', '否'), '核心关系': ('核心', '支撑', '外围'),
             '开发成本': ('低', '中', '高'), '维护成本': ('低', '中', '高')}
    names = set()
    for fid, row in rows.items():
        require(re.fullmatch(r'[A-Z][0-9]{2}', fid), f'Invalid feature ID: {fid}')
        require(row['业务功能'] not in names, f'{fid}: duplicate feature name: {row["业务功能"]}')
        names.add(row['业务功能'])
        for key, options in enums.items():
            require(row[key] in options, f'{fid}: invalid {key}: {row[key]}')
        decision, target = row['建议'], row['并入']
        if decision == '合并':
            require(target in rows and target != fid and rows[target]['建议'] not in ('合并', '删除'),
                    f'{fid}: invalid merge target: {target}')
        else:
            require(not target, f'{fid}: unexpected merge target: {target}')
        if decision in ('合并', '延期', '删除'):
            require(row['首版'] == '否', f'{fid}: incompatible first release decision: {decision}')
        check_evidence(fid, row['原版依据'])
    ordered = sorted(rows, key=lambda fid: (GROUP_ORDER.get(fid[0], len(GROUP_ORDER)), fid))
    return {fid: rows[fid] for fid in ordered}


def manual_links(routes, systems):
    # 路径有独立标题；系统号是列表项，只能链接到其实际所在的分段标题。
    paths, sections = {}, {}
    for page in sorted(MANUAL.glob('*.md')):
        for anchor, title in headings(page).items():
            if re.fullmatch(r'[A-Z][0-9]{3}', title):
                require(title not in paths, f'{page}: duplicate route heading {title}')
                paths[title] = f'{BASE}27功能入口/手册/{page.name}#{anchor}'
    cover(MANUAL, paths, routes)
    index = MANUAL / '系统索引.md'
    section = ''
    for line in index.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('## '):
            section = slug(line[3:])
        elif match := re.match(r'^- \*\*([0-9]+) · ', line):
            sid = match[1]
            require(section in headings(index) and sid not in sections, f'{index}: invalid system entry {sid}')
            sections[sid] = f'{BASE}27功能入口/手册/系统索引.md#{section}'
    cover(index, sections, systems)
    return paths, sections


def issues():
    records = {}
    for line in LEDGER.read_text(encoding='utf-8-sig').splitlines():
        if match := re.fullmatch(r'\|\s*\[(HY-[0-9]+)\]\(#([^)]+)\)\s*\|([^|]+)\|([^|]+)\|', line.strip()):
            key, anchor, title, level = (s.strip() for s in match.groups())
            require(key not in records and headings(LEDGER).get(anchor) == key and level in LEVELS,
                    f'{LEDGER}: invalid issue index entry {key}')
            records[key] = f'[{key} · {title}（{level}）]({BASE}{LEDGER.name}#{anchor})'
    ids = [s for s in headings(LEDGER).values() if re.fullmatch(r'HY-[0-9]+', s)]
    require(len(ids) == len(set(ids)), f'{LEDGER}: duplicate issue heading')
    cover(LEDGER, records, ids)
    return records


def ownership(filename, fields, source, features):
    rows = table(ROOT / filename, fields)
    cover(filename, rows, source)
    groups = defaultdict(list)
    for key in source:
        fid = rows[key]['功能ID']
        require(fid in features, f'{filename}: {key}: unknown feature {fid}')
        groups[fid].append(key)
    return rows, groups


def lookup(original, owners, features, columns):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    proposal = '功能ID 业务功能 建议 并入 首版'.split()
    fields = columns.split()
    writer.writerow(fields + proposal)
    for key, row in original.items():
        feature = features[owners[key]['功能ID']]
        writer.writerow([row[k] for k in fields] + [feature[k] for k in proposal])
    return stream.getvalue()


def generate():
    features = assessments()
    routes = table(TOPIC / '入口矩阵.csv', '路径ID 功能 入口类型 证据级别 系统ID 系统名', {'系统ID', '系统名'})
    systems = table(TOPIC / '系统目录.csv', '系统ID 系统名 分发 快捷目标 路径数 路径编号', {'路径编号'})
    related = defaultdict(set)
    for code, row in routes.items():
        require(row['证据级别'] in EVIDENCE, f'{code}: invalid evidence level')
        if sid := row['系统ID']:
            require(sid in systems, f'{code}: unknown original system {sid}')
            related[sid].add(code)
    for sid, row in systems.items():
        refs = row['路径编号'].split('|') if row['路径编号'] else []
        cover(f'System {sid}', refs, related[sid])
        require(len(refs) == len(set(refs)) and str(len(refs)) == row['路径数'], f'{sid}: inconsistent route count')
    paths, sections = manual_links(routes, systems)
    defects = issues()
    by_path, paths_of = ownership('路径归属.csv', '路径ID 功能ID', routes, features)
    by_system, systems_of = ownership('系统归属.csv', '系统ID 功能ID', systems, features)
    risks, risks_of = ownership('风险验收.csv', '缺陷ID 功能ID 规避与验收', defects, features)

    titles = {k: f"{k} {v['业务功能']}" for k, v in features.items()}

    def link(k):
        return f'[{titles[k]}](#{slug(titles[k])})'

    lines = ['# 原版功能全量评估与取舍清单', '',
             '供讨论的产品提案，不是原版规则或开发计划。首版指小规模本地可玩验证，不是上线。', '',
             f'[阅读提案与首版走查](README.md) · {len(features)} 个评估项（含待查集合） · [路径反查](路径反查.csv) {len(routes)} 条 · '
             f'[系统反查](系统反查.csv) {len(systems)} 项 · [原版问题台账]({BASE}{LEDGER.name}) {len(defects)} 条。', '',
             '路径按操作结果、系统按自身用途分别归类，两者可归到不同功能。路径有记录不代表已开放或请求成功；'
             '仅配置、未确认不能当成可用入口。系统号链接到 27 索引所在段；分发未匹配不排除其他操作路径。', '',
             '## 分组索引', '']
    groups = {group: [] for group in ['首版', *CHOICES]}
    for fid, f in features.items():
        groups[f['建议']].append(fid)
        if f['首版'] == '是':
            groups['首版'].append(fid)
    for group, ids in groups.items():
        lines.extend([f'**{group}（{len(ids)}）**：' + (' · '.join(map(link, ids)) or '无'), ''])
    lines.extend(['## 逐项评估', ''])
    for fid, f in features.items():
        lines.extend([f'### {titles[fid]}', '', f"**玩家需求**：{f['玩家需求']}", '',
                      f"**原版机制**：{f['原版机制']} [查原版依据]({BASE}{f['原版依据']})", ''])
        sys_links = []
        for sid in systems_of[fid]:
            s = systems[sid]
            note = '，无关联路径' if not related[sid] else ''
            sys_links.append(f"[{sid} · {s['系统名']}]({sections[sid]})（{s['分发']}{note}）")
        lines.append('- 原版系统：' + ('、'.join(sys_links) or '无直接归属的系统号'))
        for level in EVIDENCE:
            refs = [f'[{k}]({paths[k]})' for k in paths_of[fid] if routes[k]['证据级别'] == level]
            if refs:
                lines.append(f'- 原版路径（{level}）：' + '、'.join(refs))
        if not paths_of[fid]:
            lines.append('- 原版路径：无直接归属的入口记录，不能据此判断功能是否存在或可用。')
        elif all(routes[k]['证据级别'] in ('仅配置', '未确认') for k in paths_of[fid]):
            lines.append('- 以上路径均缺少已核实的操作证据，不作可用入口。')
        target = ' → ' + link(f['并入']) if f['并入'] else ''
        lines.extend(['', f"**提案：{f['建议']}**{target} · 首版：{f['首版']} · 核心关系：{f['核心关系']} · "
                      f"开发成本：{f['开发成本']} · 维护成本：{f['维护成本']}", '',
                      f"- 理由与范围：{f['理由与范围']}", f"- 数值经济影响：{f['数值经济影响']}",
                      f"- 玩家负担：{f['玩家负担']}", f"- 验收或重启条件：{f['验收或重启条件']}"])
        for key in risks_of[fid]:
            lines.append(f"- 原版记录 {defects[key]} → 提案规避与验收：{risks[key]['规避与验收']}")
        lines.extend(['', '[返回分组索引](#分组索引)', ''])
    return {'清单.md': '\n'.join(lines),
            '路径反查.csv': lookup(routes, by_path, features, '路径ID 功能 入口类型 证据级别 系统ID 系统名'),
            '系统反查.csv': lookup(systems, by_system, features, '系统ID 系统名 分发 快捷目标 路径数 路径编号')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='仅检查输入及生成结果是否一致')
    args = parser.parse_args()
    outputs = generate()
    stale = []
    for name, text in outputs.items():
        path = ROOT / name
        require(not path.is_symlink() and (not path.exists() or path.stat().st_nlink == 1),
                f'Unsafe output path: {path}')
        content = text.encode('utf-8')
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                stale.append(name)
        else:
            path.write_bytes(content)
    require(not stale, 'Missing or outdated: ' + ', '.join(stale))
    print('Checked' if args.check else 'Generated', ', '.join(outputs))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(str(error)) from None
