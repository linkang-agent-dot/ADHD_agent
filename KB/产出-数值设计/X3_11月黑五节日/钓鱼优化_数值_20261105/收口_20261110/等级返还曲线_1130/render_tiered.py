"""把 tiered_rewards.json 渲染成「三目标奖励按等级分档_正式值.md」。"""
import json
d = json.load(open("tiered_rewards.json", encoding="utf-8"))
T = {tuple(map(int, k.split("-"))): v for k, v in d["table"].items()}
cm, cm0 = d["cumulative"], d["baseline_cumulative"]
lv = d["newbie_levels"]
COIN, BAIT = 0.048, 4.99 / 25
QN = {1: "稀有轮", 2: "史诗轮", 3: "传说轮"}
L = []; A = L.append
A("# 三目标奖励按等级分档：正式值｜2026-11-10（Claude）")
A("")
A("> 用户 11-10 定：「分档，不同等级反馈不一样，这样也方便控投放」。Lv1~3 前期超发照旧保留；Lv4 起返还率平稳略升；基础和集齐尽量五五分。")
A("")
A("## 定值方法")
A("")
A("- Lv1~3：沿用现行值（命中 11/22/45、集齐 34/68/135），就是现有 6 行。")
A("- Lv4~8：三种轮次保持现行 **1 : 2 : 4** 的大小比例（一整轮 67 : 134 : 270），传说轮仍是大奖。每级只调一个整体系数，使免费竿返还率依次为 118% / 120% / 122% / 124% / 126%。系数 = 每饵目标价值 × 加权平均集齐饵数（按轮次出现比例 100:50:10 加权）。")
A("- 五五分：命中每次 = 一整轮 ÷ 6（取整），集齐 = 一整轮 − 3 × 命中。")
A("- Lv4 稀有轮手调成 12/34，保证集齐奖逐级不降。")
A("- 口径同表 1~3：e8 HEAD 的配置、渔场 21760002、逐条结算、竿倍率 ×1/1.2/1.6/2、1 鱼币 = $0.048、1 饵 = $0.1996。模拟 400 个新号各逐条钓 2000 饵。")
A("")
A("## 表 A 正式值：每一格的命中奖 / 集齐奖（鱼币）")
A("")
A("|等级|稀有轮 命中/集齐|史诗轮 命中/集齐|传说轮 命中/集齐|一整轮合计 稀有/史诗/传说|基础占比 稀有/史诗/传说|")
A("|---|---|---|---|---|---|")
for lvl in range(1, 9):
    cells, tot, share = [], [], []
    for q in (1, 2, 3):
        h, c = T[(lvl, q)]; t = 3 * h + c
        cells.append(f"{h} / {c}"); tot.append(str(t)); share.append(f"{3*h/t*100:.0f}%")
    A(f"|Lv{lvl}|" + "|".join(cells) + f"|{' / '.join(tot)}|{' / '.join(share)}|")
A("")
A("每种轮次的奖励都随等级单调不降；Lv8 传说轮一整轮 391 币（命中 65×3 + 集齐 196）。")
A("")
A("## 表 B 分档后各等级返还率（新号实际体验）")
A("")
A("|等级|每饵普通鱼币|每饵目标鱼币|免费竿|$4.99 竿|$19.99 竿|$49.99 竿|")
A("|---|---|---|---|---|---|---|")
for r in lv:
    rr = [((r["point"] * m + r["target"]) * COIN / BAIT) * 100 for m in (1, 1.2, 1.6, 2)]
    A(f"|Lv{r['level']}|{r['point']:.2f}|{r['target']:.2f}|" + "|".join(f"{x:.0f}%" for x in rr) + "|")
A("")
A("Lv1~3 和分档前完全一样（用户定保留）；Lv4~8 由分档前的 108~116% 改成 118~127%，逐级略升。")
A("")
A("## 表 C 整期总投放（控投放用）")
A("")
A("三档玩家一期实际耗饵量是**假设**，不是实测：")
A("- 免费 ≈ 100 饵：登录 14 + 免费 BP 线 + 首次返饵约 40")
A("- 小额 ≈ 250 饵：$4.99 竿 + $4.99 补给 25 饵 + 高级 BP（共 $19.97）")
A("- 中大额 ≈ 1100 饵：三竿 + $99.99 补给 500 饵 + 双 BP（共约 $205）")
A("")
A("只算钓鱼本身产的鱼币（普通鱼 + 三目标）和首次返饵，不含 BP / 拼图 / 存钱罐 / 排行榜 / 图鉴里程碑。")
A("")
A("|玩家|耗饵|用竿|普通鱼币|三目标鱼币|鱼币合计|≈美元|分档前鱼币合计|分档后多发|首次返饵|")
A("|---|---|---|---|---|---|---|---|---|---|")
for name, n, m, rod in (("免费", 100, 1, "免费竿 ×1"), ("小额", 250, 1.2, "$4.99 竿 ×1.2"), ("中大额", 1100, 2, "$49.99 竿 ×2")):
    a, b, c = cm[str(n)]; b0 = cm0[str(n)][1]
    tot = a * m + b; tot0 = a * m + b0
    A(f"|{name}|{n}|{rod}|{a*m:.0f}|{b:.0f}|**{tot:.0f}**|${tot*COIN:.2f}|{tot0:.0f}|+{tot-tot0:.0f}（+{(tot/tot0-1)*100:.1f}%）|{c:.0f}|")
