# -*- coding: utf-8 -*-
"""x3_merge_conflict_triage.py -- MR 报 has_conflicts 后，给 tsv 冲突「分锅」

背景：长命分支（dev_festival ↔ qa）互合时 `git merge-tree` 只会告诉你「哪个文件冲突」，
不会告诉你**这锅是谁的、要不要人判**。实测一份 ActvOnline 报 2 行冲突，逐格拆开后
两行全是**伪冲突**（管道列集合相同只是顺序不同 / base==一侧只有另一侧改过），
真正需要人判的其实是另一张 Shop 表。不分锅就会「10 行冲突」和「2 行伪冲突」同等对待，
浪费判断力，还容易在伪冲突上瞎选边把对的一侧改坏。

四类判定（逐单元格，不是逐行）：
  SAME          两侧完全一致（merge driver 可能仍因整行标冲突）
  PSEUDO_ORDER  差异格是管道列(`a|b|c`)，**集合相同仅顺序不同** → 任取一侧，语义无损
  PSEUDO_ONESIDE 差异格 base==某一侧 → 单边改，取「改过的那侧」，零丢失
  REAL          base/ours/theirs 三者互不相同 → **必须人判**，禁选边

用法：
  python x3_merge_conflict_triage.py --repo C:/x3-project \
      --tsv ActvOnline__ActvOnline.tsv --ours origin/qa --theirs origin/dev_festival
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  # 一次扫多张：--tsv 可重复，或 --auto 自动取 merge-tree 报冲突的全部 tsv

☠ 注意
  - 只管 **tsv 文本表**。`ProtoGen/*.bytes` / `AllTableDataMd5.txt` 是导表产物，
    **一律不手合**（先落 gdconfig → 跑 jolt 重生成）；`Display_*.asset` 要真并集。
    详见 workflow_x3_client_merge_asset_loss。
  - 本工具**只做分类，不改文件**。分完再按 x3_skill_merge.md 走真 3-way merge。
  - 分类干净 ≠ 可以提交：合完仍要跑 x3_merge_lossaudit / x3_merge_valueaudit /
    x3_merge_id_collide 三层审计 + 本地 ExportTable.py exit 0。
"""
import argparse
import csv
import io
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

PIPE_RE = re.compile(r'^[0-9A-Za-z_.:+%-]+(\|[0-9A-Za-z_.:+%-]+)+$')


def show(repo, ref, path):
    r = subprocess.run(['git', 'show', '%s:%s' % (ref, path)],
                       capture_output=True, cwd=repo)
    if r.returncode != 0:
        return None
    return r.stdout.decode('utf-8', 'replace')


def load(text):
    """key -> row。第一列当主键；空首列的行丢弃（表头/注释靠 caller 自己认）。"""
    if text is None:
        return {}, []
    rows = [r for r in csv.reader(io.StringIO(text), delimiter='\t') if r]
    hdr = rows[0] if rows else []
    return {r[0]: r for r in rows if r[0]}, hdr


def cell(row, i):
    return row[i] if i < len(row) else ''


def classify(bv, ov, tv):
    if ov == tv:
        return 'SAME'
    if PIPE_RE.match(ov or '') and PIPE_RE.match(tv or '') \
            and set((ov or '').split('|')) == set((tv or '').split('|')):
        return 'PSEUDO_ORDER'
    if bv == ov or bv == tv:
        return 'PSEUDO_ONESIDE'
    return 'REAL'


