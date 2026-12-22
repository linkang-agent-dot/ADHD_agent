# -*- coding: utf-8 -*-
"""X3 节日集卡册（11 月感恩+黑金黑五）数值 v1 草案 · 蒙特卡洛模拟
用法：python sim_v1.py            -> 跑全部人群，写 sim_v1b_6star_result.json
      python sim_v1.py --days 21  -> 21 天窗口（日限购不变，补缺价按 SCALE_21 缩放，见文档「21 天怎么缩」）
模型（和大收藏家 sim.py 同一口径，已用线上 2.4 万人校准过「开 N 包→集到几张」）：
  - 每包 1 件藏品：先按卡包星级概率定星，再在该星级卡池里均匀抽（服务端 RandCardByQuality 全服洗牌袋，对单人≈均匀）。
  - 重复藏品自动回收成星星（230007，实际是手动回收，大收藏家 84% 回收币被花掉，按「会回收」算）。
  - 自选藏品（CustomCard，ChoiceGroupId=节日册，可选册内任意一件）拿到就用在「最难随机撞到」的缺件上（星级高优先、同星取靠后章）。
  - 一天内的顺序：买当天额度 → 开包 → 发新藏品奖励（普通奖星星 / 黑金奖卡包，黑金奖卡包当天也开）→ 集齐章节发奖 → 回收 → 星星换自选 → 用自选，循环到当天没有新包。
参数全部集中在下面 PARAMS 区，改完直接重跑。
"""
import json, io, os, random, sys, statistics, collections

# ======================= PARAMS =======================
DAYS = 14                      # 节日窗口 11-13~11-26
SEED = 20261027
TRIALS = 3000

