# -*- coding: utf-8 -*-
"""Rank / Reward / Board 原生化。背景 Img_BoardBg 不改；排名行已是原生 UIRankTemplate，不动；领奖台不动。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *

# ---------- 奖励 Reward ----------
e = Ed("UIActvGuildRegattaReward")
e.sprite("Root/Img_SummaryBg", "card2"); e.tcolor("Root/Img_SummaryBg/Txt_Summary", BR, outline=False)
e.sprite("Row", "row")
e.tcolor("Row/Txt_Score", BR, outline=False); e.tcolor("Row/Txt_Req", BR2, outline=False)
e.tcolor("Row/Txt_State", BR2, outline=False); e.tcolor("Row/Txt_Tip", (0.75, 0.25, 0.15, 1), outline=False)
e.save()

# ---------- 任务 Board ----------
e = Ed("UIActvGuildRegattaBoard")
for p in ("Root/Img_ChanceBg", "Root/Img_PersonalRefreshBg", "Root/Img_UnionRefreshBg", "SelectedPanel/Img_ChipP"):
    e.sprite(p, "blackBg")
for h, t in (("Root/Img_PersonalHeader", "Root/Txt_PersonalTitle"), ("Root/Img_UnionHeader", "Root/Txt_UnionTitle")):
    e.sprite(h, "biaoti3"); e.tcolor(t, BR, outline=False)
e.sprite("SelectedPanel", "ditu5")
e.tcolor("SelectedPanel/Txt_Time", BR2, outline=False); e.tcolor("SelectedPanel/Txt_SelDesc", BR, outline=False)
e.tcolor("SelectedPanel/Txt_SelState", BR2, outline=False)
e.save()
json.dump(LOG, open("log_pages2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(LOG), "ops")
