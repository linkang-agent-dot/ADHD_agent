# -*- coding: utf-8 -*-
"""League / RankReward / Merit 原生化（照 v4.3/v4.4 效果图）。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *
LIGHTGREEN = (0.55, 0.92, 0.39, 1)

def close(e):
    e.sprite("Root/BtnClose", "close", sliced=False, color=WHITE); e.rect("Root/BtnClose", (104, 104)); e.active("Root/BtnClose/Txt_Close", False)

# ---------- 段位介绍 League ----------
e = Ed("UIActvGuildRegattaLeague")
e.sprite("Root/Img_Panel", "tanchu"); close(e)
e.tcolor("Root/Txt_Intro", BR)
for i in range(1, 6):
    r = f"Root/Row{i}"
    e.sprite(r, "row")
    e.tcolor(r + "/Txt_Name", BR); e.tcolor(r + "/Txt_Up", BR2); e.tcolor(r + "/Txt_Down", BR2); e.tcolor(r + "/Txt_Reward", GREEN)
    e.sprite(r + "/Img_Cur", "blackBg", color=WHITE); e.tcolor(r + "/Img_Cur/Txt_Cur", LIGHTGREEN)
e.tcolor("Root/Txt_Foot", BR2)
e.save()

# ---------- 名次奖励 RankReward ----------
e = Ed("UIActvGuildRegattaRankReward")
e.sprite("Root/Img_Panel", "tanchu"); close(e)
for i in range(1, 6):
    r = f"Root/League{i}"
    e.sprite(r, "ditu5")                                   # 代码 TAB_SEL/TAB_NORMAL 着色，常量同步改成白/灰
    e.tcolor(r + "/Txt_Name", BR)
    e.sprite(r + "/Img_Cur", "blackBg", color=WHITE); e.tcolor(r + "/Img_Cur/Txt_Cur", LIGHTGREEN)
e.tcolor("Root/Txt_Hint", BR2); e.tcolor("Root/Txt_Empty", BR2)
e.sprite("Root/Img_MyBg", "card2"); e.tcolor("Root/Img_MyBg/Txt_My", BR)
e.sprite("Root/Row", "row")
e.save()

# ---------- 功勋页 Merit（页面型，背景 Img_BoardBg 不改） ----------
e = Ed("UIActvGuildRegattaMerit")
e.sprite("Root/Img_Card", "card2")
e.tcolor("Root/Img_Card/Txt_CurTitle", BR); e.tcolor("Root/Img_Card/Txt_Merit", BR); e.tcolor("Root/Img_Card/Txt_Next", BR2)
e.sprite("Root/Img_Card/Img_BarBg", "pd5"); e.sprite("Root/Img_Card/Img_BarBg/Img_BarFill", "pd1")
for i in range(1, 6):
    r = f"Root/Rank{i}"
    e.sprite(r, "row"); e.tcolor(r + "/Txt_Name", BR); e.tcolor(r + "/Txt_Need", BR2)
e.save()
json.dump(LOG, open("log_pages1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(LOG), "ops")
