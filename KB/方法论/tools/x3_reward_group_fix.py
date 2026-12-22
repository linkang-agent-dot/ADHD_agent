#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
x3_reward_group_fix.py —— X3 Reward 表「同组行 ID 必须连号」体检 + 自动挪号

## 为什么需要它
`Tools/table_exporter/def/reward_def.py` 有两条硬校验，往**现有** Reward 组加行必踩：
  ① 同一 RewardID 内 `ID(col0)` 必须是**连续区间** → 否则报
     `Exception: rewardID:XXX ID不连续, minID:.. maxID:..`
  ② 同一 RewardID 内 `DisplayOrder(col14)` 不能重复（它决定组内展示顺序）
另外 ③ `DropType(col7)` / `DropPara(col8)` 必填，否则 `int('')` 报错。
把新行追到文件末尾（最省事的写法）100% 触发 ①。本工具把「体检 + 挪号」一条命令做完。

## 用法
  # 只体检（默认，只读）
  python x3_reward_group_fix.py                   # 默认 --repo C:/x3-project（或传其 worktree）
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  # 修：把所有非连续组整组挪进连续块（保持组内现有行顺序）
  python x3_reward_group_fix.py --fix
  # 修并指定挪号起点（默认从表内最大 16xxxxxx 段往后找空位）
  python x3_reward_group_fix.py --fix --base 16104600
  # 把某几个组的指定道具排到组首（皮肤/纪念卡这类头奖）
  python x3_reward_group_fix.py --repo ... --fix --front 62201=5304302 62311=5301411

## 判据 / 注意
- Reward 的 `ID(col0)` 是**纯内部列**（表 row4 原话「该列仅保证不重复即可」），
  实测全仓无任何其他表引用它 ⇒ 挪号安全。**RewardID(col1) 才是外部引用键，本工具绝不改它。**
- `DisplayOrder` 跟随新 ID 写，所以**组内展示顺序 = 文件里的行顺序**；用 `--front` 控制头奖位置。
- 挪号目标段建议先用 `x3_id_crossbranch_check.py` 双查 dev + dev_festival 空闲（本工具只查当前工作区）。
- 原子写入（tmp + os.replace），保留原换行风格。

出处：2026-08-26 周年庆纪念卡投放调整，往 17 个现有 Reward 组加行、被导表连拦两次后固化。
配套 memory：`reference_x3_reward_table_rules.md`（往现有组加行前先读那篇）。
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

# Windows 控制台 stdout 默认 GBK，打 ⚠/✅ 会 UnicodeEncodeError 崩在最后一行 print 上
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

HDR = 17          # Reward__Reward.tsv 表头/注释占前 17 行，第 18 行起是数据
COL_ID = 0
COL_REWARDID = 1
COL_ITEMID = 3
COL_NAME = 4
COL_NUM = 5
COL_DROPTYPE = 7
COL_DROPPARA = 8
COL_DISPLAYORDER = 14


def load(path):
    with open(path, 'r', encoding='utf-8', newline='') as f:
        raw = f.read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    trailing = ''
    if lines and lines[-1] == '':
        lines = lines[:-1]
        trailing = nl
    return nl, trailing, [l.split('\t') for l in lines]


def save(path, nl, trailing, rows):
    body = nl.join('\t'.join(r) for r in rows) + trailing
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write(body)
    os.replace(tmp, path)


def isdata(r):
    return len(r) > COL_DISPLAYORDER and r[COL_ID].isdigit()


