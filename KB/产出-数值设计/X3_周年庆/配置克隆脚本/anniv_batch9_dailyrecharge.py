# -*- coding: utf-8 -*-
"""周年庆 块B 批次9：每日充值任务（任务书 §六，随第 2 套累充 W3-W4 上）

**全仓零先例的组合** —— X3 有每日刷新框架（ActvType 39）、也有充值条件（TaskType 900/901/902），
但从没人把两者拼过。本批次的每一条机制都在 2026-08-24 由本 agent 核到代码行，见文末「代码依据」。

新 ID：
   AO **103902** / ContentID **3902**
   ActvKvkTask 行 **110**（Group=3902）
   Reward 组 **15720002**

形态（用户 2026-08-24 拍板）：**只做 1 条每日刷新任务**，档位 **$4.99（PackPrice 105）**。

★★ 为什么档位不能选 $49.99（PackPrice **116**）—— 服务端有个真 BUG
   `TriggerMeta.TriggerRechargePointCount`：
       foreach (var pId in CPackPrice.Instance.IDs) {
           if (cfg.Dollar > dollar) break;        // ← 假设 IDs 按 Dollar 升序
           AddTriggerData(RechargeSpecificAmountCount, pId, 1);
       }
   但 `PackPrice` 表里 **116($49.99) 是补在表尾的**，排在 115($99.99) 之后；
   而 `CPackPrice` 生成代码是 `IDs = tmpIDs.ToArray()`，**没有排序**。
   ⇒ 任何 < $99.99 的购买走到 115 就 break，**永远到不了 116**
   ⇒ `TaskType=901 + Parameter1=116` 的任务，买 $49.99 的包本身不算数，只有 $99.99+ 才给它 +1。
   现役已有 3 个任务踩在上面：ActvBountyTask 行4/行41、ActvWonderTask 行10005。
   **安全档位 = 105/107/111/112/113/114/115（都排在 116 之前或就是 115 本身）。本批用 105。**

★ MailID=101109 **必填**：`ActivityKvkTaskCondition.OnDayUpdate` 会把当日
  `finished && !received` 的奖励收集起来走 `Master.SendActivityRewardMail`，然后清空进度。
  MailID 空 = 服务端静默吞（feedback_x3_actv_mailid_check）。

★ PreTrace=1（AFRESH「任务开始后再计数」）：日刷新走 `TaskProgressInitType.New` →
  `InitProgress` 把进度重锚到 0 ⇒ 当日重新计数。填 0(USE_CURRENT) 会读玩家终身累计 ⇒ 秒完成，永远错。

★ 任务行文案**不用新建 i18n key**：客户端 `UIHelper.Task.cs` case `RechargeSpecificAmountCount`
  用 `TaskType.EventTxt2`（"购买{0}个{1}及以上价位的礼包"）+ `GetProductFormattedPrice(Parameter1)`
  自动渲染成真实商店价，随玩家所在区服货币走。

★ 美术：活动图标/背景**沿用 103901 的通用 research 系列**（非节日专属，不是源节日残留），
  本批不新增待出 DK。

⏳ 奖励内容 = **暂定，等用户过目**（任务书 §五：数值先出表给用户过，禁直接写库）。
   现填 寻宝券×1 + 罗盘×2，理由见文末。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

AO_ID, CID, TASK_ROW, RWD = "103902", "3902", "110", "15720002"
PRICE_TIER = "105"          # PackPrice 105 = $4.99

# ---- 1. Reward 组 15720002（暂定投放）----
f = "Reward__Reward.tsv"
lines = read(f)
assert_absent(lines, [RWD], "Reward组", col=1)
seq = reward_seq(lines)
assert 16103759 <= seq <= 16104999, "★Reward 行 id 越出块B 段位！当前 %d" % seq
# ★必须用 new_reward_group，不能手搓「拿一行当模板复制 N 次」——
#   那样 N 行会共用模板的 DisplayOrder，导表直接抛 "rewardID:xxx DisplayOrder 重复"
#   （2026-08-24 实踩；reward_def.py:71 硬校验）。helper 里把 DisplayOrder 写成新行 id。
out, seq = new_reward_group(lines, 22183, RWD, seq,
                            [(IT_HUNT, "周年寻宝券", 1), ("1057", "航海罗盘", 2)])
append_block(f, lines, out)
print("Reward OK: 组%s = 周年寻宝券x1 + 航海罗盘x2  ⏳暂定待过目" % RWD)

# ---- 2. ActvKvkTask 行 110 ----
f = "ActvKVKTask__ActvKvkTask.tsv"
lines = read(f)
assert_absent(lines, [TASK_ROW], "ActvKvkTask")
assert_absent(lines, [CID], "ActvKvkTask Group", col=1)
r = list(lines[find_idx(lines, 100)].split("\t"))
r[0] = TASK_ROW
r[1] = CID          # Group = ContentID
r[2] = "1"          # SortId
r[3] = "901"        # TaskType = RechargeSpecificAmountCount
r[4] = "1"          # Count = 每日买 1 个
r[5] = PRICE_TIER   # Parameter1 = PackPrice.Id（$4.99）
r[6] = ""           # Parameter2
r[7] = "1"          # ★PreTrace = AFRESH，配合日清零 = 当日计数
r[8] = RWD
if len(r) > 10:
    r[10] = "购买{0}个{1}及以上价位的礼包"   # 备注列，实际文案走 TaskType.EventTxt2
lines.insert(find_idx(lines, 109) + 1, "\t".join(r))
write(f, lines)
print("ActvKvkTask OK: 行110（Group=%s / TaskType=901 / Count=1 / Param1=%s($4.99) / PreTrace=1）"
      % (CID, PRICE_TIER))

# ---- 3. AO 103902 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [AO_ID], "AO")
r = list(lines[find_idx(lines, 103901)].split("\t"))
r[0] = AO_ID
r[1] = "26周年庆-每日充值任务(随第2套累充 W3-W4)"
r[2] = "每日豪礼"
r[3] = "每日购买任意礼包，即可领取周年寻宝好礼！次日刷新。"
r[4] = CID
r[7] = "0"            # TimeController=0，排期靠 iGame 部署（任务书 §四-5）
r[9] = "6,99"         # 与块B 其余节日活动对齐
r[17] = "101109"      # ★必填，日更时未领奖走邮件补发
# ★c33 展示道具必须显式改 —— 克隆源 103901 是 KVK 赛季活动，它的 c33 是「回声币|钻石」，
#   不改就是 must-check 头号复发坑（源节日/源玩法货币残留）。本活动发的是寻宝券+罗盘。
r[33] = IT_HUNT + "|1057"   # 周年寻宝券 | 航海罗盘
r[35] = "989"         # Priority：排在块B 其它活动之后
r[38] = GROUP         # 挂周年狂欢 hub
r[43] = "1"           # ★政策 shield=1
lines.insert(find_idx(lines, 103901) + 1, "\t".join(r))
write(f, lines)
print("AO OK: %s（Type39 / CID%s / TC=0 / MailID=101109 / grp=%s / shield=1；图标背景沿用通用 research 系列）"
      % (AO_ID, CID, GROUP))

# ---- 4. i18n（只需活动名+描述，任务行文案自动渲染）----
t = I18n()
t.add("TXT_ActvOnline_ActvName_" + AO_ID,
      ["每日豪礼", "Daily Bounty", "Recompensa Diaria", "Prime Quotidienne",
       "Hadiah Harian", "Tägliche Belohnung", "일일 보상", "每日豪禮",
       "Ежедневная награда", "Щоденна нагорода", "デイリーボーナス",
       "Ricompensa Giornaliera", "Codzienna Nagroda", "Recompensa Diária",
       "Günlük Ödül", "รางวัลรายวัน"])
t.add2("TXT_ActvOnline_ActvDesc_" + AO_ID,
       "每日购买任意礼包，即可领取周年寻宝好礼！次日刷新。",
       "Purchase any pack each day to claim Anniversary treasure-hunt rewards! Resets daily.")
t.flush()

# ---- 5. 收工断言 ----
KT = read("ActvKVKTask__ActvKvkTask.tsv")
row = [ln.split("\t") for ln in KT if ln.split("\t")[0] == TASK_ROW][0]
assert row[7] == "1", "★PreTrace 必须为 1(AFRESH)，否则读终身累计会秒完成"
assert row[3] == "901", "TaskType 错"
assert row[5] not in ("116",), "★档位 116($49.99) 是坏的（IDs 未排序 + break 提前退出）"
assert row[5] == PRICE_TIER, "档位错"
AO = read("ActvOnline__ActvOnline.tsv")
a = [ln.split("\t") for ln in AO if ln.split("\t")[0] == AO_ID][0]
assert a[17] == "101109", "★MailID 必填，否则日更时未领奖被静默吞"
assert a[5] == "39", "ActvType 必须 39"
assert a[4] == CID, "ContentID 与 ActvKvkTask.Group 必须一致"
assert a[43] == "1", "shield 政策"
assert_reward_group_sane(read("Reward__Reward.tsv"), {RWD})
print("断言 · PreTrace=1 ✓ · TaskType=901 ✓ · 档位=%s(非116) ✓ · MailID=101109 ✓ · Type39 ✓ · CID 对齐 ✓"
      "\n     · Reward组 DisplayOrder唯一/行id连续/DropPara非空 ✓" % PRICE_TIER)

print("""
—— 代码依据（2026-08-24 逐条核到文件:行）——
  载体/日更/邮件补发/UI : client/Assets/Scripts/CSSharedHotfix/Game/Activity/
                          ActivityTriggerConditions/ActivityKvkTaskCondition.cs
                          （OnDayUpdate → RefreshActivities(dailyUpdate:true) → SendActivityRewardMail
                            → 清 finishSubItems/progressSubItems；GetActivityUIType()=>UIExpdTask）
  PreTrace 语义         : CSShared/Game/Const/TaskConst.cs（USE_CURRENT=0 / AFRESH=1）
                          + CSShared/Game/Task/CommonTaskUpdater.cs InitProgress()
  901 触发与档位坑      : server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs
                          TriggerRechargePointCount()（约 860-890 行）
  IDs 未排序            : CSShared/Common/Cfg/CfgProtos/PackPrice.cs:165  IDs = tmpIDs.ToArray()
  任务文案自动渲染      : UI/Tools/UIHelper.Task.cs:222 case RechargeSpecificAmountCount

⏳ 待用户过目：奖励组 %s 现填「周年寻宝券x1 + 航海罗盘x2」= 1,850 钻，
   对 $4.99(2,495 钻) 一单 ≈ 74%% 额外返还，与寻宝累充首档 66%% 同量级。
   W3-W4 共 14 天，天天买满 = 寻宝券x14 + 罗盘x28。数值要调只改这一组。
""" % RWD)
print("ALL DONE batch9")
