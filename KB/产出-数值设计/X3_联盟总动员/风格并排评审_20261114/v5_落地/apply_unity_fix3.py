# -*- coding: utf-8 -*-
"""11-17 已知差异 #6：主页倒计时胶囊加时钟图标（定稿有）。新增 Img_Clock = Common/Shared/img_gift_time（现役 138 处用），28x28，胶囊内文字左侧。"""
import json
from native_lib import Ed, LOG
e = Ed("UIActvGuildRegatta")
bg = e.rt("Root/Img_TimerBg")
e.P.new_image_node("Img_Clock", bg, "ee20df454450ccc4aae6348229cfbf1a", pos=(-118, 0), size=(28, 28), index=0)
LOG.append(("UIActvGuildRegatta", "Root/Img_TimerBg/Img_Clock", "new", "img_gift_time 28x28 pos(-118,0)"))
e.save()
open("log_unity_fix3.json", "w", encoding="utf-8").write(json.dumps(LOG, ensure_ascii=False, indent=1))
print(LOG)
