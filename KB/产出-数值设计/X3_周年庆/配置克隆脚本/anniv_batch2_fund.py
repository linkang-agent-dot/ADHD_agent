# -*- coding: utf-8 -*-
"""周年庆 块B 批次2：累充 ×2 套（任务书 §三-11）

  第1套 W1-W2  AO 100601 / CID 601 / ActvTask 60111-60120 / Reward 60150-60159  → 发 1226 周年庆典券(开箱钥匙)
  第2套 W3-W4  AO 100602 / CID 602 / ActvTask 60211-60220 / Reward 60250-60259  → 发 1228 周年寻宝券(挖孔/外圈内圈燃料)
  RuleTips 16062 / 16063

数值：**照马戏 100599/100600 1:1 克隆**（任务书原文"数值已固定"），只换道具，不动阈值/数量。
白名单 col49：本批只填块B 自建付费包，块A 的 BP/扭蛋/锚点包留收口批补全（马戏同样分两次）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

# ★2026-08-25 RuleTips 让号 16047-16049 -> 16062-16064：新基线上 16047 已被 26世界杯占，
#   为保持三条连号，整组后移到 16062-16064（16061=块A 周年福箱，紧邻）。


# ---- 1. Reward 组 60150-59（克隆 59950-59，1209→1226）/ 60250-59（克隆 60050-59，1207→1228）----
f = "Reward__Reward.tsv"
lines = read(f)
assert_absent(lines, list(range(60150, 60160)) + list(range(60250, 60260)), "Reward组", col=1)
seq = reward_seq(lines)
print("Reward seq 起点(真max+1):", seq)
out = []
for i in range(10):
    rows, seq = clone_reward_group(lines, 59950 + i, 60150 + i, seq, MAP_KEY, "26周年-累充1")
    out += rows
for i in range(10):
    rows, seq = clone_reward_group(lines, 60050 + i, 60250 + i, seq, MAP_HUNT, "26周年-累充2")
    out += rows
append_block(f, lines, out)
print("Reward OK: 组60150-59 + 60250-59 共%d行 seq..%d" % (len(out), seq - 1))

# ---- 2. ActvTask 60111-20 / 60211-20 ----
f = "ActvTask__ActvTask.tsv"
lines = read(f)
assert_absent(lines, list(range(60111, 60121)) + list(range(60211, 60221)), "ActvTask")
rows = []
for src, cid, base in ((59911, "601", 60111), (60011, "602", 60211)):
    for n in range(10):
        r = list(lines[find_idx(lines, src + n)].split("\t"))
        r[0] = str(base + n)
        r[2] = cid            # ContentID
        r[5] = cid            # Parameter1 = 节日礼包积分白名单归属（TaskType 902）
        r[8] = str(int(cid) * 100 + 50 + n)   # Reward 组
        rows.append("\t".join(r))
anchor = find_idx(lines, 60020)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("ActvTask OK: 60111-20(CID601) + 60211-20(CID602)，阈值照马戏 100..20000")

# ---- 3. RuleTips 16062 / 16063 ----
f = "RuleTips__RuleTips.tsv"
lines = read(f)
assert_absent(lines, [16062, 16063], "RuleTips")
rows = []
for src, dst in ((16044, "16062"), (16046, "16063")):
    r = list(lines[find_idx(lines, src)].split("\t"))
    r[0] = dst
    for j in range(1, len(r)):
        if r[j]:
            r[j] = r[j].replace("马戏", "周年")
    rows.append("\t".join(r))
anchor = find_idx(lines, 16046)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("RuleTips OK: 16062(累充1) / 16063(累充2)")

# ---- 4. AO 100601 / 100602 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [100601, 100602], "AO")
rows = []
spec = (
    (100599, "100601", "周年累充", "累计充值领取周年庆珍稀奖励！", "601", "16062",
     IT_KEY + "|1057", "DK_img_Activity_anniv_fund_icon", "DK_img_Activity_anniv_fund_bg"),
    (100600, "100602", "寻宝累充", "累计充值领取周年寻宝券与航海罗盘！", "602", "16063",
     IT_HUNT + "|1057", "DK_img_Activity_anniv_fund_icon", "DK_img_Activity_anniv_fund_bg"),
)
for src, dst, name, desc, cid, rt, top, icon, bg in spec:
    r = list(lines[find_idx(lines, src)].split("\t"))
    r[0] = dst
    r[2] = name
    r[3] = desc
    r[4] = cid
    r[13] = rt
    r[21] = icon
    r[22] = bg
    r[33] = top          # TopResource（c33 展示道具，头号复发坑）
    r[38] = GROUP
    r[43] = "1"          # ★政策：节日活动一律 shield=1。**必须显式写**，不能沿克隆源行——
                         #  源行现在是空的（台账 八：137 行 shield 政策回归未修）。
    r[49] = ""           # 白名单：收口批全量填（马戏同样分两次）
    r[1] = "26周年庆-" + name
    rows.append("\t".join(r))
anchor = find_idx(lines, 100600)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("AO OK: 100601 / 100602 (TC=0 部署驱动; 白名单待收口批)")

# ---- 5. i18n ----
t = I18n()
fund1 = ["周年累充", "Anniversary Top-Up Bonus", "Bono de Recarga de Aniversario", "Bonus de Recharge d'Anniversaire",
         "Bonus Isi Ulang Anniversary", "Jubiläums-Aufladebonus", "주년 누적 충전", "週年累充",
         "Юбилейный бонус пополнения", "Ювілейний бонус поповнення", "アニバーサリーチャージ特典",
         "Bonus Ricarica dell'Anniversario", "Rocznicowy Bonus Doładowania", "Bônus de Recarga de Aniversário",
         "Yıl Dönümü Yükleme Bonusu", "โบนัสเติมเงินครบรอบ"]
fund2 = ["寻宝累充", "Treasure Hunt Top-Up", "Recarga de Búsqueda del Tesoro", "Recharge Chasse au Trésor",
         "Isi Ulang Buruan Harta", "Schatzsuche-Aufladung", "보물찾기 누적 충전", "尋寶累充",
         "Пополнение поиска сокровищ", "Поповнення пошуку скарбів", "宝探しチャージ",
         "Ricarica Caccia al Tesoro", "Doładowanie Poszukiwań", "Recarga de Caça ao Tesouro",
         "Hazine Avı Yüklemesi", "เติมเงินล่าสมบัติ"]
t.add("TXT_ActvOnline_ActvName_100601", fund1)
t.add("TXT_RuleTips_Title_16062", fund1)
t.add("TXT_ActvOnline_ActvName_100602", fund2)
t.add("TXT_RuleTips_Title_16063", fund2)
t.add2("TXT_ActvOnline_ActvDesc_100601", "累计充值领取周年庆珍稀奖励！",
       "Top up to earn rare Anniversary rewards!")
t.add2("TXT_ActvOnline_ActvDesc_100602", "累计充值领取周年寻宝券与航海罗盘！",
       "Top up to earn Anniversary Hunt Tickets and Voyage Compasses!")
t.add2("TXT_RuleTips_Content_16062",
       "活动期间，购买【周年庆】节日系列礼包及节日通行证可获得充值积分，达到指定积分可领取丰厚奖励。",
       "During the event, purchase [Anniversary] festival packs and festival passes to earn top-up points. "
       "Reach point milestones to claim generous rewards.")
t.add2("TXT_RuleTips_Content_16063",
       "活动期间，购买【周年庆】节日系列礼包及节日通行证可获得充值积分，达到指定积分可领取周年寻宝券与航海罗盘。",
       "During the event, purchase [Anniversary] festival packs and festival passes to earn top-up points. "
       "Reach point milestones to claim Anniversary Hunt Tickets and Voyage Compasses.")
t.flush()
print("ALL DONE batch2")