# 6 章 × 9 件，每章 (3★, 4★, 5★, 6★) 件数（10-27 用户改 3★~6★=蓝/紫/橙/红；原 5★ 拆成 5★+6★）
CHAPTERS = [
    ('丰收晚宴', (9, 0, 0, 0)),
    ('秋收集市', (8, 1, 0, 0)),
    ('炉火团聚', (7, 2, 0, 0)),
    ('黑金集市', (6, 3, 0, 0)),
    ('黑金珍藏', (2, 4, 2, 1)),
    ('黑金之夜', (0, 3, 4, 2)),
]
# 卡包星级概率（新建节日卡包道具，IsCount=1；Reward 类型 6，ExtParams2=节日册 ID）
PACKS = {
    'G': {3: .85, 4: .15},           # 感恩卡包（普通）：前 4 章主力
    'B': {4: .50, 5: .35, 6: .15},   # 黑金卡包（高级）：后 2 章主力；6★ 红稀有
}
# 重复藏品回收星星（卡表 Recycle 列）
RECYCLE = {3: 15, 4: 30, 5: 80, 6: 150}
# 普通奖（每件新藏品，FirstGotRewards）里的星星
FIRST_STARS = {3: 15, 4: 25, 5: 50, 6: 80}
# 收藏贸易中心 1601 节日分区：星星换自选藏品
SELECT_STAR_PRICE = 150
SELECT_STAR_LIMIT_PER_DAY = 3  # 每日限购（防老玩家存币一次买爆；不用整期限购——整期限购会惩罚早买的人）
SELECT_OPEN_DAY = 1            # 第几天起上架
# 钻石每日限购（当天 UTC0 刷新，不累积）
DIAMOND_DAILY = [('G', 5, 300), ('B', 1, 1000)]     # (包, 限购数, 单价钻)
# 尾段钻石自选（冲刺期，给漏天的人用钻石追回）
LATE_SELECT_DAYS = (10, 14)
LATE_SELECT_PRICE = 3000
LATE_SELECT_LIMIT_PER_DAY = 2
# 章节集齐普通奖里的自选藏品数（只算影响集卡的部分）
CH_NORMAL_SELECT = [1, 1, 1, 1, 0, 0]
# ---- 黑金鉴赏证 BP $19.99 ----
BP_PER_CARD = {3: ('speed', 1), 4: ('book', 1), 5: ('wine', 1), 6: ('wine', 1)}  # 6★ 另加传奇技能书 ×1（不影响集卡，ROI 计入）  # 每件新藏品的黑金奖（speed=1小时通用加速 / book=传奇技能书 / wine=英雄美酒，都不影响集卡）
BP_CH_SELECT = [1, 1, 1, 1, 0, 0]                         # 黑金集齐奖里的自选数（第 5/6 章给养成自选箱，不影响集卡）
BP_EXCL_DAILY = [('B', 1, 1), ('B', 1, 700)]              # 鉴赏家专享：每天 1 钻 1 个黑金包 + 黑金包 7 折额外 1 个
# ---- 每日礼包（现金） ----
DAILY_GIFT = {
    0.99: [('G', 3)],
    1.99: [('B', 2)],
    2.99: [('B', 3), ('G', 3)],
}
# ---- 冲刺限购 $9.99（D11~D14，整期限购 1） ----
SPRINT_DAYS = (11, 14)
SPRINT = [('S', 4), ('B', 5)]
SPRINT_BP_EXTRA = [('S', 1), ('B', 2)]
# ---- 人群 ----
PERSONAS = {
    '免费·天天买满':      dict(bp=False, miss=0, diamond=True, late_select=True),
    '免费·漏3天':         dict(bp=False, miss=3, diamond=True, late_select=True),
    '免费·漏5天':         dict(bp=False, miss=5, diamond=True, late_select=True),
    '免费·只买感恩包':    dict(bp=False, miss=0, diamond='G', late_select=False),
    '免费·只买感恩包+尾段钻石自选': dict(bp=False, miss=0, diamond='G', late_select=True),
    '免费·天天买满·无尾段钻石自选': dict(bp=False, miss=0, diamond=True, late_select=False),
    '免费·漏3天·无尾段钻石自选':   dict(bp=False, miss=3, diamond=True, late_select=False),
    'BP·D1买·天天买满':   dict(bp=1, miss=0, diamond=True, late_select=True),
    'BP·D1买·漏3天':      dict(bp=1, miss=3, diamond=True, late_select=True),
    'BP·D7买·漏3天':      dict(bp=7, miss=3, diamond=True, late_select=True),
    'BP·漏5天':           dict(bp=1, miss=5, diamond=True, late_select=True),
    '中R(BP+$0.99日礼包+冲刺)': dict(bp=1, miss=0, diamond=True, late_select=True, gift=[0.99], sprint=True),
    '中R·漏3天':          dict(bp=1, miss=3, diamond=True, late_select=True, gift=[0.99], sprint=True),
    '重氪(BP+一键全买+冲刺)': dict(bp=1, miss=0, diamond=True, late_select=True, gift=[0.99, 1.99, 2.99], sprint=True),
    '轻度(只来6天)':      dict(bp=False, miss=8, diamond=True, late_select=True),
    '免费·漏5天+冲刺$9.99': dict(bp=False, miss=5, diamond=True, late_select=True, sprint=True),
    '免费·漏3天·不买尾段钻石自选+冲刺$9.99': dict(bp=False, miss=3, diamond=True, late_select=False, sprint=True),
    '诊断·免费天天买满·完全不用自选': dict(bp=False, miss=0, diamond=True, late_select=False, no_select=True),
    '诊断·BP天天买满·完全不用自选': dict(bp=1, miss=0, diamond=True, late_select=False, no_select=True),
}
# 人群加权估算用的假设（开过卡包的人里各类占比，见文档「全收集率加权」）——全是假设，上线后用真实分布替换
# 活跃度分档参照大收藏家 WAU 持卡人：近 7 天 6~7 天 59% / 3~5 天 20% / 1~2 天 20%（README 1.1）
WEIGHTS = {
    '基准': {'BP·D1买·天天买满': .10, '中R(BP+$0.99日礼包+冲刺)': .05, '免费·天天买满': .30, '免费·只买感恩包+尾段钻石自选': .10,
             'BP·D1买·漏3天': .04, '免费·漏3天': .16, '免费·漏5天': .10, '轻度(只来6天)': .15},
    '轻度少(首包门槛挡掉一半轻度)': {'BP·D1买·天天买满': .11, '中R(BP+$0.99日礼包+冲刺)': .06, '免费·天天买满': .34, '免费·只买感恩包+尾段钻石自选': .10,
             'BP·D1买·漏3天': .05, '免费·漏3天': .18, '免费·漏5天': .09, '轻度(只来6天)': .07},
    '悲观(轻度多、少买黑金包)': {'BP·D1买·天天买满': .08, '中R(BP+$0.99日礼包+冲刺)': .04, '免费·天天买满': .22, '免费·只买感恩包+尾段钻石自选': .16,
             'BP·D1买·漏3天': .03, '免费·漏3天': .14, '免费·漏5天': .11, '轻度(只来6天)': .22},
}
# ======================================================