def triage(repo, path, base, ours, theirs, verbose):
    bt, ot, tt = (show(repo, r, path) for r in (base, ours, theirs))
    b, _ = load(bt)
    o, hdr = load(ot)
    t, hdr2 = load(tt)
    hdr = hdr or hdr2

    only_o = sorted(set(o) - set(t) - set(b))
    only_t = sorted(set(t) - set(o) - set(b))
    del_o = sorted(set(b) - set(o) & set(b))
    del_t = sorted(set(b) - set(t) & set(b))

    buckets = {'SAME': [], 'PSEUDO_ORDER': [], 'PSEUDO_ONESIDE': [], 'REAL': []}
    for k in sorted(set(o) & set(t)):
        if o[k] == t[k]:
            continue
        n = max(len(o[k]), len(t[k]))
        worst, detail = 'SAME', []
        for i in range(n):
            ov, tv = cell(o[k], i), cell(t[k], i)
            if ov == tv:
                continue
            bv = cell(b[k], i) if k in b else ''
            c = classify(bv, ov, tv)
            detail.append((i, hdr[i] if i < len(hdr) else '?', c, bv, ov, tv))
            order = ['SAME', 'PSEUDO_ORDER', 'PSEUDO_ONESIDE', 'REAL']
            if order.index(c) > order.index(worst):
                worst = c
        buckets[worst].append((k, detail))

    print('=== %s' % path)
    print('    ours=%s(%d行) theirs=%s(%d行) base=%s(%d行)'
          % (ours, len(o), theirs, len(t), base, len(b)))
    print('    仅 ours 新增 %d 个ID / 仅 theirs 新增 %d 个ID' % (len(only_o), len(only_t)))
    for name in ('REAL', 'PSEUDO_ONESIDE', 'PSEUDO_ORDER'):
        rs = buckets[name]
        tag = '⛔必须人判' if name == 'REAL' else '✅可机械定'
        print('    %-14s %3d 行  %s' % (name, len(rs), tag))
        if rs and (verbose or name == 'REAL'):
            for k, det in rs[:20]:
                print('        ID=%s' % k)
                for i, cn, c, bv, ov, tv in det[:8]:
                    if c == 'SAME':
                        continue
                    f = (lambda s: s if len(s) <= 70 else s[:67] + '...')
                    print('          col%-3d %-12s %-14s base=%r' % (i, cn, c, f(bv)))
                    print('                %-27s ours=%r' % ('', f(ov)))
                    print('                %-27s theirs=%r' % ('', f(tv)))
    return len(buckets['REAL'])



# ---------------------------------------------------------------- 删除审计模式
def audit_deletions(repo, path, base, ours, theirs, group_col=None):
    """闸门报「删除 N 个 ID」时用：分清 df真删 / 对侧后加 / 改号 / 内容真丢。

    四步（缺一步就误判，见 workflow_x3_config_merge_truth ⑰）：
      ① ours独有 ∩ base = theirs 真删；ours独有 - base = ours 后加(3-way 会保留,无害)
      ② 真删的那批,拿 base 行内容去 theirs 全表找 → 找到 = 改号(行号变了内容在)
      ③ 有 group_col(如 Reward 的 RewardID)则按「组内容多重集」比,行号重排天然无害
      ④ 撞号: (theirs新增) ∩ (ours新增) 内容是否一致
    """
    from collections import Counter, defaultdict
    bt, ot, tt = (show(repo, r, path) for r in (base, ours, theirs))
    b, _ = load(bt)
    o, hdr = load(ot)
    t, hdr2 = load(tt)
    hdr = hdr or hdr2
    # 字段名行不一定是第0行（X3 表前几行是中文名/类型/域），找含 group_col 的那行
    names = None
    if group_col:
        for r in csv.reader(io.StringIO(tt or ''), delimiter='\t'):
            if group_col in r:
                names = r
                break

    print('=== %s   [删除审计]' % path)
    o_only = set(o) - set(t)
    real_del = sorted(o_only & set(b))
    other_added = sorted(o_only - set(b))
    print('    %s 独有 %d 个ID' % (ours, len(o_only)))
    print('      ① ⛔ %s 真删除(base里有)   : %d 个  %s' % (theirs, len(real_del), real_del[:10]))
    print('         ✅ %s 后加(base里没有)  : %d 个  → 3-way 会保留,无害' % (ours, len(other_added)))

    # ② 改号识别：内容(除主键)在 theirs 任何号下
    tvals = defaultdict(list)
    for k, v in t.items():
        tvals[tuple(v[1:])].append(k)
    renamed, lost = [], []
    for k in real_del:
        hit = tvals.get(tuple(b[k][1:]))
        (renamed if hit else lost).append((k, hit[0] if hit else None))
    print('      ② 其中「改号」(内容在 %s 以别的号存在): %d 个  %s' % (
        theirs, len(renamed), ['%s→%s' % x for x in renamed[:6]]))
    print('         「内容在 %s 找不到」               : %d 个  %s' % (
        theirs, len(lost), [x[0] for x in lost[:10]]))
    if lost:
        print('         ⚠ 找不到 ≠ 真丢：插/删一行会让整段**位移一格**,逐行比会假报。用 ③ 按组核。')

    # ③ 按组核
    if group_col and names:
        gi = names.index(group_col)
        key = [j for j, n in enumerate(names) if n and n not in ('ID', group_col)]
        def groups(d):
            g = defaultdict(Counter)
            for k, v in d.items():
                if not k.isdigit() or gi >= len(v):
                    continue
                g[v[gi]][tuple(v[j] if j < len(v) else '' for j in key)] += 1
            return g
        gb, go, gt = groups(b), groups(o), groups(t)
        touched = {o[k][gi] for k in real_del if gi < len(o[k])}
        same = [g for g in touched if go.get(g) == gt.get(g)]
        diff = [g for g in touched if go.get(g) != gt.get(g)]
        print('      ③ 受影响 %s 组 %d 个: 组内容全等 %d 个(纯改行号,零影响) / 不同 %d 个'
              % (group_col, len(touched), len(same), len(diff)))
        for g in sorted(diff)[:6]:
            so, st_, sb = go.get(g, Counter()), gt.get(g, Counter()), gb.get(g, Counter())
            side = ('base==%s ⇒ %s 单边改' % (ours, theirs)) if sb == so else \
                   ('base==%s ⇒ %s 单边改' % (theirs, ours)) if sb == st_ else '⛔双方都改,需人判'
            print('           组%-8s %s | %s多 %s | %s多 %s' % (
                g, side, theirs, [k for k in st_ if st_[k] > so.get(k, 0)][:2],
                ours, [k for k in so if so[k] > st_.get(k, 0)][:2]))

    # ④ 撞号
    both_new = (set(t) - set(b)) & (set(o) - set(b))
    collide = [k for k in both_new if t[k] != o[k]]
    print('      ④ 双方都新增同一ID %d 个,其中内容不同(真撞号) %d 个 %s'
          % (len(both_new), len(collide), sorted(collide)[:8]))
    verdict = bool(lost and not (group_col and names)) or bool(collide)
    print('    → %s' % ('⛔ 有需人判项' if verdict else '✅ 无数据丢失/无撞号'))
    return 1 if verdict else 0


