# -*- coding: utf-8 -*-
"""周年庆 块A 批次5：巡游集市 ×4 + 拼图 ×2 + 巡游BP ×2（用户 2026-08-24 拍板）

用户口径：「巡游BP可以拆成14+14；拼图要做2套；集市特殊，每周一套」

| 模块 | 数量 | AO | ContentID | 其它 |
|---|---|---|---|---|
| 巡游集市 | **4**（一周一套） | 101348-101351 | ActvExchange 1348-1351 | 绑各期 voyage（DurationType=2 随宿主结束）→ **不提 iGame 单** |
| 拼图 | **2**（各 14 天） | 101833 / 101834 | ActvPuzzle 1833 / 1834 | RewardGroup 1104/1105 · TaskGroup 112/113 · **独立部署提单** |
| 巡游BP | **2**（14+14） | 102257 / 102258 | BattlePassScore 2257 / 2258 | RewardGroup 163/164 · 付费包 130057-130060 · **独立部署提单** |

## 为什么集市能绑、拼图和BP不绑
`ActvGroupSchedule` 的子活动生命周期挂在宿主上。集市是**一周一套**、正好与单期 voyage 同窗口
⇒ `DurationType=2`（随主活动结束）绑得干净，且按 `reference_x3_actvgroupschedule_binding` 有绑定行就**不提单**。
拼图和 BP 是 **14 天跨两期 voyage**，绑给任一期都会被宿主关闭拖死（或需要 DurationType=1 硬写 14d 去"活过"宿主，
行为没先例、风险高）⇒ 走独立部署 + 各自一张 iGame 单。

## ★ BP 满级分重算（must-check 必做项）—— 本批按「窗口砍半→满级分砍半」写，**待用户过审**
马戏巡游BP：20 级 × **3000** 分 = 满级 60000，窗口=整个马戏节（约 28 天，绑 102803 随宿主结束）。
周年拆成 14+14 ⇒ 单个 BP 窗口只有一半。BP 积分来自通用玩法（`ActvScoreTask` 501-506 集结击杀海兽 100-400/次、
601 采集 1分/分钟、602 情报任务 100/次），**产出基本随在线时长线性** ⇒ 同难度下 14 天可得分 ≈ 28 天的一半。
本批取 20 级 × **1500** = 满级 **30000**（级数与奖励梯度不动，只砍阈值）。
- 被否决：10 级 × 3000（砍级数）——会让奖励台阶从 20 段变 10 段，玩家感知"变少了"，且要重做奖励映射。
- 两个 BP **时序不重叠**（W1-W2 / W3-W4），所以不存在 must-check 说的"双BP共任务一鱼两吃"。

## 复用而非克隆的部分（都已扫过=纯通用件，无源节日残留）
- BP 三条奖励轨 `4037101-4037120` / `4037201-4037220` / `4037301-4037320`：全是航海罗盘/万能传奇信物/钻石
- 拼图行列奖 `603702`、最终奖 `603703`、任务奖 `603704`：全是航海罗盘/万能信物/钻石
⇒ 直接指过去，不新建 120+ 个 Reward 组。要做节日专属 BP/拼图奖励时再克隆。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

BP_LEVEL_SCORE = 1500      # ★待过审：马戏 3000（28天）→ 周年 14 天砍半
BP_LEVELS = 20


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


def maxid(lines, col=0):
    v = [int(ln.split("\t")[col]) for ln in lines
         if len(ln.split("\t")) > col and ln.split("\t")[col].strip().isdigit()]
    return max(v)


report = []

# ============================================================
# 一、巡游集市 ×4
#   每周货架 = 10 个通用 SKU（照马戏 1344）+ 本周纪念卡 + 本周皮肤（只有 W1 的皮已建）
#   ⚠️ 未建的皮/卡**直接不上架**，不拿别期的顶位（must-check 外显大奖铁律）
# ============================================================
# (ChangeItem, 展示名, 需要数量, 限购, Sort)  —— 通用 SKU，价格降序
GENERIC = [
    ("166004", "传奇英雄装备宝箱", 3500, 3, 995),
    ("160110", "诅咒的龙骸",       2500, 10, 994),
    ("55000",  "通用技能碎片",     1000, 20, 993),
    ("52003",  "万能传奇信物",     1000, 20, 992),
    ("55101",  "神秘金属",          120, 50, 991),
    ("19003",  "传奇技能书",        100, 100, 990),
    ("55100",  "高级木板",           40, 300, 989),
    ("1015",   "硬木板",              3, 9999, 988),
    ("11003",  "30分钟通用加速",    100, 9999, 987),
    ("1226",   "周年庆典券",        100, 50, 996),   # 原马戏门票 1209 → 周年庆典券
]
MARKETS = [
    # AO, CID, 宿主voyage, 期名, 卡Item(None=未建), 皮Item(None=未建)
    ("101348", "1348", "102806", "W1 凌霜",   "180084", "81111"),   # 81111 = 周年庆典（永久）1周年主城皮返场
    ("101349", "1349", "102805", "W2 赛米拉", "180085", None),
    ("101350", "1350", "102807", "W3 柳柳",   "180087", None),
    ("101351", "1351", "102809", "W4 海盗",   None,     None),
]
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
src_i = find(lines, "101344")
assert src_i > 0, "克隆源 AO 101344(巡游珍宝集市) 缺失"
for ao, cid, host, label, card, skin in MARKETS:
    assert find(lines, ao) == -1, "AO 已存在 " + ao
ins = []
for ao, cid, host, label, card, skin in MARKETS:
    r = lines[src_i].split("\t")
    r[0] = ao
    r[1] = "26周年庆-巡游集市-%s" % label
    r[4] = cid
    r[7] = "0"
    r[21] = "DK_img_Activity_anniv_voyage_market_icon"   # 写目标名待出图
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[38] = "147"
    ins.append("\t".join(r))
lines[src_i + 1:src_i + 1] = ins
write(p, lines)
report.append("AO OK: 巡游集市 ×4 = 101348-101351（hub=147 / TC=0）")

p = T("ActvExchange__ActvExchange.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist_cid = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
proto = None
for ln in lines:
    f = ln.split("\t")
    if len(f) > 9 and f[1] == "1344":
        proto = f
        break
assert proto, "找不到 ActvExchange 1344 原型行"
NC = len(proto)
new = []
for ao, cid, host, label, card, skin in MARKETS:
    assert cid not in exist_cid, "ActvExchange ContentID 已存在 " + cid
    seq = 0
    shelf = []
    if skin:
        shelf.append((skin, "【%s】主城皮肤" % label, 50000, 1, 999))
    if card:
        shelf.append((card, "【%s】纪念卡" % label, 1500, 5, 998))
    shelf += GENERIC
    for item, name, need, limit, sort in shelf:
        r = [""] * NC
        r[0] = cid + "%02d" % seq
        r[1] = cid
        r[2] = "1"
        r[3] = item
        r[4] = name
        r[5] = "1"
        r[6] = "1202"          # 消耗 = 节日航海代币
        r[7] = str(need)
        r[8] = str(limit)
        r[9] = str(sort)
        new.append("\t".join(r))
        seq += 1
lines.extend(new)
write(p, lines + tail)
report.append("ActvExchange OK: 1348(%d SKU) / 1349 / 1350 / 1351，共 %d 行；未建的皮/卡未上架" %
              (len(GENERIC) + 2, len(new)))

# ============================================================
# 二、拼图 ×2（克隆马戏 101829 美人鱼型 = 大富翁族那支）
# ============================================================
PUZZLES = [
    ("101833", "1833", "1104", "112", "W1-W2 凌霜"),
    ("101834", "1834", "1105", "113", "W3-W4 柳柳"),
]
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
src_i = find(lines, "101829")
assert src_i > 0, "克隆源 AO 101829 缺失"
ins = []
for ao, cid, rg, tg, label in PUZZLES:
    assert find(lines, ao) == -1, "AO 已存在 " + ao
    r = lines[src_i].split("\t")
    r[0] = ao
    r[1] = "26周年庆-巡游拼图-%s" % label
    r[4] = cid
    r[7] = "0"
    r[21] = "DK_img_Activity_anniv_voyage_puzzle_icon"
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[38] = "147"
    ins.append("\t".join(r))
lines[src_i + 1:src_i + 1] = ins
write(p, lines)
report.append("AO OK: 拼图 ×2 = 101833/101834（hub=147）")

p = T("ActvPuzzle__ActvPuzzle.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i = find(lines, "1829")
assert i > 0
ins = []
for ao, cid, rg, tg, label in PUZZLES:
    assert find(lines, cid) == -1, "ActvPuzzle 已存在 " + cid
    r = lines[i].split("\t")
    r[0] = cid
    r[1] = rg
    r[2] = tg
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines + tail)
report.append("ActvPuzzle OK: 1833(奖励组1104/任务组112) / 1834(1105/113)")

# PuzzleReward 1104/1105（11 行：5行+5列+1最终，Reward 组复用 603702/603703）
p = T("ActvPuzzle__ActvPuzzleReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 4 and ln.split("\t")[3] == "1100"]
assert len(src) == 11, "组1100 行数异常 %d" % len(src)
have = set(ln.split("\t")[3] for ln in lines if len(ln.split("\t")) > 3)
row = maxid(lines) + 1
new = []
for ao, cid, rg, tg, label in PUZZLES:
    assert rg not in have, "PuzzleReward 组已存在 " + rg
    for r0 in src:
        r = list(r0)
        r[0] = str(row); row += 1
        r[3] = rg
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("PuzzleReward OK: 组 1104/1105 各 11 行（复用 Reward 603702/603703）")

# PuzzleTask 112/113（各 25 行，克隆组 110）
p = T("ActvPuzzle__ActvPuzzleTask.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 8 and ln.split("\t")[2] == "110"]
assert len(src) == 25, "组110 行数异常 %d" % len(src)
have = set(ln.split("\t")[2] for ln in lines if len(ln.split("\t")) > 2)
new = []
for ao, cid, rg, tg, label in PUZZLES:
    assert tg not in have, "PuzzleTask 组已存在 " + tg
    for k, r0 in enumerate(src):
        r = list(r0)
        r[0] = tg + "%02d" % k
        r[2] = tg
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("PuzzleTask OK: 组 112/113 各 25 行（复用 Reward 603704）")

# ============================================================
# 三、巡游BP ×2（14+14）
# ============================================================
BPS = [
    # AO, CID, BPS奖励组, 付费包对, 期名
    ("102257", "2257", "163", ("130057", "130058"), "W1-W2 凌霜"),
    ("102258", "2258", "164", ("130059", "130060"), "W3-W4 柳柳"),
]
# 付费包：克隆马戏 130047(高级/$9.99) + 130048(至尊/$19.99)
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i47, i48 = find(lines, "130047"), find(lines, "130048")
assert i47 > 0 and i48 > 0, "克隆源 Pack 130047/130048 缺失"
ins = []
for ao, cid, rg, (pa, pb), label in BPS:
    for newid, srci, tier in ((pa, i47, "高级"), (pb, i48, "至尊")):
        assert find(lines, newid) == -1, "Pack 已存在 " + newid
        r = lines[srci].split("\t")
        r[0] = newid
        if len(r) > 35:
            r[35] = "周年巡游%s通行证-%s" % (tier, label)   # c35 = dim.iap 主数据中文名
        ins.append("\t".join(r))
anchor = max(i47, i48)
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: BP 付费包 130057-130060（克隆 130047 高级$9.99 / 130048 至尊$19.99）")

# BattlePassScoreReward 163/164（20 级 × BP_LEVEL_SCORE，三轨复用马戏）
p = T("ActvBattlePassScore__BattlePassScoreReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = {}
for ln in lines:
    f = ln.split("\t")
    if len(f) > 7 and f[1] == "149":
        src[int(f[2])] = f
assert len(src) == BP_LEVELS, "组149 级数异常 %d" % len(src)
have = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
new = []
for ao, cid, rg, packs, label in BPS:
    assert rg not in have, "BPSReward 组已存在 " + rg
    for lv in range(1, BP_LEVELS + 1):
        r = list(src[lv])
        r[0] = rg + "%02d" % lv
        r[1] = rg
        r[3] = str(BP_LEVEL_SCORE)          # ★满级分重算
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("BattlePassScoreReward OK: 组 163/164 各 %d 级 × %d 分 = 满级 %d（马戏 20×3000=60000 砍半，★待过审）"
              % (BP_LEVELS, BP_LEVEL_SCORE, BP_LEVELS * BP_LEVEL_SCORE))

# BattlePassScore 2257/2258
p = T("ActvBattlePassScore__BattlePassScore.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i = find(lines, "2251")
assert i > 0, "克隆源 BattlePassScore 2251 缺失"
ins = []
for ao, cid, rg, (pa, pb), label in BPS:
    assert find(lines, cid) == -1, "BattlePassScore 已存在 " + cid
    r = lines[i].split("\t")
    r[0] = cid
    r[1] = "26周年庆-巡游通行证-%s" % label
    r[4] = "%s|%s" % (pa, pb)
    r[5] = rg
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines + tail)
report.append("BattlePassScore OK: 2257/2258（付费包与奖励组已指新号）")

# AO 102257/102258
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
i = find(lines, "102251")
assert i > 0, "克隆源 AO 102251 缺失"
ins = []
for ao, cid, rg, packs, label in BPS:
    assert find(lines, ao) == -1, "AO 已存在 " + ao
    r = lines[i].split("\t")
    r[0] = ao
    r[1] = "26周年庆-巡游通行证-%s" % label
    r[4] = cid
    r[7] = "0"
    r[21] = "DK_img_Activity_anniv_voyage_bp_icon"
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[38] = "147"
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines)
report.append("AO OK: 巡游BP ×2 = 102257/102258（hub=147）")

# ============================================================
# 四、ActvGroupSchedule 绑定行：只绑集市（跟期，不提单）
# ============================================================
p = T("ActvOnline__ActvGroupSchedule.tsv")
lines = read(p)
lines, tail = tail_split(lines)
row = maxid(lines) + 1
have = {(ln.split("\t")[2], ln.split("\t")[4]) for ln in lines if len(ln.split("\t")) > 4}
new = []
for ao, cid, host, label, card, skin in MARKETS:
    assert (host, ao) not in have, "绑定行已存在 %s←%s" % (host, ao)
    new.append("\t".join([str(row), "1", host, "周年庆航海之路-%s" % label,
                          ao, "巡游集市-%s" % label, "0", "2", ""]))
    row += 1
lines.extend(new)
write(p, lines + tail)
report.append("ActvGroupSchedule OK: 4 条绑定行（集市 ← 各期 voyage，DurationType=2）→ 集市**不提 iGame 单**")

print("== 周年庆 批次5（巡游集市×4 + 拼图×2 + 巡游BP×2）完成 ==")
for x in report:
    print("  +", x)
print("""
★需要过审的数值（任务书 §五）：
  BP 满级分 = 20 级 × 1500 = 30000（马戏 20×3000=60000 / 28天 → 周年 14 天砍半）

提单口径：
  集市 ×4  → 有绑定行，**不提单**（reference_x3_actvgroupschedule_binding）
  拼图 ×2 / 巡游BP ×2 → 跨两期 voyage，独立部署，**各提一单**（共 4 单）

待补：
  - W2/W3/W4 三期的「皮肤」SKU 未上架（赛米拉$19.99皮 / 二周年主城皮 / 海盗主题皮 都未建 ID）
  - W4 集市没有纪念卡 SKU（海盗卡未建）
  - 集市/拼图/BP 三个新 DK 图标待出图（已写目标名）
  - 两个 BP 的奖励梯度目前完全相同（三轨复用马戏），要不要差异化待定
""")