if '--days' in sys.argv:
    DAYS = int(sys.argv[sys.argv.index('--days') + 1])
    if DAYS == 21:
        # 21 天：日限购感恩包 5→4、星星换自选 150→260、尾段钻石自选/冲刺挪到最后 5~6 天；其余不变（见文档「21 天怎么缩」）
        DIAMOND_DAILY = [('G', 4, 300), ('B', 1, 1000)]
        SELECT_STAR_PRICE = 260
        LATE_SELECT_DAYS = (16, 21)
        SPRINT_DAYS = (17, 21)

CARDS = []   # (chapter, star)
for ci, (_, cnts) in enumerate(CHAPTERS):
    for s, k in zip((3, 4, 5, 6), cnts):
        CARDS += [(ci, s)] * k
POOL = collections.defaultdict(list)
for i, (ch, s) in enumerate(CARDS):
    POOL[s].append(i)
N = len(CARDS)
CH_IDX = [[i for i, (c, s) in enumerate(CARDS) if c == ci] for ci in range(len(CHAPTERS))]
# 自选用法：先补「差得最少的章」（拿章节集齐奖），同章内先补星级高的
def pick_order(own):
    miss_ch = [sum(1 for i in CH_IDX[c] if not own[i]) for c in range(len(CHAPTERS))]
    return sorted([i for i in range(N) if not own[i]], key=lambda i: (miss_ch[CARDS[i][0]], -CARDS[i][1], CARDS[i][0]))


def draw(rnd, pk):
    x = rnd.random(); acc = 0
    for s, p in PACKS[pk].items():
        acc += p
        if x < acc:
            break
    return rnd.choice(POOL[s])


