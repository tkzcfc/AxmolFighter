"""只读核对阶段 27 随包三表和报告；可选核对 CLI 与引用行号。Python 3.10+。"""

import argparse
import csv
import json
import re
import subprocess
from collections import defaultdict
from html.parser import HTMLParser
from io import StringIO
from itertools import islice
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TOPIC = ROOT / '27功能入口'
DATA = ROOT / '00数据' / '明细'
REPORT = ROOT / '分析器' / '功能入口与打开路径.html'
FILES = dict(paths='入口矩阵', systems='系统目录', links='入口引用')
GROUPS = dict(M='主城', A='活动', P='弹窗', D='玩法', N='交互', Y='养成', G='引导')
SOURCES = ('config_operating_activity', 'config_activity_notice', 'other_daily_activity', 'other_openfunction')
KINDS = '主界面 菜单 面板按钮 弹窗按钮 自动弹窗 NPC 地图交互 任务跳转 引导跳转 活动横幅 系统事件 其他'.split()
EVIDENCE = '调用已核 条件分支 仅配置 未确认'.split()
PATH = '路径ID 系统ID 功能 入口类型 起点 操作路径 目标 条件 证据级别 源码位置 边界'.split()
ROUTE = '系统ID 系统名 路由链 落点ID 分发 快捷目标 路由证据'.split()
COLUMNS = dict(paths=PATH + ['系统名', '配置等级'],
               systems=ROUTE + '配置等级 落点等级 子系统 路径数 路径编号'.split(),
               links='来源表 原行键 字段 下标 系统ID 系统名 配置等级 路径编号'.split())

# ui/XViewFactory.lua:391-894,924-931,934-1519,1602-1701。保留两张注册表的交集，
# 不从路由底表反推优先级。普通商城在随包 openfunction 键域内只命中 1250，不含 1023。
SPECIAL = {40, 94, 115, 175, 186, 258}
VIEWS = {
    1, 3, 4, 5, 6, 9, 12, 19, 21, 23, 25, 32, 33, 34, 38, 46, 48, 72, 79, 80, 85, 93, 95, 98,
    108, 109, 110, 116, 117, 118, 121, 122, 123, 124, 125, 126, 127, 129, 131, 132, 138, 139,
    140, 141, 142, 146, 147, 150, 152, 155, 156, 158, 161, 164, 169, 170, 173, 174, 176, 178,
    181, 184, 185, 187, 188, 190, 191, 192, 193, 194, 195, 197, 201, 202, 207, 209, 210, 219,
    232, 234, 243, 252, 253, 254, 255, 256, 257, 260, 266, 267, 280, 281, 283, 284, 290, 291, 292,
}
FUNCTIONS = {
    2, 8, 14, 15, 16, 20, 27, 29, 35, 36, 37, 40, 42, 44, 45, 47, 49, 50, 52, 53, 57, 67, 70, 71,
    78, 82, 83, 84, 86, 87, 88, 89, 90, 94, 96, 97, 107, 112, 113, 115, 119, 120, 128, 130, 143,
    144, 151, 154, 159, 160, 165, 166, 167, 168, 171, 172, 175, 182, 183, 186, 189, 196, 199,
    204, 206, 208, 215, 216, 217, 220, 221, 222, 227, 228, 229, 231, 235, 236, 237, 238, 239,
    240, 241, 242, 244, 245, 247, 248, 249, 250, 258, 259, 261, 263, 264, 268, 269, 271, 272,
    280, 281, 282, 283, 284, 289, 290, 291, 292,
}


def rows(path, columns=None):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader)
        assert header and len(set(header)) == len(header), (path, header)
        assert columns is None or header == columns, (path, header, columns)
        result = []
        for line in reader:
            assert len(line) == len(header), (path, reader.line_num, line)
            result.append(dict(zip(header, line)))
        assert result, path
        return result


def indexed(records, key, label):
    result = {}
    for row in records:
        value = row[key]
        assert re.fullmatch('[1-9][0-9]*', value) and int(value) not in result, (label, key, value)
        result[int(value)] = row
    return result


def references(text, label, limits):
    for ref in text.split(';'):
        match = re.fullmatch(r'([^:;\\\r\n]+\.lua):([1-9][0-9]*)(?:-([1-9][0-9]*))?', ref)
        assert match, (label, ref)
        name, start, end = match.groups()
        assert not {'', '.', '..'}.intersection(name.split('/')), (label, ref)
        last = int(end or start)
        assert int(start) <= last, (label, ref)
        limits[name] = max(limits.get(name, 0), last)


