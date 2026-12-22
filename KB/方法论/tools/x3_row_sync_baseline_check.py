# -*- coding: utf-8 -*-
"""搬行前「同基线」核对：源分支在 base..head 改过的每一行（按 col0 键），在目标分支上是不是还等于 base。
x3_row_sync_branch.py 按 col0 整行覆盖，目标侧别人改过同一行就会被顶掉——本工具补的就是这半（x3-config-mr 路径 B 第 1 步）。

用法: python x3_row_sync_baseline_check.py --base <源改动前提交> --head <源tip> --dst <目标ref> [--repo C:/x3-project] [--files ...]
输出每张表：改 N 行 | 目标=基线（可搬）| 目标已同（已同步过）| 冲突（目标另改过，别用 row_sync，按业务键重做）
退出码：0=无冲突，1=有冲突。
2026-10-27 万圣审查修复 → dev !4432 首用：9 表 91 行全部=基线。
"""
import argparse, subprocess, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ap = argparse.ArgumentParser()
ap.add_argument('--base', required=True)
ap.add_argument('--head', required=True)
ap.add_argument('--dst', required=True)
ap.add_argument('--repo', default='C:/x3-project')
ap.add_argument('--files', nargs='*')
a = ap.parse_args()


def git(*args):
    return subprocess.run(['git', '-C', a.repo] + list(args), capture_output=True).stdout.decode('utf-8', 'replace')


def rows(ref, f):
    m = {}
    for l in git('show', '%s:%s' % (ref, f)).split('\n'):
        k = l.split('\t')[0]
        if k:
            m.setdefault(k, []).append(l)
    return m


files = a.files or git('diff', '--name-only', a.base, a.head).split()
bad_total = 0
for f in files:
    b, h, d = rows(a.base, f), rows(a.head, f), rows(a.dst, f)
    keys = [k for k in set(b) | set(h) if b.get(k) != h.get(k)]
    same = [k for k in keys if b.get(k) == d.get(k)]
    done = [k for k in keys if h.get(k) == d.get(k) and k not in same]
    bad = [k for k in keys if k not in same and k not in done]
    bad_total += len(bad)
    print('%-45s 改 %3d | 目标=基线 %3d | 目标已同 %3d | 冲突 %3d %s' % (f.split('/')[-1], len(keys), len(same), len(done), len(bad), bad[:8]))
print('冲突合计 %d ⇒ %s' % (bad_total, '可直接 x3_row_sync_branch.py' if not bad_total else '冲突行按业务键在目标基线重做'))
sys.exit(1 if bad_total else 0)
