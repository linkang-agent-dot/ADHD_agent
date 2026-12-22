# -*- coding: utf-8 -*-
"""按「数据段 + 统一口径」生成一批 media-worker task json。

设计：**口径（STYLE / 否定段）写死在本文件，各批只换数据段**，
这样批与批之间的画风、配色、禁止元素规则严格一致，不会漂。

用法：
    python run_batch.py --items batch2_items.py          # 生成第 2 批
    python run_batch.py --items batch3_items.py --dry    # 只看会生成什么

数据段文件格式见 batch2_items.py：一个 ITEMS 列表，每项
    (id, 中文名, EN描述, 目标bbox句, 锚图标记, 禁止元素, shape标注)
锚图标记：
    'ORIG:<DK号>'                 用被替换的现役原件当锚（识别符弱的件）
    'CHEST' / 'TRIDENT' / 'CLAM'  用同批已通过的海洋件当锚
                                  （识别符强的件必须走这条，第1批已验证 4/4 成立）

生成完会打印 task_id 列表，**主 agent 必须在同一动作块里逐个派 worker**
（x3-media Gotcha 17：写完 json 不派会无限躺尸）。
"""
import argparse
import datetime
import importlib.util
import io
import json
import os
import random
import sys

for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

TASKS = r"C:\Users\linkang\.claude\skills\x3-media\state\tasks"
OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\海底探秘_20260916"
T = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvDigKeys\Treasures"

ANCHORS = {
    "CHEST":   OUT + r"\850201_沉船宝箱_raw_alt1.png",
    "TRIDENT": OUT + r"\850235_海神三叉戟_raw.png",
    "CLAM":    OUT + r"\850202_巨型砗磲_raw.png",
}

# ── 统一口径：改这里 = 改全批，别在数据段里各写各的 ──────────────────
STYLE = (
    "Semi-realistic 3D game asset render, LOW saturation, PBR metal and worn material feel, "
    "soft top-down key light with gentle rim light, thick painterly shading, clean readable silhouette, "
    "single object centred, no ground shadow. "
    "Do NOT make it bright toy-like plastic candy colours. "
    "Colour palette: deep-sea blue-green, aged brass, tarnished silver, weathered pirate gold, "
    "barnacle grey, warm amber accents. "
    "*** NO PINK, NO MAGENTA, NO HOT-RED coral or growths anywhere - accents must stay within warm amber, "
    "weathered gold and verdigris copper-green only. *** "
    "Absolutely NO text, NO letters, NO words, NO numerals anywhere. "
    "ONE SINGLE object, do NOT generate multiple objects or a grid. "
    "Do NOT add any extra prop, accessory or duplicate of the object. "
    "Background: plain solid green screen background, NOT transparent, NOT checkerboard."
)


def anti(forbid):
    """参考图只作渲染语言 + 逐件点名禁止继承的原件部件（金币两连废的对策）。"""
    return (
        "The reference image is for RENDERING STYLE ONLY - lighting, material response, saturation level, "
        "line weight and level of detail. Do NOT copy its subject matter, its emblem, or any of its parts. "
        "Do NOT include: " + forbid + ". "
        "Also never include any guitar, musical instrument, music note, neon tube, tech panel or cyan tech-glow - "
        "the original asset set is a rock-music theme and none of it belongs in this ocean theme."
    )


def load_items(path):
    spec = importlib.util.spec_from_file_location("items_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ITEMS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True, help="数据段 .py 路径（含 ITEMS 列表）")
    ap.add_argument("--batch", default="", help="批次号，写进 user_prompt，如 3")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    items_path = a.items
    if not os.path.isabs(items_path):
        items_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), items_path)
    items = load_items(items_path)

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    tag = ("第%s批" % a.batch) if a.batch else "批量"
    ids = []
    for i, (tid, cn, en, box, anchor_tag, forbid, shape) in enumerate(items):
        if anchor_tag.startswith("ORIG:"):
            anchor = os.path.join(T, anchor_tag.split(":", 1)[1] + ".png")
            kind = "被替换的现役原件"
        else:
            anchor = ANCHORS[anchor_tag]
            kind = "同批已通过的海洋件（原件识别符过强，故意不用原件当锚；第1批已验证 4/4 成立）"
        if not os.path.exists(anchor):
            print("!! 锚图不存在，跳过:", tid, anchor)
            continue

        task_id = "%s-%02d%s%s" % (ts, i, random.choice("0123456789abcdef"), random.choice("0123456789abcdef"))
        ids.append((task_id, tid, cn, shape))
        notes = (
            "换皮件（" + shape + "）" + tag + "。风格锚=" + kind + "。"
            "☠出图后必须裁局部放大到 >=560px 目检（禁止只看缩略图，金币就是缩略图误判）："
            "①物件数量只有1个 ②长宽比符合要求 ③无凭空多余道具 "
            "④**无任何继承自原件的元素：" + forbid + "** ⑤无粉红/品红色珊瑚或增生物。"
            "五项全过才走透明链：remove_background -> verify_transparency -> despill_alpha -> 复验 -> "
            "resize 350x350（保比例不拉伸，居中）。"
        )
        j = {
            "schema_version": 1, "task_id": task_id, "status": "pending", "type": "activity_icon",
            "user_prompt": "X3挖孔『海底探秘』" + tag + "：" + tid + " " + cn + "（" + shape + "）",
            "goal": ("产出可直接覆盖 Treasures/ 的 350x350 透明底宝物图。物件长宽比必须符合棋盘格子形状（"
                     + box + "）。☠验收必须裁局部放大 >=560px，逐项核有无继承原件元素：" + forbid
                     + "。accent 只允许暖琥珀/做旧金/铜绿，禁粉红。"),
            "params": {
                "model": "gpt",
                "reference_images": [anchor],
                "output_dir": OUT,
                "output_filename": tid + "_" + cn + ".png",
                "postprocess": "transparent_icon_350",
                "prompt": en + ". " + box + ". " + anti(forbid) + " " + STYLE,
                "notes": notes,
            },
            "started_at": None, "finished_at": None,
            "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
            "error": None, "retry_count": 0, "created_by": "main-agent",
        }
        if not a.dry:
            io.open(os.path.join(TASKS, task_id + ".json"), "w", encoding="utf-8").write(
                json.dumps(j, ensure_ascii=False, indent=2))

    for t in ids:
        print(t[0], t[1], t[2], t[3])
    print("共 %d 件%s" % (len(ids), "（dry，未落盘）" if a.dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
