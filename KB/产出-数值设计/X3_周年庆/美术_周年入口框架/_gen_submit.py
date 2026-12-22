# -*- coding: utf-8 -*-
r"""周年庆「活动入口框架」五件套 —— 顶/底边框 + 退出按钮 + 亮/暗页签。

## 问题：ActvGroup 148 的框架件全是**去年 1 周年**的美术
`ActvOnline__ActvGroup.tsv` 第 148 行（周年狂欢）：

| 列 | DK | 现状 |
|---|---|---|
| c3 入口图标 | `DK_img_Activity_anniv_hud_icon` | ✅ 藏青"2"徽章，是今年的 |
| c5 顶部边框 | `DK_img_Activity_anniversary_bg_2` | 🔴 去年：暖木横杆挂彩旗 |
| c6 底部边框 | `DK_img_Activity_anniversary_bg_1` | 🔴 去年：暖木横杆 + 气球彩球 |
| c7 退出按钮 | `DK_img_Activity_anniversary_btn_3` | 🔴 去年：橙色箭头 |
| c8 亮页签 | `DK_img_Activity_anniversary_btn_2` | 🔴 去年：奶油蛋糕 + 三根蜡烛 |
| c9 暗页签 | `DK_img_Activity_anniversary_btn_1` | 🔴 去年：棕色蛋糕剪影 |

这五件是**玩家进节日的第一眼**，暖木+蛋糕跟今年凌霜黑金 / 柳柳蓝晶 / 藏青金完全不搭。

## 为什么参考尼罗而不是马戏
马戏节 144 的框架件用的是**通用件**（`DK_img_cm_bg_1` / `DK_img_gift_btn_1`），没换皮，参考不了。
尼罗 146 是**每期自出一套**的范式（`Egypt_bg_2/bg_1/btn_3/btn_2/btn_1`），
结构与 148 一一对应 ⇒ 拿它当构图基准。

## 配色 = 周年整体识别色，不是分期皮肤色
框架件挂在 **ActvGroup** 上、四周全期共用 ⇒ 不能带凌霜黑金或柳柳蓝晶。
走 `anniv_hud_icon` 那套：**深藏青 + 抛光金 + 蓝宝石 + 象牙白**。

## 规格（量现役所得，必须精确）
| 件 | 尺寸 | 说明 |
|---|---|---|
| 顶部边框 bg_2 | 1080×112 | 极扁横条，左右出画，中间大段留白（上面要压标题） |
| 底部边框 bg_1 | 1080×140 | 同上，装饰略重 |
| 退出按钮 btn_3 | 184×136 | 一个左向回退箭头 + 发光 |
| 亮页签 btn_2 | 180×200 | 选中态：亮、暖、发光 |
| 暗页签 btn_1 | 180×200 | 未选中态：暗、哑光、低饱和 |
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


def R(*a):
    return os.path.join(S, *a)


NAVY = ("deep midnight navy blue and polished warm gold, with sapphire-blue gem accents and "
        "ivory-white highlights; a formal, celebratory anniversary gala look")

BAN = ("Reject: no text, no letters, no numbers, no watermark; no birthday cake, no candles; "
       "no red-and-white circus stripes, no bunting, no balloons, no party flags; "
       "no warm wood planks; no egyptian motifs, no hieroglyphs, no scarab; "
       "no snow, no ice; no neon glow; no photorealistic photo; no flat minimal vector design; "
       "no shadow cast onto the green background.")

D = r"ActivityImg_Download"

JOBS = {
    "bar_top": (R(D, "img_Activity_Egypt_bg_2.png"), "landscape_16_9",
        "Recreate the horizontal UI trim bar shown in reference image 1 with the SAME extremely "
        "wide flat proportions, SAME thin height, SAME left-right symmetry and SAME painterly "
        "game-UI style.\n\n"
        "KEEP the structural idea: a slim rail that runs edge to edge.\n\n"
        "*** THE ENTIRE BAR IS A TEXT BACKPLATE - KEEP ITS WHOLE FACE FLAT AND FEATURELESS ***\n"
        "UI text and icons are drawn on top of this bar ACROSS ITS FULL WIDTH: the activity "
        "title in large white letters at the far LEFT, and currency icons with white NUMBERS on "
        "the RIGHT HALF. So the bar's whole face - left, middle and right alike - must be an "
        "almost UNIFORM, EVEN, MID-DARK surface. NO scrollwork, NO volutes, NO gems, NO filigree, "
        "NO laurel, NO repeating pattern, NO engraved band, NO bright highlights, NO strong "
        "light-to-dark transitions ANYWHERE on the face. Treat the entire face as reserved "
        "space for text.\n\n"
        "RESTYLE to: " + NAVY + ". The rail is a plain dark navy enamel panel. The ONLY "
        "decoration permitted is a THIN polished gold line along its very top edge and another "
        "along its very bottom edge - simple clean pinstripes, no beading clusters, nothing that "
        "reaches into the face. The face itself is a smooth, slightly darker navy with at most a "
        "very soft even vertical gradient. Nothing protrudes above or below.\n\n"
        "Composition: the single bar centered on a flat solid pure green #00FF00 background, the "
        "bar spanning the full width edge to edge, with generous green margin above and below. "
        "FRAMING IS CRITICAL: the rail must SPAN THE FULL WIDTH of the image edge to edge, and "
        "its own thickness must occupy about 20 PERCENT OF THE IMAGE HEIGHT - a substantial, "
        "chunky rail, NOT a hairline and NOT a thin wire. If the rail looks thinner than one "
        "fifth of the picture height, it is wrong.\n" + BAN),

    "bar_bottom": (R(D, "img_Activity_Egypt_bg_1.png"), "landscape_16_9",
        "Recreate the horizontal UI trim bar shown in reference image 1 with the SAME extremely "
        "wide flat proportions, SAME left-right symmetry and SAME painterly game-UI style.\n\n"
        "KEEP the structural idea: a slim rail running edge to edge, slightly thicker than a "
        "top rail.\n\n"
        "*** THE ENTIRE BAR IS A TEXT BACKPLATE - KEEP ITS WHOLE FACE FLAT AND FEATURELESS ***\n"
        "A row of navigation tabs with white LABELS underneath them sits on top of this bar "
        "across its FULL WIDTH. So the bar's whole face must be an almost UNIFORM, EVEN, MID-DARK "
        "surface. NO laurel band, NO guilloche, NO repeating pattern, NO engraved ornament, "
        "NO scrollwork, NO gems, NO bright highlights, NO strong light-to-dark transitions "
        "ANYWHERE on the face. Treat the entire face as reserved space for text.\n\n"
        "RESTYLE to: " + NAVY + ". The rail is a plain dark navy enamel panel. The ONLY "
        "decoration permitted is a THIN polished gold line along its very top edge and another "
        "along its very bottom edge - simple clean pinstripes, nothing that reaches into the "
        "face. The face itself is a smooth, slightly darker navy with at most a very soft even "
        "vertical gradient. Keep it calm and completely uniform end to end.\n\n"
        "Composition: the single bar centered on a flat solid pure green #00FF00 background, "
        "spanning the full width edge to edge, with generous green margin above and below. "
        "FRAMING IS CRITICAL: the rail must SPAN THE FULL WIDTH of the image edge to edge, and "
        "its own thickness must occupy about 25 PERCENT OF THE IMAGE HEIGHT - a substantial, "
        "chunky rail, NOT a hairline and NOT a thin wire. If the rail looks thinner than one "
        "fifth of the picture height, it is wrong.\n" + BAN),

    "btn_exit": (R(D, "img_Activity_Egypt_btn_3.png"), "square",
        "Recreate the UI back-arrow button glyph shown in reference image 1 with the SAME shape, "
        "SAME curved hooked left-pointing arrow, SAME thickness, SAME three-quarter tilt and "
        "SAME painterly game-UI style.\n\n"
        "RESTYLE to: " + NAVY + ". The arrow is polished warm gold with a bright specular edge "
        "and a soft warm gold glow behind it, over a faint dark navy inner shading. It must read "
        "instantly as a back / return arrow at 184x136 pixels.\n\n"
        "Composition: the single arrow centered on a flat solid pure green #00FF00 background "
        "with clear green margin on all four sides.\n" + BAN),

    "tab_light": (R(D, "img_Activity_Egypt_btn_2.png"), "square",
        "Recreate the vertical UI tab plate shown in reference image 1 with the SAME silhouette: "
        "a tall rounded-top plate, taller than it is wide, with a thin ornamental border and a "
        "plain filled interior. SAME painterly game-UI style.\n\n"
        "This is the SELECTED / ACTIVE tab, so it must read as LIT: the interior is glowing warm "
        "gold with soft light welling up from inside, framed by a polished gold border with a "
        "small sapphire at the top. It should look obviously brighter and warmer than an "
        "unselected tab. The interior must stay a clean even field - an icon will be drawn on "
        "top of it - so no busy detail in the middle.\n\n"
        "Composition: the single tab plate centered on a flat solid pure green #00FF00 "
        "background. FRAMING IS CRITICAL: the plate must FILL almost the whole picture - its "
        "width about 90 PERCENT of the image width and its height about 98 PERCENT of the image "
        "height, leaving only a thin green sliver at the edges. It is only slightly taller than "
        "it is wide (about 9 wide to 10 tall) - it must NOT be a narrow vertical strip. "
        "If the plate looks less than half the picture width, it is wrong.\n" + BAN),

    "tab_dark": (R(D, "img_Activity_Egypt_btn_1.png"), "square",
        "Recreate the vertical UI tab plate shown in reference image 1 with the SAME silhouette: "
        "a tall rounded-top plate, taller than it is wide, with a thin ornamental border and a "
        "plain filled interior. SAME painterly game-UI style.\n\n"
        "This is the UNSELECTED / INACTIVE tab, so it must read as DIM: the interior is dark "
        "navy enamel, matte, low saturation, with no glow at all, framed by a muted antique-gold "
        "border. It must be obviously darker and flatter than the lit tab of the same family, "
        "while clearly being the same shape. The interior must stay a clean even field - an icon "
        "will be drawn on top of it - so no busy detail in the middle.\n\n"
        "Composition: the single tab plate centered on a flat solid pure green #00FF00 "
        "background. FRAMING IS CRITICAL: the plate must FILL almost the whole picture - its "
        "width about 90 PERCENT of the image width and its height about 98 PERCENT of the image "
        "height, leaving only a thin green sliver at the edges. It is only slightly taller than "
        "it is wide (about 9 wide to 10 tall) - it must NOT be a narrow vertical strip. "
        "If the plate looks less than half the picture width, it is wrong.\n" + BAN),
}


def main():
    only = set(sys.argv[1:]) or None
    tasks = {}
    for name, (ref, aspect, prompt) in JOBS.items():
        if only and name not in only:
            continue
        assert os.path.exists(ref), "参考图不存在: " + ref
        params = {"prompt": prompt, "model": "gpt", "aspect_ratio": aspect}
        r = subprocess.run([sys.executable, GRFAL, "--tool", "generate_image",
                            "--params", json.dumps(params, ensure_ascii=False),
                            "--file", "image=" + ref, "--submit-only"], capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
        tid = m.group(1) if m else None
        tasks[name] = {"task_id": tid, "ref": ref, "aspect": aspect}
        print("  %-14s task_id=%s%s" % (name, tid, "" if tid else "  <- 失败: " + out[:160]))
    tp = os.path.join(BASE, "_tasks.json")
    merged = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
    merged.update(tasks)
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in tasks.values() if v["task_id"])
    print("\n提交 %d/%d 成功" % (ok, len(tasks)))
    return 0 if ok == len(tasks) else 1


if __name__ == "__main__":
    sys.exit(main())
