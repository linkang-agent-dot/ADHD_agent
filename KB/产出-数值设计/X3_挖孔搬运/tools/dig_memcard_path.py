# -*- coding: utf-8 -*-
"""纪念卡「付费路径要花多少钱才能集满/升到 N 级」核算器

问题形态：一张纪念卡按「关卡通关 + 成就礼包购买」两路投放，问付费玩家花 $X 能拿几张、到几级，
以及集满（满级）要花多少。卡的升级需求读 MemorialCardLevel（Num 列是**增量**，累计才是总需求）。

用法：
  python dig_memcard_path.py                          # 默认卡 180092，读 tiamat worktree 的投放
  python dig_memcard_path.py --card 180092 --repo C:/X3/gdcfg-tiamat --budget 400
  python dig_memcard_path.py --target 62              # 反查「集满要多少刀」
  python dig_memcard_path.py --replan                 # 方向2 通用试算（∝价格自动分配）
  python dig_memcard_path.py --pacing                 # 09-21 用户拍板版分配的解锁节奏 + 满级花费

口径：付费路径 = dig_budget_1000 的贪心模拟（BP+成就+连锁+累充），卡不计钻值（外显无锚）。
☠ 卡片投放可能在**另一条未合入的分支**上（本案就是 feature/digkeys-tiamat-memcard），
  所以投放数据用 --repo 指到那个 worktree 读，而铲子经济仍用 snap/（= 当前基线）。
"""
import io
import os
import csv
import sys

sys.stdout.reconfigure(encoding='utf-8')
_ARGV = list(sys.argv)
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D


def arg(flag, default=None):
    return _ARGV[_ARGV.index(flag) + 1] if flag in _ARGV else default


CARD = arg('--card', '180092')
REPO = arg('--repo', r'C:\X3\gdcfg-tiamat')
BUDGET = float(arg('--budget', '400'))
TARGET = arg('--target')


def T(path):
    rows = list(csv.reader(io.open(path, encoding='utf-8'), delimiter='\t'))
    hi = [i for i, r in enumerate(rows[:8])
          if 'ID' in r or 'RewardID' in r or 'Id' in r][0]
    return rows, {n: j for j, n in enumerate(rows[hi]) if n}, hi


# ── 卡片投放：哪个 RewardID 给几张 ──────────────────────────────────────
rw, hr, hi = T(os.path.join(REPO, 'tsv', 'Reward__Reward.tsv'))
PER_REWARD = {}
for r in rw[hi + 1:]:
    if len(r) > hr['ItemID'] and r[hr['ItemID']].strip() == CARD:
        PER_REWARD[r[hr['RewardID']].strip()] = PER_REWARD.get(r[hr['RewardID']].strip(), 0) + float(r[hr['MinNum']])

# 关卡侧：Level → 张数
lv = D.load('ActvDigKeys__ActvDigKeysLevel.tsv')
hl, sl = D.hdr(lv, 'Level')
BY_LEVEL = {}
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    L = int(r[hl['Level']] or 0)
    rid = r[hl['RewardID']].strip()
    if 1 <= L <= 100 and rid in PER_REWARD:
        BY_LEVEL[L] = PER_REWARD[rid]

# 成就礼包侧：PackID → 张数（Pack.Content 指向的 RewardID）
pk = D.load('Pack__Pack.tsv')
hp, sp = D.hdr(pk, 'ID')
BY_PACK = {}
for r in pk[sp:]:
    if not r or not r[0].strip():
        continue
    c = r[hp['Content']].strip()
    if c in PER_REWARD:
        BY_PACK[r[0].strip()] = PER_REWARD[c]

# ── 卡片升级需求（Num 是增量，累计才是总需求）──────────────────────────
mc, hm, hmi = T(os.path.join(REPO, 'tsv', 'MemorialCard__MemorialCard.tsv'))
grp = cname = None
_cid = str(int(CARD) - 180000)          # 道具 180092 ↔ MemorialCard 92
for r in mc[hmi + 1:]:
    if r and r[0].strip() == _cid:
        grp = r[hm['PropertyGroup']].strip()
        cname = r[hm['Name']].strip()
        break
