# -*- coding: utf-8 -*-
"""周年庆换皮 批次1：货币道具 1226-1229 + ActvGroup 147 + 福箱开箱 ×2(AO 101031/101032)
克隆马戏源行，字段级替换；LF 写盘；写前断言目标 ID 不存在。
数值一律沿用马戏基线（待用户过审），奖池大奖位用占位并在备注标【待换】。

基线 = origin/dev_festival @ 74da3fa8（2026-08-24 dev 合入后）。
本版相对首版改了 4 个撞号常量：RuleTips 16053→16061 / Item 82008→82012（batch1b）/
Reward 行 id 16011000→16102000 / AO GroupId 114→148。判空闲口径=dev 与 dev_festival 都空。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda name: os.path.join(REPO, "tsv", name)

ITEM   = T("Item__Item.tsv")
GRP    = T("ActvOnline__ActvGroup.tsv")
AO     = T("ActvOnline__ActvOnline.tsv")
CRAFT  = T("ActvCrafting__ActvCrafting.tsv")
CRW    = T("ActvCrafting__ActvCraftingReward.tsv")
CORW   = T("ActvCrafting__ActvCraftingOtherReward.tsv")
RANK   = T("Rank__RankCfg.tsv")
RULE   = T("RuleTips__RuleTips.tsv")
REWARD = T("Reward__Reward.tsv")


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


def find_last_of_col(lines, col, val):
    """返回 col 列等于 val 的最后一行下标（用于把新组插在同类块之后）"""
    hit = -1
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > col and f[col] == val:
            hit = i
    return hit


def assert_absent(lines, ids, tag):
    for x in ids:
        assert find(lines, x) == -1, "%s 已存在: %s" % (tag, x)


def tail_split(lines):
    """摘掉末尾空行，返回 (lines, tail)"""
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


report = []

# ============================================================
# 1. Item：1226 周年钥匙(克隆1209马戏门票) / 1227 周年勋章(克隆1210马戏勋章)
#    1228 周年寻宝券(克隆1207) / 1229 周年邀请函(克隆1213)
# ============================================================
lines = read(ITEM)
assert_absent(lines, ["1226", "1227", "1228", "1229"], "Item")
src = {k: find(lines, k) for k in ("1209", "1210", "1207", "1213")}
for k, v in src.items():
    assert v > 0, "Item 源行缺失 " + k

NEW_ITEMS = [
    # 新ID, 源ID, 中文名, 中文描述
    ("1226", "1209", "周年钥匙", "周年福箱的开启钥匙，可开启周年福箱赢取珍稀奖励！"),
    ("1227", "1210", "周年勋章", "周年盛宴的纪念勋章，可用于周年珍宝集市兑换珍稀道具与外显。"),
    ("1228", "1207", "周年寻宝券", "周年寻宝的入场券，可用于转动外圈赢取奖励。"),
    ("1229", "1213", "周年邀请函", "周年盛宴的邀请函，可用于拜访酒馆赢取珍稀奖励。"),
]
new_rows = []
for nid, sid, cn_name, cn_desc in NEW_ITEMS:
    r = lines[src[sid]].split("\t")
    r[0], r[1], r[3] = nid, cn_name, cn_desc
    r[10] = ""  # ObtainID：获取途径按周年活动另配，禁带马戏的
    new_rows.append("\t".join(r))
anchor = max(src.values())
lines[anchor + 1:anchor + 1] = new_rows
write(ITEM, lines)
report.append("Item OK: 1226/1227/1228/1229 (ObtainID 已清空待周年活动落地后补)")

# ============================================================
# 2. ActvGroup 147「周年巡航」（大富翁子 hub，克隆 146 尼罗航行）
#    主 hub = 块B 的 148「周年狂欢」（batch1c 逐字搬入），不用 114
#    ⚠️ 新基线(74da3fa8)上 146=尼罗航行 / 145=珠宝女王，号段跟旧基线不同
# ============================================================
lines = read(GRP)
assert_absent(lines, ["147"], "ActvGroup")
assert find(lines, "114") > 0, "ActvGroup 114 周年盛宴 不存在，台账假设失效"
i146 = find(lines, "146")
assert i146 > 0, "ActvGroup 146(尼罗航行) 不存在，克隆源失效"
r114 = lines[find(lines, "114")].split("\t")
r = lines[i146].split("\t")
r[0], r[2] = "147", "周年巡航"
r[3] = "DK_img_Activity_anniv_voyage_hud_icon"     # 写周年目标名（块B D1 决定：不沿用通用/马戏图占位）
for c in (5, 6, 7, 8, 9, 10):                      # 边框/页签沿用 114 周年盛宴整套已有美术
    if len(r) > c and len(r114) > c:
        r[c] = r114[c]
lines[i146 + 1:i146 + 1] = ["\t".join(r)]
write(GRP, lines)
report.append("ActvGroup OK: 147 周年巡航（克隆146尼罗航行；边框沿用114美术；入口图标写目标名待出图）")

# ============================================================
# 3. RuleTips 16061（福箱规则，禁共用马戏 16043）
#    ⚠️ 原定 16053 在新基线上已被占（dev/dev_festival 双分支都占）
# ============================================================
lines = read(RULE)
assert_absent(lines, ["16061"], "RuleTips")
i16043 = find(lines, "16043")
assert i16043 > 0
r = lines[i16043].split("\t")
r[0] = "16061"
r[2] = "周年福箱"
r[3] = ("<color=#18962D>【周年福箱：星辉启幕】</color>\\n"
        "<color=#18962D>【活动介绍】</color>\\n"
        "1.活动期间，可消耗【周年钥匙】进行开箱，获得随机奖励。\\n"
        "2.累计开箱达到指定次数，可领取对应的阶段奖励。\\n"
        "3.活动结束后，未使用的【周年钥匙】将转化为资源。")
lines[i16043 + 1:i16043 + 1] = ["\t".join(r)]
write(RULE, lines)
report.append("RuleTips OK: 16061 周年福箱（逐条改语义，未照抄马戏）")

# ============================================================
# 4. RankCfg 2010-2013（福箱两池 × 跨服/本服）
# ============================================================
lines = read(RANK)
assert_absent(lines, ["2010", "2011", "2012", "2013"], "RankCfg")
i2003, i2006 = find(lines, "2003"), find(lines, "2006")
assert i2003 > 0 and i2006 > 0
mk = []
for nid, sid, memo in (("2010", "2003", "活动-26周年庆-福箱池1-全服积分排名"),
                       ("2011", "2006", "活动-26周年庆-福箱池1-本服积分排名"),
                       ("2012", "2003", "活动-26周年庆-福箱池2-全服积分排名"),
                       ("2013", "2006", "活动-26周年庆-福箱池2-本服积分排名")):
    r = lines[find(lines, sid)].split("\t")
    r[0], r[1] = nid, memo
    mk.append("\t".join(r))
anchor = max(i2003, i2006)
lines[anchor + 1:anchor + 1] = mk
write(RANK, lines)
report.append("RankCfg OK: 2010/2011(池1 跨服/本服) 2012/2013(池2)")

# ============================================================
# 5. Reward：福箱阶段奖 31200-31210(池1) / 31220-31230(池2)
#    结构照马戏 1016 组（30940-30946 勋章 7 档 + 30947/48/49/58 纪念卡 4 档）
#    ★数值 = 马戏基线，待用户过审
# ============================================================
lines = read(REWARD)
lines, tail = tail_split(lines)
exist_groups = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
MEDAL_STEPS = [50, 100, 200, 400, 800, 1600, 3000]      # 勋章阶段奖（马戏基线）
CARD_STEPS = [4, 6, 8, 10]                               # 纪念卡阶段奖（马戏基线）
POOLS = [
    # 池号, RewardID 起点, 勋章道具, 纪念卡道具, 备注
    (1, 62001, "1227", "180084", "周年凌霜卡(dev_festival=月下定心;★与马戏鎏金魅影ID冲突见台账)"),
    (2, 62101, "1227", "180087", "周年柳柳卡(周年私誓)"),
]
rid = 16102000   # 新基线 Reward 真 max=16101001；块A 分段 16102000-16102999
new = []
for pool, base, medal, card, memo in POOLS:
    for k, amt in enumerate(MEDAL_STEPS):
        g = str(base + k)
        assert g not in exist_groups, "Reward组已存在 " + g
        new.append("\t".join([str(rid), g, "1", medal, "周年勋章", str(amt), "", "1", "10000",
                              "", "", "", "", "", str(rid)]))
        rid += 1
    for k, amt in enumerate(CARD_STEPS):
        g = str(base + 10 + k)
        assert g not in exist_groups, "Reward组已存在 " + g
        new.append("\t".join([str(rid), g, "1", card, memo, str(amt), "", "1", "10000",
                              "", "", "", "", "", str(rid)]))
        rid += 1
lines.extend(new)
write(REWARD, lines + tail)
report.append("Reward OK: 62001-62007/62011-62014(池1) 62101-62107/62111-62114(池2)，行id 16102000+ 连续新块")

# ============================================================
# 6. ActvCraftingOtherReward 1017/1018（阶段门槛，11 档，马戏基线）
# ============================================================
lines = read(CORW)
lines, tail = tail_split(lines)
exist = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
assert "1017" not in exist and "1018" not in exist, "OtherRewardGroup 1017/1018 已存在"
NEED = [50, 150, 300, 500, 750, 1000, 1500, 2000, 2500, 3000, 4000]   # 开箱累计次数（马戏基线）
rowid = 10300
new = []
for grp, base in (("1017", 62001), ("1018", 62101)):
    # 前 7 档发勋章(base+0..6)，后 4 档发纪念卡(base+10..13)
    rewards = [base + i for i in range(7)] + [base + 10 + i for i in range(4)]
    for need, rw in zip(NEED, rewards):
        new.append("\t".join([str(rowid), grp, str(rw), str(need)]))
        rowid += 1
lines.extend(new)
write(CORW, lines + tail)
report.append("ActvCraftingOtherReward OK: 1017/1018 各 11 档（门槛=马戏基线 50~4000）")

# ============================================================
# 7. ActvCraftingReward 117/118（开箱奖池，克隆马戏组 116）
#    大奖位(SReward=1)用占位并标【待换】——凌霜皮/柳柳二周年皮 ID 未建
# ============================================================
lines = read(CRW)
lines, tail = tail_split(lines)
src_rows = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 1 and ln.split("\t")[1] == "116"]
assert src_rows, "找不到马戏奖池组 116"
exist = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
assert "117" not in exist and "118" not in exist, "CraftingReward 117/118 已存在"
new = []
# 大奖位：池1 = 已建成的 鎏金纪年·凌霜(Item 5304302 / HeroSkin 104302)
#         池2 = 柳柳二周年皮未建 → 暂用已存在的柳柳周年纪念卡 180087 顶位并标【待换】
#         （不留马戏琥珀皮 5300901，避免误发别节日外显——must-check 皮肤大奖铁律）
GRAND = {"117": ("5304302", "鎏金纪年·凌霜(核心大奖)"),
         "118": ("180087", "【待换·柳柳二周年皮未建】暂置周年私誓纪念卡")}
new = []
for grp, rid_base in (("117", 11700), ("118", 11800)):
    for k, sr in enumerate(src_rows):
        r = list(sr)
        r[0] = str(rid_base + k + 1)
        r[1] = grp
        if r[2] == "1210":                 # 马戏勋章 → 周年勋章
            r[2] = "1227"
            r[3] = "周年勋章"
        if r[2] == "5300901":              # 马戏核心大奖 → 周年大奖
            r[2], r[3] = GRAND[grp]
        new.append("\t".join(r))
lines.extend(new)
write(CRW, lines + tail)
report.append("ActvCraftingReward OK: 117/118 各 %d 行（勋章→1227；池1大奖=5304302 鎏金纪年·凌霜，池2大奖占位待换）" % len(src_rows))

# ============================================================
# 8. ActvCrafting 1518/1519
# ============================================================
lines = read(CRAFT)
lines, tail = tail_split(lines)
assert_absent(lines, ["1518", "1519"], "ActvCrafting")
i1517 = find(lines, "1517")
assert i1517 > 0
mk = []
for cid, rwg, org, rank, memo in (("1518", "117", "1017", "2011", "26周年庆-周年福箱-池1(凌霜 W1-W2)"),
                                  ("1519", "118", "1018", "2013", "26周年庆-周年福箱-池2(柳柳 W3-W4)")):
    r = lines[i1517].split("\t")
    r[0] = cid
    r[1] = "1226"       # Consume 周年钥匙
    r[3] = "1227"       # Product 周年勋章
    r[4] = rwg
    r[5] = org
    r[6] = rank
    r[7] = "DK_img_Activity_anniversary_box_1"   # 复用 25 周年箱体图（占位·新图出了再换）
    r[8] = "DK_img_Activity_anniversary_box_2"
    if len(r) > 10:
        r[10] = memo
    mk.append("\t".join(r))
lines[i1517 + 1:i1517 + 1] = mk
write(CRAFT, lines + tail)
report.append("ActvCrafting OK: 1518/1519（消耗1226/产出1227，箱体图复用 anniversary_box_1/2 占位）")

# ============================================================
# 9. ActvOnline 101031/101032
# ============================================================
lines = read(AO)
lines, tail = tail_split(lines)
assert_absent(lines, ["101031", "101032"], "AO")
i101026 = find(lines, "101026")
assert i101026 > 0
mk = []
SPEC = [
    # AO, ContentID, 跨服榜, 备注, 回收(末期才配)
    ("101031", "1518", "2010", "26周年庆-周年福箱-池1(凌霜 W1-W2)", ""),
    ("101032", "1519", "2012", "26周年庆-周年福箱-池2(柳柳 W3-W4)", "1226,2022"),
]
for aid, cid, rank, memo, recycle in SPEC:
    r = lines[i101026].split("\t")
    r[0] = aid
    r[1] = memo
    r[4] = cid
    r[7] = "0"                  # TimeCycle 全填 0，排期靠 iGame 部署
    r[13] = "16061"             # RuleTips 周年专属
    r[20] = rank
    r[21] = "DK_img_Activity_anniversary_icon_9"   # 占位·周年福箱专属图标待出
    r[22] = "DK_img_Activity_anniversary_bg_2"     # 占位·周年福箱背景待出
    r[31] = ""                  # ChainPackID：周年福箱连锁链待建(711)，先留空
    r[33] = "1226"              # TopResource 顶部资源 = 周年钥匙
    r[38] = "148"               # GroupId = 块B 主 hub「周年狂欢」(batch1c 逐字搬入)
    r[44] = recycle             # ItemRecycle：只末期配
    r[50] = ""                  # DK_Video：马戏是琥珀皮视频，周年视频待出
    mk.append("\t".join(r))
lines[i101026 + 1:i101026 + 1] = mk
write(AO, lines + tail)
report.append("AO OK: 101031/101032（TC=0 / RuleTips 16061 / c33=1226 / hub=148 / 回收只配 101032）")

print("== 周年庆 批次1 完成 ==")
for x in report:
    print("  +", x)
print("""
待补（本批次故意留空，见 ID 台账 §六）：
  - AO c31 ChainPackID（福箱连锁链 711）：礼包/ROI 需过审后配
  - AO c21/c22 活动图标与背景：现用 114 周年盛宴通用图占位
  - ActvCraftingReward 大奖位 5300901：周年核心大奖 ID 未建
  - 阶段奖数值 / 奖池权重：全部沿用马戏基线，待用户过审
""")
