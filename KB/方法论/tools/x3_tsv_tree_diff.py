# -*- coding: utf-8 -*-
r"""
x3_tsv_tree_diff.py -- 两份 tsv 树的「行级三分类」差异（仅A有 / 仅B有 / 值不同）

为什么要有它：
  KB 里的 x3_merge_lossaudit.py / x3_merge_valueaudit.py 都是**同仓三方**（base/ours/theirs），
  回答不了「两个不同仓（或同仓两分支）的配置树到底差在哪」。2026-09-22 比
  老仓 x3/gdconfig 与 x3-project 子树 gdconfig/ 时现写了一版，这里固化。

☠ 三个必踩的坑（本工具已内置处理，自己现写必中）：
  1. **别用「整行 grep 命中率」判某笔改动有没有同步过来。**
     Reward 在 subtree 合并时被重编号（137 行挪到 41005098+），整行必不命中 → 全报假阴性。
     ⇒ Reward 这类表要改键为 RewardID(第2列) → 该组 (ItemType,ItemID,Num) 的集合，用 --group-key 2。
  2. **Text__Text.tsv 的 key 是 `|` 拼的多 key 串**，不拆开比会虚高好几倍 → 用 --split-key。
  3. 比「某笔改动在不在对面」时，判据是**物品种类**不是数量：
     种类还是旧物 = 对面确实缺这笔；种类一样只是数量不同 = 对面自己重配过，别当成丢失。

用法：
  # A. 两个仓的两个 ref（自动 git archive 解到临时目录）
  python x3_tsv_tree_diff.py \
      --a-repo C:\x3-project --a-ref origin/dev_festival --a-prefix gdconfig/tsv \
      --b-repo C:\x3-project --b-ref origin/master        --b-prefix gdconfig/tsv

  # B. 已经解好的两个目录
  python x3_tsv_tree_diff.py --a-dir D:\t\old --b-dir D:\t\new

  # C. 只看某张表 + 按 RewardID 分组比内容
  python x3_tsv_tree_diff.py ... --only Reward__Reward.tsv --group-key 2 --detail

选项：
  --only <表名>      只比这一张（可多次）
  --group-key N      按第 N 列(1-based)分组，比「组内 (col3,col4,col6) 集合」而不是整行
  --split-key        首列按 `|` 拆成多 key（Text__Text.tsv 专用）
  --detail           打印差异明细（默认只打汇总表）
  --max N            每张表最多打印 N 条明细（默认 40）
"""
import argparse, io, os, subprocess, sys, tempfile, shutil, collections, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

def sh(args, cwd=None):
    # ☠ 必须 shell=False：Windows cmd.exe 把 `^` 当转义字符，
    #    走 shell 时 `<ref>^`(父提交) 的 ^ 会被静默吃掉 → 两个 ref 解出同一份，差异恒为空。
    return subprocess.run(args, cwd=cwd, shell=False, capture_output=True)

def export_tree(repo, ref, prefix, dest):
    """git archive <ref> <prefix> -> dest/，并把 prefix 那层剥掉"""
    os.makedirs(dest, exist_ok=True)
    tar = os.path.join(dest, '_t.tar')
    r = sh(['git', 'archive', '--format=tar', '-o', tar, ref, prefix], cwd=repo)
    if r.returncode:
        sys.exit('git archive 失败: %s' % r.stderr.decode('utf-8', 'replace')[:300])
    with tarfile.open(tar) as tf:
        tf.extractall(dest)
    os.remove(tar)
    inner = os.path.join(dest, *prefix.replace(chr(92), '/').split('/'))
    if os.path.isdir(inner) and os.path.abspath(inner) != os.path.abspath(dest):
        for n in os.listdir(inner):
            shutil.move(os.path.join(inner, n), os.path.join(dest, n))
    return dest

def list_tsv(d):
    out = {}
    for root, _, files in os.walk(d):
        for f in files:
            if not f.endswith('.tsv'):
                continue
            p = os.path.join(root, f)
            out[os.path.relpath(p, d).replace(chr(92), '/')] = p
    return out

def load(path, group_key=None, split_key=False):
    """-> {key: 可比对的值}；数据行判据＝首列是整数（表头/类型行自动跳过）"""
    rows = collections.defaultdict(list)
    with io.open(path, encoding='utf-8', errors='replace') as f:
        for ln in f:
            c = ln.rstrip('\r\n').split('\t')
            k0 = c[0].strip()
            if split_key:
                if not k0 or not (k0.startswith('TXT_') or k0.lower().startswith('lc_')):
                    continue
                for k in k0.split('|'):
                    k = k.strip()
                    if k:
                        rows[k].append(tuple(c[1:]))
                continue
            try:
                int(k0)
            except ValueError:
                continue
            if group_key:
                gi = group_key - 1
                if len(c) <= gi:
                    continue
                # 组内只比「是什么、给多少」，不比行号/备注 —— 行号会被合并重编号
                pick = tuple(c[i] for i in (2, 3, 5) if i < len(c))
                rows[c[gi].strip()].append(pick)
            else:
                rows[k0].append(tuple(c[1:]))
    return {k: sorted(v) for k, v in rows.items()}