assert grp, '在 %s 的 MemorialCard 表里找不到卡 %s' % (REPO, _cid)
ml, hml, hmli = T(os.path.join(REPO, 'tsv', 'MemorialCard__MemorialCardLevel.tsv'))
tiers, cum = [], 0
for r in ml[hmli + 1:]:
    if r and len(r) > hml['Group'] and r[hml['Group']].strip() == grp:
        cum += int(r[hml['Num']])
        tiers.append((int(r[hml['Level']]), int(r[hml['Num']]), cum))

TOTAL = sum(BY_LEVEL.values()) + sum(BY_PACK.values())
print('=' * 92)
print('纪念卡 %s「%s」（组 %s）付费路径核算   投放源=%s' % (CARD, cname, grp, REPO))
print('=' * 92)
print('投放总量 %g 张 ＝ 关卡 %g 张（%d 关）+ 成就礼包 %g 张（%d 档）'
      % (TOTAL, sum(BY_LEVEL.values()), len(BY_LEVEL), sum(BY_PACK.values()), len(BY_PACK)))
print('  关卡：' + '、'.join('L%d×%g' % (L, n) for L, n in sorted(BY_LEVEL.items())))
print('  成就：' + '、'.join('%s×%g' % (p, n) for p, n in sorted(BY_PACK.items())))
print('升级需求（增量/累计）：' + '、'.join('L%d +%d=%d' % t for t in tiers))
print('  ⇒ 满级（L%d）需 %d 张；投放总量 %g 张 ⇒ %s'
      % (tiers[-1][0], tiers[-1][2], TOTAL,
         '刚好满级，一张不多' if TOTAL == tiers[-1][2] else '差 %g 张' % (tiers[-1][2] - TOTAL)))
print()


def cards_at(budget):
    r = D.run(budget, verbose=False)
    lvcards = sum(n for L, n in BY_LEVEL.items() if L <= r['lvl'])
    pkcards = sum(n for p, n in BY_PACK.items() if p in r['bought'])
    return r, lvcards, pkcards


def level_of(n):
    lv_ = 0
    for L, _, c in tiers:
        if n >= c:
            lv_ = L
    return lv_


r, a, b = cards_at(BUDGET)
print('【$%.0f 能拿到什么】实付 $%.2f，推进到第 %d 关，买到成就档 %d 个'
      % (BUDGET, r['spent'], r['lvl'], len([p for p in BY_PACK if p in r['bought']])))
print('  关卡侧 %g 张（已过 %s）' % (a, '、'.join('L%d' % L for L in sorted(BY_LEVEL) if L <= r['lvl']) or '无'))
print('  成就侧 %g 张（%s）' % (b, '、'.join(sorted(p for p in BY_PACK if p in r['bought'])) or '无'))
print('  合计 %g 张 ⇒ 卡等级 **%d 级**（满级 %d 级需 %d 张）'
      % (a + b, level_of(a + b), tiers[-1][0], tiers[-1][2]))
print()
print('【各等级要花多少刀】（二分，步进 $10）')
want = [c for _, _, c in tiers] if not TARGET else [int(TARGET)]
lo_cache = {}
for need in want:
    found = None
    for usd in range(10, 3001, 10):
        rr, x, y = cards_at(float(usd))
        if x + y >= need:
            found = (usd, rr, x, y)
            break
    if found:
        usd, rr, x, y = found
        print('  %2d 张（L%s）→ 约 **$%d**（到第 %d 关，关卡 %g + 成就 %g）'
              % (need, level_of(need), usd, rr['lvl'], x, y))
    else:
        print('  %2d 张 → $3000 内拿不到（当前投放结构下不可达）' % need)


