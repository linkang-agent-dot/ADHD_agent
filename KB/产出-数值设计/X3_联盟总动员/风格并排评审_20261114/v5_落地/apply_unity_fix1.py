# -*- coding: utf-8 -*-
"""11-17 Unity 静态档并排后当场修：船队 BP 列表头 226x64 → 226x84（定稿约 96 高，受上方领取钮 -75 / 下方 PassScroll 顶 -161 夹住，取 84 居中 -118）。"""
import json
from native_lib import Ed, LOG
e = Ed("UIActvGuildRegattaFleet")
for h in ("Img_HdrFree", "Img_HdrVoyage", "Img_HdrCaptain"):
    x = {"Img_HdrFree": -180, "Img_HdrVoyage": 50, "Img_HdrCaptain": 280}[h]
    e.rect("Root/" + h, size=(226, 84), pos=(x, -118))
e.rect("Root/Img_Badge", pos=(-350, -118))
e.save()
open("log_unity_fix1.json", "w", encoding="utf-8").write(json.dumps(LOG, ensure_ascii=False, indent=1))
print(LOG)
