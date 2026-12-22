# -*- coding: utf-8 -*-
"""按【单档】粒度重算付费路径：连锁链顺序解锁、可随时停，不必整轮买满。"""
import json, io

levels = json.load(io.open('levelroi.json', encoding='utf-8'))
LV = {r['lv']: r['exp'] for r in levels}
NEED = sum(LV.values())

# 连锁链 859 的 15 档（顺序解锁；免费档不花钱）
CHAIN = [(0, 2), (0.99, 8), (0, 2), (2.99, 20), (0, 5), (4.99, 30), (0, 8), (9.99, 50),
         (0, 13), (19.99, 100), (0, 25), (49.99, 250), (0, 63), (99.99, 600), (0, 150)]
DAILY = 5                       # 每日豪礼：当天买过 ≥$4.99 的包即得
ACHIEVE = [(1,99.99,700),(5,1.99,20),(10,4.99,40),(15,9.99,80),(20,19.99,160),(25,49.99,300),
           (30,49.99,350),(35,99.99,750),(40,99.99,750),(45,99.99,700),(50,99.99,700),
           (60,99.99,700),(70,99.99,700),(80,99.99,700),(85,99.99,700)]
RECHARGE = [(50,10),(150,15),(500,50),(1000,75),(2000,150),(5000,450),(10000,750),(15000,750),(20000,750)]
ANCHOR = [(4.99,30),(4.99,20)]
BP = (29.98, 699)               # 通行证双轨（至尊轨已拉到 650 铲）

def run(day_cap, buy_bp=True, label=''):
    spent = 0.0; sh = 600; lv = 1; day = 0
    ach = set(); rech = set(); chain_steps = 0
    for u, n in ANCHOR: spent += u; sh += n
    if buy_bp: spent += BP[0]; sh += BP[1]

    def settle_recharge():
        pts = spent * 10
        got = 0
        for t, n in RECHARGE:
            if pts >= t and t not in rech:
                rech.add(t); got += n
        return got

    while lv <= 100 and day <= day_cap:
        # 能推就推
        pushed = False
        while lv <= 100 and sh >= LV.get(lv, 0):
            sh -= LV[lv]; lv += 1; pushed = True
            for g, u, n in ACHIEVE:
                if g <= lv - 1 and g not in ach:
                    ach.add(g); spent += u; sh += n
                    sh += settle_recharge()
        if lv > 100: break
        if pushed: continue
        # 推不动 → 今天从链的下一档继续买（跨天则重置到第 1 档）
        if chain_steps >= len(CHAIN):
            day += 1; chain_steps = 0
            continue
        usd, n = CHAIN[chain_steps]; chain_steps += 1
        spent += usd; sh += n
        if usd >= 4.99:
            sh += DAILY                      # 当日豪礼（同一天只给一次，近似处理）
        if usd > 0:
            sh += settle_recharge()
    return spent, day + 1, lv - 1, len(rech), sh

o = io.open('paypath2.txt', 'w', encoding='utf-8')
P = lambda *a: o.write(' '.join(str(x) for x in a) + '\n')
P('主线 100 关期望需求 %s 铲；免费侧 600 铲' % '{:,}'.format(int(NEED)))
P('连锁链按【单档】买，顺序解锁、可随时停（不再假设整轮买满）')
P('')
P('%-10s %-12s %-9s %-9s %-9s %s' % ('活动天数上限', '通关花费', '实际用天', '到达关卡', '累充档', '结余铲'))
for cap in (7, 14, 21, 30, 60, 400):
    s, d, lv, r, left = run(cap)
    P('%-10s $%-11.2f %-9d %-9d %-9s %d' % (cap, s, min(d, cap), lv, '%d/9' % r, left))
P('')
P('=== 与「整轮买满」旧模型对照（都买通行证）===')
P('  旧模型（每次整轮 $188.93）  通关 $1,832.53')
s, d, lv, r, left = run(400)
P('  新模型（单档粒度，不限天）  通关 $%.2f  到第 %d 关  用 %d 天' % (s, lv, d))
P('  差额 $%.2f' % (1832.53 - s))
o.close()
print(io.open('paypath2.txt', encoding='utf-8').read())
