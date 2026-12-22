#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3 合并「ID 撞车」审计 —— 补 x3_merge_row_audit.py 的盲区。

什么时候用：任何一次 tsv 表的分支合并之后，尤其是发现
「合并结果逐字节 == 某一侧」（整表采纳一侧、零融合）的时候。

为什么需要它：
  x3_merge_row_audit.py 只查一种丢法——「主 ID 在我方有、合并结果没了」。
  但真事故常藏在另一种形态：**两侧对同一个主 ID 各写了完全不同的业务数据**
  （ID 撞车）。合并采纳一侧时，另一侧那行内容被整行换掉，主 ID 还在，
  行数也不变 ⇒ 行级审计全绿，业务数据却静默蒸发。

  2026-09-15 dev_festival→dev 实例：同一个 Reward 41003598，
  dev 侧是「庆典弹弹乐/黑帆掠夺者」、festival 侧是「挖矿币 x20」。
  该次共 59 行撞车（幸而上游已让号，58 行以新号收录，无损）。

判定口径（两层都查，缺一层就可能漏）：
  一层  A 侧独有主 ID       -> 在合并结果里按「指纹」找新号，找不到 = 真丢
  二层  两侧共有但内容不同   -> 同上，对 A 侧那一版内容找新号，找不到 = 真丢
  指纹 = 去掉 col0（主 ID）后的全部列。X3 里主 ID 常「仅保证不重复即可」，
        业务靠组号/引用列认人，所以改号无害、内容消失才是事故。

☠ 解析必须用 csv.reader(delimiter='\t')：X3 表头常是 CSV 多行单元格
  （如 Reward 的 row4 开引号、row8 闭引号），按物理行 split/awk 切必错位。

用法：
    python x3_merge_clash_audit.py --merge <merge_sha> \\
        --files Reward__Reward.tsv [更多表...] [--side 1|2] [--show N] [--repo C:/x3-project]
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）

    --side 1  以 parent1（通常是 target/被合入侧）为「我方」，默认
    --side 2  以 parent2（通常是 source/合入侧）为「我方」
"""
import argparse
import csv
import io
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def git_show(repo, rev, path):
    out = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (rev, path)],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if out.returncode != 0:
        raise SystemExit('git show %s:%s 失败: %s' % (rev, path, out.stderr.decode('utf-8', 'replace')[:200]))
    return out.stdout.decode('utf-8', 'replace')


def parse(text):
    """返回 [row, ...]，row 是列列表。用 csv 正确处理多行单元格。"""
    return [r for r in csv.reader(io.StringIO(text, newline=''), delimiter='\t')]


def is_data_row(r):
    """数据行判据：col0 必须是纯数字的主 ID。

    ☠ 必须有这一步：X3 表头是 CSV 多行单元格（Reward 的 row4 开引号、row8 闭引号），
      csv.reader 会把整段表头解析成 1 条「行」，其 col0 是中文注释
      （如「该列仅保证不重复即可…」）。不过滤就会被算成一条「真丢失」的伪报
      —— 2026-09-15 本工具首版就是这么虚报了 1 行。
    """
    return bool(r) and bool(r[0]) and r[0].strip().isdigit()


def index(rows):
    """主 ID -> row。只收数据行，表头/注释行不参与。"""
    return {r[0]: r for r in rows if is_data_row(r)}


def fingerprint(row):
    return tuple(row[1:])


def audit_one(repo, merge, path, side):
    p_mine = '%s^%d' % (merge, side)
    p_other = '%s^%d' % (merge, 2 if side == 1 else 1)

    mine = parse(git_show(repo, p_mine, path))
    other = parse(git_show(repo, p_other, path))
    merged = parse(git_show(repo, merge, path))

    M, O = index(mine), index(other)
    fp_merged = {}
    for r in merged:
        fp_merged.setdefault(fingerprint(r), []).append(r[0] if r else '')

    same_bytes = (git_show(repo, merge, path) == git_show(repo, p_other, path))

    only_mine = [r for r in mine if is_data_row(r) and r[0] not in O]
    clash = [k for k in (set(M) & set(O)) if M[k] != O[k]]

    def classify(rows_):
        keep, lost = [], []
        for r in rows_:
            hit = fp_merged.get(fingerprint(r))
            (keep if hit else lost).append((r, hit))
        return keep, lost

    l1_keep, l1_lost = classify(only_mine)
    l2_keep, l2_lost = classify([M[k] for k in sorted(clash)])
    return dict(path=path, same_bytes=same_bytes,
                n_mine=len(M), n_other=len(O), n_merged=len(index(merged)),
                l1_keep=l1_keep, l1_lost=l1_lost,
                l2_keep=l2_keep, l2_lost=l2_lost)


def report(r, show):
    print('=' * 74)
    print('表 %s' % r['path'])
    print('  行数  我方 %d | 对侧 %d | 合并后 %d' % (r['n_mine'], r['n_other'], r['n_merged']))
    if r['same_bytes']:
        print('  ⚠ 合并结果与【对侧】逐字节相同 = 整表采纳对侧、我方零融合')
        print('    （这不必然是丢行——上游可能已让号收录；下面两层才是判据）')
    print('  一层 我方独有主 ID : %d  -> 改号收录 %d / 真丢 %d'
          % (len(r['l1_keep']) + len(r['l1_lost']), len(r['l1_keep']), len(r['l1_lost'])))
    print('  二层 ID 撞车       : %d  -> 改号收录 %d / 真丢 %d'
          % (len(r['l2_keep']) + len(r['l2_lost']), len(r['l2_keep']), len(r['l2_lost'])))

    for tag, lost in (('一层', r['l1_lost']), ('二层', r['l2_lost'])):
        if not lost:
            continue
        print('\n  🔴 %s 真丢失明细（前 %d 条）：' % (tag, show))
        for row, _ in lost[:show]:
            print('     ' + ' | '.join(c[:18] for c in row[:8]))
    if not (r['l1_lost'] or r['l2_lost']):
        print('  ✅ 两层均零丢失')

    samples = (r['l1_keep'] + r['l2_keep'])[:3]
    if samples:
        print('\n  改号样例：')
        for row, hit in samples:
            print('     %s -> %s   [%s]' % (row[0], ','.join(hit), row[4][:20] if len(row) > 4 else ''))


def main():
    ap = argparse.ArgumentParser(description='X3 合并 ID 撞车审计（补行级审计的盲区）')
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（只读，默认 %(default)s）')
    ap.add_argument('--merge', required=True, help='merge commit sha')
    ap.add_argument('--files', required=True, nargs='+', help='要审的 tsv：表名 / tsv/X.tsv / gdconfig/tsv/X.tsv')
    ap.add_argument('--side', type=int, default=1, choices=(1, 2),
                    help='以哪个 parent 为「我方」，默认 1')
    ap.add_argument('--show', type=int, default=30, help='真丢失明细最多打印几条')
    a = ap.parse_args()

    root = RR.resolve(a.repo)   # git 必须在仓根跑（嵌套老仓 checkout 坑）
    bad = 0
    for path in a.files:
        r = audit_one(root, a.merge, RR.to_rel(path), a.side)
        report(r, a.show)
        bad += len(r['l1_lost']) + len(r['l2_lost'])
    print('=' * 74)
    if bad:
        print('结论：发现 %d 行疑似真丢失 —— 逐条核「是不是有意下架」再定性。' % bad)
    else:
        print('结论：零丢失。（仍建议本地 ExportTable.py 跑一遍验引用完整性）')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
