# -*- coding: utf-8 -*-
"""SeasonMerit + MeritUp 原生化（照 v4.5 效果图）。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *

# ---------- 本期功勋 SeasonMerit ----------
e = Ed("UIActvGuildRegattaSeasonMerit")
e.sprite("Root/Img_Panel", "tanchu")
e.sprite("Root/BtnClose", "close", sliced=False, color=WHITE); e.rect("Root/BtnClose", (104, 104), (420, 560)); e.active("Root/BtnClose/Txt_Close", False)
for s in ("Root/Img_SecUnion", "Root/Img_SecThanks"):
    e.sprite(s, "biaoti3"); e.tcolor(s + "/Txt", BR, 32, outline=False)
e.sprite("Root/Card", "card2")
e.tcolor("Root/Card/Txt_UnionName", BR, outline=False); e.tcolor("Root/Card/Txt_League", BR, outline=False)
e.tcolor("Root/Card/Txt_Rank", GREEN, outline=False); e.tcolor("Root/Card/Txt_Score", BR2); e.tcolor("Root/Card/Txt_Leader", BR, outline=False)
e.sprite("Root/Card/Img_LeaderBar", "ditu5", color=WHITE)
e.sprite("Root/Card/Img_LeaderTag", "blackBg", color=WHITE); e.tcolor("Root/Card/Img_LeaderTag/Txt_LeaderTag", CREAM)
for i in (1, 2, 3):
    r = f"Root/Row{i}"
    e.sprite(r, "row", color=WHITE)
    e.sprite(r + "/Img_Medal", f"rank{i}", sliced=False)
    e.tcolor(r + "/Txt_Name", BR, outline=False); e.tcolor(r + "/Txt_MeritTitle", BR2, outline=False); e.tcolor(r + "/Txt_Merit", BR, outline=False)
    e.sprite(r + "/Img_RoleTag", "ditu5")          # 代码按职位给 Image.color 着色，照常生效
e.tcolor("Root/Txt_Empty", BR2)
e.save()

# ---------- 军衔晋升 MeritUp ----------
e = Ed("UIActvGuildRegattaMeritUp")
e.sprite("Root/Img_TitleBg", "vipline", sliced=False); e.rect("Root/Img_TitleBg", (1080, 110), None)
e.rect("Root/Img_TitleBg/Txt_Title", (1000, 110), (0, 0)); e.tcolor("Root/Img_TitleBg/Txt_Title", (0.996, 0.937, 0.451, 1), 80)
e.tcolor("Root/Txt_Name", (0.976, 0.875, 0.522, 1), 64)
e.tcolor("Root/Txt_Desc", (0.945, 0.871, 0.745, 1), 34)
e.save()
json.dump(LOG, open("log_popups.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(LOG), "ops")
