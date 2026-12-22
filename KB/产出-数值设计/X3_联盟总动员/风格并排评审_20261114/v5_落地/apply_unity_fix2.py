# -*- coding: utf-8 -*-
"""11-17 Unity 数据态渲染发现：船队等级条 Img_LvFill 用了 woodenstake_jdt_2（原生里是「未达成」灰褐块，压在 jdt_1 深底上几乎看不见）。
改成 公會集結令 UIActvBattlePassScore 同款填充 img_TXDS_jindutiao1（Common/Shared，9 宫 8px）。"""
import json
import native_lib
from native_lib import Ed, LOG
native_lib.G["jdt_fill"] = "0666aeb5e11fa9d4c813294ef55ba353"   # Common/Shared/img_TXDS_jindutiao1
e = Ed("UIActvGuildRegattaFleet")
e.sprite("Root/Img_MeritBg/Img_LvFill", "jdt_fill", sliced=True)
e.save()
open("log_unity_fix2.json", "w", encoding="utf-8").write(json.dumps(LOG, ensure_ascii=False, indent=1))
print(LOG)
