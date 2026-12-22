# -*- coding: utf-8 -*-
"""万圣福箱池1（阿迪娜）批次1：外显件 + 代币 + 入口组 + 开箱本体 + 奖池 + 阶段奖 + 跨服榜 + 钥匙礼包

克隆源 = 26 周年庆福箱池1 凌霜的**现状终态**（origin/dev_festival @ 74eb5d18），数值/结构 1:1，
只换节日品牌件。对照表见同目录上级 `_换皮清单.md`。

占位口径（美术未到）：
  - 活动包装 DK（箱体/承托面/全屏背景/页签图标/hub 框/礼包图标/钥匙勋章图标）= 沿用周年件，逐条记入 `_换皮清单.md` §占位
  - 阿迪娜皮肤/头衔/头像框 DK = 直接写**目标名**（图在 KB，待 DK 注册卡落 client）
  - 视频 DK（开箱传说/至尊视频、AO 视频、皮肤视频）= 留空，不挂凌霜视频
"""
import sys
from hw_common import *

report = []

# ------------------------------------------------------------------ 1. Item
f = "Item__Item.tsv"
L = read(f)
NEW = [IT for IT in (KEY, MEDAL, IT_SKIN, IT_COMP, IT_FRAME, IT_T_RAD, IT_T_GOLD, IT_T_SILV)]
assert_absent(L, NEW, "Item")
rows = [
    clone_row(L, "1226", KEY, {1: "万圣夜钥匙", 3: "万圣夜钥匙，可开启万圣福箱，赢取珍稀奖励！", 10: ""}),
    clone_row(L, "1227", MEDAL, {1: "万圣纪念勋章", 3: "万圣夜的纪念勋章，可用于万圣活动商店兑换珍稀道具与外显。", 10: ""}),
]
insert_after(L, find_idx(L, "1233") if rows_where(L, 0, "1233") else find_idx(L, "1227"), rows)
rows = [
    clone_row(L, "5304302", IT_SKIN, {1: "月蚀猎装·阿迪娜", 2: "万圣节", 3: "使用后可获得阿迪娜皮肤——月蚀猎装。",
                                     8: SKIN_LEG + "|-1", 20: "DK_Img_C_H_22_Skin03"}),
    clone_row(L, "5304311", IT_COMP, {1: "月蚀猎装·高级皮肤", 2: "万圣节-至尊套装组件",
                                     3: "「月蚀猎装·阿迪娜」至尊套装组件。获得后自动解锁至尊形态皮肤。", 8: SKIN_SUP + "|-1"}),
    clone_row(L, "5304312", IT_FRAME, {1: "月蚀猎装·主题头像框", 2: "万圣节-至尊套装组件",
                                      3: "「月蚀猎装·阿迪娜」至尊套装组件。获得后自动解锁主题头像框。", 8: FRAME + "|-1",
                                      11: "通过万圣珍宝集市购买", 20: "DK_Img_Player_AvatarFrame_hw_adina_supreme"}),
]
insert_after(L, find_idx(L, "5302202"), rows)
rows = []
for nid, sid, tid, tier, cn in ((IT_T_RAD, "82012", T_RAD, "radiant", "璀璨"),
                                (IT_T_GOLD, "82014", T_GOLD, "gold", "黄金"),
                                (IT_T_SILV, "82015", T_SILV, "silver", "白银")):
    rows.append(clone_row(L, sid, nid, {1: "月蚀·%s冠（头衔）" % cn, 2: "道具-万圣节",
                                        3: "使用后可获得传说级头衔。万圣福箱排行榜的荣耀印记，%s档。" % cn,
                                        8: tid + "|-1", 11: "万圣福箱排行榜获取",
                                        20: "DK_icon_global_halloweentitle_adina_" + tier}))
insert_after(L, find_idx(L, "82023"), rows)
write(f, L)
report.append("Item +8: %s" % ",".join(NEW))

# ------------------------------------------------------------------ 2. HeroSkin
f = "Hero__HeroSkin.tsv"
L = read(f)
assert_absent(L, [SKIN_LEG, SKIN_SUP], "HeroSkin")
leg = clone_row(L, "104302", SKIN_LEG, {
    1: "节庆-万圣", 2: "月蚀猎装·阿迪娜", 3: "1022",
    5: "DK_Img_C_H_22_Skin03", 6: "DK_Role_F_22_Skin03", 8: "DK_Role_BlackGirl", 9: "DK_Role_C_22_Skin03",
    11: IT_SKIN, 20: ""})
