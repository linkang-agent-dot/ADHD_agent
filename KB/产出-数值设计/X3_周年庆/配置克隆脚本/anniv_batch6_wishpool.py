# -*- coding: utf-8 -*-
"""周年庆 块B 批次6：许愿池（跨服·一池无榜，任务书 §三-16，W3）

克隆源 = 马戏 AO 105014 / ActvWishingPool 5014 / 奖池组 106。

新 ID：
   AO 105015 / ActvWishingPool 5015 / WishingPoolReward 组 **107**（行 10700-10705）

⚠️ 与任务书的偏差（同 D2 的理由）：任务书写「原位改共享组 105 先例」，本批**新建组 107**。
   马戏那期其实也不是原位改 —— 它新建了组 106（batch8 先建壳沿用 105，后续批次才补的 106）。
   新建组 = 不动仍在线上的马戏奖池，也不用卡「马戏下线后才能改」的时间闸门。

复用不克隆（都是通用件）：
   - 阶段奖组 **103**（10/20/30 次 → Reward 2054），无节日语义
   - 许愿礼包 **1002001**、每轮 6 人、180s 开奖倒计时
   - RuleTips **16026**：正文纯机制描述（6 人一轮/概率相同/每轮 1 奖），零节日词零道具名，
     逐条核过 → 属 must-check「RuleTips 禁共用」的合法例外（那条禁的是带源活动语义的文案）

★ ServerMergeShield：按 2026-08-18 用户拍板政策「节日活动一律 shield=1」显式填 1。
  （跨服部署时 shield 判断会被跳过，填了无害；不填则一旦改成单服部署就违反政策）
  ⚠️ 新基线 74da3fa8 上马戏那 137 行 shield 被 dev 合并冲回空值 —— 见台账 §八，别照抄源行。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

POOL_GROUP = "107"
CID = "5015"

# ---- 1. WishingPoolReward 组 107（克隆组 106，1209→1226）----
f = "ActvWishingPool__ActvWishingPoolReward.tsv"
lines = read(f)
assert_absent(lines, [POOL_GROUP], "WishingPool奖池组", col=1)
assert_absent(lines, [str(10700 + i) for i in range(6)], "WishingPoolReward行")
rows = []
for i in range(6):
    r = list(lines[find_idx(lines, 10600 + i)].split("\t"))
    r[0] = str(10700 + i)
    r[1] = POOL_GROUP
    if r[2] == "1209":
        r[2] = IT_KEY
        r[3] = "周年庆典券"
    rows.append("\t".join(r))
anchor = find_idx(lines, 10605)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("WishingPoolReward OK: 组107 行10700-10705（幸运家具木匣x1 + 庆典券 25/20/16/14/12）")

# ---- 2. ActvWishingPool 5015 ----
f = "ActvWishingPool__ActvWishingPool.tsv"
lines = read(f)
assert_absent(lines, [CID], "WishingPool")
r = list(lines[find_idx(lines, 5014)].split("\t"))
r[0] = CID
r[2] = POOL_GROUP                                  # RewardGroup
# r[3] RewardGroup2=103 阶段奖组 沿用；r[4] 180s；r[5] 礼包1002001；r[6] 6人 —— 全照源
r[7] = "DK_img_Activity_anniv_wishpool_fountain"   # 喷泉图：建专属，别覆盖通用（must-check）
lines.insert(find_idx(lines, 5014) + 1, "\t".join(r))
write(f, lines)
print("WishingPool OK: 5015（奖池组107 / 阶段组103沿用 / 礼包1002001 / 6人180s）")

# ---- 3. AO 105015 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [105015], "AO")
r = list(lines[find_idx(lines, 105014)].split("\t"))
r[0] = "105015"
r[1] = "26周年庆-许愿池(跨服)"
r[3] = "在周年许愿池许下心愿！每日可许愿3次，连续许愿额外赠礼！"
r[4] = CID
r[17] = "101109"                                   # MailID（源行已有，显式再确认）
r[21] = "DK_img_Activity_anniv_wishpool_icon"
r[22] = "DK_img_Activity_anniv_wishpool_bg"
r[33] = IT_KEY + "|" + IT_MEDAL                    # c33 展示道具（头号复发坑）
r[38] = GROUP
r[43] = "1"                                        # ★ShieldMerge 政策：节日活动一律 1
lines.insert(find_idx(lines, 105014) + 1, "\t".join(r))
write(f, lines)
print("AO OK: 105015 (CID5015 / RT16026沿用 / c33=%s|%s / grp=%s / shield=1)" % (IT_KEY, IT_MEDAL, GROUP))

# ---- 4. i18n ----
t = I18n()
name = t.langs_of("TXT_ActvOnline_ActvName_105014")
assert name, "源 i18n 缺失"
t.add("TXT_ActvOnline_ActvName_105015", name)      # 「许愿池」是通用词，16 语直接复用
t.add2("TXT_ActvOnline_ActvDesc_105015",
       "在周年许愿池许下心愿！每日可许愿3次，连续许愿额外赠礼！",
       "Make a wish at the Anniversary Wishing Pool! Wish up to 3 times daily, with bonus gifts for consecutive wishes!")
t.flush()

# ---- 5. 收工断言 ----
RW = read("ActvWishingPool__ActvWishingPoolReward.tsv")
grp = [ln.split("\t") for ln in RW if len(ln.split("\t")) > 2 and ln.split("\t")[1] == POOL_GROUP]
assert len(grp) == 6, "奖池坑数不对: %d" % len(grp)
old = [g[2] for g in grp if g[2] in ("1200", "1207", "1209", "1210")]
assert not old, "奖池仍有前节日道具残留: %s" % old
print("断言 · 奖池 6 坑 ✓ · 零前节日道具残留 ✓ · 内容:",
      " / ".join("%s x%s" % (g[3], g[4]) for g in grp))

AO = read("ActvOnline__ActvOnline.tsv")
row = [ln.split("\t") for ln in AO if ln.split("\t")[0] == "105015"][0]
assert row[43] == "1", "shield 未按政策填 1"
assert row[33] == IT_KEY + "|" + IT_MEDAL, "c33 展示道具错: " + row[33]
print("断言 · shield=1 ✓ · c33=%s ✓" % row[33])
print("ALL DONE batch6")
