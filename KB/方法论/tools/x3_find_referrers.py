#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3 配置表「谁引用了这个 ID」全表反查 —— 关活动/删行/改号之前必跑。

为什么需要它（两次现写后固化，2026-09-17）：
  X3 配置里一个 ID 被谁引用，散落在几十张表的任意列，且多为
  `a|b|c` 或 `a | b | c` 的列表型字段。用 grep 查有两个致命问题：
    1. **撞号**：怪物表/情报表里一个纯属巧合的同数字也会命中（108501 在
       UnitMonster、ActvOnline 的等级串里都出现过，全是噪声）
    2. **漏查**：只翻自己猜到的那几张表 —— 实测靠猜会得出完全相反的结论
       （查 ActvScoreTask 2210 时只扫了 BattlePassScore，得出"全分支无人引用"
        的错误结论，改全表全列扫才在 ActvBpFund 命中）

  本工具按分隔符切开精确匹配，只报「列表型/精确等值」命中，天然滤掉撞号。

典型用途（都踩过坑）：
  - **关活动前**：`IsOn=0` 的行不导出，引用方会悬空 → `depend_checks` 抛
    `depend_keys: {xxx} not existed`，整条配置线 FAILURE。
    实证：关 ActvOnline 108501 → AchievePack 组121 反向依赖 → 导表挂。
  - **删行/改号前**：确认没有别的表指着它。
  - **判「这个 ID 到底在不在用」**：无引用 + 无部署 = 孤儿，可安全处置。

用法：
    python x3_find_referrers.py --id 108501                       # 默认 --repo C:/x3-project（读 gdconfig/tsv 磁盘）
    python x3_find_referrers.py --repo C:/x3-project --id 2210 --exclude ActvScore__ActvScoreTask
    python x3_find_referrers.py --repo <x3-project worktree> --id 1516 --with-self   # 连定义行一起列
    （2026-09-23 默认已切 x3-project；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），传过来会直接拒绝）

☠ 它只查**配置表之间**的引用。还要另查：
  - 客户端硬编码：`grep -rn "<id>" client/Assets/Scripts --include=*.cs`
  - 线上部署记录：iGame `query-activity.py --cfg <id>`
  三者都干净才算真孤儿（见 memory reference_x3_timecycle「下线活动五条清单」）。
"""
import argparse
import csv
import glob
import io
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def split_cell(cell):
    """按 X3 的两种列表分隔符切开：'a | b | c' 和 'a|b|c'。"""
    return [x.strip() for x in cell.replace(' | ', '|').split('|')]


def scan(repo, target, exclude, with_self):
    tsv_dir = os.path.join(repo, 'tsv')
    if not os.path.isdir(tsv_dir):
        raise SystemExit('找不到 %s' % tsv_dir)

    defs, list_hits, exact_hits = [], [], []
    files = sorted(glob.glob(os.path.join(tsv_dir, '*.tsv')) +
                   glob.glob(os.path.join(tsv_dir, '**', '*.tsv'), recursive=True))
    for path in dict.fromkeys(files):
        base = os.path.basename(path)
        if any(e in base for e in exclude):
            continue
        try:
            rows = list(csv.reader(io.open(path, encoding='utf-8', newline=''), delimiter='\t'))
        except Exception:
            continue
        for ri, r in enumerate(rows, 1):
            if not r:
                continue
            for ci, cell in enumerate(r):
                if not cell or target not in cell:
                    continue
                parts = split_cell(cell)
                if target not in parts:
                    continue                      # 只是子串（撞号/拼接），跳过
                rec = (base, ri, ci, (r[0] or '')[:14], (r[1] if len(r) > 1 else '')[:26], cell[:44])
                if ci == 0 and r[0].strip() == target:
                    defs.append(rec)              # 定义行（自己）
                elif len(parts) > 1:
                    list_hits.append(rec)         # 列表型引用，最可能是真引用
                else:
                    exact_hits.append(rec)        # 单值精确等值
    return defs, list_hits, exact_hits


def show(title, recs, note=''):
    print('=' * 72)
    print('%s : %d 处%s' % (title, len(recs), ('  — ' + note) if note else ''))
    print('=' * 72)
    for base, ri, ci, c0, c1, cell in recs:
        print('  %-42s 行%-6s 列%-3s id=%-14s %s' % (base, ri, ci, c0, c1))
        print('       值: %s' % cell)
    if not recs:
        print('  （无）')
    print()


def main():
    ap = argparse.ArgumentParser(description='X3 配置表全表反查引用')
    ap.add_argument('--repo', default=RR.DEFAULT_REPO,
                    help='x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project，只读磁盘；老仓一律拒绝）')
    ap.add_argument('--id', required=True, help='要查的 ID')
    ap.add_argument('--exclude', default='', help='跳过的表名子串，逗号分隔')
    ap.add_argument('--with-self', action='store_true', help='连该 ID 自己的定义行一起列出')
    a = ap.parse_args()

    a.repo = RR.gdconfig_dir(a.repo)   # → <仓>/gdconfig（下面有 tsv/）
    exclude = [x.strip() for x in a.exclude.split(',') if x.strip()]
    defs, list_hits, exact_hits = scan(a.repo, a.id.strip(), exclude, a.with_self)

    if a.with_self:
        show('定义行（该 ID 自己所在的行）', defs)
    show('列表型引用（`a|b|c` 里含它）', list_hits, '最可能是真引用，逐个判')
    show('单值精确引用（整格 == 它）', exact_hits, '含外键列，也要逐个判')

    total = len(list_hits) + len(exact_hits)
    print('合计引用 %d 处（不含定义行 %d 处）' % (total, len(defs)))
    if total:
        print('\n⚠ 关活动/删行前，这些引用方**每个都要判**：')
        print('   · 是挖孔/某活动专属 → 随主体一起关，不误伤')
        print('   · 是通用/共用的     → 不能连坐，先摘掉这条引用')
        print('   改完**必须**本地跑 ExportTable.py 到 exit0（三签名齐+零 Exception）再提 MR，')
        print('   否则 depend_checks 会抛 "depend_keys: {%s} not existed" 卡住整条配置线。' % a.id)
    else:
        print('\n✅ 配置表内无人引用。但这还不够，另查两处才算真孤儿：')
        print('   · 客户端硬编码: grep -rn "%s" client/Assets/Scripts --include=*.cs' % a.id)
        print('   · 线上部署记录: query-activity.py --cfg %s' % a.id)
    return 0


if __name__ == '__main__':
    sys.exit(main())
