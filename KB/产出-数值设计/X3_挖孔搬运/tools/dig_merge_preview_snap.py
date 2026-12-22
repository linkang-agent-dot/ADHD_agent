# -*- coding: utf-8 -*-
"""生成「两条未合入分支的合并预览」快照，供刷页签用（行级 3-way，按 (RewardID, ItemID) 配对）。

为什么要它：挖孔数值现在分在两条都没推的分支上——
  A `feature/digkeys-atlas-reward`（worktree gdcfg-digatlas）：信物曲线 B、图鉴里程碑、L97↔L99
  B `feature/digkeys-tiamat-memcard`（worktree gdcfg-tiamat）：紫夜迷航纪念卡 + $400 满级方案甲（含成就档铲子 +10%/基线统一）
git 真合会剩 5 处冲突要人工判；但对「页签展示」来说语义是确定的，做一次行级 3-way 即可。

☠ **别用「某一侧整体优先」的土办法**（2026-09-21 实摔）：第一版写的是「卡行取 B、其余取 A」，
   结果把 B 在成就档上做的铲子 +10% / 基线统一**整批吃掉**，页签上刷出来还是旧铲数。
   两条分支各自改了不同「格子」，必须**逐格对 base 判谁动过**，不能按文件或按行类型整体选边。

规则（key = RewardID + ItemID）：
  A 改过 → 取 A ； 否则 B 改过 → 取 B ； 两边都改同一格 → 报冲突（本案实测 0 个）
  只在一侧新增的行 → 取那侧 ； 某侧删掉的行 → 删

用法：python dig_merge_preview_snap.py [--a <worktreeA>] [--b <worktreeB>] [--base <base tsv>]
"""
import io
import os
import csv
import sys

sys.stdout.reconfigure(encoding='utf-8')
_A = list(sys.argv)


def arg(f, d):
    return _A[_A.index(f) + 1] if f in _A else d


WT_A = arg('--a', r'C:\X3\gdcfg-digatlas')
WT_B = arg('--b', r'C:\X3\gdcfg-tiamat')
BASE = arg('--base', os.path.join('snap_27e9d7e7', 'Reward__Reward.tsv'))
OUT = os.path.join('snap', 'Reward__Reward.tsv')


def read(path):
    rows = list(csv.reader(io.open(path, encoding='utf-8'), delimiter='\t'))
    hi = [i for i, r in enumerate(rows[:8]) if 'RewardID' in r][0]
    h = {n: j for j, n in enumerate(rows[hi]) if n}
    idx = {}
    for r in rows[hi + 1:]:
        if len(r) > h['ItemID'] and r[h['RewardID']].strip().isdigit():
            idx[(r[h['RewardID']].strip(), r[h['ItemID']].strip())] = list(r)
    return rows, hi, h, idx


ra, hia, ha, A = read(os.path.join(WT_A, 'tsv', 'Reward__Reward.tsv'))
_, _, _, B = read(os.path.join(WT_B, 'tsv', 'Reward__Reward.tsv'))
_, _, _, O = read(BASE)


def body(row):
    """比内容时忽略 col0(seq)、备注列，并去掉行尾空列
    ☠ 不去尾空列会误报冲突：seq 迁移工具重写行时尾部列数可能变，内容其实一模一样"""
    v = [c.strip() for i, c in enumerate(row) if i not in (0, 11)]
    while v and v[-1] == '':
        v.pop()
    return v


keys = set(A) | set(B)
take, conflicts, from_a, from_b = {}, [], 0, 0
for k in keys:
    a, b, o = A.get(k), B.get(k), O.get(k)
    a_ch = (a is not None) != (o is not None) or (a is not None and o is not None and body(a) != body(o))
    b_ch = (b is not None) != (o is not None) or (b is not None and o is not None and body(b) != body(o))
    if a_ch and b_ch and a is not None and b is not None and body(a) != body(b):
        conflicts.append(k)
    if a_ch and a is not None:
        take[k] = a; from_a += 1
    elif b_ch:
        if b is not None:
            take[k] = b; from_b += 1
        # b 删掉了这格 → 不收
    elif a_ch and a is None:
        pass                       # a 删掉了这格 → 不收
    else:
        take[k] = a if a is not None else b

# 按 A 的物理顺序输出；A 里没有的（B 新增）追加到其组末尾
# ☠ 别在逐行循环里做 set 差集/排序（36k 行会跑成 O(n^2)，实测卡到分钟级）：先按组建索引
import collections
by_group = collections.defaultdict(list)
for kk in take:
    by_group[kk[0]].append(kk)
out = list(ra[:hia + 1])
seen = set()
for i, r in enumerate(ra[hia + 1:], start=hia + 1):
    if len(r) <= ha['ItemID']:
        continue
    k = (r[ha['RewardID']].strip(), r[ha['ItemID']].strip())
    if k in take and k not in seen:
        out.append(take[k]); seen.add(k)
    nxt = ra[i + 1] if i + 1 < len(ra) else None
    same = nxt is not None and len(nxt) > ha['RewardID'] and nxt[ha['RewardID']].strip() == k[0]
    if not same:
        for kk in by_group.get(k[0], []):
            if kk not in seen:
                out.append(take[kk]); seen.add(kk)
for kk in take:
    if kk not in seen:
        out.append(take[kk]); seen.add(kk)

csv.writer(io.open(OUT, 'w', encoding='utf-8', newline=''), delimiter='\t',
           quoting=csv.QUOTE_MINIMAL, lineterminator='\n').writerows(out)
# Item / MemorialCard 等「只在 B 侧新增」的表整份取 B（A 侧根本没有 180092 这个道具，
# 不同步的话页签上会显示成裸 ID「180092×1」而不是道具名——2026-09-21 实摔）
import shutil
for f in ('Item__Item.tsv',):
    src = os.path.join(WT_B, 'tsv', f)
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join('snap', f))
        print('  同步 B 侧 %s（含新道具）' % f)

ref = 'A:feature/digkeys-atlas-reward + B:feature/digkeys-tiamat-memcard 合并预览（两条均未推，非 dev_festival 实况）'
io.open(os.path.join('snap', '_REF.txt'), 'w', encoding='utf-8').write(ref)
print('合并预览写入 %s：取 A 侧改动 %d 格、B 侧改动 %d 格，共 %d 行；冲突 %d'
      % (OUT, from_a, from_b, len(out) - hia - 1, len(conflicts)))
if conflicts:
    print('★两边都改了同一格（需人工判）：%s' % conflicts[:20])
