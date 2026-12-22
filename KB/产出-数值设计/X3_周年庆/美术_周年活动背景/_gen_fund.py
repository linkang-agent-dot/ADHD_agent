# -*- coding: utf-8 -*-
r"""周年累充背景重出：以「周年庆典钥匙」为主体（用户 2026-08-26 指定）

## 为什么要重出
现役 `img_Activity_anniv_fund_bg`（540×500）是**空框式**——四周藏青金边框、
中间一大片空，没有主体物。而克隆源 `circus_fund_bg` 中央是**堆满金币的宝箱**，
一眼读出「充值拿奖励」。累充这种模块，中央主体是它的卖点表达，不该空着。

用户指定主题：**用钥匙作为背景主题**。钥匙 = 周年庆典钥匙（Item 1226），
是本期的核心货币，累充送的就是它，主题自洽。

## 形制照现役道具图 `anniversary_key_icon`（256×256）实抠
那张图的钥匙长这样，必须照抄形制否则玩家认不出是同一把：
- 柄头 = **金色罗盘星盘**（八角星 + 环形刻度 + 数颗蓝宝石镶在环上）
- 杆身 = 抛光金，缠**藏青丝带**并在下段飘出
- 齿部 = 传统钥匙齿
⇒ prompt 里逐条写死，并明确「与参考图 2 的钥匙同一把」。

## 构图：中央主体 + 四周留白，不能盖住 UI
累充界面中间要压档位进度条和奖励格 ⇒ 主体钥匙**斜置偏上**、下 1/3 留干净，
边框沿用现役那套藏青金拱形（保持与其他周年界面同族）。

## 规格
540×500，全不透明（背景类）。落 `Spirits/ActivityImg_Download`（现役同款目录）。
DK 复用现有的 `DK_img_Activity_anniv_fund_bg` ⇒ **只换图不改配置**（该 DK 已注册且在白名单）。
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
S = r"C:\x3-project\client\Assets\Res\UI\Spirits"
REF_BG = os.path.join(S, "ActivityImg_Download", "img_Activity_anniv_fund_bg.png")
REF_KEY = os.path.join(S, "ItemIcons", "anniversary_key_icon.png")

PROMPT = (
    "Recreate the vertical game activity backdrop shown in reference image 1, KEEPING its "
    "existing frame exactly: the deep midnight-navy field, the gold filigree arch across the "
    "top edge, the slim gold pilasters down the left and right edges, the small sapphire "
    "cabochons on the frame, the scatter of tiny gold stars, and the treasure clutter along the "
    "very bottom corners. Same painterly 3D game-UI style.\n\n"
    "ADD A MAIN SUBJECT into the empty middle, which is currently bare: one single large "
    "ORNATE GOLDEN KEY, shown at a three-quarter tilt, its head pointing to the upper left and "
    "its teeth to the lower right, floating in the upper-middle of the frame with a soft warm "
    "gold glow behind it.\n\n"
    "THE KEY MUST BE THE SAME KEY as the one in reference image 2 - copy its design closely:\n"
    "- the head of the key is a GOLD COMPASS ROSE / ASTROLABE: an eight-pointed star inside a "
    "circular ring that carries engraved graduations, with several small round SAPPHIRE gems "
    "set around that ring\n"
    "- the shaft is polished warm gold with a DEEP NAVY SILK RIBBON wound around it, the loose "
    "end of the ribbon trailing away below the shaft\n"
    "- the business end is a classic key with cut teeth\n"
    "Render it larger and more detailed than the small icon, but unmistakably the same key.\n\n"
    "COMPOSITION IS CRITICAL: the key occupies roughly the upper-middle 55 percent of the "
    "picture height. The BOTTOM THIRD of the picture must stay calm, dark and almost empty - "
    "progress bars and reward tiles will be drawn on top of it, so no large object, no bright "
    "highlight and no busy detail down there. Do not cover the frame's own arch or pilasters.\n\n"
    "Fills the whole frame, no green background, no border added.\n"
    "Reject: no text, no letters, no numbers, no watermark; no keyhole, no padlock, no chain; "
    "no red-and-white circus stripes, no circus tent, no bunting, no balloons; no birthday cake; "
    "no pink cherry blossom; no egyptian motifs; no snow or ice; no neon glow; "
    "no photorealistic photo; no flat minimal vector design; no people."
)


def main():
    for p in (REF_BG, REF_KEY):
        assert os.path.exists(p), "参考图不存在: " + p
    params = {"prompt": PROMPT, "model": "gpt", "aspect_ratio": "portrait_9_16"}
    r = subprocess.run([sys.executable, GRFAL, "--tool", "generate_image",
                        "--params", json.dumps(params, ensure_ascii=False),
                        "--file", "image=" + REF_BG,
                        "--file", "image=" + REF_KEY,
                        "--submit-only"], capture_output=True)
    out = r.stdout.decode("utf-8", "replace")
    m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
    tid = m.group(1) if m else None
    print("  fund_bg        task_id=%s%s" % (tid, "" if tid else "  <- 失败: " + out[:200]))
    tp = os.path.join(BASE, "_tasks.json")
    merged = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
    merged["fund_bg"] = {"task_id": tid, "ref": REF_BG, "aspect": "portrait_9_16"}
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    return 0 if tid else 1


if __name__ == "__main__":
    sys.exit(main())
