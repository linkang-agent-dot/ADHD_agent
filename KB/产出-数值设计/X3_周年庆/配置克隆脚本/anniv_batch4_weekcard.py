# -*- coding: utf-8 -*-
"""周年庆 块B 批次4：节日周卡（任务书 §三-12，仅 W2 一期）

克隆源 = 马戏 AO 109101 / ActvWeeklyCard 61001 全套。

⚠️ 与任务书的一处偏差（有据）：任务书写「马戏 109101 原位改先例」，本批**改为新建**。
   依据：服务端 ActivityMeta.WeeklyCard.cs 第 26 行按 `activityCfg.ContentID` 查
   `CActvWeeklyCardTier.Instance.ContentTierIds`，全链路泛型；客户端 grep 109101/61001
   零硬编码。→ 新建 ContentID 61002 完全可行，且不必去动马戏那张还在线上的表
   （原位改要卡「马戏下线后才能改」的时间闸门，深海→马戏那次就是这么挂账的）。

新 ID：
   AO 109102 / ActvWeeklyCard 61002 / Tier 6100201-04
   Pack 2026114-2026117（$9.99/$19.99/$29.99/$49.99，与马戏同价位）
   Reward 购买即得 826305-826308 / 自选池 826341-826370（3 档 ×10 坑）

数值：马戏 1:1，只换道具 —— 1209 马戏门票→1226 周年庆典券、1207 马戏团寻宝券→1228 周年寻宝券。
   ★任务书点名的坑：这两个道具在自选池里是**两个不同的坑**（坑1 券×6/12/18，坑4 寻宝券×1/2/3），
    价值差 6-8 倍，克隆时绝不能塌成同一个。本批用 MAP_ALL 逐 ItemID 映射，跑完有断言复核。

★ MailID：马戏 109101 是空的（违反 feedback_x3_actv_mailid_check「除 ActvType=8 外必填 101109」），
   本批新行补上 101109，不继承这个漏配。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

TIERS = (
    # (src_tier_id, dst_tier_id, src_pack, dst_pack, src_buy, dst_buy, src_pool_base, dst_pool_base)
    ("6100101", "6100201", "2026101", "2026114", "826301", "826305", 826311, 826341),
    ("6100102", "6100202", "2026102", "2026115", "826302", "826306", 826321, 826351),
    ("6100103", "6100203", "2026103", "2026116", "826303", "826307", 826331, 826361),
    ("6100104", "6100204", "2026104", "2026117", "826304", "826308", None, None),
)

# ---- 1. Reward：购买即得 826305-08 + 自选池 826341-370 ----
f = "Reward__Reward.tsv"
lines = read(f)
new_groups = [t[5] for t in TIERS] + [str(826341 + i) for i in range(30)]
assert_absent(lines, new_groups, "Reward组", col=1)
seq = reward_seq(lines)
out = []
for _, _, _, _, sbuy, dbuy, spool, dpool in TIERS:
    rows, seq = clone_reward_group(lines, sbuy, dbuy, seq, None, None)   # 钻石+VIP，无节日道具
    out += rows
    if spool is None:
        continue
    for i in range(10):
        rows, seq = clone_reward_group(lines, spool + i, dpool + i, seq, MAP_ALL, None)
        out += rows
append_block(f, lines, out)
print("Reward OK: 购买即得4组 + 自选池30组，共%d行 seq..%d" % (len(out), seq - 1))

# ---- 2. Pack 2026114-2026117 ----
f = "Pack__Pack.tsv"
lines = read(f)
assert_absent(lines, [t[3] for t in TIERS], "Pack")
rows = []
for _, _, spack, dpack, _, dbuy, _, _ in TIERS:
    r = list(lines[find_idx(lines, spack)].split("\t"))
    r[0] = dpack
    r[13] = dbuy                     # Content = 购买即得奖励组
    rows.append("\t".join(r))
anchor = find_idx(lines, "2026113")
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("Pack OK: 2026114-2026117（价位/Tag/GuildGift 照马戏；Name 沿用通用「基础/进阶/至尊/全包周卡」）")

# ---- 3. ActvWeeklyCard 61002 ----
f = "ActvWeeklyCard__ActvWeeklyCard.tsv"
lines = read(f)
assert_absent(lines, [61002], "ActvWeeklyCard")
r = list(lines[find_idx(lines, 61001)].split("\t"))
r[0] = "61002"
lines.insert(find_idx(lines, 61001) + 1, "\t".join(r))
write(f, lines)
print("ActvWeeklyCard OK: 61002 (7天/每日自选4/池10)")

# ---- 4. ActvWeeklyCardTier 6100201-04 ----
f = "ActvWeeklyCard__ActvWeeklyCardTier.tsv"
lines = read(f)
assert_absent(lines, [t[1] for t in TIERS], "WeeklyCardTier")
rows = []
for stier, dtier, _, dpack, _, dbuy, _, dpool in TIERS:
    r = list(lines[find_idx(lines, stier)].split("\t"))
    r[0] = dtier
    r[1] = "61002"
    r[3] = dpack
    r[4] = dbuy
    if r[5]:                          # UnlockTierIds（全包档解锁前三档）
        r[5] = "|".join(t[1] for t in TIERS[:3])
    if r[6]:                          # PoolRewards
        r[6] = "|".join(str(dpool + i) for i in range(10))
    rows.append("\t".join(r))
anchor = find_idx(lines, "6100104")
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("WeeklyCardTier OK: 6100201-04")

# ---- 5. AO 109102 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [109102], "AO")
r = list(lines[find_idx(lines, 109101)].split("\t"))
r[0] = "109102"
r[1] = "26周年庆-节日周卡(W2)"
r[4] = "61002"
r[17] = "101109"                                        # ★马戏源行漏配，此处补
# ★周卡背景**不新出**，复用去年周年庆真件（用户 2026-08-25 定「旧的复用就行」）。
#   选 bg_18（蓝白鎏金飞艇+金币宝箱+八芒星，压中色板锚）。同尺寸 540×500 的另外三张为什么不选：
#   bg_5 蛋糕上插着大大的「1」（去年一周年，今年二周年）/ bg_6 已被酒馆占 / bg_7 酒馆女招待街景偏暖棕。
#   ⚠️ 一度写成 `DK_img_Activity_deepsea_weekcard_bg` —— 那个 DK **全仓根本不存在**
#      （只有马戏的 circus_weekcard_bg 注册过），运行时是一片空白且导表不报错。
r[22] = "DK_img_Activity_anniversary_bg_18"
r[38] = GROUP
lines.insert(find_idx(lines, 109101) + 1, "\t".join(r))
write(f, lines)
print("AO OK: 109102 (CID61002, GroupId=%s, MailID=101109 已补)" % GROUP)

# ---- 6. i18n：全部照抄马戏同位 key 的 16 语（名字本来就是通用词，零新译文风险）----
t = I18n()


def copy16(src_key, dst_key):
    l = t.langs_of(src_key)
    assert l, "源 i18n key 缺失: " + src_key
    t.add(dst_key, l)


copy16("TXT_ActvOnline_ActvName_109101", "TXT_ActvOnline_ActvName_109102")
copy16("TXT_ActvOnline_ActvDesc_109101", "TXT_ActvOnline_ActvDesc_109102")
for _, _, spack, dpack, _, _, _, _ in TIERS:
    for field in ("Name", "Desc", "Tag"):
        sk = "TXT_Pack_%s_%s" % (field, spack)
        if t.langs_of(sk):
            copy16(sk, "TXT_Pack_%s_%s" % (field, dpack))
t.flush()

# ---- 7. 收工断言：自选池道具映射复核（任务书点名的 1207/1209 塌坑防线）----
R = read("Reward__Reward.tsv")
pool = {}
for ln in R:
    fl = ln.split("\t")
    if len(fl) > 5 and fl[1].isdigit() and 826341 <= int(fl[1]) <= 826370:
        pool.setdefault(fl[1], []).append((fl[3], fl[5]))
assert len(pool) == 30, "自选池组数不对: %d" % len(pool)
key_slots = sorted(int(g) for g, v in pool.items() if v[0][0] == IT_KEY)
hunt_slots = sorted(int(g) for g, v in pool.items() if v[0][0] == IT_HUNT)
print("复核 · 庆典券(1226)坑:", key_slots, "→", [pool[str(g)][0][1] for g in key_slots])
print("复核 · 寻宝券(1228)坑:", hunt_slots, "→", [pool[str(g)][0][1] for g in hunt_slots])
assert key_slots == [826341, 826351, 826361], "庆典券坑位错"
assert hunt_slots == [826344, 826354, 826364], "寻宝券坑位错"
assert not set(key_slots) & set(hunt_slots), "两券塌成同一坑！"
old = [ln.split("\t")[3] for ln in R
       if len(ln.split("\t")) > 5 and ln.split("\t")[1].isdigit()
       and 826341 <= int(ln.split("\t")[1]) <= 826370
       and ln.split("\t")[3] in ("1207", "1209", "1210")]
assert not old, "自选池仍有马戏道具残留: %s" % old
print("断言全过：两券分坑正确、零马戏道具残留")
print("ALL DONE batch4")
