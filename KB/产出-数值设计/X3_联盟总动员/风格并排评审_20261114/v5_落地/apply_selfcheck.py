# -*- coding: utf-8 -*-
"""11-16 自查：对照 v4.4/v4.5 部件清单补齐偏差（任务页标题条/详情面板/进度条、奖励汇总条、船队特权盒/阶段点）。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *
G.update({"tz4": "dbb247ae6a2600c4cac58d8cb44ba129", "pt1": "5a7eeba89f023ae41bf7737ae18d00f8", "pt2": "73632ca6c086ab74f8b821e54471b470"})
e = Ed("UIActvGuildRegattaBoard")
for h, t in (("Root/Img_PersonalHeader", "Root/Txt_PersonalTitle"), ("Root/Img_UnionHeader", "Root/Txt_UnionTitle")):
    e.sprite(h, "biaoti", sliced=False); e.tcolor(t, CREAM, outline=True)
e.sprite("SelectedPanel", "card2")
e.sprite("SelectedPanel/Img_ProgBg", "pd5"); e.sprite("SelectedPanel/Img_ProgBg/Img_ProgFill", "pd1")
e.save()
e = Ed("UIActvGuildRegattaReward")
e.sprite("Root/Img_SummaryBg", "biaoti", sliced=False); e.tcolor("Root/Img_SummaryBg/Txt_Summary", CREAM, outline=True)
e.save()
e = Ed("UIActvGuildRegattaFleet")
e.sprite("Root/PerkBox", "tz4"); e.sprite("Root/PerkBox/Img_PerkRibbon", "biaoti", sliced=False)
for i in range(1, 5):
    e.sprite(f"Root/Stage{i}/DotOff", "pt2", sliced=False); e.sprite(f"Root/Stage{i}/DotOn", "pt1", sliced=False); e.sprite(f"Root/Stage{i}/DotCur", "pt1", sliced=False)
e.save()
json.dump(LOG, open("log_selfcheck.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(LOG), "ops")
