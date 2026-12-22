# -*- coding: utf-8 -*-
"""x3_i18n_missing_scan.py —— 扫「客户端代码/prefab 用了哪些文案 key，i18n 表里缺哪些」。

## 为什么要它（2026-09-22 纪念卡预览实证）
新界面上线后常见症状：**界面上直接显示 `Text_Xxx_Yyy` 原文**。
根因几乎总是「客户端代码加了 key，但没人往 i18n 表补行」。
实测：纪念卡预览用了 35 个 `Text_MemorialCard_*`，**其中 25 个表里压根没有**。
☠ 别靠肉眼在截图里找——截图只露出当前屏幕上那几个，扫一遍才知道全量。

## 用法
    python x3_i18n_missing_scan.py --prefix Text_MemorialCard \
        --scan client/Assets/Scripts/UI/Date client/Assets/Res/UI/Prefab/MemorialCard \
        [--repo C:/x3-project] [--tsv <x3-project 或其 worktree>/gdconfig/tsv/i18n/Text__Text.tsv]
    --tsv 默认 = <--repo>/gdconfig/tsv/i18n/Text__Text.tsv
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）

输出：用到 N 个 / 缺 M 个 + 缺的清单 + 已有的（带 cn 值，方便挑同义行复用译文）。

## 补行的省力办法（实测 13/25 靠这招）
先看「已有」清单里有没有同义 key（如 `Unlock_Memory1Title` ↔ `Preview_TitleMemory1`），
**整行复制只换 key**，16 语种译文直接继承；剩下的短标签再手写。
Text 表列序：[0]key [1]校对结果 [2]中文备份 [3..18]=cn,en,sp,fr,id,de,kr,zh,ru,ua,jp,it,pl,po,tr,th
"""
import io
import os
import csv
import sys
import subprocess
import argparse

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

_ap = argparse.ArgumentParser(description='扫客户端代码/prefab 用到的文案 key 在 i18n 表里缺哪些')
_ap.add_argument('--prefix', default='Text_', help='key 前缀（默认 Text_）')
_ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
_ap.add_argument('--tsv', default=None, help='i18n 表路径；默认 <repo>/gdconfig/tsv/i18n/Text__Text.tsv')
_ap.add_argument('--scan', nargs='+', default=['client/Assets/Scripts'], help='git grep 的路径（相对仓根）')
_a = _ap.parse_args()
PREFIX = _a.prefix
REPO = RR.resolve(_a.repo)   # 拒老仓；git grep 必须在仓根跑
if _a.tsv and RR.is_banned(_a.tsv):
    sys.exit('[x3_repo_root] 拒绝：%s 在已禁用的老仓/gdcfg-* worktree 下' % _a.tsv)
TSV = _a.tsv or os.path.join(RR.tsv_dir(REPO), 'i18n', 'Text__Text.tsv')
SCAN = _a.scan

o = subprocess.run(['git', '-C', REPO, 'grep', '-ohE', PREFIX + r'[A-Za-z0-9_]+', '--'] + SCAN,
                   capture_output=True, text=True, errors='replace')
need = sorted(set(x.strip() for x in o.stdout.split() if x.strip()))
if not need:
    raise SystemExit('[停] 在 %s 下没扫到 %s* 的 key（路径或前缀写错？）' % (SCAN, PREFIX))

rows = list(csv.reader(io.open(TSV, encoding='utf-8'), delimiter='\t'))
have = {}
for r in rows[4:]:
    if r and r[0].strip():
        for k in r[0].split('|'):
            have[k.strip()] = r

miss = [k for k in need if k not in have]
print('前缀 %s* ：代码/prefab 用到 %d 个，i18n 表缺 **%d** 个' % (PREFIX, len(need), len(miss)))
for k in miss:
    print('   ❌ %s' % k)
print()
print('已有的（cn 值，可挑同义行复制译文）：')
for k in need:
    if k in have:
        r = have[k]
        print('   %-48s %s' % (k, (r[3] if len(r) > 3 else '')[:40]))
sys.exit(1 if miss else 0)
