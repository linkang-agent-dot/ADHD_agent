# -*- coding: utf-8 -*-
"""复扫补漏：段位介绍/名次奖励标题条、任务页 +钮/时间胶囊、船卡未解锁条。"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *
G["plus"] = "172c814d21e0ebc46aa9175f2334d5ef"   # Common/Shared/img_dtc_btn_+（UIActvBattlePassScore Level/BtnAdd/Image）
for n in ("UIActvGuildRegattaLeague", "UIActvGuildRegattaRankReward"):
    e = Ed(n)
    e.sprite("Root/Img_TitleBg", "biaoti", sliced=False); e.rect("Root/Img_TitleBg", (660, 88))
    e.tcolor("Root/Img_TitleBg/Txt_Title", CREAM, 36, outline=True)
    e.save()
e = Ed("UIActvGuildRegattaBoard")
e.sprite("Root/Img_ChanceBg/BtnBuy", "plus", sliced=False)
e.sprite("SelectedPanel/Img_TimeBg", "blackBg")
e.save()
e = Ed("UIActvGuildRegattaFleet")
e.sprite("Root/ShipCard/Img_Locked", "blackBg", color=WHITE)
e.save()
json.dump(LOG, open("log_fixups.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(LOG), "ops")
