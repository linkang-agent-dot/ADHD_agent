# -*- coding: utf-8 -*-
r"""周年庆活动背景补两张：珍宝/巡游集市底 + 签到底。

## 起因：17 个周年活动的 `ActvOnline.c22 背景图` 填的是同一个**占位窄条**
`DK_img_Activity_anniversary_bg_2` 是 **1080×112** 的顶部装饰栏杆，
被当占位填进了集市/通行证/扭蛋机/签到/寻宝/拼图/门票礼包等 17 个活动的**背景图**列。
⇒ 界面底图整个不对（集市看起来像马戏帐篷就是这么来的）。

## ★ 但不需要出 8 张 —— 照马戏的做法，6 类可以复用
把马戏同模块的 c22 拉出来横比后才发现，马戏自己也大量**复用**而非每个模块新出：
| 模块 | 马戏 c22 | 周年对策 | 要出图吗 |
|---|---|---|---|
| 拼图 | `circus_crafting_bg`（**福箱的背景**） | 复用 `anniv_crafting_bg_frost/liuliu` | ❌ |
| 扭蛋机 / 扭蛋积分 | `circus_monopoly_bg`（**大富翁的背景**） | 复用 `voyage_anniversary_bg_frost/liuliu` | ❌ |
| 寻宝 | `labor_bg_01`（**全局通用件**） | 同用 | ❌ |
| 巡游通行证 | `navigation_bg_1`（**全局通用件**） | 同用 | ❌ |
| **珍宝集市 + 巡游集市（6 活动）** | 专属 `circus_exchange_bg` 540×500 | 🔴 新出 | ✅ |
| **签到（2 活动）** | 专属 `circus_checkin_bg` 1028×568 | 🔴 新出 | ✅ |

⇒ 本批只出 2 张。**先横比克隆源再决定出几张**，能省掉 6 张的工作量。

## 配色
两张都**跨期共用**（集市 6 个活动横跨凌霜/赛米拉/柳柳/海盗四期；签到 W1/W3 两期共用同一张？
—— 签到是 101408 凌霜 / 101409 柳柳两条，但都指同一个 c22）
⇒ 走**周年整体识别色**：深藏青 + 抛光金 + 蓝宝石 + 象牙白。不带任何一期的皮肤色。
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

NAVY = ("deep midnight navy blue and polished warm gold, with sapphire-blue gem accents and "
        "ivory-white highlights; a formal, celebratory anniversary gala look")

BAN = ("Reject: no text, no letters, no numbers, no watermark; no birthday cake, no candles; "
       "no red-and-white circus stripes, no circus tent, no bunting, no balloons; "
       "no pink cherry blossom; no egyptian motifs; no snow, no ice; no neon glow; "
       "no photorealistic photo; no flat minimal vector design; no people in the foreground.")

JOBS = {
    "exchange_bg": (
        os.path.join(S, "ActivityImg_Download", "img_Activity_circus_exchange_bg.png"), "landscape_16_9",
        "Recreate the game shop-panel backdrop shown in reference image 1 with the SAME layout, "
        "SAME shallow depth and SAME painterly style: an interior scene viewed straight on that "
        "is deliberately QUIET and UNCLUTTERED across the whole middle, because a grid of item "
        "cards will be drawn on top of it.\n\n"
        "RESTYLE the theme to an ANNIVERSARY GALA TREASURE MARKET: " + NAVY + ". "
        "A softly lit hall with deep navy drapery falling at the far left and far right edges, "
        "gold filigree arches along the top, a few warm gold lanterns glowing high up, and a "
        "quiet dark-navy wall filling the centre. Everything decorative must sit at the very "
        "edges; the central two thirds stays a calm, low-contrast, almost empty field.\n\n"
        "Composition: fills the whole frame, no border, no green background.\n" + BAN),

    "checkin_bg": (
        os.path.join(S, "ActivityImg_Download", "img_Activity_circus_checkin_bg.png"), "landscape_16_9",
        "Recreate the daily-check-in panel backdrop shown in reference image 1 with the SAME "
        "layout, SAME shallow depth and SAME painterly style: a wide backdrop that stays QUIET "
        "and UNCLUTTERED across the middle, because a row of day-reward tiles will be drawn on "
        "top of it.\n\n"
        "RESTYLE the theme to an ANNIVERSARY GALA: " + NAVY + ". A wide deep-navy hall with gold "
        "filigree cornice along the top edge, gilded laurel garlands swagged at the two far "
        "corners, warm gold light pooling from below, and a scatter of tiny gold sparkles. "
        "Keep the middle calm, low contrast and free of any large object.\n\n"
        "Composition: fills the whole frame, no border, no green background.\n" + BAN),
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
