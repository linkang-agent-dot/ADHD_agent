# 节日集卡册 整体数值框架 v4 模拟（用户 10-28 定稿口径；21 天 = 宿主 106911 11-06~11-26）
import random, statistics, json
N = {3: 32, 4: 13, 5: 6, 6: 3}
VAL = {3: 0.08, 4: 0.5, 5: 2.0, 6: 8.0}
POOL = {'紫': {3: .8, 4: .2}, '橙': {3: .7, 4: .22, 5: .08}, '红': {3: .6, 4: .25, 5: .10, 6: .05}}
CHEST = {'蓝': [('fix', 3)], '紫': [('pool', '紫'), ('fix', 4)], '橙': [('pool', '橙'), ('pool', '橙'), ('fix', 5)], '红': [('pool', '红'), ('pool', '红'), ('fix', 6)]}
RECYCLE = {3: 1, 4: 5, 5: 20, 6: 50}
DAYS = 21
# ── 免费活跃投放（每天，人人能拿）
def free_schedule(d):
    s = {'蓝': 2, '紫': 1}                                   # 节日每日任务 / 签到
    if d <= 7: s['蓝'] += 30 / 7; s['紫'] += 10 / 7          # 福箱商店（勋章，第一周）：蓝 30 / 紫 10 均摊
    if d in (1, 6, 11, 16): s['蓝'] += 8; s['紫'] += 3       # 航海商店 4 期，每期开头换满：蓝 8 / 紫 3
    return s
CH_SELF = 4                                                  # 第 1~4 章集齐各 1 个自选
DIAMOND = {'普通': {'蓝': 80, '紫': 400, '橙': 2000}, '通行证': {'蓝': 40, '紫': 200, '橙': 1000}}
LIMIT = {'蓝': 2, '紫': 2, '橙': 1}
DAILY_PACK = {'蓝': 31, '紫': 12, '橙': 3}                   # 一键全买 = $0.99(蓝6紫1)+$2.99(蓝10紫4橙1)+$4.99(蓝15紫7橙2)
def slot(sl):
    k, x = sl
    if k == 'fix': return x
    r = random.random(); a = 0
    for s, p in POOL[x].items():
        a += p
        if r < a: return s
    return s
def run(kind):
    got = {s: set() for s in N}; dup = 0; stars = 0; gem = 0; usd = 0; self_left = 0; ch_done = [False] * 6
    red_star_used = 0; red_bp_used = 0; bp_red_given = False; curve = []; earned = [0]; buy = {'红': 0, '橙': 0, '紫': 0, '自选': 0}
    bp = kind in ('通行证', '通行证+每日一键'); spend_gem = kind != '免费活跃'
    if bp: usd += 19.99
    def take(s, cid):
        nonlocal stars
        if cid in got[s]: stars += RECYCLE[s]; earned[0] += RECYCLE[s]
        else: got[s].add(cid)
    def open_(c, n=1):
        for _ in range(int(n)):
            for sl in CHEST[c]:
                s = slot(sl); take(s, random.randrange(N[s]))
    def missing(s): return N[s] - len(got[s])
    for d in range(1, DAYS + 1):
        frac = {}
        for c, n in free_schedule(d).items():
            whole = int(n); frac[c] = n - whole; open_(c, whole)
            if random.random() < frac[c]: open_(c)
        if kind == '通行证+每日一键' and sum(len(got[x]) for x in N) < 54: open_('蓝', DAILY_PACK['蓝']); open_('紫', DAILY_PACK['紫']); open_('橙', DAILY_PACK['橙']); usd += 4.99
        if spend_gem:
            price = DIAMOND['通行证' if bp else '普通']
            for c, s in (('橙', 5), ('紫', 4), ('蓝', 3)):
                if missing(s) > 0:
                    for _ in range(LIMIT[c]): open_(c); gem += price[c]
            if bp and missing(6) > 0 and red_bp_used < 3: open_('红'); gem += 5000; red_bp_used += 1
        if bp and not bp_red_given and len(got[6]) >= 1: open_('红'); bp_red_given = True   # 黑金手册：集到黑金王冠给红（近似为首张 6★）
        # 鉴赏星兑换：红(200,整期2) → 橙(120,日1) → 紫(30,日3) → 自选(300,日1)
        if missing(6) > 0 and red_star_used < 2 and stars >= 200: stars -= 200; red_star_used += 1; buy['红'] += 1; open_('红')
        if missing(5) > 0 and stars >= 120: stars -= 120; buy['橙'] += 1; open_('橙')
        for _ in range(3):
            if missing(4) > 0 and stars >= 30: stars -= 30; buy['紫'] += 1; open_('紫')
        if stars >= 300 and any(missing(s) > 0 for s in (6, 5)): stars -= 300; buy['自选'] += 1; self_left += 1
        # 章节集齐给自选（1~4 章近似：3★/4★ 收集到 9 成以上视为前 4 章陆续集齐）
        for i in range(4):
            if not ch_done[i] and len(got[3]) >= 32 * (0.8 + 0.05 * i) and len(got[4]) >= 13 * (0.5 + 0.15 * i):
                ch_done[i] = True; self_left += 1
        while self_left > 0:
            s = next((s for s in (6, 5, 4, 3) if missing(s) > 0), None)
            if s is None: break
            got[s].add(next(i for i in range(N[s]) if i not in got[s])); self_left -= 1
        curve.append(sum(len(got[s]) for s in N))
    return curve, gem, usd, earned[0], buy
KINDS = ['免费活跃', '免费+花钻', '通行证', '通行证+每日一键']
res = {}
for k in KINDS:
    rs = [run(k) for _ in range(2000)]
    curves = list(zip(*[r[0] for r in rs]))
    res[k] = {'median_by_day': [statistics.median(c) for c in curves],
              'full_rate_by_day': [sum(x == 54 for x in c) / len(c) for c in curves],
              'gem_median': statistics.median(r[1] for r in rs), 'usd': statistics.median(r[2] for r in rs),
              'stars_earned': statistics.mean(r[3] for r in rs), 'star_buy': {c: statistics.mean(r[4][c] for r in rs) for c in ('红','橙','紫','自选')}}
    print('   鉴赏星 整期攒', round(res[k]['stars_earned']), '换到', {c: round(v, 1) for c, v in res[k]['star_buy'].items()})
    print(k, 'D7/D14/D21 中位件数', [res[k]['median_by_day'][i] for i in (6, 13, 20)], '全收集', [f"{res[k]['full_rate_by_day'][i]:.0%}" for i in (6, 13, 20)], '花钻', res[k]['gem_median'], '$', round(res[k]['usd'], 2))
sched = [{c: round(v, 1) for c, v in free_schedule(d).items()} for d in range(1, DAYS + 1)]
json.dump({'res': res, 'free_schedule': sched}, open('sim_v4_result.json', 'w', encoding='utf-8'), ensure_ascii=False)