# ── 方向2 试算（2026-09-21 用户方向）：把卡压到「$200 内买得完」的低价成就档 ──────
# 规则：①成就侧全部卡进「门槛≤25关」那 6 档（合计 $186.94），按价格权重分配使 $/张 拉平
#      ②其余 9 档不放卡、铲子 +10% 作补偿
#      ③关卡侧 25 张前移到每 5 关一档、铺到 L55（否则 $400 只到 ~L58，后面的卡够不着）
# 评估用「集卡玩家买法」：先买齐带卡档，余钱按有效价换铲——**不能用默认的铲/$贪心**，
# ☠ 那个贪心为了铲子会跳过 208516（7.0 铲/$ 不如 208518 的 7.5），于是永远买不到卡。
if '--replan' in _ARGV:
    CARD_TIERS = ['208511', '208512', '208513', '208514', '208515', '208516']
    THRESH = {'208516': 1, '208511': 5, '208512': 10, '208513': 15, '208514': 20, '208515': 25,
              '208517': 30, '208518': 35, '208519': 40, '208520': 45, '208521': 50,
              '208522': 60, '208523': 70, '208524': 80, '208525': 85}
    NOCARD = [p for p in THRESH if p not in CARD_TIERS]
    ACH_CARDS = int(sum(BY_PACK.values()))
    w = {p: D.PACK[p]['usd'] for p in CARD_TIERS}
    sw = sum(w.values())
    raw = {p: ACH_CARDS * w[p] / sw for p in CARD_TIERS}
    alloc = {p: max(1, int(round(v))) for p, v in raw.items()}
    d = ACH_CARDS - sum(alloc.values())
    order = sorted(CARD_TIERS, key=lambda x: -(raw[x] - alloc[x]) if d > 0 else (raw[x] - alloc[x]))
    i = 0
    while d != 0 and i < 999:
        p = order[i % len(order)]
        if d > 0:
            alloc[p] += 1; d -= 1
        elif alloc[p] > 1:
            alloc[p] -= 1; d += 1
        i += 1
    usd6 = sum(D.PACK[p]['usd'] for p in CARD_TIERS)
    sh6 = sum(D.PACK[p]['sh'] for p in CARD_TIERS)
    print()
    print('=' * 92)
    print('【方向2 试算】成就侧 %d 张 → 门槛≤25关 的 6 档（$%.2f，自带 %g 铲）' % (ACH_CARDS, usd6, sh6))
    print('=' * 92)
    for p in sorted(CARD_TIERS, key=lambda x: D.PACK[x]['usd']):
        print('  %s 门槛%2d关 $%-7.2f  卡 %g → %2d 张（$%.2f/张）'
              % (p, THRESH[p], D.PACK[p]['usd'], BY_PACK.get(p, 0), alloc[p], D.PACK[p]['usd'] / alloc[p]))
    add = sum(round(D.PACK[p]['sh'] * 0.1) for p in NOCARD)
    print('非放卡 9 档 铲子 +10%% → 额外 +%g 铲（$%.0f 价值 @锚 $0.20）' % (add, add * 0.20))
    for p in NOCARD:
        D.PACK[p]['sh'] = round(D.PACK[p]['sh'] * 1.1)
    EFF = D.run(1000.0, verbose=False)
    eff = EFF['spent'] / EFF['paid']
    cum = {}
    c = 0
    for L in range(1, 101):
        c += D.NEED[L]; cum[L] = c
    print()
    print('关卡侧前移建议：每 5 关一档铺到 L55 = L5×1 L10×1 L15×2 L20×2 L25×2 L30×2 L35×3 L40×3 L45×3 L50×3 L55×3 = 25 张')
    gap = cum[55] - (sh6 + D.FREE_SHOVEL)
    print('  通关 55 关需 %d 铲；6 档自带 %g + 免费 %g = %g ⇒ 差 %d 铲 ≈ $%.0f（@有效价 $%.4f）'
          % (cum[55], sh6, D.FREE_SHOVEL, sh6 + D.FREE_SHOVEL, gap, gap * eff, eff))
    print('  ⇒ **满级 62 张总花费 ≈ $%.0f**（目标 $400 以内，余量 $%.0f）' % (gap * eff + usd6, 400 - (gap * eff + usd6)))


