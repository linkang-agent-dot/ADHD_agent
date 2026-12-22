#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 来源：GitLab skills/x3/agent_skill  gd/design-config-audit/scripts/content_diff.py（master@cff4caf，2026-09-23 收进 KB）
# 仅加了本行来源注释，逻辑未改。stdlib-only。在 C:\x3-project 仓根跑（git show 读的是它所在仓）。
"""gdconfig TSV 内容级 diff——忽略行ID平移，提取真实变更。

大表（如 Reward）插行后行ID不变但内容整体平移，git diff 会报数万行假变更。
本工具按"内容多重集"对比：行内容（除自增主键外）做 multiset，
真实变更 = 消失的行 + 新增的行 + 共同主键的字段级修改。

用法:
  python content_diff.py <tsv相对路径> <old_ref> [new_ref]
  new_ref 缺省 = 工作区文件
  --key-col N   主键列序号（默认0；传 -1 表示无自增主键，整行做内容键）
  --id-mode     按主键对齐做字段级diff（适合主键稳定的表，如 CoinPusher）

示例:
  python content_diff.py tsv/Reward__Reward.tsv 389014f HEAD
  python content_diff.py tsv/CoinPusher__CoinPusher.tsv HEAD~5 --id-mode
"""
import argparse
import csv
import io
import subprocess
import sys
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')


def load_rows(ref, path):
    if ref is None:
        with open(path, encoding='utf-8', newline='') as f:
            text = f.read()
    else:
        out = subprocess.run(['git', 'show', f'{ref}:{path.replace(chr(92), "/")}'],
                             capture_output=True)
        if out.returncode != 0:
            sys.exit(f'git show 失败: {ref}:{path}\n{out.stderr.decode("utf-8", "replace")[:300]}')
        text = out.stdout.decode('utf-8', errors='replace')
    return list(csv.reader(io.StringIO(text), delimiter='\t'))


def header_index(rows):
    for i, r in enumerate(rows):
        if r and r[0].strip() in ('Id', 'ID'):
            return i
    sys.exit('未找到表头行（首格 Id/ID）；如表结构特殊请人工核对')


def fmt(row, limit=14):
    cells = [c for c in row if c.strip()][:limit]
    return ' | '.join(c[:40] for c in cells)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('old_ref')
    ap.add_argument('new_ref', nargs='?', default=None)
    ap.add_argument('--key-col', type=int, default=0)
    ap.add_argument('--id-mode', action='store_true')
    a = ap.parse_args()

    old_rows = load_rows(a.old_ref, a.path)
    new_rows = load_rows(a.new_ref, a.path)
    hi_o, hi_n = header_index(old_rows), header_index(new_rows)
    hdr = new_rows[hi_n]
    if old_rows[hi_o] != hdr:
        print('⚠️ 表头有变化！先人工确认列结构:')
        print('  旧:', old_rows[hi_o][:20])
        print('  新:', hdr[:20])

    data_o = [r for r in old_rows[hi_o + 1:] if r and r[0].strip()]
    data_n = [r for r in new_rows[hi_n + 1:] if r and r[0].strip()]

    if a.id_mode:
        d_o = {r[a.key_col]: r for r in data_o}
        d_n = {r[a.key_col]: r for r in data_n}
        gone = sorted(set(d_o) - set(d_n))
        came = sorted(set(d_n) - set(d_o))
        print(f'按主键对齐: 删除 {len(gone)} 行 | 新增 {len(came)} 行')
        for k in gone:
            print(f'  - [{k}] {fmt(d_o[k])}')
        for k in came:
            print(f'  + [{k}] {fmt(d_n[k])}')
        changed = [k for k in (set(d_o) & set(d_n)) if d_o[k] != d_n[k]]
        print(f'字段级修改 {len(changed)} 行:')
        for k in changed:
            o, n = d_o[k], d_n[k]
            for ci in range(max(len(o), len(n))):
                ov = o[ci] if ci < len(o) else ''
                nv = n[ci] if ci < len(n) else ''
                if ov != nv:
                    cname = hdr[ci] if ci < len(hdr) else f'col{ci}'
                    print(f'  [{k}].{cname}: {ov[:60]!r} -> {nv[:60]!r}')
        return

    def key(row):
        if a.key_col < 0:
            return tuple(row)
        return tuple(row[:a.key_col] + row[a.key_col + 1:])

    ms_o = Counter(key(r) for r in data_o)
    ms_n = Counter(key(r) for r in data_n)
    gone, came = ms_o - ms_n, ms_n - ms_o
    print(f'内容级: 消失 {sum(gone.values())} 行 | 新增 {sum(came.values())} 行 '
          f'(git diff 行数与此相差越大，平移噪音越多)')
    print('===== 消失 =====')
    for t, c in sorted(gone.items()):
        print(f'  -{"" if c == 1 else f"x{c}"} {fmt(list(t))}')
    print('===== 新增 =====')
    for t, c in sorted(came.items()):
        print(f'  +{"" if c == 1 else f"x{c}"} {fmt(list(t))}')


if __name__ == '__main__':
    main()