sup = clone_row(L, "104303", SKIN_SUP, {
    1: "节庆-万圣-至尊进阶", 2: "月蚀猎装·阿迪娜·至尊", 3: "1022",
    5: "DK_Img_C_H_22_Skin04", 6: "DK_Role_F_22_Skin04", 8: "DK_Role_BlackGirl", 9: "DK_Role_C_22_Skin04",
    17: "DK_img_heros_card_skin_title_supreme_adina", 19: "DK_img_heros_card_skin_frame_adina_102204", 20: "",
    22: SKIN_LEG, 23: "%s|%s|%s" % (IT_COMP, IT_FRAME, IT_T_RAD),
    24: "DK_img_heros_card_skin_bg_adina_102204",
    25: "DK_img_heroclub_adina_102204_interact_drink_locked_firstframe",
    26: "DK_img_heroclub_adina_102204_interact_whisper_locked_firstframe",
    27: "DK_img_heroclub_adina_102204_interact_intimate_locked_firstframe",
    28: "DK_img_heroclub_adina_102204_interact_frame_bg"})
insert_after(L, find_idx(L, "102202"), [leg, sup])
write(f, L)
report.append("HeroSkin +2: 102203 传奇 / 102204 至尊（AdvanceCost=%s|%s|%s）" % (IT_COMP, IT_FRAME, IT_T_RAD))

# ------------------------------------------------------------------ 3. PlayerTitle + AvatarFrame
f = "PlayerTitle__PlayerTitle.tsv"
L = read(f)
assert_absent(L, [T_RAD, T_GOLD, T_SILV], "PlayerTitle")
rows = []
for nid, sid, tier, cn in ((T_RAD, "108", "radiant", "璀璨"), (T_GOLD, "110", "gold", "黄金"), (T_SILV, "111", "silver", "白银")):
    rows.append(clone_row(L, sid, nid, {1: "月蚀·%s冠" % cn, 2: "DK_img_Activity_hw_title_adina_" + tier,
                                        5: "万圣福箱排行榜获取", 6: "DK_icon_global_halloweentitle_adina_" + tier}))
insert_after(L, find_idx(L, "113"), rows)
write(f, L)

f = "Personalize__PersonalizeAvatarFrameCfg.tsv"
L = read(f)
assert_absent(L, [FRAME], "AvatarFrame")
insert_after(L, find_idx(L, "10095"), [clone_row(L, "10094", FRAME, {
    4: "DK_Img_Player_AvatarFrame_hw_adina_supreme", 5: "万圣庆典获取", 9: "月蚀猎环"})])
write(f, L)
report.append("PlayerTitle +3: 114/115/116 · AvatarFrame +1: 10096")

# ------------------------------------------------------------------ 4. ActvGroup hub
f = "ActvOnline__ActvGroup.tsv"
L = read(f)
assert_absent(L, [HUB], "ActvGroup")
insert_after(L, find_idx(L, "148"), [clone_row(L, "148", HUB, {2: "万圣狂欢"})])   # 框/图标暂沿用周年件
write(f, L)
report.append("ActvGroup +1: 149 万圣狂欢（美术占位=周年148整套）")

# ------------------------------------------------------------------ 5. RuleTips
f = "RuleTips__RuleTips.tsv"
L = read(f)
assert_absent(L, ["16066"], "RuleTips")
insert_after(L, find_idx(L, "16065"), [clone_row(L, "16061", "16066", {
    2: "万圣福箱",
    3: ("<color=#18962D>【万圣福箱：月蚀猎魔】</color>\\n"
        "<color=#18962D>【活动介绍】</color>\\n"
        "1.活动期间，可消耗【万圣夜钥匙】进行开箱，获得随机奖励。\\n"
        "2.每次开箱必定额外获得1枚【万圣纪念勋章】，可在万圣珍宝集市兑换道具与外显。\\n"
        "3.累计开箱达到指定次数，可领取对应的阶段奖励。\\n"
        "4.活动结束后，未使用的【万圣夜钥匙】将转化为资源。")})])
write(f, L)
report.append("RuleTips +1: 16066（补写「每次必得1勋章」，对应客诉 AI-40339 描述缺口）")