# ── 09-21 用户拍板的分配（PLAN2）：改口径了就改这里，别再另算一版 ──────────────
#   成就侧 39 张：208516(门槛1关,$99.99)=15、208514(20关,$19.99)=3、208515(25关,$49.99)=6、
#                208518(35关,$99.99)=15   ←「两个 $99.99 档同步 15 张」是用户定的
#   1.99/4.99/9.99 三档**不给卡**；其余 11 档不给卡、铲子 +10%
#   关卡侧 23 张（= 62 − 39，用户「关卡的抠 2 张出来」）：甲 铺到 L50 / 乙 铺到 L55
PLAN2_ACH = {'208516': (1, 15), '208514': (20, 3), '208515': (25, 6), '208518': (35, 15)}
PLAN2_LEVEL = {
    '甲 铺到L50': (list(range(5, 51, 5)), [1, 1, 2, 2, 2, 2, 3, 3, 3, 4]),
    '乙 铺到L55': (list(range(5, 56, 5)), [1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 3]),
}

if '--pacing' in _ARGV:
    NOCARD = [p for p in D.PACK if p.startswith('2085') and p not in PLAN2_ACH
              and p in {'208511', '208512', '208513', '208517', '208519', '208520',
                        '208521', '208522', '208523', '208524', '208525'}]
    ach_total = sum(n for _, n in PLAN2_ACH.values())
    ach_usd = sum(D.PACK[p]['usd'] for p in PLAN2_ACH)
    ach_sh = sum(D.PACK[p]['sh'] for p in PLAN2_ACH)
    print()
    print('=' * 92)
    print('【PLAN2 拍板版】成就侧 %d 张 / $%.2f / 自带 %g 铲；关卡侧 %d 张'
          % (ach_total, ach_usd, ach_sh, 62 - ach_total))
    print('=' * 92)
    for p, (th, n) in sorted(PLAN2_ACH.items(), key=lambda x: x[1][0]):
        print('  %s 门槛%2d关 $%-7.2f 铲%-5g 卡 %2d 张（$%.2f/张）'
              % (p, th, D.PACK[p]['usd'], D.PACK[p]['sh'], n, D.PACK[p]['usd'] / n))
    addsh = sum(round(D.PACK[p]['sh'] * 0.1) for p in NOCARD)
    print('  非放卡 %d 档 +10%% 铲 → 额外 +%g 铲（@锚 $0.20 ≈ $%.0f）' % (len(NOCARD), addsh, addsh * 0.2))
    for p in NOCARD:
        D.PACK[p]['sh'] = round(D.PACK[p]['sh'] * 1.1)
    rr = D.run(1000.0, verbose=False)
    eff = rr['spent'] / rr['paid']
    cum = 0
    needc = {}
    for L in range(1, 101):
        cum += D.NEED[L]; needc[L] = cum

    def lv_of(n):
        o = 0
        for L, c in TIERS_CUM:
            if n >= c:
                o = L
        return o

    TIERS_CUM = [(1, 1), (2, 4), (3, 10), (4, 22), (5, 42), (6, 62)]
    for tag, (pts, alloc) in PLAN2_LEVEL.items():
        print()
        print('  【%s】%s' % (tag, '、'.join('L%d×%d' % (a, b) for a, b in zip(pts, alloc))))
        c = 0
        for a, b in zip(pts, alloc):
            c += b
            ach = sum(n for _, (th, n) in PLAN2_ACH.items() if th <= a)
            print('     到 L%-3d 成就%2d + 关卡%2d = %2d 张 → %d 级' % (a, ach, c, ach + c, lv_of(ach + c)))
        gap = max(0, needc[pts[-1]] - (ach_sh + D.FREE_SHOVEL))
        print('     通关 L%d 需 %d 铲，自带 %g + 免费 %g ⇒ 补 %d 铲 ≈ $%.0f ⇒ **满级 ≈ $%.0f**'
              % (pts[-1], needc[pts[-1]], ach_sh, D.FREE_SHOVEL, gap, gap * eff, ach_usd + gap * eff))
