"""阶段 21 只读核对：以 00 明细复算职业、替换、技能和候选命中，交叉检查 01/05/07。Python 3.10+。"""

import argparse
import csv
import json
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from functools import cache
from io import StringIO
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FILES = dict(careers='职业对照', changes='转职替换', skills='技能对照', paths='候选命中')
KEYS = dict(careers=('转职',), changes=('转职', '序号'), skills=('职业', '叶'), paths=('职业', '叶', '段序'))

# 01成长/说明.md §6：创角、转职和展示键是三套入口，不从叶键或展示键猜职业。
BASE = {1: '神月', 2: 'LING', 4: '莉莉姆'}
BRANCHES = {
    11: (1, '苍炎骑士', 111), 12: (1, '次元领主', 112),
    21: (2, '逐影之心', 221), 22: (2, '神兵之眼', 222),
    41: (4, '虚空魔女', 441), 42: (4, '雷光神使', 442),
}


def read_csv(stream):
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames
    assert header and all(header) and len(set(header)) == len(header), header
    for row in reader:
        assert None not in row and None not in row.values(), (reader.line_num, row)
        yield row


def rows(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as stream:
        yield from read_csv(stream)


def index(records, *fields):
    result = {}
    for row in records:
        key = tuple(Decimal(row[f]) for f in fields)
        assert key not in result, ('duplicate', fields, key)
        result[key] = row
    return result


@cache
def raw(name):
    data = {}
    for r in rows(f'00数据/明细/{name}.csv'):
        key = int(r.pop('原行键'))
        assert key not in data, (name, key)
        data[key] = r
    return data


def positive(text):
    return [n for n in json.loads(text) if n > 0]


def tree_leaves():
    control = index(rows('07技能神器/树叶与改造入口.csv'), '树键', '叶键')
    trees, previews = defaultdict(list), {}
    for tree, t in raw('skill_tree').items():
        job = int(t['profession_type'])
        assert int(t['tree_type']) == (1 if job in BASE else 2)
        for group in ('leaf_ids', 'leaf_rub_id', 'leaf_buff_id'):
            for leaf in positive(t[group]):
                assert leaf not in previews, leaf
                trees[job].append((tree, leaf))
                r = raw('skill_leaf')[leaf]
                ref = control.pop((tree, leaf))
                assert (group, r['skill_id'], r['unlock_role_level']) == (ref['集合'], ref['战斗技能键'], ref['角色等级'])
                chips = previews[leaf] = positive(r['chip_ids'])
                assert '|'.join(map(str, chips)) == ref['预览芯片键'], leaf
                assert '|'.join(raw('skill_chip')[c]['sp'] for c in chips) == ref['预览对应SP'], leaf
                for c in chips:
                    chip = raw('skill_chip')[c]
                    assert (int(chip['belong_tree_id']), int(chip['belong_leaf_id'])) == (tree, leaf), c
    assert not control and trees.keys() == BASE.keys() | BRANCHES.keys()
    assert len(previews) == 72 and sum(map(len, previews.values())) == 153
    return trees, previews


def base_stats(base):
    fair = 10000 * base + 1
    attr, standard = raw('entity_attribute')[fair], raw('entity_fight_value')[30]
    hp, atk, defense = (int(attr[k]) for k in ('hp', 'atk', 'def'))
    assert all(attr[k] == standard[k] for k in ('hp', 'atk', 'def'))
    level = next(r for r in rows('01成长/等级战力对照.csv') if r['键'] == '30')
    assert int(level['战力']) == int(standard['fight_value']) == atk + defense + (hp + 5) // 10

    def rules(job):
        return Counter((r['primary_attributes'], r['result_attributes'], r['coefficient'])
                       for r in raw('attribute_change').values() if int(r['occupation']) == job)

    def equipment(job):
        ignored = {'goods_id', 'name_id', 'spine_id'}
        return {key: {k: v for k, v in r.items() if k not in ignored}
                for key, r in raw(f'item_equip_role_type{job}').items()}

    conversions, reference = rules(base), rules(1)
    gear, baseline = equipment(base), equipment(1)
    assert gear.keys() == baseline.keys()
    return dict(公平键=fair, HP=hp, ATK=atk, DEF=defense, 标准量=atk + int(raw('skill_hurt')[30]['hurt']),
                转换条数=conversions.total(), 转换差异=(conversions - reference).total(),
                同键装备数=len(gear), 装备差异=sum(gear[k] != baseline[k] for k in gear))


def replacements(job, previews):
    base, name, display = BRANCHES[job]
    transfer = raw('other_transfer_data')[display]
    before, after = (json.loads(transfer[f'skill_leaf_id_{side}']) for side in ('before', 'after'))
    for number, (old, new) in enumerate(zip(before, after, strict=True), 1):
        old_leaf, new_leaf = (raw('skill_leaf')[i] for i in (old, new))
        src, dst = (int(r['skill_id']) for r in (old_leaf, new_leaf))
        a, b = (raw('skill_attack')[i] for i in (src, dst))
        # 只匹配原叶正向预览中的本职业样式，不能纳入仅反向归属的芯片。
        eligible = [c for c in previews[old] if (r := raw('skill_chip')[c])['chip_type'] == '1'
                    and (int(r['belong_leaf_id']), int(r['relate_id']), int(r['belong_profession'])) == (old, new, job)]
        assert len(eligible) == 1, (job, old, new, eligible)
        chip = raw('skill_chip')[eligible[0]]
        yield dict(基础职业=base, 转职=job, 转职名称=name, 展示键=display, 序号=number, 原叶=old, 替换叶=new,
                   芯片=eligible[0], 芯片等级=int(chip['lv_limit']), SP=int(chip['sp']), 自动学习=int(chip['automatic_learn']),
                   原技能=src, 替换技能=dst, 原面板=Decimal(old_leaf['skill_damage_factor']),
                   替换面板=Decimal(new_leaf['skill_damage_factor']), 原CD毫秒=int(a['cd']), 替换CD毫秒=int(b['cd']),
                   原MP=int(a['mp']), 替换MP=int(b['mp']))


def career(job, stats, trees, previews, changes):
    base, name, display = BRANCHES[job]
    (level,), (first, count), (reset, cost) = (json.loads(raw('world_config')[k]['value']) for k in (184, 185, 186))
    transfer = raw('other_transfer_data')[display]
    added, shown = (json.loads(transfer[f'skill_leaf_id_{key}']) for key in ('new', 'show'))
    assert set(added + shown) <= raw('skill_leaf').keys()
    cd = {r['序号'] for r in changes if r['替换CD毫秒'] > r['原CD毫秒']}
    mp = {r['序号'] for r in changes if r['替换MP'] > r['原MP']}
    return dict(基础职业=base, 基础名称=BASE[base], 转职=job, 转职名称=name, 展示键=display, **stats,
                转职等级=level, 初转物品=first, 初转数量=count, 换职物品=reset, 换职数量=cost,
                基础叶数=len(trees[base]), 分支叶数=len(trees[job]), 分支预览芯片数=sum(len(previews[i]) for _, i in trees[job]),
                替换对数=len(changes), 到转职级满足芯片等级=sum(r['芯片等级'] <= level for r in changes),
                展示替换SP=sum(r['SP'] for r in changes), 到转职级累计SP=sum(int(raw('other_exp')[i]['skill_sp']) for i in range(1, level + 1)),
                CD增加=len(cd), MP增加=len(mp), 任一增加=len(cd | mp), 新增叶=added, 展示叶=shown)


def split_row(table, key):
    return raw(table if key < 2_000_000 else table + '2')[key]


def effects(effect_id, edge='直接', ancestors=(), prefix=''):
    # 只对当前栈查环；重复槽、汇合路径和重复动作都要各自计入。
    assert effect_id not in ancestors, (ancestors, effect_id)
    stack = (*ancestors, effect_id)
    path = f'{prefix}{effect_id}'
    effect = split_row('entity_effect', effect_id)
    hit_id = int(effect['hit_id'])
    if hit_id > 0 and effect['hit_target'] != '1':
        hit = raw('skill_hit')[hit_id]
        if hit['hit_type'] != '-1' and Decimal(hit['hurt_rate']) > 0:
            yield path, edge, effect_id, hit_id, hit, Decimal(effect['energy'])
    following = int(effect['next_effect_id'])
    if following > 0:
        yield from effects(following, '接续', stack, f'{path}→')
    for action in positive(effect['action_ids']):
        child_action = split_row('action_attack_effect', action)
        for child in positive(child_action['effect_ids']):
            yield from effects(child, '子效', stack, f'{path}→动作[{action}]→')


def candidates(source, job, leaf, skill, standard):
    steps, actions, result = set(), 0, []
    while skill > 0:
        assert skill not in steps, (job, leaf, skill)
        steps.add(skill)
        step = raw('skill_attack')[skill]
        direction = json.loads(step['action_ids'])[0]
        actions += len(direction)
        for position, action in enumerate(direction, 1):
            r = raw('action_attack')[action]
            frames = json.loads(r['effect_frames'])
            # 帧数组可有额外项，按原始出效槽下标取帧，不先压缩空槽。
            for slot, root in enumerate(json.loads(r['effect_ids'])):
                if root <= 0:
                    continue
                for path, edge, final, key, h, energy in effects(root):
                    rate = Decimal(h['hurt_rate'])
                    result.append(dict(来源=source, 职业=job, 叶=leaf, 段序=len(result) + 1, 技能步=len(steps),
                                       战斗技能=skill, 动作序=position, 角色动作=action, 出效帧=frames[slot], 初始特效=root,
                                       路径=path, 类型=edge, 结算特效=final, 命中键=key, 命中条件=int(h['hit_condition']),
                                       次数=int(h['hit_counts']), 间隔毫秒=int(h['hit_interval']), 倍率=rate,
                                       PVP倍率=Decimal(h['pvp_hurt_rate']), 取整伤害=int(standard * rate), 名义回能=energy))
        skill = int(step['next_skill'])
    return len(steps), actions, result


def summarize(job, tree, leaf, standard, change=None):
    source = '替换' if change else '挂树'
    base, name = (job, BASE[job]) if job in BASE else BRANCHES[job][:2]
    old = change['原叶'] if change else leaf
    info = raw('skill_leaf')[leaf]
    skill = int(info['skill_id'])
    attack = raw('skill_attack')[skill]
    steps, actions, paths = candidates(source, job, leaf, skill, standard)
    counts = Counter(r['类型'] for r in paths)
    summary = dict(来源=source, 基础职业=base, 职业=job, 职业名称=name, 树=tree, 原叶=old, 叶=leaf, 技能=skill,
                   解锁等级=int(raw('skill_leaf')[old]['unlock_role_level']), 芯片=change['芯片'] if change else None,
                   芯片等级=change['芯片等级'] if change else None, SP=change['SP'] if change else None,
                   面板=Decimal(info['skill_damage_factor']), 标准量=standard, CD毫秒=int(attack['cd']),
                   PVP冷却毫秒=int(attack['pvp_cd']), MP=int(attack['mp']), EP=int(attack['ep']), 晶体=int(attack['crystal']),
                   方向数=len(json.loads(attack['action_ids'])), 技能步数=steps, 动作数=actions,
                   直接段=counts['直接'], 接续段=counts['接续'], 子效段=counts['子效'], 候选段=len(paths),
                   间隔段=sum(r['间隔毫秒'] > 0 for r in paths))
    for dest, key in [('倍率和', '倍率'), ('PVP倍率和', 'PVP倍率'), ('逐段取整合计', '取整伤害'), ('名义回能', '名义回能')]:
        summary[dest] = sum(r[key] for r in paths) if paths else None
    return summary, paths


def check_sample(paths):
    ref = [r for r in rows('05实战/命中链.csv') if r['组'] == '主角']
    columns = dict(叶='skill_leaf', 战斗技能='skill_attack', 角色动作='action_attack', 出效帧='出效帧',
                   初始特效='初始特效', 结算特效='结算特效', 命中键='skill_hit', 命中条件='hit_condition',
                   次数='hit_counts', 间隔毫秒='hit_interval毫秒', 倍率='hurt_rate', 名义回能='energy')
    for leaf, n in [(10010, 6), (10050, 3)]:
        hits = [p for p in paths if p['叶'] == leaf]
        assert len(hits) == n
        for hit, control in zip(hits, (r for r in ref if int(r['skill_leaf']) == leaf), strict=True):
            for key, field in columns.items():
                assert hit[key] == Decimal(control[field]), (leaf, hit['段序'], key)


def model():
    trees, previews = tree_leaves()
    stats = {base: base_stats(base) for base in BASE}
    careers, changes, skills, paths = [], [], [], []
    for job, (base, _, _) in BRANCHES.items():
        pairs = list(replacements(job, previews))
        careers.append(career(job, stats[base], trees, previews, pairs))
        changes.extend(pairs)
    for job, entries in trees.items():
        base = job if job in BASE else BRANCHES[job][0]
        for tree, leaf in entries:
            summary, hits = summarize(job, tree, leaf, stats[base]['标准量'])
            skills.append(summary)
            paths.extend(hits)
    for change in changes:
        base = change['基础职业']
        tree, = (t for t, leaf in trees[base] if leaf == change['原叶'])
        summary, hits = summarize(change['转职'], tree, change['替换叶'], stats[base]['标准量'], change)
        skills.append(summary)
        paths.extend(hits)
    data = dict(careers=careers, changes=changes, skills=skills, paths=paths)
    for mode, count in zip(FILES, (6, 25, 97, 510), strict=True):
        assert len(index(data[mode], *KEYS[mode])) == count, mode
    assert Counter(r['来源'] for r in skills) == {'挂树': 72, '替换': 25}
    assert Counter(r['来源'] for r in paths) == {'挂树': 381, '替换': 129}
    assert all(r['转换条数'] == 10 and r['同键装备数'] == 248 and r['转换差异'] == r['装备差异'] == 0 for r in careers)
    check_sample(paths)
    return data


def equivalent(text, expected):
    if expected is None:
        return text == ''
    if isinstance(expected, str):
        return text == expected
    if isinstance(expected, list):
        values = json.loads(text) if text.startswith('[') else text.split('|')
        return [Decimal(n) for n in values] == expected
    return Decimal(text) == expected


def compare(mode, stream, expected, label):
    actual = list(read_csv(stream))
    assert actual and list(actual[0]) == list(expected[0]), (label, list(actual[0]) if actual else 'empty')
    got, want = (index(records, *KEYS[mode]) for records in (actual, expected))
    assert got.keys() == want.keys(), (label, len(got), len(want), list(got.keys() ^ want.keys())[:5])
    for key, row in want.items():
        for col, value in row.items():
            text = got[key][col]
            try:
                ok = equivalent(text, value)
            except (InvalidOperation, ValueError, TypeError) as exc:
                raise AssertionError((label, key, col, text, value)) from exc
            assert ok, (label, key, col, text, value)


def check_cli(exe, data):
    def run(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, capture_output=True, encoding='utf-8-sig', timeout=60)

    def verify(mode, *args, job=None, leaf=None):
        job_field = '转职' if mode in ('careers', 'changes') else '职业'
        fields = ('原叶', '替换叶') if mode == 'changes' else ('叶',)
        expected = [r for r in data[mode] if (job is None or r[job_field] == job)
                    and (leaf is None or any(r[f] == leaf for f in fields))]
        assert expected, args
        p = run('profession', *args)
        assert p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr)
        compare(mode, StringIO(p.stdout), expected, args)

    verify('careers')
    verify('careers', 'job=11', job=11)
    verify('skills', 'skills', 'leaf=10030', leaf=10030)  # 挂树但无候选，合计应留空。
    for mode in FILES:
        verify(mode, mode)
        verify(mode, mode, 'job=41', job=41)
    for mode in ('changes', 'skills', 'paths'):
        verify(mode, mode, 'leaf=10010', leaf=10010)
        verify(mode, mode, 'leaf=10012', leaf=10012)
        verify(mode, mode, 'leaf=10012', 'job=11', job=11, leaf=10012)
    for mode in ('skills', 'paths'):
        verify(mode, mode, 'job=1', job=1)
        verify(mode, mode, 'job=1', 'leaf=10010', job=1, leaf=10010)

    invalid = [('unknown',), ('careers', 'skills'), ('other=11',), ('job=11', 'job=11'),
               ('skills', 'leaf=10010', 'leaf=10012'), ('leaf=10010',), ('careers', 'leaf=10010'),
               ('careers', 'job=1'), ('changes', 'job=1'), ('changes', 'job=11', 'leaf=10011'),
               ('skills', 'job=11', 'leaf=10010'), ('paths', 'job=1', 'leaf=10012'), ('paths', 'leaf=10030')]
    for key, value in [('job', '11'), ('leaf', '10012')]:
        for bad in ('', '0', '999999', '999999999999999999999', '+' + value, '-' + value, '0' + value,
                    value + '.0', value + 'x', ' ' + value, value + ' '):
            invalid.append(('skills', f'{key}={bad}'))
    rejected = [('profession', *args) for args in invalid] + [('profreport', 'job=11'), ('profreport', 'careers')]
    for args in rejected:
        p = run(*args)
        assert p.returncode > 0 and p.stderr and not p.stdout, (args, p.returncode, p.stderr, p.stdout[:150])
    print(f'CLI：四表、默认模式、职业和叶筛选、{len(rejected)} 项参数拒绝通过。')


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', type=Path, help='核对四份正式 CSV 后，额外核对分析器 profession 命令')
    args = parser.parse_args()
    data = model()
    print('原表：6 个转职、25 对替换、72 + 25 项技能、381 + 129 条候选命中通过。')
    for mode, name in FILES.items():
        path = ROOT / '21职业平衡' / f'{name}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            compare(mode, stream, data[mode], path.name)
        print(f'{path.name}：核对通过。')
    if args.bin is not None:
        check_cli(args.bin.resolve(strict=True), data)


if __name__ == '__main__':
    main()
