# -*- coding: utf-8 -*-
"""x3_reward_group_transplant.py —— 把 Reward 表的**整组**改动搬到另一个仓（双写场景）。

## 为什么不能用 x3_row_sync_branch.py
那个工具按**第一列 col0(seq)** 当 key。Reward 表的 col0 只是行号，**两个仓各自分配**：
2026-09-21 实测同一个 seq `41003944`，旧仓 `x3/gdconfig` 里属于挖孔组 85332，
在 `x3-project/gdconfig` 里却属于毫不相干的 15310001 ——
按 seq 搬会把别人的行覆盖掉，而且 73 个新增 seq 全部撞号。
⇒ Reward 表跨仓搬运**只能按业务键 RewardID 整组搬**，目标侧重新分配 seq。

## 前置（工具会验）
受影响的每个组，在目标仓的内容必须等于源仓 base 的内容（＝同基线，只是 seq 编号体系不同）。
有任何一组不一致 → 停，别硬搬（说明目标仓那边也改过，要人工并）。

## 用法
    python x3_reward_group_transplant.py \
        --src-repo C:/x3-project --base 8dbcb3e6 --head feature/digkeys-cycle-level \
        --dst-repo <x3-project 目标 worktree> [--dst-path gdconfig/tsv/Reward__Reward.tsv] [--dry-run]
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
    （原本是「老仓→x3-project」双写用的；老仓禁用后源/目标都只能是 x3-project 或其 worktree，
      --src-path 默认也改成 gdconfig/tsv/Reward__Reward.tsv）

自动算出「源仓 base→head 里改动涉及的全部 RewardID 组」，逐组整体替换。
落盘后自检：seq 全表唯一 + 各组 seq 连续 + 各组内容与源 head 逐字节一致（忽略 col0）。
"""
import io
import os
import csv
import sys
import collections
import subprocess
import argparse

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

_ap = argparse.ArgumentParser(description='Reward 表按 RewardID 整组搬到另一个 x3-project 工作区')
_ap.add_argument('--src-repo', default=RR.DEFAULT_REPO, help='源仓（读 git，默认 %(default)s）')
_ap.add_argument('--base', required=True, help='源仓改动前 rev')
_ap.add_argument('--head', required=True, help='源仓改动后 rev')
_ap.add_argument('--dst-repo', required=True, help='目标 x3-project 仓根/worktree（会被改写，除非 --dry-run）')
_ap.add_argument('--dst-path', default=RR.TSV + 'Reward__Reward.tsv')
_ap.add_argument('--src-path', default=RR.TSV + 'Reward__Reward.tsv')
_ap.add_argument('--dry-run', action='store_true')
_a = _ap.parse_args()
SRC, BASE, HEAD = RR.resolve(_a.src_repo), _a.base, _a.head   # 拒老仓；git 在仓根跑
DST = RR.resolve(_a.dst_repo)
DPATH = RR.to_rel(_a.dst_path)
SPATH = RR.to_rel(_a.src_path)
DRY = _a.dry_run


def show(repo, ref, path):
    o = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (ref, path)], capture_output=True)
    assert o.returncode == 0, '读不到 %s:%s' % (ref, path)
    return list(csv.reader(io.StringIO(o.stdout.decode('utf-8')), delimiter='\t'))


def groups(rows):
    g = collections.defaultdict(list)
    for r in rows:
        if len(r) > 1 and r[1].strip().isdigit():
            g[r[1].strip()].append(r)
    return g


sb, sh = groups(show(SRC, BASE, SPATH)), groups(show(SRC, HEAD, SPATH))


def body(rs):
    return sorted(tuple(c.strip() for i, c in enumerate(r) if i != 0) for r in rs)


touched = sorted({k for k in set(sb) | set(sh) if body(sb.get(k, [])) != body(sh.get(k, []))})
print('源仓改动涉及 %d 个 RewardID 组' % len(touched))

dst_rows = list(csv.reader(io.open(os.path.join(DST, DPATH.replace('/', os.sep)), encoding='utf-8'),
                           delimiter='\t'))
dg = groups(dst_rows)

bad = [k for k in touched if k in sb and body(dg.get(k, [])) != body(sb[k])]
if bad:
    print('★ 这些组在目标仓与源仓 base 不一致（目标侧也改过），停：%s' % bad[:10])
    raise SystemExit(1)
print('前置检查通过：%d 组在目标仓都是同基线' % len([k for k in touched if k in sb]))

maxseq = max(int(r[0]) for r in dst_rows if r and r[0].strip().isdigit())
nxt = maxseq + 1
out, done = [], set()
for r in dst_rows:
    rid = r[1].strip() if len(r) > 1 else ''
    if rid in touched and rid.isdigit():
        if rid in done:
            continue                      # 该组已整体换过，其余旧行丢弃
        done.add(rid)
        for src in sh.get(rid, []):       # 源 head 该组的新内容（组被删空则不写）
            row = list(src)
            row[0] = str(nxt); nxt += 1
            out.append(row)
        continue
    out.append(r)
for rid in touched:                        # 源新增、目标没有的组，追加到表尾
    if rid not in done and sh.get(rid):
        for src in sh[rid]:
            row = list(src); row[0] = str(nxt); nxt += 1
            out.append(row)
        done.add(rid)

# 自检
seqs = [r[0] for r in out if r and r[0].strip().isdigit()]
assert len(seqs) == len(set(seqs)), 'seq 有重复'
g2 = groups(out)
noncont = [k for k, v in g2.items()
           if sorted(int(r[0]) for r in v) != list(range(min(int(r[0]) for r in v),
                                                         min(int(r[0]) for r in v) + len(v)))]
mismatch = [k for k in touched if body(g2.get(k, [])) != body(sh.get(k, []))]
print('自检：seq 唯一 ✓ / 组内不连续 %s / 与源 head 不一致的组 %s'
      % (noncont[:5] or '无', mismatch[:5] or '无'))
assert not noncont and not mismatch

if DRY:
    print('[dry-run] 未写盘。行数 %d → %d' % (len(dst_rows), len(out)))
else:
    f = os.path.join(DST, DPATH.replace('/', os.sep))
    csv.writer(io.open(f, 'w', encoding='utf-8', newline=''), delimiter='\t',
               quoting=csv.QUOTE_MINIMAL, lineterminator='\n').writerows(out)
    print('已写入 %s：行数 %d → %d，新分配 seq %d..%d' % (f, len(dst_rows), len(out), maxseq + 1, nxt - 1))