def check_source(src, limits):
    # 每个精确文件只计行到最远引用，不枚举目录、不解析或执行 Lua。
    src = src.resolve(strict=True)
    for name, last in limits.items():
        path = (src / name).resolve(strict=True)
        assert path.is_relative_to(src) and path.is_file(), name
        with path.open('rb') as stream:
            count = sum(1 for _ in islice(stream, last))
        assert count == last, (name, 'last reference', last, 'file lines', count)
    print(f'源码位置：{len(limits)} 个引用文件的行号均未越界。')


def route(start, children):
    # EnterQuickEntry:1705-1752。重定向、递归首子均在等级判断及查注册表之前。
    chain = [start]
    while True:
        current = chain[-1]
        if current == 270:
            target = 250
        elif current in SPECIAL or children[current][0] <= 0:
            break
        else:
            target = children[current][0]
        assert target in children and target not in chain, (chain, target)
        chain.append(target)
    if current in VIEWS:
        dispatch = 'ToViewArr'
    elif current == 1250:
        dispatch = '商城请求'
    elif current in FUNCTIONS:
        dispatch = '函数'
    else:
        dispatch = '未匹配'
    return '>'.join(map(str, chain)), current, dispatch


def routes(config, limits):
    base = indexed(rows(TOPIC / '路由底表.csv', ROUTE), '系统ID', '路由底表')
    assert base.keys() == config.keys(), base.keys() ^ config.keys()
    children = {}
    for key, row in config.items():
        assert row['id'] == str(key) and re.fullmatch('0|[1-9][0-9]*', row['open_lv']), key
        subs = json.loads(row['subsystem'])
        assert isinstance(subs, list) and subs and all(type(n) is int for n in subs), (key, subs)
        children[key] = subs
    for key, row in base.items():
        assert all(v.strip() for v in row.values()), row
        references(row['路由证据'], key, limits)
        chain, dest, dispatch = route(key, children)
        got = row['路由链'], row['落点ID'], row['分发']
        assert got == (chain, str(dest), dispatch), (key, got, chain, dest, dispatch)
        assert row['快捷目标'] == base[dest]['快捷目标'], (key, dest, row['快捷目标'])
        assert (row['快捷目标'] == '未匹配') == (dispatch == '未匹配'), key
    return base, children


def check_npcs(paths):
    # 营地的两个数组按位置配对；数组下标本身不是地图槽号。
    camps = defaultdict(lambda: defaultdict(set))
    for row in rows(DATA / 'map_camp.csv'):
        for npc, slot in zip(json.loads(row['npc_ids']), json.loads(row['npc_slots']), strict=True):
            camps[npc][slot].add(row['原行键'])

    records = indexed(rows(DATA / 'entity_npc.csv'), '原行键', 'entity_npc')
    npcs = [(key, json.loads(records[key]['system_id'])) for key in sorted(records)]
    active = [(key, args) for key, args in npcs if args[0] != 0]
    assert len(active) == 10 and sum(len(args) for _, args in active) == 14
    number = 0
    for npc, args in active:
        for index, value in enumerate(args):
            number += 1
            code = f'N{number:03}'
            row = paths[code]
            start = row['起点']
            assert row['入口类型'] == 'NPC' and re.search(rf'NPC\s*{npc}(?!\d)', start), (code, npc, start)
            assert row['系统ID'] == (str(value) if index == 0 else ''), (code, npc, args, row['系统ID'])
            if index:
                assert str(value) in re.findall(r'\d+', row['目标']), (code, value, row['目标'])
            if not camps[npc]:
                assert '未放置' in start, (code, start)
                continue
            # 单槽可先列营地再写槽号；多槽时分别核对每一组，避免串槽。
            parts = re.split(r'槽\s*(\d+)', start)
            if len(parts) == 3:
                parts[2] += ' ' + parts[0]
            groups = {int(slot): set(re.findall(r'\d+', text)) for slot, text in zip(parts[1::2], parts[2::2])}
            for slot, ids in camps[npc].items():
                assert ids <= groups.get(slot, set()), (code, slot, ids, start)


