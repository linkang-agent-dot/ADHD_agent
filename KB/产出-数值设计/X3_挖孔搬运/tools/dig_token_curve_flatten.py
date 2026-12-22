# -*- coding: utf-8 -*-
"""逐关投放曲线「做平」求解器（挖孔万能信物案抽出，可复用到任何「某道具散落在 N 关」的投放）

问题：同一道具散在很多关上，数量上蹿下跳（2→7→2→8→3→8→3→11…），单关 ROI 从 0.5x 跳到 4.2x。
约束（三条都强制，缺一条就会出「拿 1.9x 的关补 0.2x 的关」那种解）：
  1) **总量守恒**——不改整体投放量，只改分布（要改总量走 seg_roi_retune.py，那是抬档不是平滑）
  2) **只改数量、不换道具**
  3) 分轨处理——里程碑（大奖）与常规（小奖）是两条独立轨，混在一起拉平会把设计意图抹掉

三种口径（"平"有歧义，跑之前先想清楚要哪个）：
  A 全拉平      每关 ROI 相同（数量 ∝ 该关铲子成本）——里程碑感消失
  B 双轨各拉平   每条轨内部 ROI 恒定，轨间仍有高低——保留交替节奏
  C 双轨+单调    在 B 上再做保序回归，保证数量只增不减——表里那条曲线好看，ROI 稍散

用法：python dig_token_curve_flatten.py [--item 52003] [--plan A|B|C|all]
     里程碑关号写在 MILESTONES；换案子就改 ITEM / MILESTONES 两个常量。
口径：成本 = dig_budget_1000.NEED[关] × 单铲锚价；价值 = 数量 × 单价钻 / 1000。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
_ARGV = list(sys.argv)
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D


def arg(flag, default):
    return _ARGV[_ARGV.index(flag) + 1] if flag in _ARGV else default


ITEM = arg('--item', '52003')
PLAN = arg('--plan', 'all').upper()
ANCHOR = D.SHOVEL_USD
UNIT_GEM = D.GEM.get(ITEM, 0)
# 挖孔万能信物：每 5 关一个「小奖」，其余是「大奖」里程碑
MILESTONES = [7, 12, 17, 22, 27, 32, 37, 42, 47, 52, 57, 63, 67, 82, 87, 92, 96, 99]   # 09-21 用户把收官大奖从 L97 挪到 L99（与 L99 的神秘金属对换）

lv = D.load('ActvDigKeys__ActvDigKeysLevel.tsv')
hl, sl = D.hdr(lv, 'Level')


def g(r, k):
    return r[hl[k]].strip() if k in hl and len(r) > hl[k] else ''


CUR, RID = {}, {}
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    L = int(g(r, 'Level') or 0)
    if not (1 <= L <= 100):
        continue
    for i, n in D.BY.get(g(r, 'RewardID'), []):
        if i == ITEM:
            CUR[L] = int(n)
            RID[L] = g(r, 'RewardID')

MILE = [L for L in CUR if L in MILESTONES]
SMALL = [L for L in CUR if L not in MILESTONES]


def roi(L, n):
    return (n * UNIT_GEM / 1000.0) / (D.NEED[L] * ANCHOR) if D.NEED[L] else 0.0


def _isotonic(levels, raw):
    """保序回归（PAVA）：把 raw 压成单调不减，最小二乘意义上最贴"""
    ls = sorted(levels)
    y = [raw[L] for L in ls]
    blocks = [[i] for i in range(len(y))]
    vals = list(y)
    i = 0
    while i < len(vals) - 1:
        if vals[i] > vals[i + 1] + 1e-9:
            merged = blocks[i] + blocks[i + 1]
            vals[i] = sum(y[j] for j in merged) / len(merged)
            blocks[i] = merged
            del blocks[i + 1], vals[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = {}
    for b, v in zip(blocks, vals):
        for j in b:
            out[ls[j]] = v
    return out


def alloc(levels, total, monotonic=False):
    """把 total 按「该关铲子成本」权重分给 levels，整数化且总量守恒"""
    w = {L: D.NEED[L] for L in levels}
    sw = sum(w.values()) or 1
    raw = {L: total * w[L] / sw for L in levels}
    if monotonic:
        raw = _isotonic(levels, raw)
    out = {L: max(1, int(round(v))) for L, v in raw.items()}
    # 总量守恒：按小数部分排序补/扣（单调模式下从末尾开始动，避免破坏序）
    d = total - sum(out.values())
    order = sorted(levels, reverse=True) if monotonic else \
        sorted(levels, key=lambda L: -(raw[L] - out[L]) if d > 0 else (raw[L] - out[L]))
    i = 0
    while d != 0 and i < 100000:
        L = order[i % len(order)]
        if d > 0:
            out[L] += 1; d -= 1
        elif out[L] > 1:
            out[L] -= 1; d += 1
        i += 1
    if monotonic:
        # 补扣后再保一次序；☠ max() 修序会把总量顶上去，必须再收一轮（否则 C 方案总量 +1）
        for _ in range(64):
            prev = 0
            for L in sorted(levels):
                out[L] = max(out[L], prev)
                prev = out[L]
            d = total - sum(out.values())
            if d == 0:
                break
            for L in sorted(levels, reverse=True):
                if d == 0:
                    break
                if d < 0 and out[L] > 1:
                    out[L] -= 1; d += 1
                elif d > 0:
                    out[L] += 1; d -= 1
    return out


TOT = sum(CUR.values())
PLANS = {}
PLANS['A'] = alloc(list(CUR), TOT)
PLANS['B'] = {**alloc(MILE, sum(CUR[L] for L in MILE)),
              **alloc(SMALL, sum(CUR[L] for L in SMALL))}
PLANS['C'] = {**alloc(MILE, sum(CUR[L] for L in MILE), True),
              **alloc(SMALL, sum(CUR[L] for L in SMALL), True)}

want = [PLAN] if PLAN in PLANS else ['A', 'B', 'C']
name = {'A': 'A 全拉平', 'B': 'B 双轨各拉平', 'C': 'C 双轨+数量单调'}
print('道具 %s（%g 钻/个）散在 %d 关，合计 %d 个 = %s 钻'
      % (ITEM, UNIT_GEM, len(CUR), TOT, '{:,}'.format(int(TOT * UNIT_GEM))))
print('里程碑关 %d 个 / 常规关 %d 个；总量守恒：%s'
      % (len(MILE), len(SMALL), {k: sum(v.values()) for k, v in PLANS.items()}))
print()
hdr = '%-5s %-5s %-8s %-7s %-8s' % ('关', '轨', '期望铲', '现量', '现ROI')
for p in want:
    hdr += ' %-7s %-8s' % (p + '量', p + '_ROI')
print(hdr)
for L in sorted(CUR):
    line = '%-5d %-5s %-8d %-7d %-8.2f' % (L, '大奖' if L in MILE else '小奖',
                                           D.NEED[L], CUR[L], roi(L, CUR[L]))
    for p in want:
        line += ' %-7d %-8.2f' % (PLANS[p][L], roi(L, PLANS[p][L]))
    print(line)
print()
cr = [roi(L, CUR[L]) for L in CUR]
print('现状       ROI %.2f~%.2fx' % (min(cr), max(cr)))
for p in want:
    rs = [roi(L, PLANS[p][L]) for L in CUR]
    mono = all(PLANS[p][a] <= PLANS[p][b] for grp in (MILE, SMALL)
               for a, b in zip(sorted(grp), sorted(grp)[1:]))
    print('%-10s ROI %.2f~%.2fx   轨内数量单调：%s' % (name[p], min(rs), max(rs), '是' if mono else '否'))


# ── 落地 / 复核 ──────────────────────────────────────────────────────────
# python dig_token_curve_flatten.py --plan B --apply C:/X3/gdcfg-<短名>   # 写 Reward.MinNum（逐格断言旧值）
# python dig_token_curve_flatten.py --plan B --verify C:/X3/gdcfg-<短名>  # 独立重读 worktree 复核（不看内存里的解）
def _reward_rows(repo):
    import csv as _csv
    f = os.path.join(repo, 'tsv', 'Reward__Reward.tsv')
    rw = list(_csv.reader(io.open(f, encoding='utf-8'), delimiter='\t'))
    hi = [i for i, r in enumerate(rw[:8]) if 'RewardID' in r][0]
    hh = {n: j for j, n in enumerate(rw[hi]) if n}
    out = {}
    for r in rw[hi + 1:]:
        if len(r) > hh['ItemID'] and r[hh['ItemID']].strip() == ITEM:
            out[r[hh['RewardID']].strip()] = (r[0].strip(), r[hh['MinNum']].strip())
    return out


if '--apply' in _ARGV:
    import subprocess
    repo = arg('--apply', '')
    assert PLAN in PLANS, '--apply 必须配 --plan A|B|C'
    SCRIPTS = os.path.expanduser(r'~\.claude\skills\x3-config-export\scripts')
    rowid = _reward_rows(repo)
    todo = [(L, rowid[RID[L]][0], rowid[RID[L]][1], PLANS[PLAN][L])
            for L in sorted(CUR) if int(rowid[RID[L]][1]) != PLANS[PLAN][L]]
    print('\n[apply %s] 要改 %d 关（%d 关已符合）' % (PLAN, len(todo), len(CUR) - len(todo)))
    ok = 0
    for L, row, old, new in todo:
        r = subprocess.run([sys.executable, 'tsv_edit.py', '--repo', repo, 'set',
                            '--file', 'tsv/Reward__Reward.tsv', '--id', row, '--col', '5',
                            '--old', str(old), '--new', str(new)],
                           cwd=SCRIPTS, capture_output=True, text=True, encoding='utf-8')
        if r.returncode == 0 and '改了1处' in (r.stdout or ''):
            ok += 1
        else:
            print('  FAIL L%d 行%s %s→%d: %s' % (L, row, old, new, (r.stdout or r.stderr)[:120]))
    print('[apply] 成功 %d / %d —— 接着跑 --verify，再本地导表' % (ok, len(todo)))

if '--verify' in _ARGV:
    repo = arg('--verify', '')
    rowid = _reward_rows(repo)
    got = {L: int(rowid[RID[L]][1]) for L in CUR if RID[L] in rowid}
    print('\n[verify] 重读 %s：%d 关发 %s，合计 %d（原 %d）'
          % (repo, len(got), ITEM, sum(got.values()), TOT))
    for grp, nm in ((MILE, '大奖轨'), (SMALL, '小奖轨')):
        ls = sorted(L for L in grp if L in got)
        rs = [roi(L, got[L]) for L in ls]
        dips = ['L%d→L%d' % (a, b) for a, b in zip(ls, ls[1:]) if got[b] < got[a]]
        print('  %s %d 关 数量%s' % (nm, len(ls), [got[L] for L in ls]))
        print('     ROI %.2f~%.2fx（极差 %.2f）数量回落：%s'
              % (min(rs), max(rs), max(rs) - min(rs), '、'.join(dips) or '无'))
