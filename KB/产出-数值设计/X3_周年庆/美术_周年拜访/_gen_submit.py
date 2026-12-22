# -*- coding: utf-8 -*-
r"""周年「庆典之约」(拜访 105607/5608) 三张缺图 —— 提交生成。

## 为什么要出：实机是**圣诞场景**
巡检 W1 该活动界面显示圣诞夜景。反查根因：
`DK_img_Activity_anniv_visit_icon` / `_bg` / `_pack` 三个 DK
**白名单里有（tsv 导表带进去的）、Display/Path 未注册、图文件根本不存在**
⇒ `ToDisplayKeyAssetPath` 返回 "" ⇒ 控件**保留上一次加载的贴图**（不是白图）⇒ 串成别的活动的画面。
这正是 memory `reference_x3_client_resources` 记的那个坑，Edit 模式测不出来。

## 规格（量现役 马戏/深海 两套得出，不是拍脑袋）
| DK | 尺寸 | 落地目录 | 画什么 |
|---|---|---|---|
| icon | 124×136 | `Spirits/ActivityImg` | 邀请函（马戏=樱花信封 / 深海=酒馆岛） |
| bg   | 540×960 | `Spirits/ActivityImg_Download` | 上 1/3 装扮好的酒馆门头，下 2/3 纯色渐变留白放 UI |
| pack | 368×260 | `Spirits/ActivityImg_Download` | 门头小岛 + 下方橙色缎带（缎带是通用件，两期一模一样） |

## ⏸ 本轮只出 icon，bg / pack 挂起
bg 和 pack 画的都是「**礼包卖的那套门头装扮**」的实景。
而周年礼包 211142 目前卖的是**樱花三件套 —— 和马戏 211046 完全同一套**（克隆时 Reward 组没换）。
历史规律：深海=海滨假日、马戏=樱花，**每期换一套**。所以这套要换，换成哪套等拍板。
⇒ 套装定了才知道 bg/pack 里的酒馆该是什么装扮。**icon 画的是邀请函，与套装无关，先出。**
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
SPR = r"C:\x3-project\client\Assets\Res\UI\Spirits"
REF_ICON = os.path.join(SPR, "ActivityImg", "img_Activity_circus_visit_icon.png")

# 周年线的既有色彩语言（与凌霜头衔框/福箱/岛屿件同源，保证一眼是同一期）
FROST = ("deep obsidian black and antique warm gold, with ivory-white accents and a few small "
         "dark-red garnet gems; rich, formal and celebratory rather than icy")

ICON = (
    "Recreate the invitation-letter icon shown in reference image 1 with the SAME composition, "
    "SAME camera angle, SAME lighting and SAME painterly game-UI style, but restyled into an "
    "ANNIVERSARY GALA theme. Keep: one closed envelope lying at a slight tilt filling most of "
    "the frame, a round wax seal in the middle of the envelope flap, and a decorative botanical "
    "spray resting diagonally across the envelope's left side.\n\n"
    "CHANGE the theme to: " + FROST + ". The envelope is ivory-cream paper with an embossed "
    "gold filigree border and gold-foil corner ornaments; the wax seal is deep garnet red "
    "stamped with a small gold crown; the botanical spray becomes a small cluster of gilded "
    "laurel leaves with two or three ivory-white blossoms and a thin black silk ribbon curling "
    "off it. A few tiny gold sparkles float around the envelope.\n\n"
    "Composition: the single envelope centered on a flat solid pure green #00FF00 background "
    "with clear green margin on all four sides. Style: polished painterly 3D game UI icon, "
    "crisp clean edges, readable at 124x136 pixels — favour a bold clear silhouette over fine "
    "detail.\n"
    "Reject: no text, no letters, no numbers, no watermark; no pink cherry blossom / sakura; "
    "no red-and-white circus stripes; no anchor, no compass, no shells, no pearls, no waves; "
    "no snow, no ice, no frost crystals; no neon glow; no photorealistic photo; "
    "no flat minimal vector design; no shadow cast onto the green background."
)

JOBS = {"visit_icon": dict(prompt=ICON, ref=REF_ICON, aspect="square")}


def main():
    only = set(sys.argv[1:]) or None
    tasks = {}
    for name, j in JOBS.items():
        if only and name not in only:
            continue
        assert os.path.exists(j["ref"]), "参考图不存在: " + j["ref"]
        params = {"prompt": j["prompt"], "model": "gpt", "aspect_ratio": j["aspect"]}
        r = subprocess.run([sys.executable, GRFAL, "--tool", "generate_image",
                            "--params", json.dumps(params, ensure_ascii=False),
                            "--file", "image=" + j["ref"], "--submit-only"],
                           capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
        tid = m.group(1) if m else None
        tasks[name] = {"task_id": tid, "raw_head": out[:300]}
        print("%-14s task_id=%s" % (name, tid))
        if not tid:
            print("   提交输出头: %s" % out[:300])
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
