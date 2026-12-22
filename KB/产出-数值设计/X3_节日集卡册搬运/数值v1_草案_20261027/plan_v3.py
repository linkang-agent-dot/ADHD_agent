# 投放 v3（用户 10-28）：商店/签到/玩法只投蓝紫（过量）；橙=纯钻石消耗；红=纯付费
import random, statistics
exec(open('pit_depth.py', encoding='utf-8').read().split('ORDER =')[0])
DAYS = 21
FREE_DAILY = {'蓝': 6, '紫': 2}        # 签到/任务/航海商店/福箱商店合计，21 天 = 蓝126 紫42
GEM_ORANGE = 1200; ORANGE_LIMIT = 1    # 钻石商店橙每天限 1
BP = {'红': 2}                          # 通行证 $19.99 整期
DAILY_PACK = {'蓝': 15, '紫': 6, '橙': 1}  # 每日礼包一键全买/天
SPRINT = {'红': 2}                      # 冲刺 $9.99（D15 后）
def sim(buy_orange, bp, daily, sprint):
    got = {s: set() for s in N}; gem = 0; dd = None
    def open_(c, n=1):
        for _ in range(n):
            for slot in CHEST[c]:
                s = slot_star(slot); got[s].add(random.randrange(N[s]))
    if bp: [open_(c, n) for c, n in BP.items()]
    for d in range(1, DAYS + 1):
        for c, n in FREE_DAILY.items(): open_(c, n)
        if daily: [open_(c, n) for c, n in DAILY_PACK.items()]
        if sprint and d == 15: [open_(c, n) for c, n in SPRINT.items()]
        if buy_orange and len(got[5]) < N[5]:
            open_('橙', ORANGE_LIMIT); gem += GEM_ORANGE * ORANGE_LIMIT
        if dd is None and all(len(got[s]) == N[s] for s in N): dd = d
    return {s: len(got[s]) / N[s] for s in N}, gem, dd
CASES = [('免费，不花钻', 0, 0, 0, 0), ('免费，每天买1橙', 1, 0, 0, 0), ('通行证+买橙', 1, 1, 0, 0),
         ('通行证+买橙+冲刺', 1, 1, 0, 1), ('通行证+每日一键+买橙', 1, 1, 1, 0)]
for name, *a in CASES:
    rs = [sim(*a) for _ in range(3000)]
    cov = {s: statistics.mean(r[0][s] for r in rs) for s in N}; full = sum(r[2] is not None for r in rs) / len(rs)
    days = [r[2] for r in rs if r[2]]
    print(f'{name:16s} ' + ' '.join(f'{s}★{cov[s]:.0%}' for s in N) + f' | 全收集 {full:.0%}' +
          (f' 中位D{statistics.median(days):.0f}' if days else '') + f' | 花钻中位 {statistics.median(r[1] for r in rs):.0f}')
