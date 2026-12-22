# -*- coding: utf-8 -*-
"""坑深分析：改造后通关变便宜了多少，要补回来该怎么调"""
import json, io

SH = 0.20                      # 能量铲 $0.20/个
GPU = 1000.0                   # 1 USD = 1000 钻
levels = json.load(io.open('levelroi.json', encoding='utf-8'))
LV = {r['lv']: r for r in levels}
NEED = sum(r['exp'] for r in levels)          # 15,396

CHAIN_USD = 188.93
CHAIN_ALL = 1058 + 268                        # 付费档 + 免费档
ACH_USD, ACH_N = 1036.85, 7350
RECH_TOTAL = 3000                             # 累充满额返利
DAILY = 5

o = io.open('depth.txt', 'w', encoding='utf-8')
P = lambda *a: o.write(' '.join(str(x) for x in a) + '\n')

# ---------- 1. 坑深对比 ----------
BEFORE, AFTER = 2369.34, 1802.55
P('=== 1. 通关坑深 ===')
P('  改造前 $%.2f → 改造后 $%.2f，降 $%.2f（-%.1f%%）' % (BEFORE, AFTER, BEFORE - AFTER, (BEFORE - AFTER) / BEFORE * 100))
P('  三块让利的贡献：')
P('    连锁免费档  268 铲/轮 × 4 轮 = 1,072 铲 = $214（按 $0.20 裸价）')
P('    累充返利    2,250 铲（触发到 $1500 档）= $450')
P('    每日豪礼    5 铲 × 4 天 = 20 铲 = $4')
P('    合计让利约 3,342 铲 ≈ $668（部分被"少买链"抵消，净降 $567）')

# ---------- 2. 要把坑填回 $2,369 该怎么调 ----------
P('')
P('=== 2. 要把坑填回改造前的 $2,369，三条路 ===')
eff_after = (NEED - 600) / AFTER               # 改造后每美元能买到多少铲（含所有返利）
P('  改造后综合效率 = %.2f 铲/$（改造前 %.2f）' % (eff_after, (NEED - 600) / BEFORE))
need_new = eff_after * BEFORE + 600
mult = need_new / NEED
P('')
P('  【路线A】整体拉高单格消耗 ×%.2f' % mult)
P('    总需求 %s → %s 铲' % ('{:,}'.format(int(NEED)), '{:,}'.format(int(need_new))))
P('    缺点：前 10 关也跟着贵，新手体感更差（现在累计 ROI 已经只有 0.36~0.66x）')
P('')
# 路线B：只调后段
for lo in (51, 61, 71):
    front = sum(r['exp'] for r in levels if r['lv'] < lo)
    back = sum(r['exp'] for r in levels if r['lv'] >= lo)
    k = (need_new - front) / back
    P('  【路线B-%d】只拉 L%d-100，前段不动 → 后段 ×%.2f' % (lo, lo, k))
P('    优点：保住前期体验；缺点：后段本来就是 ROI 高段(L86-100=2.27x)，拉消耗会把它压下来')
P('')
add_lv = (need_new - NEED) / (LV[100]['exp'])
P('  【路线C】加关卡：按第 100 关的量级(%d 铲/关)，需补 %.1f 关 → 100 关扩到 %d 关'
  % (LV[100]['exp'], add_lv, int(100 + add_lv)))
P('    优点：坑深靠内容撑，不动既有曲线；缺点：要配关卡+宝物+奖励，且 9999 循环关入口还没做')

# ---------- 3. 改造后 $100 横比 ----------
P('')
P('=== 3. 改造后「花 $100 拿到多少养成价值」（三活动横比复核）===')
# $99.99 走链顶档：600 铲 + 钻石50000 + VIP500 + 累充($100档累计150铲) + 每日豪礼5
sh_100 = 600 + 150 + 5
cum = 0.0; lv = 1; got = 0
for r in levels:
    if got + r['exp'] > sh_100: break
    got += r['exp']; cum += r['gem']; lv = r['lv']
total_gem = cum + 50000
P('  挖孔 $99.99：铲 600(礼包) + 150(累充$100档累计) + 5(每日豪礼) = %d 铲' % sh_100)
P('    → 推进到第 %d 关，关卡奖励 %s 钻 + 礼包直给钻石 50,000 = %s 钻'
  % (lv, '{:,}'.format(int(cum)), '{:,}'.format(int(total_gem))))
P('    → %.2fx（改造前 1.52x）' % (total_gem / 99990))
P('  对照：周年福箱 2.38x / 弹弹乐 1.22x')
o.close()
print(io.open('depth.txt', encoding='utf-8').read())
