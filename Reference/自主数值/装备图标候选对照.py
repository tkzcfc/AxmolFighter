"""按 equip.lua 的显式 icon 盘点参考散图；不执行 Lua，不遍历资源目录。"""

import argparse
import csv
import hashlib
import io
import re
import struct
from collections import defaultdict
from pathlib import Path


OUTPUT = Path(__file__).resolve().with_suffix('.csv')
ROOT = OUTPUT.parents[2]
SOURCE = ROOT / 'AxmolFighter-Config/table/equip.lua'
RES = ROOT / 'heiyue/res'

# 仅为《装备部位与穿戴规则详设》第一节明示的参考位，不是新槽号。
POSITIONS = {1: '手环', 2: '衣服', 3: '裤子', 4: '手套',
             5: '鞋', 6: '项链', 7: '耳环', 8: '戒指'}
FIELDS = {'id', 'position', 'occupation', 'quality', 'level', 'icon'}


def references():
    """只接受当前导出格式的顶层记录；同路径的职业与品质必须成对保留。"""
    groups = {}
    seen = set()
    text = SOURCE.read_text(encoding='utf-8')
    records = re.findall(r'^    \{\n(.*?)^    \},?$', text, re.M | re.S)
    if len(records) != len(re.findall(r'^\s*icon\s*=', text, re.M)) or not records:
        raise ValueError('Unexpected record or icon count in equip.lua')
    for index, record in enumerate(records, 1):
        row = {}
        for key, value in re.findall(r'^        (\w+) = (.*?),?$', record, re.M):
            if key not in FIELDS:
                continue
            if key in row:
                raise ValueError(f'Duplicate {key} in record {index}')
            row[key] = value if key == 'icon' else int(value)
        if row.keys() != FIELDS or not re.fullmatch(r'"[\w./-]+\.png"', row['icon']):
            raise ValueError(f'Invalid fields in record {index}')
        icon = row['icon'][1:-1]
        identity = row['id'], row['occupation']
        if identity in seen or row['position'] not in POSITIONS:
            raise ValueError(f'Duplicate key or unknown position: {identity}')
        seen.add(identity)
        key = row['level'], row['position'], row['id']
        existing, pairs = groups.setdefault(icon, (key, {}))
        if existing != key:
            raise ValueError(f'Conflicting level, position or id for {icon}')
        pairs[row['occupation']] = row['quality']
    return groups


def metadata(icon):
    path = RES / icon
    if Path(icon).is_absolute() or '..' in Path(icon).parts or RES.resolve() not in path.resolve().parents:
        raise ValueError(f'Invalid resource path: {icon}')
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return '', '', ''
    if not data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR') or len(data) < 33:
        raise ValueError(f'Invalid PNG header: {icon}')
    width, height = struct.unpack_from('>II', data, 16)
    return width, height, hashlib.sha256(data).hexdigest()


def suggestion(level, qualities, shared_codes):
    if not shared_codes:
        return '缺图；不补首档或武器'
    if level in range(10, 101, 10):
        if qualities == {200}:
            return '同档同部位精良候选；普通可共形'
        if qualities == {400}:
            return '同档同部位稀有候选'
    if level == 10 and qualities == {100} and 200 in shared_codes:
        return '白蓝同图对照；不另计'
    return '备选；按内容去重'


def render():
    refs = references()
    files = {icon: metadata(icon) for icon in refs}
    paths = defaultdict(list)
    qualities = defaultdict(set)
    rows = []
    for icon, (key, pairs) in refs.items():
        rows.append((*key, icon, pairs))
        digest = files[icon][2]
        if digest:
            paths[digest].append(icon)
            qualities[digest].update(pairs.values())
    labels = {sha: f'G{i:03d}' for i, sha in enumerate(sorted(paths), 1)}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['position', '明示参考位', 'id', 'occupation:quality', 'level', 'icon',
                     '存在', '宽px', '高px', 'sha256', '同内容组', '组内路径数',
                     '组内品质码', '跨品质同图', '建议用途（非授权、非业务定义）'])
    for level, position, item_id, icon, pairs in sorted(rows):
        width, height, digest = files[icon]
        mapping = ';'.join(f'{occ}:{q}' for occ, q in sorted(pairs.items()))
        codes = sorted(qualities.get(digest, ()))
        group_info = ['', '', '', '未知']
        if digest:
            group_info = [labels[digest], len(paths[digest]), ';'.join(map(str, codes)),
                          '是' if len(codes) > 1 else '否']
        writer.writerow([position, POSITIONS[position], item_id, mapping, level, icon,
                         '是' if digest else '否', width, height, digest, *group_info,
                         suggestion(level, set(pairs.values()), codes)])
    return out.getvalue().encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare CSV bytes without writing')
    args = parser.parse_args()
    data = render()
    if args.check:
        if not OUTPUT.is_file() or data != OUTPUT.read_bytes():
            raise SystemExit(f'Missing or mismatched CSV: {OUTPUT.name}')
        print(f'Byte comparison passed: {OUTPUT.name}')
    else:
        OUTPUT.write_bytes(data)
        print(f'Wrote {len(data.splitlines()) - 1} references: {OUTPUT.name}')


if __name__ == '__main__':
    main()
