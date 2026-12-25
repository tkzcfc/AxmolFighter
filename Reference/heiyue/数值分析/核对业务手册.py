"""只读核对 28 业务手册的包内链接、首页目录和入口复核清单。Python 3.10+。"""

import csv
import re
from functools import cache
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent
BOOK = ROOT / '28业务手册'
HOME = BOOK / 'README.md'
REVIEW = BOOK / '入口复核.md'
MANUAL = ROOT / '27功能入口' / '手册'
MATRIX = MANUAL.parent / '入口矩阵.csv'
# 27 的路径编号由分册代码和序号组成，入口矩阵没有单独的分册列。
VOLUMES = dict(M='主城', A='活动', P='弹窗', D='玩法', N='交互', Y='养成', G='引导')
CODE = re.compile(r'([A-Z])[0-9]{3}')
LINK = re.compile(r'\[([^\]]*)\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\s*\)')
ROW = re.compile(r'\s*\|\s*(?=\[[A-Za-z][0-9]+\])' + LINK.pattern + r'\s*\|')


def load_matrix():
    routes = {}
    pending = set()
    with MATRIX.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.DictReader(stream, strict=True)
        if not {'路径ID', '证据级别'}.issubset(rows.fieldnames or []):
            raise ValueError(f'{MATRIX}:1: missing 路径ID or 证据级别')
        for row in rows:
            code = row['路径ID']
            match = CODE.fullmatch(code or '')
            if not match or match[1] not in VOLUMES or code in routes:
                raise ValueError(f'{MATRIX}:{rows.line_num}: invalid or duplicate ID {code}')
            if not row['证据级别']:
                raise ValueError(f'{MATRIX}:{rows.line_num}: missing 证据级别')
            routes[code] = MANUAL / (VOLUMES[match[1]] + '.md')
            if row['证据级别'] in {'仅配置', '未确认'}:
                pending.add(code)
    if not routes:
        raise ValueError(f'{MATRIX}: no routes')
    return routes, pending


def lines(path):
    fence = ''
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if fence:
            if line.strip() == fence:
                fence = ''
        elif marker := re.match(r'\s*(`{3,}|~{3,})', line):
            fence = marker[1]
        else:
            yield number, line


@cache
def anchors(path):
    result = set()
    for _, line in lines(path):
        if title := re.match(r'^ {0,3}#{1,6}\s+(.+)', line):
            text = re.sub(r'\s+#+$', '', LINK.sub(r'\1', title[1]).strip()).lower()
            base = re.sub(r'[^\w -]', '', text).replace(' ', '-')
            slug, suffix = base, 0
            while slug in result:
                suffix += 1
                slug = f'{base}-{suffix}'
            result.add(slug)
    return result


def destination(page, href):
    url = urlsplit(href.strip('<>'))
    if url.scheme or url.netloc:
        return None, ''
    target = (page.parent / unquote(url.path)).resolve() if url.path else page
    return target, unquote(url.fragment)


def main():
    routes, pending = load_matrix()
    pages = set(BOOK.glob('*.md'))
    listed, seen, errors = set(), {}, []
    for missing in sorted({HOME, REVIEW} - pages):
        errors.append(f'Missing page: {missing.name}')
    for page in sorted(pages):
        for number, line in lines(page):
            where = f'{page.name}:{number}'
            if page == REVIEW and (row := ROW.match(line)):
                code, href = row.groups()
                if code not in pending:
                    errors.append(f'{where}: unexpected review ID {code}')
                elif destination(page, href) != (routes[code], code.lower()):
                    errors.append(f'{where}: wrong review link for {code}: {href}')
                elif code in seen:
                    errors.append(f'{where}: duplicate {code}, first at {seen[code]}')
                else:
                    seen[code] = where
            for label, href in LINK.findall(re.sub(r'`[^`]*`', '', line)):
                target, anchor = destination(page, href)
                if target is None:
                    continue
                if not target.is_relative_to(ROOT) or not target.is_file():
                    errors.append(f'{where}: missing or outside package: {href}')
                    continue
                if page == HOME:
                    listed.add(target)
                if anchor and target.suffix == '.md' and anchor not in anchors(target):
                    errors.append(f'{where}: missing heading: {href}')
                if target.parent == MANUAL:
                    code = anchor.upper()
                    if CODE.fullmatch(code) and routes.get(code) != target:
                        errors.append(f'{where}: unknown ID or wrong volume: {href}')
                    if CODE.fullmatch(label) and label != code:
                        errors.append(f'{where}: {label} does not match {href}')
    for page in sorted(pages - listed - {HOME}):
        errors.append(f'{HOME.name}: missing link to {page.name}')
    for code in sorted(pending - seen.keys()):
        errors.append(f'{REVIEW.name}: missing {code}')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {len(pages)} pages and {len(seen)} review entries.')


if __name__ == '__main__':
    try:
        main()
    except csv.Error as error:
        raise SystemExit(f'{MATRIX}: {error}') from None
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
