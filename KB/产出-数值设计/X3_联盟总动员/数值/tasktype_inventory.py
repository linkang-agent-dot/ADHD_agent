# -*- coding: utf-8 -*-
"""X3 全部任务类型（TaskType__TaskType，214 个）× 现役用法盘点，并标出本玩法用没用、为什么。
读 x3-project 的 origin/<branch>（默认 dev_festival），扫全部 tsv 里带 TaskType 列的表，统计每个类型的用例数和数量分布。
用法：python tasktype_inventory.py [--branch origin/dev_festival] > tasktype_inventory.md
可复用：别的任务型玩法（悬赏令、BP 积分任务、拼图任务）要挑任务类型时同样适用，改 USED / FEST 即可。
"""
import argparse, csv, io, re, subprocess, sys, tarfile, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
REPO = r'C:\x3-project'
SCENE = {'KVK', '大KVK', '海域入侵', '丰碑', '驻防', '奇观'}


def read_tables(branch):
    raw = subprocess.run(['git', '-C', REPO, 'archive', branch, 'gdconfig/tsv'], capture_output=True, check=True).stdout
    out = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        for m in tf.getmembers():
            if m.name.endswith('.tsv'):
                out[m.name.split('/')[-1][:-4]] = tf.extractfile(m).read().decode('utf-8', 'replace')
    return out


def scan(tables):
    use = collections.defaultdict(list)
    for name, text in tables.items():
        rows = list(csv.reader(io.StringIO(text), delimiter='\t'))
        hi = next((i for i, r in enumerate(rows[:8]) if 'ID' in r and any(c.startswith('TaskType') for c in r)), None)
        if hi is None:
            continue
        h = rows[hi]
        ci = next((h.index(c) for c in ('Count', 'TaskCount', 'Num', 'Value', 'Target') if c in h), None)
        for ti, c in enumerate(h):
            if c.startswith('TaskType'):
                for r in rows[hi + 1:]:
                    if len(r) > ti and r[ti].strip().isdigit():
                        use[r[ti].strip()].append((name, r[ci] if ci is not None and ci < len(r) else ''))
    return use


def verdict(r, u, used, fest):
    tid, mod, en, txt = int(r[0]), r[1], r[5], (r[6] if len(r) > 6 else '')
    if tid in fest: return '✅ 节日 B 类'
    if tid in used: return '✅ 已放入'
    if mod in SCENE: return '❌ 只在 KVK/入侵/奇观等特定场景'
    if mod == '新手引导': return '❌ 新手引导'
    if mod == '累充': return '❌ 累充（付费只走 901 单笔）'
    if re.search(r'(To|Reach|Unlock|Open)$|UpTo|LevelTo|StarTo', en) or re.search(r'达到|提升为|升至|提升至|解锁|拥有|到达', txt):
        return '❌ 里程碑型（"达到 X 级"是状态，不是本期能重复做的量）'
    if not u: return '⚪ 现役没人用（计数是否实现要问程序），备选'
    tabs = {x[0] for x in u}
    if tabs <= {'ActvScore__ActvScoreTask'}: return '⚪ 只在积分活动里按单次计分用过，没有"累计 N 次"的数量先例，备选'
    if tabs <= {'GuideTask__GuideTask', 'FunctionUnlockTask__FunctionUnlockTask'}: return '❌ 只在引导/功能解锁里用'
    return '⚪ 可用，本版没放（和已放的重复，或量级差太大定不了），备选'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--branch', default='origin/dev_festival')
    a = ap.parse_args()
    sys.path.insert(0, __file__.rsplit('\\', 1)[0] if '\\' in __file__ else '.')
    import tasks_v01 as T
    used = {x[2] for x in T.TASKS} | {x[1] for x in T.B_TEMPLATE} | {901}
    fest = {x[1] for x in T.B_TEMPLATE}
    tables = read_tables(a.branch)
    use = scan(tables)
    tt = [r for r in csv.reader(io.StringIO(tables['TaskType__TaskType']), delimiter='\t') if r and r[0].isdigit()]
    print('| ID | 模块 | 任务文本 | 主体 | 现役用例 | 用在哪（前 2） | 数量 min/中位/max | 结论 |')
    print('|---|---|---|---|---|---|---|---|')
    cnt = collections.Counter()
    for r in tt:
        u = use.get(r[0], [])
        nums = [float(x[1]) for x in u if x[1].replace('.', '', 1).isdigit()]
        rng = f'{min(nums):g}/{st.median(nums):g}/{max(nums):g}' if nums else ''
        tabs = ','.join(f"{k.split('__')[-1]}×{v}" for k, v in collections.Counter(x[0] for x in u).most_common(2))
        w = verdict(r, u, used, fest)
        cnt[w.split(' ')[0]] += 1
        txt = (r[6] if len(r) > 6 else '').replace('\n', ' ').replace('|', '/')[:34]
        print(f"| {r[0]} | {r[1]} | {txt} | {'公会' if r[4] == '1' else '个人'} | {len(u)} | {tabs} | {rng} | {w} |")
    print(f"\n共 {len(tt)} 个类型，现役在用 {sum(1 for r in tt if use.get(r[0]))} 个。结论：" + ' · '.join(f'{k} {v}' for k, v in cnt.items()))


if __name__ == '__main__':
    main()