def simulate(rnd, P):
    own = [0] * N
    stars = 0
    selects = 0           # 手上没用的自选
    star_sel_bought = 0
    ch_done = [False] * len(CHAPTERS)
    ch_day = [None] * len(CHAPTERS)
    full_day = None
    diamonds = 0
    usd = 0.0
    cnt = collections.Counter()   # 渠道计数
    bp_on = False
    bp_backlog = []               # BP 买之前已集到的藏品（买时补领）
    distinct_by_day = []
    missed = set(rnd.sample(range(1, DAYS + 1), round(P.get('miss', 0) * DAYS / 14))) if P.get('miss') else set()  # 漏天数按窗口等比（21 天 漏3→漏4~5）
    if P.get('sprint') and P.get('miss'):
        # 中R 至少有一天在冲刺期上线
        pass
    sprint_done = False
    wine = 0

    def give_new(i, queue):
        nonlocal stars, wine
        s = CARDS[i][1]
        stars += FIRST_STARS[s]
        if bp_on:
            pk, n = BP_PER_CARD[s]
            if pk not in PACKS:
                cnt['BP黑金奖_' + pk] += n
            else:
                queue += [pk] * n; cnt['BP黑金奖_' + pk] += n
        else:
            bp_backlog.append(i)

    snaps = []
    dia_by_day = []
    for day in range(1, DAYS + 1):
        if day in missed:
            distinct_by_day.append(sum(1 for x in own if x)); snaps.append(collections.Counter(cnt)); dia_by_day.append(diamonds); continue
        queue = []
        # BP 购买
        if P.get('bp') and not bp_on and day >= P['bp']:
            bp_on = True; usd += 19.99
            for i in bp_backlog:
                pk, n = BP_PER_CARD[CARDS[i][1]]
                if pk not in PACKS:
                    cnt['BP黑金奖_' + pk] += n
                else:
                    queue += [pk] * n; cnt['BP黑金奖_' + pk] += n
            bp_backlog.clear()
            for ci in range(len(CHAPTERS)):
                if ch_done[ci] and BP_CH_SELECT[ci]:
                    selects += BP_CH_SELECT[ci]; cnt['BP黑金集齐奖_S'] += BP_CH_SELECT[ci]
        done = full_day is not None   # 集齐后不再买钻石卡包 / 专享包（每日礼包照买，里面还有别的东西）
        # 钻石限购
        if P.get('diamond') and not done:
            for pk, n, price in DIAMOND_DAILY:
                if P['diamond'] is True or P['diamond'] == pk:
                    queue += [pk] * n; diamonds += n * price; cnt['钻石限购_' + pk] += n
        if bp_on and not done:
            for pk, n, price in BP_EXCL_DAILY:
                queue += [pk] * n; diamonds += n * price; cnt['专享_' + pk] += n
        for g in P.get('gift', []):
            for pk, n in DAILY_GIFT[g]:
                queue += [pk] * n; cnt['每日礼包_' + pk] += n
            usd += g
        if len(P.get('gift', [])) == 3:   # 三档都买 = 走一键全买：$4.99，鉴赏家 $3.99
            usd += (3.99 if bp_on else 4.99) - (0.99 + 1.99 + 2.99)
        if P.get('sprint') and not sprint_done and SPRINT_DAYS[0] <= day <= SPRINT_DAYS[1] and full_day is None:
            sprint_done = True; usd += 9.99
            for pk, n in SPRINT + (SPRINT_BP_EXTRA if bp_on else []):
                if pk == 'S':
                    selects += n
                else:
                    queue += [pk] * n
                cnt['冲刺_' + pk] += n
        late_used = 0
        sel_today = 0
        while True:
            while queue:
                pk = queue.pop()
                i = draw(rnd, pk)
                if own[i] == 0:
                    own[i] = 1; give_new(i, queue)
                else:
                    own[i] += 1
            # 章节集齐奖
            for ci in range(len(CHAPTERS)):
                if not ch_done[ci] and all(own[i] for i in CH_IDX[ci]):
                    ch_done[ci] = True; ch_day[ci] = day
                    selects += CH_NORMAL_SELECT[ci]; cnt['章节集齐奖_S'] += CH_NORMAL_SELECT[ci]
                    if bp_on and BP_CH_SELECT[ci]:
                        selects += BP_CH_SELECT[ci]; cnt['BP黑金集齐奖_S'] += BP_CH_SELECT[ci]
            # 回收：每件留 1
            for i in range(N):
                if own[i] > 1:
                    stars += (own[i] - 1) * RECYCLE[CARDS[i][1]]; own[i] = 1
            missing = pick_order(own)
            if not missing:
                break
            # 星星换自选（只在还缺的时候换）
            while (not P.get('no_select') and day >= SELECT_OPEN_DAY and stars >= SELECT_STAR_PRICE and sel_today < SELECT_STAR_LIMIT_PER_DAY
                   and selects < len(missing)):
                stars -= SELECT_STAR_PRICE; star_sel_bought += 1; sel_today += 1; selects += 1; cnt['星星换自选'] += 1
            # 尾段钻石自选
            if (P.get('late_select') and not P.get('no_select') and LATE_SELECT_DAYS[0] <= day <= LATE_SELECT_DAYS[1]
                    and late_used < LATE_SELECT_LIMIT_PER_DAY and selects < len(missing)):
                late_used += 1; selects += 1; diamonds += LATE_SELECT_PRICE; cnt['尾段钻石自选'] += 1
            if selects == 0 or P.get('no_select'):
                break
            # 用自选（用出的新藏品会再触发奖励 → 下一轮循环）
            while selects and missing:
                i = missing.pop(0); own[i] = 1; selects -= 1; cnt['自选用掉'] += 1
                give_new(i, queue)
        d = sum(1 for x in own if x)
        distinct_by_day.append(d); snaps.append(collections.Counter(cnt)); dia_by_day.append(diamonds)
        if d == N and full_day is None:
            full_day = day
    return dict(distinct=distinct_by_day, full_day=full_day, ch_day=ch_day, diamonds=diamonds, usd=usd,
                cnt=cnt, stars_left=stars, wine=wine, snaps=snaps, dia_by_day=dia_by_day)


