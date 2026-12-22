# -*- coding: utf-8 -*-
"""公会远航赛（联盟总动员）数值模型 —— 改参数重跑即可，输出直接贴进 12_数值方案。
口径：一期 7 天；任务分 = 基础分（活跃类 A 再乘活跃度加成）；个人、公会同额双记。
所有"假设"参数集中在 ASSUME / CHOICE*，首期上线后用真实数据回填。
v0.1.1（09-24 复查后）：池均值用精确值；中位公会活跃度按 +5% 档；称号按段位各一套；
消费任务分值压到≈普通均值；红线自检加上付费刷新带来的挑任务溢价。
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

# ---------- 段位表（本方案输出值）----------
LEAGUES = [
    # name, use(本期参赛次数), 个人池EV, 公会池EV
    ('青铜', 15, 146.5, 160.5),
    ('白银', 15, 146.5, 160.5),
    ('黄金', 16, 146.5, 160.5),
    ('史诗', 17, 146.5, 160.5),
    ('传说', 18, 146.5, 160.5),
]
PASS_CHANCE = 3                                   # 远航/船长通行证 参赛次数 +3
BUY_PRICES = [100, 200, 300, 500, 800, 1200]      # 钻石买参赛次数，本期上限 6 次
A_SHARE = 0.60                                    # 任务里活跃类(A)占比
ACTIVE_TIERS = [(0.30, 0.05), (0.50, 0.10), (0.70, 0.20)]   # 覆盖率 → A 类加成
MEDIAN_BONUS = 0.05                               # 中位公会覆盖率≈40% ⇒ +5% 档
TOP_BONUS = 0.20

C_TASKS = [(0.99, 100, 200), (4.99, 150, 150), (9.99, 200, 120), (19.99, 250, 90), (49.99, 300, 90)]  # 单笔门槛, 分, 权重

PASS_TRACK = [100, 250, 400, 550, 700, 850, 1000, 1200, 1400, 1600,
              1850, 2100, 2350, 2600, 2900, 3150, 3450, 3700, 4000, 4400]  # 20 级累计功勋（全段位共用）
TITLE_NAMES = ['见习水手', '熟练水手', '大副', '航海长', '传奇船长']
TITLE_RATIO = [0.09, 0.26, 0.52, 0.76, 1.00]      # 相对本段位顶档
TITLE_GAP = 1.33                                  # 顶档 = 本段位零氪满勤(顶档活跃度)×1.33

# ---------- 假设（待首期回归校准）----------
ASSUME = dict(
    split_personal=0.5,        # 玩家接个人/公会任务各半
    part_rate=0.60,            # 7 日活跃成员里参赛的比例
    completion=0.70,           # 参赛者平均完成本期次数的比例
    pay_share_pass=0.20,       # 参赛者买通行证比例（含船长）
)
ACT7 = [('p10', 17), ('p25', 22), ('p50', 33), ('p75', 48), ('p90', 60)]  # Datain 09-16~22，≥15 活跃盟 370 个

CHOICE = 1.15        # 挑任务溢价（零氪：每天 5 次个人刷新）
CHOICE_PAID = 1.25   # 挑任务溢价（通行证 +5、船 +1~+4 刷新后）——假设，首期回归校准


def ev(lg, choice=None):
    _, _, pe, ae = lg
    s = ASSUME['split_personal']
    return (s * pe + (1 - s) * ae) * (CHOICE if choice is None else choice)


def mult(bonus):
    return 1 + A_SHARE * bonus


def level(score):
    return sum(1 for t in PASS_TRACK if score >= t)


def r50(x):
    return int(round(x / 50.0) * 50)


def titles(lg):
    top = lg[1] * ev(lg) * mult(TOP_BONUS) * TITLE_GAP
    return [(n, r50(top * r)) for n, r in zip(TITLE_NAMES, TITLE_RATIO)]


def title(lg, score):
    got = [n for n, t in titles(lg) if score >= t]
    return got[-1] if got else '—'


def player_rows():
    print('## 个人满勤表（一期 7 天）\n')
    print('| 段位 | 玩家 | 任务数 | 活跃度 | 挑任务溢价 | 个人功勋 | 通行证等级(/20) | 最高称号 |')
    print('|---|---|---|---|---|---|---|---|')
    for lg in LEAGUES:
        cases = [
            ('零氪·半勤', lg[1] * 0.5, 0.0, CHOICE),
            ('零氪·满勤', lg[1], MEDIAN_BONUS, CHOICE),
            ('零氪·满勤·顶档', lg[1], TOP_BONUS, CHOICE),
            ('通行证·满勤·顶档', lg[1] + PASS_CHANCE, TOP_BONUS, CHOICE_PAID),
            ('通行证+买满6次·顶档', lg[1] + PASS_CHANCE + len(BUY_PRICES), TOP_BONUS, CHOICE_PAID),
        ]
        for name, n, b, c in cases:
            sc = n * ev(lg, c) * mult(b)
            print(f'| {lg[0]} | {name} | {n:.0f} | +{b*100:.0f}% | {c:.2f} | {sc:,.0f} | {level(sc)} | {title(lg, sc)} |')
    print()


def titles_table():
    print('## 称号门槛（各段位一套）\n')
    print('| 段位 | ' + ' | '.join(TITLE_NAMES) + ' | 顶档 vs 零氪满勤(+5%/+20%) | 通行证满勤·顶档（不买）够不够顶档 |')
    print('|---|' + '---|' * (len(TITLE_NAMES) + 2))
    for lg in LEAGUES:
        t = titles(lg)
        f5 = lg[1] * ev(lg) * mult(MEDIAN_BONUS)
        f20 = lg[1] * ev(lg) * mult(TOP_BONUS)
        pz = (lg[1] + PASS_CHANCE) * ev(lg, CHOICE_PAID) * mult(TOP_BONUS)
        print(f'| {lg[0]} | ' + ' | '.join(f'{v:,}' for _, v in t)
              + f' | +{(t[-1][1]/f5-1)*100:.0f}% / +{(t[-1][1]/f20-1)*100:.0f}% | {pz:,.0f} {"✅ 不够" if pz < t[-1][1] else "❌ 够"} |')
    print()


def union_score(act, lg, choice=None):
    p = act * ASSUME['part_rate']
    base = p * ASSUME['completion'] * lg[1] * ev(lg, choice)
    paid = p * ASSUME['pay_share_pass'] * PASS_CHANCE * ev(lg, choice)
    return (base + paid) * mult(MEDIAN_BONUS)


def union_rows():
    print('## 公会本期积分估算（按 7 日活跃成员分位，活跃度 +5%）\n')
    print('| 分位 | 7日活跃 | 参赛人数 | 青铜/白银 | 黄金 | 史诗 | 传说 |')
    print('|---|---|---|---|---|---|---|')
    for tag, a in ACT7:
        cells = [f'{union_score(a, LEAGUES[i]):,.0f}' for i in (0, 2, 3, 4)]
        print(f'| {tag} | {a} | {a*ASSUME["part_rate"]:.0f} | ' + ' | '.join(cells) + ' |')
    print()


UNION_LADDER = [  # (公会分门槛 Arg1, 个人功勋下限 Arg2)，青铜 12 档；高段位在后面追加
    (2500, 0), (6000, 0), (10000, 175), (14000, 175), (19000, 350), (24000, 350),
    (30000, 525), (36000, 525), (42000, 875), (50000, 875), (60000, 1200), (70000, 1200)]
EXTRA = {'白银': [(80000, 1200)], '黄金': [(80000, 1200), (92000, 1400)],
         '史诗': [(80000, 1200), (92000, 1400), (110000, 1400)],
         '传说': [(80000, 1200), (92000, 1400), (110000, 1400), (128000, 1500), (150000, 1500)]}


def union_ladder():
    print('## 公会奖励档：各分位公会能拿到第几档（青铜）\n')
    print('| 分位 | 本期公会分 | 达到档位(/12) | 个人要几次任务才解锁全部已达档 |')
    print('|---|---|---|---|')
    e = ev(LEAGUES[0])
    for tag, a in ACT7:
        sc = union_score(a, LEAGUES[0])
        got = [x for x in UNION_LADDER if sc >= x[0]]
        lock = max([x[1] for x in got], default=0)
        print(f'| {tag} | {sc:,.0f} | {len(got)} | {lock} 功勋 ≈ {lock/e:.0f} 次 |')
    lg = LEAGUES[0]
    half = lg[1] * 0.5 * ev(lg)
    print(f'\n锁上限 {max(x[1] for x in UNION_LADDER)} vs 青铜零氪半勤 {half:,.0f}：{"✅ 不超过" if max(x[1] for x in UNION_LADDER) <= half else "❌ 超过"}')
    print(f'青铜升段线参考：p50 公会分 {union_score(33, lg):,.0f}\n')


def sensitivity():
    print('## 敏感性：零氪挑任务溢价 1.00 / 1.15 / 1.40 时（青铜）\n')
    print('| 溢价 | 零氪满勤功勋 | 通行证等级 | p50 公会分 | 公会档 |')
    print('|---|---|---|---|---|')
    lg = LEAGUES[0]
    for c in (1.00, 1.15, 1.40):
        f = lg[1] * ev(lg, c) * mult(MEDIAN_BONUS)
        u = union_score(33, lg, c)
        print(f'| {c:.2f} | {f:,.0f} | {level(f)} | {u:,.0f} | {sum(1 for x in UNION_LADDER if u >= x[0])} |')
    print()


def c_task():
    w = sum(x[2] for x in C_TASKS)
    avg = sum(x[1] * x[2] for x in C_TASKS) / w
    print(f'## 消费任务：按权重均分 {avg:.0f} 分 vs 普通任务池均值 {(146.5+160.5)/2:.0f} 分（未含挑任务溢价）\n')


def paid_share():
    print('## 付费带来的积分占比（红线自检，同为顶档活跃度）\n')
    print('| 段位 | 零氪满勤 | 付费买满（次数 + 刷新溢价） | 只算次数 | 次数+刷新 |')
    print('|---|---|---|---|---|')
    for lg in LEAGUES:
        f = lg[1] * ev(lg, CHOICE)
        n = lg[1] + PASS_CHANCE + len(BUY_PRICES)
        only_n = n * ev(lg, CHOICE)
        full = n * ev(lg, CHOICE_PAID)
        print(f'| {lg[0]} | {lg[1]} 次 | {n} 次 × 溢价 {CHOICE_PAID} | {(only_n-f)/only_n*100:.0f}% | {(full-f)/full*100:.0f}% |')
    print(f'\n买满 6 次共 {sum(BUY_PRICES):,} 钻 ≈ ${sum(BUY_PRICES)/500:.2f}；消费任务分值≈普通任务均值 ⇒ 不额外加分\n')
    print('收紧选项（青铜，次数+刷新口径）：')
    lg = LEAGUES[0]
    f = lg[1] * ev(lg, CHOICE)
    for tag, extra, c in (('现方案 +3/+6', 9, CHOICE_PAID), ('① 通行证不给次数', 6, CHOICE_PAID),
                          ('② 买次数上限 3', 6, CHOICE_PAID), ('①+②', 3, CHOICE_PAID)):
        full = (lg[1] + extra) * ev(lg, c)
        print(f'- {tag}：{(full-f)/full*100:.0f}%')
    print()


if __name__ == '__main__':
    player_rows()
    titles_table()
    union_rows()
    union_ladder()
    sensitivity()
    c_task()
    paid_share()
