# -*- coding: utf-8 -*-
"""周年庆 块A 批次8：W4 海盗期核心线 —— 外圈内圈（拓荒者之城）+ 门票阶梯

用户 2026-08-24：「海盗第四期的配置配一下」
任务书 A1#5：外圈内圈（拓荒者之城）· W4 · 内圈大奖 = 新周年海妖主城皮肤 · 克隆马戏 AO 103101 / ActvPioneerCity 81001

| 模块 | AO | ContentID | 其它 | 提单 |
|---|---|---|---|---|
| 外圈内圈 | **103103** | ActvPioneerCity **81002** | 外圈奖励组 **101**｜内圈奖励组 **201**｜榜 **2014** | 1 单 |
| 门票阶梯 | **103104** | **709**（= ChainPack 709，两者相等） | Pack **81323/81324/81325** | 0 单（绑定） |

## 关键换算
- 外圈消耗 `1207 马戏团寻宝券` → **`1228 周年寻宝券`**（块B 已建）
- 内圈消耗 `1208 彩虹星` → **沿用**（通用命名，跨节日复用）
- 外圈奖池里那颗彩虹星（`IsRainbowStar=1`）也沿用 1208
- 顶部资源 c33 `1207|1208` → **`1228|1208`**
- 回收 c44 `1207,4200110|1208,4200111` → **`1228,4200110|1208,4200111`**（W4 是末期，回收留着）
- hub → **148**（块B 主 hub）
- RuleTips **新建 40011**（马戏用 40001，禁共用；正文逐条改语义）
- 榜 **RankCfg 2014**（马戏用 192「马戏团寻宝-抽奖排名」，节日专属榜不复用）

## 🔴 内圈大奖是占位，上线前必须换
马戏那版 `GrandRewardItemID = 81081「狂欢剧场（永久）」` —— 那是**愚人节**的返场岛屿皮，
说明这个位子历来放"返场/新岛屿皮"。周年应放**新周年海妖主城皮**，但**该皮未建 ID**。
本批放 **`81111「周年庆典（永久）」`**（= 1 周年主城皮，本节日真件）+ 备注标【待换】。
⚠️ 副作用：`81111` 同时也是 W1 巡游集市的皮肤 SKU（任务书指定的"1周年主城返场"），
**同一件皮出现在两处** —— 换成真海妖皮后自然解决，但换之前这是个已知重复，别当成设计。

## 不在本批（数值要过审，任务书 §五）
`AO c31 ChainPackID`（马戏是 705「寻宝豪礼」10 档真金白银礼包）**留空**。
门票阶梯 3 档的价格档位照抄马戏基线（PackPrice 显示价 111 = $19.99），内容按新券换算。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

OLD_TICKET, NEW_TICKET = "1207", "1228"
GRAND_PLACEHOLDER = "81111"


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

# ---------- 1. RuleTips 40011（外圈内圈规则，禁共用马戏 40001） ----------
p = T("RuleTips__RuleTips.tsv")
lines = read(p)
assert find(lines, "40011") == -1, "RuleTips 40011 已存在"
i = find(lines, "40001")
assert i > 0, "克隆源 RuleTips 40001 缺失"
r = lines[i].split("\t")
r[0] = "40011"
r[2] = "周年寻宝"
r[3] = ("<color=#18962D>【周年寻宝：星海探秘】</color>\\n"
        "<color=#18962D>【活动介绍】</color>\\n"
        "1.活动期间，可消耗【周年寻宝券】转动外圈，获得随机奖励。\\n"
        "2.外圈抽中【彩虹星】可开启内圈，内圈有机会直接获得终极大奖。\\n"
        "3.内圈奖池抽空后会刷新，可重复挑战。\\n"
        "4.活动结束后，未使用的【周年寻宝券】将转化为资源。")
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines)
report.append("RuleTips OK: 40011 周年寻宝（逐条改语义，未照抄马戏 40001）")

# ---------- 2. RankCfg 2014 + 档位奖（复用马戏的 Reward 组 81901-81908） ----------
p = T("Rank__RankCfg.tsv")
lines = read(p)
assert find(lines, "2014") == -1, "RankCfg 2014 已存在"
i192 = find(lines, "192")
assert i192 > 0, "克隆源 RankCfg 192 缺失"
r = lines[i192].split("\t")
r[0], r[1] = "2014", "活动-26周年庆-周年寻宝-抽奖排名"
lines[i192 + 1:i192 + 1] = ["\t".join(r)]
write(p, lines)
report.append("RankCfg OK: 2014 周年寻宝抽奖排名（克隆 192）")

p = T("Rank__RankRewardSlotCfg.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 4 and ln.split("\t")[1] == "192"]
assert len(src) == 8, "榜 192 档位数异常 %d" % len(src)
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
assert "2014" not in have, "RankRewardSlotCfg 已有 2014"
row = maxid(lines) + 1
new = []
for r0 in src:
    r = list(r0)
    r[0] = str(row); row += 1
    r[1] = "2014"
    if len(r) > 5:
        r[5] = r[5].replace("马戏团寻宝", "26周年庆-周年寻宝")
    new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("RankRewardSlotCfg OK: 榜 2014 共 8 档（奖励组沿用 81901-81908，均为通用件）")

# ---------- 3. 外圈奖励组 101 / 内圈奖励组 201 ----------
for fn, col, oldg, newg, label in (
        ("ActvPioneerCity__ActvPioneerCityOuterReward.tsv", 1, "100", "101", "外圈"),
        ("ActvPioneerCity__ActvPioneerCityInnerReward.tsv", 1, "200", "201", "内圈")):
    p = T(fn)
    lines = read(p)
    lines, tail = tail_split(lines)
    src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > col and ln.split("\t")[col] == oldg]
    assert src, "源组 %s 缺失" % oldg
    have = {ln.split("\t")[col] for ln in lines if len(ln.split("\t")) > col}
    assert newg not in have, "%s 组 %s 已存在" % (fn, newg)
    row = maxid(lines) + 1
    new = []
    for r0 in src:
        r = list(r0)
        r[0] = str(row); row += 1
        r[col] = newg
        if r[2] == OLD_TICKET:          # 奖池里若发旧券，换新券
            r[2] = NEW_TICKET
        new.append("\t".join(r))
    lines.extend(new)
    write(p, lines + tail)
    report.append("%s奖励组 OK: %s 共 %d 行（克隆 %s）" % (label, newg, len(new), oldg))

# ---------- 4. ActvPioneerCity 81002 ----------
p = T("ActvPioneerCity__ActvPioneerCity.tsv")
lines = read(p)
lines, tail = tail_split(lines)
assert find(lines, "81002") == -1, "ActvPioneerCity 81002 已存在"
i = find(lines, "81001")
assert i > 0
r = lines[i].split("\t")
r[0] = "81002"
assert r[1] == OLD_TICKET, "外圈消耗道具非预期 %s" % r[1]
r[1] = NEW_TICKET          # 外圈消耗 = 周年寻宝券
r[3] = "101"               # 外圈奖励组
r[7] = "201"               # 内圈奖励组
r[8] = GRAND_PLACEHOLDER   # 大奖【待换·周年海妖主城皮未建】
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines + tail)
report.append("ActvPioneerCity OK: 81002（外圈消耗→1228 / 组101·201 / 大奖=%s【待换】）" % GRAND_PLACEHOLDER)

# ---------- 5. 门票阶梯 3 档 Pack + ChainPack 709 ----------
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
NEWPACKS = [("81323", "81320"), ("81324", "81321"), ("81325", "81322")]
for nid, sid in NEWPACKS:
    assert find(lines, nid) == -1, "Pack 已存在 " + nid
ins = []
for nid, sid in NEWPACKS:
    i = find(lines, sid)
    assert i > 0, "克隆源 Pack %s 缺失" % sid
    r = lines[i].split("\t")
    r[0] = nid
    r[13] = nid                               # content = 自身（照源结构）
    if len(r) > 35:
        r[35] = "周年寻宝门票特惠"              # c35 = dim.iap 主数据中文名
    ins.append("\t".join(r))
anchor = max(find(lines, s) for _, s in NEWPACKS)
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: 门票阶梯 3 档 81323/81324/81325（克隆 81320-322，主数据名已改）")

p = T("Pack__ChainPack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
assert find(lines, "709") == -1, "ChainPack 709 已存在"
i = find(lines, "708")
assert i > 0
r = lines[i].split("\t")
r[0] = "709"
r[1] = "周年寻宝门票特惠"
r[3] = "DK_img_Activity_anniv_hunt_icon"      # 写目标名待出图
r[4] = "81323|81324|81325"
if len(r) > 8:
    r[8] = ""                                 # 视频 DK：马戏的 circus_ticket 视频不带走
if len(r) > 9:
    r[9] = "26周年庆-门票阶梯礼包(克隆708结构,卖周年寻宝券1228,3档$19.99买后解锁下一档)"
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines + tail)
report.append("ChainPack OK: 709 周年寻宝门票特惠（3 档，视频 DK 已清空不带马戏的）")

# ---------- 6. AO 103103 / 103104 ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
for ao in ("103103", "103104"):
    assert find(lines, ao) == -1, "AO 已存在 " + ao
i101 = find(lines, "103101")
i102 = find(lines, "103102")
assert i101 > 0 and i102 > 0

r = lines[i101].split("\t")
r[0] = "103103"
r[1] = "26周年庆-周年寻宝(玩法复用拓荒者之城/ActvType=81)"
r[4] = "81002"
r[7] = "0"
r[13] = "40011"
r[20] = "2014"
r[21] = "DK_img_Activity_anniv_hunt_icon"
r[22] = "DK_img_Activity_anniversary_bg_2"
r[31] = ""                                        # ChainPackID：寻宝豪礼 10 档待数值过审
r[33] = "%s|1208" % NEW_TICKET
r[38] = "148"
r[44] = "%s,4200110|1208,4200111" % NEW_TICKET     # W4 末期，回收留着
r[51] = ""                                        # ActivityBoundPacks：绑的是马戏豪礼包，清空
row103103 = "\t".join(r)

r = lines[i102].split("\t")
r[0] = "103104"
r[1] = "26周年庆-门票阶梯礼包"
r[4] = "709"                                      # ContentID 与 ChainPackID 相等（照 103102 正例）
r[7] = "0"
r[21] = "DK_img_Activity_anniv_hunt_icon"
r[22] = "DK_img_Activity_anniversary_bg_2"
r[31] = "709"
r[38] = "148"
row103104 = "\t".join(r)

lines[i102 + 1:i102 + 1] = [row103103, row103104]
write(p, lines)
report.append("AO OK: 103103 外圈内圈（榜2014 / RuleTips40011 / c33=1228|1208 / 回收留着 / c31 与 c51 已清空）")
report.append("AO OK: 103104 门票阶梯（ContentID=709=ChainPackID，两者相等）")

# ---------- 7. ActvGroupSchedule：门票阶梯绑外圈内圈 ----------
p = T("ActvOnline__ActvGroupSchedule.tsv")
lines = read(p)
lines, tail = tail_split(lines)
have = {(ln.split("\t")[2], ln.split("\t")[4]) for ln in lines if len(ln.split("\t")) > 4}
assert ("103103", "103104") not in have
row = maxid(lines) + 1
lines.append("\t".join([str(row), "1", "103103", "26周年庆-周年寻宝",
                        "103104", "门票阶梯礼包", "0", "2", ""]))
write(p, lines + tail)
report.append("ActvGroupSchedule OK: 103104 ← 103103（DurationType=2）→ 门票阶梯**不提单**")

print("== 周年庆 批次8（W4 外圈内圈 + 门票阶梯）完成 ==")
for x in report:
    print("  +", x)
print("""
🔴 上线前必须换：ActvPioneerCity 81002 的 GrandRewardItemID = 81111（占位）
   应为「新周年海妖主城皮」，该皮未建 ID。且 81111 同时是 W1 巡游集市的皮肤 SKU，
   换成真海妖皮后这个重复自然解决 —— 换之前是已知重复，不是设计。

不在本批（任务书 §五 数值要过审）：
   AO 103103 的 c31 ChainPackID —— 马戏是 705「寻宝豪礼」10 档真金白银礼包，本批留空。
   门票阶梯 3 档沿用马戏价格档位（显示价 111 = $19.99），内容已按 1228 换算。

待出图：DK_img_Activity_anniv_hunt_icon（外圈内圈 + 门票阶梯共用入口图标）
""")