A("")
A("分档只影响 Lv4 以后（耗饵超过 170 个）的玩家：免费玩家不变，小额基本不变，中大额多约 5%。")
A("")
A("### 按耗饵量查（任意玩家）")
A("")
A("|累计耗饵|大约等级|普通鱼币（×1）|三目标鱼币|免费竿合计|$4.99 竿合计|$19.99 竿合计|$49.99 竿合计|首次返饵|")
A("|---|---|---|---|---|---|---|---|---|")
lvmap = [(0, 1), (20, 2), (70, 3), (170, 4), (320, 5), (520, 6), (820, 7), (1320, 8)]
for n in (50, 100, 200, 250, 400, 520, 800, 1100, 1320, 2000):
    a, b, c = cm[str(n)]
    L_ = max(l for t, l in lvmap if t <= n)
    A(f"|{n}|Lv{L_}|{a:.0f}|{b:.0f}|" + "|".join(f"{a*m+b:.0f}" for m in (1, 1.2, 1.6, 2)) + f"|{c:.0f}|")
A("")
A("## 表 D 配置映射（给 e8）")
A("")
A("表 `ActvFishingGameOrderRule__ActvFishingGameOrderRule`。代码按 e8 方案：TARGET_HIT_REWARD / TARGET_COMPLETE_REWARD 取「OrderQuality = 本轮档位，且 MatchCount ≤ 当前等级」里 MatchCount 最大的一行；等级按这条鱼结算前的经验算（批前经验 + i）。")
A("")
A("现有 6 行只改 MatchCount：")
A("")
A("|ID|RuleKind|OrderQuality|MatchCount|RewardOutcomeJson|")
A("|---|---|---|---|---|")
for i, (kind, q) in enumerate([("TARGET_HIT_REWARD", 1), ("TARGET_HIT_REWARD", 2), ("TARGET_HIT_REWARD", 3)]):
    A(f"|{19+i}|{kind}|{q}|0 → **1**|不变（{T[(1,q)][0]}）|")
for i, q in enumerate((1, 2, 3)):
    A(f"|{26+i}|TARGET_COMPLETE_REWARD|{q}|0 → **1**|不变（{T[(1,q)][1]}）|")
A("")
A("新增 30 行（其他列照抄同类型现有行，FishQuality1~4Weight、RandomWeight 填 0）：")
A("")
A("|ID|RuleKind|OrderQuality|MatchCount（起始等级）|RewardOutcomeJson|")
A("|---|---|---|---|---|")
nid = 29
for lvl in range(4, 9):
    for kind, idx in (("TARGET_HIT_REWARD", 0), ("TARGET_COMPLETE_REWARD", 1)):
        for q in (1, 2, 3):
            cnt = T[(lvl, q)][idx]
            A(f'|{nid}|{kind}|{q}|{lvl}|`[{{"itemID":9201077,"count":{cnt},"weight":1}}]`|')
            nid += 1
A("")
A("- 行 22（命中·OrderQuality 4）早已不被读取；行 23（集齐·OrderQuality 0 兜底）保持 MatchCount 0，只在找不到对应档位时兜底。两行都不用改。")
A("- 查重：新行 29~58 在 origin/dev、origin/dev_festival、origin/dev_festival_11、origin/qa（其他分支此表最大 ID 18 或不存在）和 e8 HEAD `26a2ec301bb`（最大 28）五处都没被占用。")
A("- 需要 e8 改代码：`FishingGameRules.TargetRewards` 增加「当前等级」参数，按上面的规则选行；`PlanFishingCatch` 传入批前经验 + i 对应的等级。")
A("")
A("## 复现")
A("")
A("`python -X utf8 tiered_rewards.py` → `tiered_rewards.json`；`python -X utf8 render_tiered.py` → 本文件。")
open("三目标奖励按等级分档_正式值.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("ok", len(L))
