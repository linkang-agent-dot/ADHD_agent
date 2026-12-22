# -*- coding: utf-8 -*-
"""周年庆 块B 批次1：地基
  Item 1226 周年庆典券 / 1227 周年纪念勋章 / 1228 周年寻宝券 / 1229 周年邀请函（克隆马戏 1209/1210/1207/1213）
  ActvGroup 148「周年狂欢」主 hub（146=尼罗航行 已占 / 147 归块A 大富翁子 hub）
  i18n 8 key
⚠️ 1226/1227/1228 是**块A 也要用的核心货币**，本批先建、块A 沿用，见 _周年庆_ID台账.md
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

# ---- 1. Item 1226-1229：块A 已在 dev_festival 建好，本批**不再建**，只补 ObtainID ----
# ★2026-08-25 二次基线过期后改：块A 跑了 anniv_batch1c_reconcile_blockB.py，把 1226-1229
#   逐字对齐成块B 版本写进了 dev_festival（且 DK_Icon 就是最终那 4 个），但**按约定把 ObtainID 留空**
#   （因为块A 分支上没有对应的 ItemObtain 行）。所以这里只做一件事：把 ObtainID 指回本批新建的 ItemObtain。
f = "Item__Item.tsv"
lines = read(f)
have = {ln.split("	")[0] for ln in lines}
assert {"1226", "1227", "1228", "1229"} <= have, "块A 的 Item 1226-1229 不在基线上，基线不对"

# ---- 2. ItemObtain：**让号** 100552->100553 起（100552 已被 26情人节耳语信物占）----
f2 = "ItemObtain__ItemObtain.tsv"
lines2 = read(f2)
IO_KEY, IO_HUNT, IO_VISIT = "100553", "100554", "100555"
assert_absent(lines2, [IO_KEY, IO_HUNT, IO_VISIT], "ItemObtain")
rows = []
for new_id, sort, ao, icon, nm, note in (
    (IO_KEY,   "537", "100601", "DK_img_Activity_anniversary_icon_7", "周年庆典钥匙", "26周年-庆典钥匙(跳周年累充)"),
    (IO_HUNT,  "538", "100602", "DK_img_Activity_anniversary_icon_7", "周年寻宝券",  "26周年-寻宝券(跳寻宝累充)"),
    (IO_VISIT, "539", "105607", "DK_img_Activity_anniv_visit_icon",   "海盗高帆",    "26周年-拜访礼包"),
):
    r = list(lines2[find_idx(lines2, 100363)].split("	"))
    r[0] = new_id; r[1] = note; r[3] = sort; r[5] = ao; r[6] = icon; r[7] = nm
    rows.append("	".join(r))
anchor = find_idx(lines2, 100552)
lines2[anchor + 1:anchor + 1] = rows
write(f2, lines2)
print("ItemObtain OK: %s/%s/%s（原定 100552-554，100552 被 26情人节占，整组后挪一位）"
      % (IO_KEY, IO_HUNT, IO_VISIT))

# 回填 Item.ObtainID（必须在 ItemObtain 建完之后，否则指向空号）
n = 0
for i, ln in enumerate(lines):
    fl = ln.split("	")
    if fl[0] in ("1226", "1228", "1229"):
        fl[10] = {"1226": IO_KEY, "1228": IO_HUNT, "1229": IO_VISIT}[fl[0]]
        lines[i] = "	".join(fl); n += 1
assert n == 3, "Item ObtainID 回填行数不对: %d" % n
write(f, lines)
print("Item OK: 1226/1228/1229 的 ObtainID 已指向 %s/%s/%s（1227 勋章无获取途径，留空）"
      % (IO_KEY, IO_HUNT, IO_VISIT))

# ---- 3. ActvGroup 148：块A 已建（周年狂欢 + DK_img_Activity_anniv_hud_icon），跳过 ----
_ag = read("ActvOnline__ActvGroup.tsv")
_g = [ln.split("	") for ln in _ag if ln.split("	")[0] == GROUP]
assert _g and _g[0][2] == "周年狂欢", "ActvGroup %s 不是周年狂欢，基线不对" % GROUP
print("ActvGroup: %s 周年狂欢 已在基线上（块A 建），跳过" % GROUP)

# ---- 4. i18n ----
t = I18n()
t.add("TXT_Item_Name_1226", ["周年庆典券", "Anniversary Ticket", "Boleto de Aniversario", "Ticket d'Anniversaire",
      "Tiket Anniversary", "Jubiläumsticket", "주년 기념 티켓", "週年慶典券", "Юбилейный билет", "Ювілейний квиток",
      "アニバーサリーチケット", "Biglietto dell'Anniversario", "Bilet Rocznicowy", "Bilhete de Aniversário",
      "Yıl Dönümü Bileti", "ตั๋วครบรอบ"])
t.add2("TXT_Item_Desc_1226", "周年庆典券，凭券开启周年福箱，赢取珍稀奖励！",
       "Anniversary Tickets open Anniversary Fortune Chests for rare rewards!")
t.add("TXT_Item_Name_1227", ["周年纪念勋章", "Anniversary Medal", "Medalla de Aniversario", "Médaille d'Anniversaire",
      "Medali Anniversary", "Jubiläumsmedaille", "주년 기념 훈장", "週年紀念勳章", "Юбилейная медаль", "Ювілейна медаль",
      "アニバーサリーメダル", "Medaglia dell'Anniversario", "Medal Rocznicowy", "Medalha de Aniversário",
      "Yıl Dönümü Madalyası", "เหรียญครบรอบ"])
t.add2("TXT_Item_Desc_1227", "周年庆典的纪念勋章，可用于周年活动商店兑换珍稀道具与外显。",
       "An Anniversary commemorative medal, used in the Anniversary shop to exchange for rare items and cosmetics.")
t.add("TXT_Item_Name_1228", ["周年寻宝券", "Anniversary Hunt Ticket", "Boleto de Búsqueda de Aniversario",
      "Ticket de Chasse d'Anniversaire", "Tiket Buruan Anniversary", "Jubiläums-Schatzsuchticket", "주년 보물찾기 티켓",
      "週年尋寶券", "Юбилейный билет поиска", "Ювілейний квиток пошуку", "アニバーサリー宝探しチケット",
      "Biglietto Caccia dell'Anniversario", "Bilet Poszukiwań Rocznicowych", "Bilhete de Caça de Aniversário",
      "Yıl Dönümü Av Bileti", "ตั๋วล่าสมบัติครบรอบ"])
t.add2("TXT_Item_Desc_1228", "周年寻宝的入场券，可用于转动外圈转盘，探寻惊喜奖励。",
       "An admission ticket for the Anniversary hunt. Use it to spin the outer wheel for surprise rewards.")
t.add("TXT_Item_Name_1229", ["周年邀请函", "Anniversary Invitation", "Invitación de Aniversario",
      "Invitation d'Anniversaire", "Undangan Anniversary", "Jubiläumseinladung", "주년 초대장", "週年邀請函",
      "Юбилейное приглашение", "Ювілейне запрошення", "アニバーサリー招待状", "Invito dell'Anniversario",
      "Zaproszenie Rocznicowe", "Convite de Aniversário", "Yıl Dönümü Davetiyesi", "บัตรเชิญครบรอบ"])
t.add2("TXT_Item_Desc_1229", "持有邀请函拜访拥有【海盗高帆】门头装扮的酒馆，可获得额外奖励！",
       "Visit taverns decorated with the [Pirate Sails] entrance while holding an invitation to earn extra rewards!")
t.flush()
print("ALL DONE batch1")
