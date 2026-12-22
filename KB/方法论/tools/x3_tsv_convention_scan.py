# -*- coding: utf-8 -*-
r"""
x3_tsv_convention_scan.py —— 扫全仓 tsv，用**工程惯例**裁决「这个字段该怎么写」。

## 为什么需要它（2026-09-07 专属互动属性 MR 实战）
机审建议「int 列的未填值应显式补 0，不要留空」。听起来合理，但改与不改都能自圆其说
⇒ **让工程自己投票**：扫 80 张表的非序号 int 列，结果
**未填值留空的 73 列 vs 显式填 0 的 3 列（96% 留空）** ⇒ 留空才是惯例，填 0 是少数派，不改。

这是「视觉范式」那条经验（见 x3_prefab_visual_pattern_scan.py）在配置层的同一招：
**遇到风格/默认值之争，别争论也别凭感觉 —— 数一遍工程里别人怎么写的。**

## 用法
    # int 列未填值：留空 vs 填 0（默认判据）
    python x3_tsv_convention_scan.py

    # 换类型：string / long / float / bool
    python x3_tsv_convention_scan.py --type string

    # 只扫某些表（子串匹配，可多个）
    python x3_tsv_convention_scan.py --grep Actv Hero

    # 全扫（默认随机抽 80 张，够统计了；大仓全扫较慢）
    python x3_tsv_convention_scan.py --all

    # 换仓
    python x3_tsv_convention_scan.py --repo C:\x3-project   # 或其 worktree 根
    （2026-09-23 默认已切 x3-project，读 gdconfig/tsv/；禁用老仓 C:\x3\gdconfig 会被拒）

## 输出
「留空派 N 列 / 填零派 M 列」+ 双方样本（表名.字段名 + 计数）。
比例悬殊的一侧就是惯例。

## tsv 结构假设（X3 gdconfig）
行1=cs标记 / 行2=类型(int/string/…) / 行3-5=注释 / 行6=中文名 / **行7=字段名** / 行8+=数据。
`--header` 可调（传字段名行的 0-based 下标，默认 6）。

## ☠ 坑
- **必须排除 col0**：那多半是「序号」列，大量留空是正常的，不代表业务字段的惯例
  （第一版没排除，12 个样本全是 col0，结论没有参考价值）
- 整列全空 / 全 0 的列**不计入**：没有"有值"对照就说明不了默认值该怎么写
- 用 `csv.reader` 读（tsv 里有多行 cell），别按 `\n` 硬 split
"""
import argparse
import csv
import io
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
DEFAULT_REPO = RR.DEFAULT_REPO


def scan_table(path, want_type, header_idx, min_vals, min_hits):
    """返回 [(字段名, 'empty'|'zero', 未填数, 有值数), ...]"""
    try:
        rows = list(csv.reader(io.open(path, encoding='utf-8', newline=''), delimiter='\t'))
    except Exception:
        return []
    if len(rows) < header_idx + 3:
        return []

    types = rows[1] if len(rows) > 1 else []
    names = rows[header_idx] if len(rows) > header_idx else []
    data = rows[header_idx + 1:]
    out = []

    for ci, t in enumerate(types):
        if ci == 0:
            continue                       # ☠ 跳过序号列，见 docstring
        if t.strip() != want_type:
            continue
        vals = [r[ci].strip() for r in data if len(r) > ci]
        if len(vals) < min_vals:
            continue
        n_empty = sum(1 for v in vals if v == '')
        n_zero = sum(1 for v in vals if v == '0')
        n_real = sum(1 for v in vals if v not in ('', '0'))
        if n_real == 0:
            continue                       # 整列没有效值，无参考意义
        name = names[ci].strip() if len(names) > ci else 'col%d' % ci
        if n_empty >= min_hits and n_zero == 0:
            out.append((name, 'empty', n_empty, n_real))
        elif n_zero >= min_hits and n_empty == 0:
            out.append((name, 'zero', n_zero, n_real))
    return out


def main():
    # ☠ Windows 控制台默认 GBK，输出里的 ⇒ / ★ 等符号会抛 UnicodeEncodeError。
    # 工具是给人跑的，不能因为一个箭头崩掉统计结果
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

    ap = argparse.ArgumentParser(description='扫 tsv 统计「未填值留空 vs 显式填0」的工程惯例')
    ap.add_argument('--repo', default=DEFAULT_REPO, help='x3-project 仓根/worktree 根（默认 %(default)s）')
    ap.add_argument('--type', default='int', help='只看该类型的列（int/long/string/float/bool）')
    ap.add_argument('--grep', nargs='*', default=None, help='只扫文件名含这些子串的表')
    ap.add_argument('--all', action='store_true', help='全扫（默认随机抽样 --sample 张）')
    ap.add_argument('--sample', type=int, default=80, help='随机抽样张数（默认 80）')
    ap.add_argument('--header', type=int, default=6, help='字段名行的 0-based 下标（默认 6）')
    ap.add_argument('--min-vals', type=int, default=5, help='列至少有多少数据行才纳入')
    ap.add_argument('--min-hits', type=int, default=3, help='未填值至少出现几次才算一票')
    ap.add_argument('--seed', type=int, default=11, help='抽样随机种子（便于复现）')
    a = ap.parse_args()

    tsv_dir = os.path.join(RR.gdconfig_dir(a.repo), 'tsv')
    if not os.path.isdir(tsv_dir):
        print('找不到 tsv 目录: %s' % tsv_dir)
        return 2

    files = [f for f in os.listdir(tsv_dir) if f.endswith('.tsv')]
    if a.grep:
        files = [f for f in files if any(g.lower() in f.lower() for g in a.grep)]
    if not a.all and len(files) > a.sample:
        random.seed(a.seed)
        random.shuffle(files)
        files = files[:a.sample]

    empty_cols = zero_cols = 0
    ex_empty, ex_zero = [], []
    for fn in files:
        for name, kind, n_def, n_real in scan_table(
                os.path.join(tsv_dir, fn), a.type, a.header, a.min_vals, a.min_hits):
            row = '%-30s %-20s 未填%-5d 有值%d' % (fn[:30], name[:20], n_def, n_real)
            if kind == 'empty':
                empty_cols += 1
                if len(ex_empty) < 10:
                    ex_empty.append(row)
            else:
                zero_cols += 1
                if len(ex_zero) < 10:
                    ex_zero.append(row)

    total = empty_cols + zero_cols
    print('扫了 %d 张表的【非序号 %s 列】（已排除 col0 序号列、全空/全零列）\n' % (len(files), a.type))
    print('  未填值【留空】 : %d 列' % empty_cols)
    print('  未填值【填 0 】: %d 列' % zero_cols)
    if total:
        win = '留空' if empty_cols >= zero_cols else '填 0'
        pct = 100.0 * max(empty_cols, zero_cols) / total
        print('\n⇒ 工程惯例 = 【%s】（占 %.0f%%）' % (win, pct))
    print('\n-- 留空派样本 --')
    for r in ex_empty or ['  (无)']:
        print('  ' + r if not r.startswith('  ') else r)
    print('\n-- 填0派样本 --')
    for r in ex_zero or ['  (无)']:
        print('  ' + r if not r.startswith('  ') else r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
