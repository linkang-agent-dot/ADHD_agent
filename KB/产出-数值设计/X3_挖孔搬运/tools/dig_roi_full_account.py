# -*- coding: utf-8 -*-
"""全部改造落地后，打通 100 关的完整 ROI（关卡奖励 + 礼包直给钻石 ÷ 实际付费）"""
import json, io

GPU = 1000.0          # 1 USD = 1000 钻（本表口径）
GEM_PER_USD_PACK = 500  # A方案：礼包补的钻石 = 售价 × 500
VIP_PER_USD = 5

levels = json.load(io.open('levelroi.json', encoding='utf-8'))
LV_COST = {r['lv']: r['exp'] for r in levels}
LV_GEM = {r['lv']: r['gem'] for r in levels}

CHAIN_PAID_USD = 0.99 + 2.99 + 4.99 + 9.99 + 19.99 + 49.99 + 99.99   # 188.93
CHAIN_PAID_N = 8 + 20 + 30 + 50 + 100 + 250 + 600                     # 1058
CHAIN_FREE_N = 2 + 2 + 5 + 8 + 13 + 25 + 63 + 150                     # 268
DAILY = 5
ACHIEVE = [(1, 99.99, 700), (5, 1.99, 20), (10, 4.99, 40), (15, 9.99, 80), (20, 19.99, 160),
           (25, 49.99, 300), (30, 49.99, 350), (35, 99.99, 750), (40, 99.99, 750),
           (45, 99.99, 700), (50, 99.99, 700), (60, 99.99, 700), (70, 99.99, 700),
           (80, 99.99, 700), (85, 99.99, 700)]
RECHARGE = [(50, 10), (150, 15), (500, 50), (1000, 75), (2000, 150),
            (5000, 450), (10000, 750), (15000, 750), (20000, 750)]
ANCHOR = [(4.99, 30), (4.99, 20)]

spent = 0.0; shovels = 600; lv = 1; day = 0
bought_ach = set(); got_rech = set()
pack_usd = 0.0        # 产生"礼包直给钻石"的付费额（= 所有礼包购买额）
for usd, n in ANCHOR:
    spent += usd; pack_usd += usd; shovels += n
lv_gem_total = 0.0
while lv <= 100:
    need = LV_COST.get(lv, 0)
    if shovels >= need:
        shovels -= need
        lv_gem_total += LV_GEM.get(lv, 0)
        lv += 1
        for gate, usd, n in ACHIEVE:
            if gate <= lv - 1 and gate not in bought_ach:
                bought_ach.add(gate); spent += usd; pack_usd += usd; shovels += n
        continue
    day += 1
    spent += CHAIN_PAID_USD; pack_usd += CHAIN_PAID_USD
    shovels += CHAIN_PAID_N + CHAIN_FREE_N + DAILY
    pts = spent * 10
    for th, n in RECHARGE:
        if pts >= th and th not in got_rech:
            got_rech.add(th); shovels += n
    if day > 400: break

pack_gem = pack_usd * GEM_PER_USD_PACK
pack_vip = pack_usd * VIP_PER_USD
total_gem = lv_gem_total + pack_gem

o = io.open('roinow.txt', 'w', encoding='utf-8')
P = lambda *a: o.write(' '.join(str(x) for x in a) + '\n')
P('=== 全部改造落地后：打通 100 关的完整账 ===')
P('口径：1 USD = 1000 钻；礼包直给钻石 = 售价 × 500（A方案比例）；VIP 点无钻锚不计入')
P('')
P('【付出】')
P('  实际付费                    $%.2f' % spent)
P('  其中：礼包购买额            $%.2f（连锁链 %d 轮 + 成就 %d 档 + 锚点 2 个）' % (pack_usd, day, len(bought_ach)))
P('')
P('【拿到】')
P('  ① 关卡通关奖励              %s 钻 = $%.2f' % ('{:,}'.format(int(lv_gem_total)), lv_gem_total / GPU))
P('  ② 礼包直给钻石（A方案）     %s 钻 = $%.2f' % ('{:,}'.format(int(pack_gem)), pack_gem / GPU))
P('  ③ VIP 点数                  %s 点（无钻锚，单列不计）' % '{:,}'.format(int(pack_vip)))
P('  合计可估价值                %s 钻 = $%.2f' % ('{:,}'.format(int(total_gem)), total_gem / GPU))
P('')
P('【ROI】')
P('  完整口径 = (①+②) / 实际付费 = %.2f 钻/钻 → **%.2fx**' % (total_gem / (spent * GPU), total_gem / (spent * GPU)))
P('  只算关卡奖励 = ① / 实际付费 = %.2fx' % (lv_gem_total / (spent * GPU)))
P('')
P('【对照】')
P('  改造前（无累充/豪礼/免费档，礼包也没补钻石）：')
P('    付费 $2,369.34，只有关卡奖励 %s 钻 ⇒ %.2fx' % ('{:,}'.format(int(lv_gem_total)), lv_gem_total / (2369.34 * GPU)))
P('  三活动横比（$99.99 单档口径）：周年福箱 2.38x / 挖孔 1.69x / 弹弹乐 1.22x')
P('')
P('  ⚠️ 注意两个口径别混：')
P('    「$99.99 单档 1.69x」= 只买一个顶档包能拿到什么（横比用，和另两个活动同口径）')
P('    「全程通关 %.2fx」   = 打通 100 关的全过程总账（含成就礼包/连锁链/累充等全部渠道）' % (total_gem / (spent * GPU)))
o.close()
print(io.open('roinow.txt', encoding='utf-8').read())