# ------------------------------------------------------------------ 6. Reward（阶段奖 14 组 + 榜奖 8 组 + 钥匙包 18 组）
f = "Reward__Reward.tsv"
L = read(f)
STAGE_SRC = ["62001", "62002", "63201", "62003", "63202", "62004", "62005", "63203",
             "62006", "63204", "62007", "63205", "63206", "62205"]      # 1017 组按 NeedTime 升序
STAGE_MAP = {s: str(66001 + i) for i, s in enumerate(STAGE_SRC)}
RANK_SRC = ["622%02d" % i for i in range(11, 19)]
RANK_MAP = {s: str(66021 + i) for i, s in enumerate(RANK_SRC)}
ANCHOR_PACK = ["130063", "130064", "130065", "130066", "130067"]
ANCHOR_NEW = ["130086", "130087", "130088", "130089", "130090"]
ANCHOR_GRP_SRC = ["207120", "207121", "207122", "207123", "207124"]
ANCHOR_GRP_MAP = {s: str(212021 + i) for i, s in enumerate(ANCHOR_GRP_SRC)}
CHAIN_SRC = ["211109", "211110", "211111", "211112", "211113", "211114", "211115",
             "211116", "211117", "211118", "211119", "211120", "211121"]
CHAIN_MAP = {s: str(212001 + i) for i, s in enumerate(CHAIN_SRC)}
ALL_GRP = {}
ALL_GRP.update(STAGE_MAP); ALL_GRP.update(RANK_MAP); ALL_GRP.update(ANCHOR_GRP_MAP); ALL_GRP.update(CHAIN_MAP)
assert_absent(L, ALL_GRP.values(), "Reward 组", col=1)
seq = 16107000          # 万圣福箱专用段 16107000-16107999（三分支并集查空；全表 max+1 会撞 dev/dev_festival_10 的 41xxxxxx 段）
assert_absent(L, range(16107000, 16108000), "Reward 行id段")
seq0 = seq
out = []
for s, d in ALL_GRP.items():
    rows, seq = clone_reward_group(L, s, d, seq, ITEM_MAP, NOTE_MAP)
    out += rows
append_tail(L, out)
assert_reward_group_sane(L, ALL_GRP.values())
write(f, L)
report.append("Reward +%d 组 / %d 行（行 id %d-%d）" % (len(ALL_GRP), len(out), seq0, seq - 1))

# ------------------------------------------------------------------ 7. RankCfg + Slot
f = "Rank__RankCfg.tsv"
L = read(f)
assert_absent(L, ["2025"], "RankCfg")
insert_after(L, find_idx(L, "2024"), [clone_row(L, "2010", "2025", {1: "活动-26万圣节-福箱池1(阿迪娜)-全服积分排名"})])
write(f, L)
f = "Rank__RankRewardSlotCfg.tsv"
L = read(f)
new_slot = [str(1005132 + i) for i in range(8)]
assert_absent(L, new_slot, "RankRewardSlot")
rows = []
for i, sid in enumerate(range(1005108, 1005116)):
    r = L[find_idx(L, str(sid))].split("\t")
    assert r[1] == "2010"
    r[0], r[1], r[4] = new_slot[i], "2025", RANK_MAP[r[4]]
    r[5] = "26万圣节-福箱池1(阿迪娜)-全服积分排名"
    rows.append("\t".join(r))
insert_after(L, find_idx(L, "1005131"), rows)
write(f, L)
report.append("RankCfg +1: 2025 · Slot +8: 1005132-1005139")

# ------------------------------------------------------------------ 8. ActvCrafting 三表
f = "ActvCrafting__ActvCrafting.tsv"
L = read(f)
assert_absent(L, ["1520"], "ActvCrafting")
insert_after(L, find_idx(L, "1519"), [clone_row(L, "1518", "1520", {
    1: KEY, 3: MEDAL, 4: "119", 5: "1019", 10: "26万圣节-万圣福箱-池1(阿迪娜 W1-W2)",
    11: "", 12: "", 13: SKIN_SUP})])       # 7/8/9 箱体/承托面 = 周年凌霜件占位
write(f, L)