def pct(a, q):
    a = sorted(a); i = (len(a) - 1) * q; lo = int(i); hi = min(lo + 1, len(a) - 1)
    return round(a[lo] + (a[hi] - a[lo]) * (i - lo), 1)


def run_persona(name, P, trials=TRIALS):
    rnd = random.Random(SEED + sum(map(ord, name)))
    rs = [simulate(rnd, P) for _ in range(trials)]
    full = [r for r in rs if r['full_day']]
    out = dict(persona=name, cfg={k: v for k, v in P.items()}, trials=trials,
               full_rate=round(len(full) / trials * 100, 1),
               full_day_p50=pct([r['full_day'] for r in full], .5) if full else None,
               full_day_p90=pct([r['full_day'] for r in full], .9) if full else None,
               distinct_p50_by_day=[pct([r['distinct'][d] for r in rs], .5) for d in range(DAYS)],
               distinct_p10_end=pct([r['distinct'][-1] for r in rs], .1),
               ch_rate=[round(sum(1 for r in rs if r['ch_day'][c]) / trials * 100, 1) for c in range(len(CHAPTERS))],
               ch_day_p50=[pct([r['ch_day'][c] for r in rs if r['ch_day'][c]], .5) if any(r['ch_day'][c] for r in rs) else None
                           for c in range(len(CHAPTERS))],
               diamonds_p50=pct([r['diamonds'] for r in rs], .5),
               usd_p50=pct([r['usd'] for r in rs], .5),
               channel_avg={k: round(sum(r['cnt'][k] for r in rs) / trials, 1)
                            for k in sorted(set().union(*[r['cnt'].keys() for r in rs]))},
               stars_left_p50=pct([r['stars_left'] for r in rs], .5),
               per_day_avg=[dict({k: round(sum(r['snaps'][d][k] - (r['snaps'][d - 1][k] if d else 0) for r in rs) / trials, 2)
                                  for k in set().union(*[r['snaps'][d].keys() for r in rs])},
                                 钻石=round(sum(r['dia_by_day'][d] - (r['dia_by_day'][d - 1] if d else 0) for r in rs) / trials))
                            for d in range(DAYS)])
    return out


if __name__ == '__main__':
    res = dict(days=DAYS, params=dict(CHAPTERS=CHAPTERS, PACKS=PACKS, RECYCLE=RECYCLE, FIRST_STARS=FIRST_STARS,
                                      SELECT_STAR_PRICE=SELECT_STAR_PRICE, SELECT_STAR_LIMIT_PER_DAY=SELECT_STAR_LIMIT_PER_DAY, SELECT_OPEN_DAY=SELECT_OPEN_DAY,
                                      DIAMOND_DAILY=DIAMOND_DAILY, LATE_SELECT=(LATE_SELECT_DAYS, LATE_SELECT_PRICE),
                                      CH_NORMAL_SELECT=CH_NORMAL_SELECT, BP_PER_CARD=BP_PER_CARD,
                                      BP_CH_SELECT=BP_CH_SELECT, BP_EXCL_DAILY=BP_EXCL_DAILY,
                                      DAILY_GIFT={str(k): v for k, v in DAILY_GIFT.items()}, SPRINT=SPRINT,
                                      SPRINT_BP_EXTRA=SPRINT_BP_EXTRA), personas=[])
    for name, P in PERSONAS.items():
        r = run_persona(name, P)
        res['personas'].append(r)
        print(f"{name:28s} 全齐{r['full_rate']:5.1f}%  中位集齐日D{r['full_day_p50']}  P90日D{r['full_day_p90']}  "
              f"末日P10={r['distinct_p10_end']}  章集齐率{r['ch_rate']}  钻{r['diamonds_p50']:.0f}  ${r['usd_p50']}")
    by = {r['persona']: r for r in res['personas']}
    res['weighted'] = {}
    for wn, w in WEIGHTS.items():
        assert abs(sum(w.values()) - 1) < 1e-6, wn
        v = round(sum(by[k]['full_rate'] * x for k, x in w.items()), 1)
        res['weighted'][wn] = v
        print(f'加权全收集率[{wn}] = {v}%')
    fn = 'sim_v1b_6star_result.json' if DAYS == 14 else f'sim_v1b_6star_result_{DAYS}d.json'
    json.dump(res, io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