def audit(rows):
    """返回 (非连续组, DisplayOrder重复组, 重复行ID, DropType/Para缺失行)"""
    g = collections.defaultdict(list)
    for r in rows:
        if isdata(r):
            g[r[COL_REWARDID]].append(r)
    noncontig, duporder = [], []
    for gid, v in g.items():
        ids = sorted(int(x[COL_ID]) for x in v)
        if ids[-1] != ids[0] + len(ids) - 1:
            missing = sorted(set(range(ids[0], ids[-1] + 1)) - set(ids))
            noncontig.append((gid, ids[0], ids[-1], len(ids), missing[:8]))
        ords = [x[COL_DISPLAYORDER] for x in v]
        if len(set(ords)) != len(ords):
            duporder.append(gid)
    allids = [int(r[COL_ID]) for r in rows if isdata(r)]
    dupid = [k for k, c in collections.Counter(allids).items() if c > 1]
    badfill = [(r[COL_ID], r[COL_REWARDID], r[COL_ITEMID])
               for r in rows if isdata(r)
               and (r[COL_DROPTYPE].strip() == '' or r[COL_DROPPARA].strip() == '')]
    return noncontig, duporder, dupid, badfill


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ap.add_argument('--fix', action='store_true', help='实际挪号写回（默认只体检）')
    ap.add_argument('--base', type=int, default=None, help='挪号起点，默认自动挑空段')
    ap.add_argument('--front', nargs='*', default=[],
                    help='把某组的某道具排到组首，形如 62201=5304302（可多个）')
    a = ap.parse_args()

    path = os.path.join(RR.gdconfig_dir(a.repo), 'tsv', 'Reward__Reward.tsv')   # 拒老仓
    if not os.path.exists(path):
        sys.exit('找不到 %s' % path)
    nl, trailing, rows = load(path)

    noncontig, duporder, dupid, badfill = audit(rows)
    print('=' * 78)
    print('Reward 表体检：%s' % path)
    print('  数据行 %d / 组 %d' % (sum(1 for r in rows if isdata(r)),
                                len(set(r[COL_REWARDID] for r in rows if isdata(r)))))
    print('-' * 78)
    if badfill:
        print('[ERROR] DropType/DropPara 为空 %d 行（导表会 int(\'\') 报错），前 10 条：' % len(badfill))
        for x in badfill[:10]:
            print('    id=%s rewardID=%s item=%s' % x)
    else:
        print('[OK] DropType/DropPara 全部已填')
    print('[%s] 重复行 ID：%s' % ('ERROR' if dupid else 'OK', dupid[:10] if dupid else '无'))
    print('[%s] 组内 DisplayOrder 重复：%s'
          % ('ERROR' if duporder else 'OK', duporder[:10] if duporder else '无'))
    if noncontig:
        print('[ERROR] 非连续组 %d 个（导表必拦）：' % len(noncontig))
        for gid, lo, hi, n, miss in noncontig[:20]:
            print('    rewardID=%-9s %d..%d 共 %d 行，缺号 %s' % (gid, lo, hi, n, miss))
    else:
        print('[OK] 所有组行 ID 连续')

    if not a.fix:
        print('-' * 78)
        print('只体检模式。要修加 --fix')
        sys.exit(1 if (noncontig or dupid or duporder or badfill) else 0)

    if not noncontig and not a.front:
        print('无需挪号。')
        sys.exit(0)

    front = {}
    for spec in a.front:
        gid, item = spec.split('=')
        front[gid] = item

    targets = set(x[0] for x in noncontig) | set(front)

    idx_by_grp = collections.OrderedDict()
    for i, r in enumerate(rows):
        if i >= HDR and isdata(r):
            idx_by_grp.setdefault(r[COL_REWARDID], []).append(i)

    used = set(int(r[COL_ID]) for r in rows if isdata(r))
    plan = {}
    for gid in targets:
        if gid not in idx_by_grp:
            print('  [skip] 组 %s 不存在' % gid)
            continue
        idxs = idx_by_grp[gid]
        block = [rows[i] for i in idxs]
        if gid in front:
            hits = [r for r in block if r[COL_ITEMID] == front[gid]]
            if len(hits) != 1:
                sys.exit('组 %s 里道具 %s 命中 %d 行，无法确定组首' % (gid, front[gid], len(hits)))
            block.remove(hits[0])
            block.insert(0, hits[0])
        plan[gid] = (idxs, block)
        for i in idxs:
            used.discard(int(rows[i][COL_ID]))

    def free(c, n):
        return all((c + k) not in used for k in range(n))

    def take(c, n):
        for k in range(n):
            used.add(c + k)
        return c

    def alloc(n, prefer):
        """优先原地保号（最小 diff），放不下才从 --base / 组内最小号往后扫空位。"""
        if prefer is not None and free(prefer, n):
            return take(prefer, n)
        c = a.base if a.base else prefer
        while True:
            if free(c, n):
                return take(c, n)
            c += 1

    print('-' * 78)
    for gid, (idxs, block) in plan.items():
        prefer = min(int(rows[i][COL_ID]) for i in idxs
                     if rows[i] is not None and isdata(rows[i]))
        b = alloc(len(block), prefer)
        for k, r in enumerate(block):
            newid = str(b + k)
            r[COL_ID] = newid
            r[COL_DISPLAYORDER] = newid
        print('[renum] rewardID=%-9s %d 行 -> %d..%d  顺序: %s'
              % (gid, len(block), b, b + len(block) - 1,
                 ' / '.join(('%s x%s' % (r[COL_NAME] or r[COL_ITEMID], r[COL_NUM]))[:20]
                            for r in block)))
        for j, i in enumerate(idxs):
            rows[i] = block[j] if j < len(block) else None
        extra = block[len(idxs):]
        if extra:
            ins = idxs[-1] + 1
            for e in reversed(extra):
                rows.insert(ins, e)
    rows = [r for r in rows if r is not None]

    noncontig2, duporder2, dupid2, _ = audit(rows)
    print('-' * 78)
    print('挪号后自检 —— 非连续组: %s / DisplayOrder重复: %s / 重复行ID: %s'
          % (noncontig2 or '无', duporder2 or '无', dupid2 or '无'))
    if noncontig2 or duporder2 or dupid2:
        sys.exit('自检未过，未写回')
    save(path, nl, trailing, rows)
    print('已写回。⚠️ 接着必须跑 Tools/table_exporter/ExportTable.py 兜底（exit 0 + 三行成功标识）。')


if __name__ == '__main__':
    main()