def check_coverage(records, sources):
    paths = {row['路径ID']: row for row in records}
    for source, prefix, offset, count in [('config_operating_activity', 'A', 0, 40),
                                          ('config_activity_notice', 'A', 40, 5),
                                          ('other_daily_activity', 'D', 6, 17)]:
        assert sources[source].keys() == set(range(1, count + 1)), source
        for key, config in sources[source].items():
            code = f'{prefix}{offset + key:03}'
            row = paths[code]
            assert row['系统ID'] == config['system_id'], (code, row['系统ID'], config['system_id'])
            if source == 'config_activity_notice':
                if key <= 4:
                    assert config['show'] == '0' and row['证据级别'] == '仅配置', code
                else:
                    assert int(config['show']) and int(config['skip']) and row['证据级别'] != '仅配置', code

    messages = indexed(rows(DATA / 'other_message_push.csv'), '原行键', 'other_message_push')
    assert messages.keys() == set(range(1, 33))
    clocks = 0
    for key, config in messages.items():
        code = f'M{800 + key}'
        row = paths[code]
        if int(config['system_id']) > 0:
            assert row['系统ID'] == config['system_id'], (code, row['系统ID'], config['system_id'])
        if config['message_type'] == '3':
            clocks += 1
            assert '时钟' in row['起点'] or 'UiMainCityActivity' in row['起点'], (code, row['起点'])
    assert clocks == 10, clocks
    check_npcs(paths)


def model():
    sources = {name: indexed(rows(DATA / f'{name}.csv'), '原行键', name) for name in SOURCES}
    config = sources['other_openfunction']
    limits = {}
    base, children = routes(config, limits)
    paths, systems, links = [], [], []
    by_system = defaultdict(list)
    for prefix, group in GROUPS.items():
        records = rows(TOPIC / f'{group}路径.csv', PATH)
        previous = None
        for row in sorted(records, key=lambda r: r['路径ID']):
            code, sid = row['路径ID'], row['系统ID']
            assert re.fullmatch(prefix + '[0-9]{3}', code) and code != previous, (group, code)
            previous = code
            assert all(row[k].strip() for k in PATH if k not in ('系统ID', '边界')), row
            assert row['入口类型'] in KINDS and row['证据级别'] in EVIDENCE, row
            references(row['源码位置'], code, limits)
            name = level = ''
            if sid:
                assert re.fullmatch('[1-9][0-9]*', sid) and int(sid) in config, (code, sid)
                key = int(sid)
                name, level = base[key]['系统名'], config[key]['open_lv']
                by_system[key].append(code)
            paths.append(dict(row, 系统名=name, 配置等级=level))

    check_coverage(paths, sources)
    for key in sorted(config):
        row, info = base[key], config[key]
        dest = int(row['落点ID'])
        codes = by_system[key]
        systems.append(dict(row, 配置等级=info['open_lv'], 落点等级=config[dest]['open_lv'],
                            子系统=info['subsystem'], 路径数=str(len(codes)), 路径编号='|'.join(codes)))

    for name, records in sources.items():
        for key in sorted(records):
            if name == 'other_openfunction':
                field = 'subsystem'
                refs = [(str(i), n) for i, n in enumerate(children[key], 1) if n > 0]
            else:
                field = 'system_id'
                refs = [('', int(records[key][field]))]
            for index, sid in refs:
                assert sid in config, (name, key, field, index, sid)
                links.append(dict(来源表=name, 原行键=str(key), 字段=field, 下标=index, 系统ID=str(sid),
                                  系统名=base[sid]['系统名'], 配置等级=config[sid]['open_lv'],
                                  路径编号='|'.join(by_system[sid])))
    return dict(paths=paths, systems=systems, links=links), limits


def compare(mode, columns, data, expected, label):
    assert columns == COLUMNS[mode], (label, columns, COLUMNS[mode])
    assert len(data) == len(expected), (label, 'row count', len(data), len(expected))
    for i, (got, row) in enumerate(zip(data, expected, strict=True), 1):
        want = [row[k] for k in columns]
        assert got == want, (label, i, got, want)


def check_csv(stream, mode, expected, label):
    reader = csv.reader(stream, strict=True)
    compare(mode, next(reader, None), list(reader), expected, label)