f = "ActvCrafting__ActvCraftingReward.tsv"
L = read(f)
new = [str(11901 + i) for i in range(10)]
assert_absent(L, new, "CraftingReward")
rows = []
for i, sid in enumerate(range(11701, 11711)):
    r = L[find_idx(L, str(sid))].split("\t")
    assert r[1] == "117"
    r[0], r[1] = new[i], "119"
    if r[2] in ITEM_MAP:
        r[2], r[3] = ITEM_MAP[r[2]][0], ITEM_MAP[r[2]][1].replace("（基础皮肤·可穿）", "(核心大奖)")
        if r[2] == MEDAL:
            r[3] = "万圣勋章"
    rows.append("\t".join(r))
insert_after(L, find_idx(L, "11810"), rows)
write(f, L)

f = "ActvCrafting__ActvCraftingOtherReward.tsv"
L = read(f)
src_idx = rows_where(L, 1, "1017")
assert len(src_idx) == 14
new = [str(10332 + i) for i in range(14)]
assert_absent(L, new, "CraftingOtherReward")
rows = []
for i, ix in enumerate(sorted(src_idx, key=lambda j: int(L[j].split("\t")[3]))):
    r = L[ix].split("\t")
    r[0], r[1], r[2] = new[i], "1019", STAGE_MAP[r[2]]
    rows.append("\t".join(r))
insert_after(L, max(rows_where(L, 1, "1018") + src_idx), rows)
write(f, L)
report.append("ActvCrafting 1520 · 奖池组119(11901-11910) · 阶段奖组1019(10332-10345)")

# ------------------------------------------------------------------ 9. Pack（锚点 5 + 连锁 13）+ ChainPack 716
f = "Pack__Pack.tsv"
L = read(f)
assert_absent(L, ANCHOR_NEW + list(CHAIN_MAP.values()), "Pack")
rows = []
for s, d in zip(ANCHOR_PACK, ANCHOR_NEW):
    r = L[find_idx(L, s)].split("\t")
    assert r[11] == "101031", "锚点包 %s ContentID 不是 101031" % s
    r[0], r[11], r[13] = d, "101041", ANCHOR_GRP_MAP[r[13]]
    r[2] = r[2].replace("26周年庆-庆典钥匙", "26万圣节-万圣夜钥匙")
    r[35] = "万圣夜钥匙礼包"
    rows.append("\t".join(r))
insert_after(L, find_idx(L, "130083"), rows)
rows = []
for s in CHAIN_SRC:
    r = L[find_idx(L, s)].split("\t")
    assert r[13] == s, "连锁包 %s Content 不自指" % s
    r[0] = r[13] = CHAIN_MAP[s]
    tier = r[2].split("-")[-1].replace("（新增$99.99特殊投放档）", "").replace("（新增免费档）", "")
    r[2] = "26万圣节-福箱连锁-" + tier
    r[35] = r[35].replace("周年庆典钥匙", "万圣夜钥匙").replace("周年", "万圣")
    rows.append("\t".join(r))
append_tail(L, rows)
write(f, L)

f = "Pack__ChainPack.tsv"
L = read(f)
assert_absent(L, ["716"], "ChainPack")
r = L[find_idx(L, "711")].split("\t")
r[0], r[1] = "716", "万圣福箱连锁"
r[4] = "|".join(CHAIN_MAP[x] for x in r[4].split("|"))
r[9] = "26万圣节-万圣福箱连锁（克隆 ChainPack 711 周年福箱连锁，档位与内容 1:1，钥匙换 1234）"
insert_after(L, find_idx(L, "715"), ["\t".join(r)])
write(f, L)
report.append("Pack +18: 锚点 130086-130090 / 连锁 212001-212013 · ChainPack 716")

# ------------------------------------------------------------------ 10. ActvOnline 开箱本体
f = "ActvOnline__ActvOnline.tsv"
L = read(f)
assert_absent(L, ["101041"], "ActvOnline")
insert_after(L, find_idx(L, "101040"), [clone_row(L, "101031", "101041", {
    1: "26万圣节-万圣福箱-池1(阿迪娜 W1-W2)", 2: "万圣福箱",
    3: "开启万圣福箱，有机会赢取万圣至尊外显！", 4: "1520", 13: "16066", 20: "2025",
    31: "716", 33: KEY, 38: HUB, 50: ""})])     # 21/22 页签图标+全屏背景 = 周年凌霜件占位
write(f, L)
report.append("ActvOnline +1: 101041 万圣福箱（CID1520/Rank2025/Chain716/Rule16066/hub149/TC=0 走 iGame）")

print("\n".join(report))