def auto_tsvs(repo, ours, theirs):
    r = subprocess.run(['git', 'merge-tree', '--write-tree', ours, theirs],
                       capture_output=True, cwd=repo)
    out = r.stdout.decode('utf-8', 'replace')
    found = []
    for m in re.finditer(r'^CONFLICT \([^)]*\): Merge conflict in (.+)$', out, re.M):
        p = m.group(1).strip()
        if p.endswith('.tsv'):
            found.append(p)
        else:
            print('[SKIP 非tsv] %s%s' % (p, '   ← 导表产物,禁手合' if '.bytes' in p or 'Md5' in p else ''))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ap.add_argument('--tsv', action='append', default=[], help='表名 / tsv/X.tsv / gdconfig/tsv/X.tsv，可重复')
    ap.add_argument('--ours', required=True, help='通常 = 目标分支，如 origin/qa')
    ap.add_argument('--theirs', required=True, help='通常 = 源分支，如 origin/dev_festival')
    ap.add_argument('--auto', action='store_true', help='自动取 merge-tree 报冲突的全部 tsv')
    ap.add_argument('-v', '--verbose', action='store_true', help='连伪冲突也打明细')
    ap.add_argument('--deletions', action='store_true', help='删除审计模式:闸门报「删除N个ID」时用')
    ap.add_argument('--group-col', help='分组外键列名(如 Reward 用 RewardID),给了才做组内容核')
    a = ap.parse_args()

    repo = RR.resolve(a.repo)   # 拒老仓；cwd=repo 的 git 必须在仓根（嵌套老仓 checkout 坑）
    mb = subprocess.run(['git', 'merge-base', a.ours, a.theirs],
                        capture_output=True, cwd=repo).stdout.decode().strip()
    if not mb:
        print('[FAIL] 取不到 merge-base，先 git fetch')
        return 2

    tsvs = [RR.to_rel(x) for x in a.tsv]
    if a.auto or not tsvs:
        tsvs += auto_tsvs(repo, a.ours, a.theirs)
    if not tsvs:
        print('[OK] 没有冲突的 tsv')
        return 0

    real = 0
    for p in dict.fromkeys(tsvs):
        if a.deletions:
            real += audit_deletions(repo, p, mb, a.ours, a.theirs, a.group_col)
        else:
            real += triage(repo, p, mb, a.ours, a.theirs, a.verbose)
        print()
    print('==== 合计需人判(REAL)行数: %d' % real)
    print('     0 = 全是伪冲突，可按 PSEUDO_* 规则机械定（单边改取改过那侧 / 顺序差任取一侧）')
    print('     >0 = 逐行找归属人确认，⛔ 禁 checkout --ours/--theirs 批量选边')
    return 1 if real else 0


if __name__ == '__main__':
    sys.exit(main())