class Report(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        key = dict(attrs).get('id')
        if tag == 'script' and key in {f'{mode}-data' for mode in FILES}:
            assert key not in self.blocks, ('duplicate report data', key)
            self.current = key
            self.blocks[key] = []

    def handle_data(self, data):
        if self.current:
            self.blocks[self.current].append(data)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.current = None

    def check(self, html, tables):
        self.feed(html)
        self.close()
        for mode, expected in tables.items():
            key = f'{mode}-data'
            assert key in self.blocks, ('missing report data', key)
            table = json.loads(''.join(self.blocks[key]))
            assert set(table) == {'c', 'r'} and isinstance(table['r'], list), key
            compare(mode, table['c'], table['r'], expected, key)


def cli_checks(exe, tables):
    fields = dict(id='系统ID', path='路径ID', kind='入口类型', evidence='证据级别', source='来源表')

    def call(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode='paths', *, default=False, **filters):
        args = ['feature'] if default else ['feature', mode]
        args.extend(f'{k}={v}' for k, v in filters.items())
        query = filters.pop('q', '')
        expected = [r for r in tables[mode] if all(r[fields[k]] == v for k, v in filters.items())
                    and any(query in cell for cell in r.values())]
        assert expected, args
        p = call(*args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        check_csv(StringIO(p.stdout), mode, expected, args)

    verify(default=True)
    paths = tables['paths']
    sample = next(r for r in paths if r['系统ID'])
    verify(default=True, path=sample['路径ID'])
    verify(path=sample['路径ID'], kind=sample['入口类型'], evidence=sample['证据级别'],
           id=sample['系统ID'], q=sample['功能'][:2])
    for key in ('kind', 'evidence', 'source'):
        mode = 'links' if key == 'source' else 'paths'
        for value in sorted({r[fields[key]] for r in tables[mode]}):
            verify(mode, **{key: value})
    for mode, records in tables.items():
        verify(mode)
        verify(mode, id=min((r['系统ID'] for r in records if r['系统ID']), key=int))
        verify(mode, q='1')
        verify(mode, q=next(r['系统名'][:1] for r in records if r['系统名']))
    verify(q='.lua:')
    verify('systems', q=sample['路径ID'])
    verify('systems', id='270', q='>250')
    verify('systems', q='requestNavigate')
    link = next(r for r in tables['links'] if r['下标'])
    verify('links', source=link['来源表'], id=link['系统ID'], q='bsyst')
    p = call('featurereport')
    assert p.returncode == 0 and not p.stderr and '<html' in p.stdout.lower(), (p.returncode, p.stderr)
    Report().check(p.stdout, tables)

    invalid = [('unknown',), ('paths', 'systems'), ('=1',), ('other=1',), ('kind=主界'),
               ('evidence=调用'), ('path=M01',), ('path=m001',), ('path=Z001',), ('links', 'source=other'),
               ('paths', 'source=' + SOURCES[0]), ('systems', 'source=' + SOURCES[0])]
    for mode in ('systems', 'links'):
        for key in ('kind', 'path', 'evidence'):
            invalid.append((mode, f'{key}={sample[fields[key]]}'))
    for mode in FILES:
        for bad in ('', '0', '01', '-1', '+1', '1.0', '1x', ' 1', '1 ', '１', '999999', '9' * 30):
            invalid.append((mode, f'id={bad}'))
        invalid.extend([(mode, 'q='), (mode, 'q=__no_such_feature__'), (mode, 'unknown=1'),
                        (mode, 'q=1', 'q=1'), (mode, 'id=1', 'id=1')])
    for key in ('kind', 'path', 'evidence', 'source'):
        mode = 'links' if key == 'source' else 'paths'
        option = f'{key}={tables[mode][0][fields[key]]}'
        invalid.extend([(mode, key + '='), (mode, option, option)])
    other = next(r['系统ID'] for r in tables['systems'] if r['系统ID'] != sample['系统ID'])
    invalid.append(('paths', 'path=' + sample['路径ID'], 'id=' + other))
    rejected = [('feature', *args) for args in invalid] + [('featurereport', 'paths'), ('featurereport', 'id=1')]
    for args in rejected:
        p = call(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：三表、默认模式、筛选、报告和 {len(rejected)} 项拒绝调用通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='额外核对 feature 和 featurereport 命令')
    parser.add_argument('--src', type=Path, help='heiyue/src 目录，仅检查精确引用文件和行号')
    args = parser.parse_args()
    tables, limits = model()
    for mode, name in FILES.items():
        path = TOPIC / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            check_csv(stream, mode, tables[mode], path.name)
        print(f'{path.name}：{len(tables[mode])} 行核对通过。')
    Report().check(REPORT.read_text(encoding='utf-8-sig'), tables)
    print(f'{REPORT.name}：三份内嵌数据核对通过。')
    if args.src is not None:
        check_source(args.src, limits)
    if args.bin is not None:
        cli_checks(args.bin.resolve(strict=True), tables)


if __name__ == '__main__':
    main()