def main():
    ap = argparse.ArgumentParser(description='两份 tsv 树的行级三分类差异')
    for s in 'ab':
        ap.add_argument('--%s-repo' % s, default=RR.DEFAULT_REPO); ap.add_argument('--%s-ref' % s)
        ap.add_argument('--%s-prefix' % s, default='gdconfig/tsv')
        ap.add_argument('--%s-dir' % s)
    ap.add_argument('--only', action='append', default=[])
    ap.add_argument('--group-key', type=int)
    ap.add_argument('--split-key', action='store_true')
    ap.add_argument('--detail', action='store_true')
    ap.add_argument('--max', type=int, default=40)
    a = ap.parse_args()

    tmp = None
    dirs = {}
    for s in 'ab':
        d = getattr(a, '%s_dir' % s)
        if not d:
            repo, ref = getattr(a, '%s_repo' % s), getattr(a, '%s_ref' % s)
            repo = RR.resolve(repo)   # 2026-09-23：拒老仓，gdconfig 自动回退仓根
            if not (repo and ref):
                sys.exit('需要 --%s-dir 或 --%s-ref（--%s-repo 默认 C:/x3-project）' % (s, s, s))
            tmp = tmp or tempfile.mkdtemp(prefix='tsvdiff_')
            d = export_tree(repo, ref, getattr(a, '%s_prefix' % s), os.path.join(tmp, s))
        if RR.is_banned(d):
            sys.exit('[x3_repo_root] 拒绝：%s 在已禁用的老仓/gdcfg-* worktree 下' % d)
        dirs[s] = d

    A, B = list_tsv(dirs['a']), list_tsv(dirs['b'])
    only_a = sorted(set(A) - set(B))
    only_b = sorted(set(B) - set(A))
    print('A: %d 张 (%s)' % (len(A), dirs['a']))
    print('B: %d 张 (%s)' % (len(B), dirs['b']))
    if only_a: print('\n=== 仅 A 有的表 (%d) ===\n  %s' % (len(only_a), '\n  '.join(only_a)))
    if only_b: print('\n=== 仅 B 有的表 (%d) ===\n  %s' % (len(only_b), '\n  '.join(only_b)))

    names = sorted(set(A) & set(B))
    if a.only:
        want = set(a.only)
        names = [n for n in names if n in want or os.path.basename(n) in want]

    rep = []
    detail = {}
    for n in names:
        if open(A[n], 'rb').read() == open(B[n], 'rb').read():
            continue
        ra = load(A[n], a.group_key, a.split_key)
        rb = load(B[n], a.group_key, a.split_key)
        oa = sorted(set(ra) - set(rb), key=lambda x: (len(x), x))
        ob = sorted(set(rb) - set(ra), key=lambda x: (len(x), x))
        ch = sorted([k for k in set(ra) & set(rb) if ra[k] != rb[k]], key=lambda x: (len(x), x))
        if not (oa or ob or ch):
            continue          # 只有空白/顺序差异
        rep.append((n, len(ra), len(rb), len(oa), len(ob), len(ch)))
        detail[n] = (ra, rb, oa, ob, ch)

    print('\n=== 行级差异（键=%s）===' % ('首列按|拆' if a.split_key else
                                        ('第%d列分组' % a.group_key if a.group_key else '首列ID')))
    print('%-46s %8s %8s %8s %8s %8s' % ('表', 'A行数', 'B行数', '仅A有', '仅B有', '值不同'))
    for r in sorted(rep, key=lambda x: -(x[3] + x[5])):
        print('%-46s %8d %8d %8d %8d %8d' % r)
    if not rep:
        print('  (无)')

    if a.detail:
        for n, (ra, rb, oa, ob, ch) in detail.items():
            print('\n###### %s' % n)
            for k in oa[:a.max]: print('  仅A有  %s  %s' % (k, ra[k][:3]))
            for k in ob[:a.max]: print('  仅B有  %s  %s' % (k, rb[k][:3]))
            for k in ch[:a.max]:
                print('  值不同 %s\n     A: %s\n     B: %s' % (k, ra[k][:6], rb[k][:6]))

    if tmp:
        print('\n(临时解出目录: %s —— 要留着细看就别删)' % tmp)

if __name__ == '__main__':
    main()
