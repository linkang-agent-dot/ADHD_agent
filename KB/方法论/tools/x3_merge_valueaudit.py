# -*- coding: utf-8 -*-
"""gdconfig 合并「值级三方审计」——补 x3_merge_lossaudit.py 的盲区。

丢行审计只回答「行/组还在不在」，回答不了「行还在、但某个字段被合并改回旧值」。
2026-08-28 排查「合并把三选一礼包冲了」时现写 → 固化。

用法：
    python x3_merge_valueaudit.py <merge_sha> [<merge_sha> ...] [--repo C:/x3-project] [--max-report 40]
自动取 base=merge-base(^1,^2)、ours=^1、theirs=^2、merged=该 merge 本身。

判据（按 主键+列号 四方比）：
    ours   != base 且 merged != ours    -> dev 侧改动没进结果
    theirs != base 且 merged != theirs  -> festival 侧改动没进结果

★ 四个必须知道的点（踩过）
1. 报出来的是「待判定」不是「确认丢失」。双方都改同一字段时合并只能选一边，
   这是正常的——要看哪侧更新。实战 6 条报警里 4 条是「dev 侧后做的新配法胜出」= 正确。
2. 缺列 != 改动。tsv 行尾空列常被截断，一侧列数少会被误判成「改动被回滚」，
   一次就造 300+ 假阳性。=> 缺列一律按 '' 处理（本脚本已修）。
3. i18n 首列是 | 打包多 key，用「首个 key」当主键；若某侧把 key 打包进同一行、
   另一侧分行写，会报 col0 差异 —— 那是形式差异不是丢 key，
   拿 grep -c 逐 key 去合并结果里数一遍即可排除。
4. 主键重复的行直接跳过（不审），避免行号型表的假阳性。

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根。rev 解析失败 / 0 张表 → 非零退出，不再打「表数=0 ✅」假绿。
"""
import argparse, os, subprocess, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

REPO = None   # main() 里由 --repo 解析

def sh(a, check=False):
    r = subprocess.run(a, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and r.returncode != 0:
        print(f'🔴 {" ".join(a)} 失败: {r.stderr.decode("utf-8", "replace").strip()[:200]}')
        sys.exit(4)
    return r.stdout.decode('utf-8', 'replace')

def load(ref, path):
    txt = sh(['git', 'show', f'{ref}:{path}'])
    d = {}
    dup = set()
    for i, line in enumerate(txt.split('\n')):
        if i < 6:      # 表头 6 行
            continue
        if not line.strip():
            continue
        f = line.rstrip('\r').split('\t')
        pk = f[0].strip()
        if not pk:
            continue
        if 'i18n' in path:
            pk = pk.split('|')[0]
        if pk in d:
            dup.add(pk)
        d[pk] = f
    for k in dup:
        d.pop(k, None)      # 主键重复的行不审（避免假阳性）
    return d

def audit(M, max_report=40):
    base = sh(['git', 'merge-base', f'{M}^1', f'{M}^2'], check=True).strip()
    files = [l for l in sh(['git', 'diff', '--name-only', base, M, '--', RR.TSV], check=True).strip().split('\n') if l]
    subj = sh(['git', 'log', '-1', '--format=%ad %an %s', '--date=short', M]).strip()
    print(f'\n{"="*70}\n#### {M[:8]}  {subj[:90]}\n  base={base[:8]}  ours={M}^1(dev)  theirs={M}^2(festival)  表数={len(files)}')
    total = 0
    for path in files:
        B, O, T, Mg = (load(r, path) for r in (base, f'{M}^1', f'{M}^2', M))
        hits = []
        for pk in set(O) & set(Mg) & set(B):
            b, o, m = B[pk], O[pk], Mg[pk]
            t = T.get(pk)
            n = max(len(b), len(o), len(m))
            for c in range(n):
                vb = b[c] if c < len(b) else ''
                vo = o[c] if c < len(o) else ''
                vm = m[c] if c < len(m) else ''
                vt = (t[c] if c < len(t) else '') if t is not None else None
                if vo != vb and vm != vo:
                    tag = 'DEV改动被回滚到base' if vm == vb else ('DEV改动被festival值覆盖' if vm == vt else 'DEV改动变成第三值')
                    hits.append(('DEV', pk, c, vb, vo, vt, vm, tag))
                if t is not None and vt != vb and vm != vt:
                    tag = 'FES改动被回滚到base' if vm == vb else ('FES改动被dev值覆盖' if vm == vo else 'FES改动变成第三值')
                    hits.append(('FES', pk, c, vb, vt, vo, vm, tag))
        if hits:
            total += len(hits)
            print(f'  🔴 {path}  {len(hits)} 处')
            for h in hits[:max_report]:
                side, pk, c, vb, vmine, vother, vm, tag = h
                cut = lambda s: (s[:40] + '…') if s and len(s) > 40 else s
                print(f'     [{side}] id={pk} col{c}: base={cut(vb)!r} {side}={cut(vmine)!r} 对侧={cut(vother)!r} => 结果={cut(vm)!r}  ({tag})')
            if len(hits) > max_report:
                print(f'     … 还有 {len(hits)-max_report} 处')
    if not files:
        print(f'  🔴 未审计：{base[:8]}..{M[:8]} 在 {RR.TSV} 下 0 张表改动（纯代码合并？rev 写错？）')
        return 2
    if total == 0:
        print('  ✅ 值级审计通过：两侧改动全部保留，零覆盖')
        return 0
    print(f'  ⚠️ 合计 {total} 处待判定')
    return 1


def main():
    global REPO
    ap = argparse.ArgumentParser(description='合并「值级三方审计」（x3-project 布局，表路径 gdconfig/tsv/）')
    ap.add_argument('merges', nargs='+', help='合并提交 sha（可多个）')
    ap.add_argument('--repo', default=RR.DEFAULT_REPO,
                    help='x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）')
    ap.add_argument('--max-report', type=int, default=40)
    a = ap.parse_args()
    REPO = RR.resolve(a.repo)
    print(f'仓根: {REPO}   表路径前缀: {RR.TSV}')
    rc = 0
    for m in a.merges:
        rc = max(rc, audit(m, a.max_report))
    return rc


if __name__ == '__main__':
    sys.exit(main())
