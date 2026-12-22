# -*- coding: utf-8 -*-
"""周年头衔框 · 中央皇冠三档（璀璨/黄金/白银）—— 整张直出，一档一张。

用户 2026-08-25：
  「柳柳的头衔可以用V1」
  「后续要改一下上面那个皇冠，出3个版本，璀璨皇冠、黄金皇冠、白银皇冠，对应不同的排行榜排序」
  「凌霜的也要加，中央样式配色和样式都要有改动，配色是最主要的变化点」
  「建议是不分离，还是一张图直出」「不要去拼或者改，都让AI直出就行」

⇒ 2 个配色线 × 3 档 = **6 张整框直出**。不抠件、不合成、不改色。

## 为什么「配色是最主要的变化点」是对的（实测数据）
在 752×192 成品里，中央件的实际占位：
  柳柳皇冠  = 62×42 px（33% 缩放后 ≈ 20×14 px）
  凌霜月徽  = 96×53 px（33% 缩放后 ≈ 32×18 px）
⇒ 这个尺寸下**形体繁复度基本读不出**，能读出的只有色相与明度。
   所以三档按「暖金 / 冷银 / 高饱和虹彩」三个互不相邻的色相区分，而不是靠加冠齿数量。

## 三档的色相分工（保证 33% 下两两可分）
| 档 | 金属 | 宝石 | 小尺寸读到的印象 |
|---|---|---|---|
| 璀璨皇冠 | 虹彩棱镜白金（彩虹火彩） | 多色彩钻 | **一团彩** |
| 黄金皇冠 | 暖抛光黄金 | 琥珀/黄玉 | **暖金** |
| 白银皇冠 | 冷抛光白银/铂 | 苍白冷调 | **冷白** |

## 参考图
ref1 = 已定稿框的**绿幕原图 2048×1152**（柳柳 v1 / 凌霜 v3d），作「除中央件外全部照抄」的构图基准。
⚠️ 出图公约：ref1 是**要被逐像素照抄的对象**，属于有意为之的同构参考；
   不再额外塞同类成品图（那会被模型当内容参考，深海的贝壳就是这么串进来的）。
"""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(BASE)

REF = {
    "liuliu": os.path.join(ART, "柳柳_两端方向", "_raw", "liuliu_side_v1_rose_raw.png"),
    "frost": os.path.join(ART, "凌霜_v3细化", "frost_v3d_bold_ribbon_原图.png"),
}

# 每条线「除中央件外必须逐像素保住」的描述
KEEP = {
    "liuliu": (
        "Keep EVERYTHING ELSE identical to reference image 1: the deep saturated sapphire "
        "royal-blue inner panel (clean and evenly lit so white title text could sit on it), "
        "the large blooming rose clusters at both left and right ends (two or three big fully "
        "open blooms per side, half creamy white and half deep sapphire blue, seated in gilded "
        "scrolled cradles with gilded acanthus leaves behind), the gilded gold frame body with "
        "warm specular highlights, the single diamond-cut blue sapphire centered on the bottom "
        "edge, the overall silhouette and proportions. Strict left-right mirror symmetry."
    ),
    "frost": (
        "Keep EVERYTHING ELSE identical to reference image 1: the near-black obsidian inner panel "
        "with faint warm gold dust speckles (dark but not flat black, evenly lit so pale title "
        "text could sit on it), the bold gilded scrollwork volutes at both left and right ends "
        "with the ribbon sweep and the small hanging obsidian teardrop pendants below each end, "
        "the antique dark-gold frame body with crisp warm specular highlights and deep bronze "
        "shading in the recesses, the small diamond-cut dark gem centered on the bottom edge, "
        "the overall silhouette and proportions. Strict left-right mirror symmetry."
    ),
}

# 中央件的「本线语言」——换成皇冠后仍要认得出是同一期
CREST_LANG = {
    "liuliu": (
        "a royal banquet crown seen from the front, star-tipped crown points, a round cabochon "
        "gem on the crown brow, small gilded winged ornament bands spreading a short distance to "
        "both sides of the crown, sapphire-blue enamel filling the arches between the points"
    ),
    "frost": (
        "a royal crown seen from the front whose brow ornament is a crescent moon, sharp "
        "star-tipped crown points with one taller eight-pointed star at the very top, obsidian "
        "black enamel filling the arches between the points, small gilded ornament bands "
        "spreading a short distance to both sides"
    ),
}

TIERS = {
    "radiant": dict(
        cn="璀璨皇冠", order=1,
        metal=(
            "IRIDESCENT PRISMATIC PLATINUM with rainbow fire — the crown metal throws multi-"
            "coloured prismatic reflections (violet, cyan, magenta, warm amber) like fire opal "
            "and rainbow-cut diamond. Set with many small MULTI-COLOURED brilliant-cut gems "
            "across the whole crown. Very high chroma and very bright: at a glance this crown "
            "must read as A BURST OF MANY COLOURS, clearly the richest of the three."
        ),
        size=(
            "CREST SIZE — THIS OVERRIDES THE SIZE GUIDANCE ABOVE: this is the TOP-TIER badge, "
            "so make the crown NOTICEABLY LARGER than an ordinary small crest. It rises above "
            "the top edge of the plaque by roughly ONE THIRD of the plaque height and spans "
            "roughly ONE FIFTH of the plaque width — taller, wider and visibly more massive, "
            "with longer crown points. It must be obvious at a glance that this crown is BIGGER "
            "than the plainer gold and silver crowns of the same family, while still sitting "
            "cleanly on the top edge and not overpowering the plaque."
        ),
    ),
    "gold": dict(
        cn="黄金皇冠", order=2,
        metal=(
            "WARM POLISHED YELLOW GOLD, rich and saturated, with warm specular highlights and "
            "dark bronze shading in the recesses. Set with amber and golden-topaz gems. "
            "At a glance this crown must read as UNAMBIGUOUSLY WARM GOLD — no cool tones, "
            "no rainbow, no silver."
        ),
    ),
    "silver": dict(
        cn="白银皇冠", order=3,
        metal=(
            "COOL POLISHED SILVER AND PLATINUM, pale blue-white, low saturation and high "
            "lightness, with crisp cool-white specular highlights and cool grey shading in the "
            "recesses. Set with pale ice-white and pale blue-grey gems. Slightly simpler and "
            "plainer than the other two crowns. At a glance this crown must read as "
            "UNAMBIGUOUSLY COOL SILVER-WHITE — no yellow, no warm gold, no rainbow."
        ),
    ),
}

BAN = (
    "Reject: no text, no letters, no numbers, no watermark; no red-and-gold circus palette, "
    "no red-and-white stripes; no anchor, no compass, no ship wheel, no waves, no shells, "
    "no pearls; no beast heads; no neon glow; no photorealistic photo; no flat minimal vector "
    "design; no shadow cast onto the green background."
)

COMPO = (
    "Composition: one single nameplate centered on a flat solid pure green #00FF00 background "
    "with green margin all around. The nameplate artwork's own bounding box is about 2.85 to 1 "
    "in width to height — clearly wide, but thick, heavy and substantial. It must NOT be a thin "
    "elongated 4:1 strip, and must NOT be a squarish 2:1 block. "
    "Style: polished 3D game UI asset render, crisp clean edges suitable for a small UI sprite."
)


def build(line, tier_key):
    t = TIERS[tier_key]
    return (
        "Recreate the ornate title nameplate shown in reference image 1 EXACTLY, changing ONLY "
        "the single central crest that sits on the top edge in the middle. "
        + KEEP[line] + "\n\n"
        "NEW CENTRAL TOP CREST — replace whatever crest is currently there with " + CREST_LANG[line]
        + ". The crest is the same physical size and sits in the same position as the crest it "
        "replaces: it rises above the top edge of the plaque by roughly one fifth of the plaque "
        "height and is about one eighth of the plaque width. Keep it compact and legible — this "
        "crest will be viewed at about 60 pixels wide in game, so favour a bold clear silhouette "
        "over fine detail.\n\n"
        "CREST MATERIAL (this is the most important part of the brief): " + t["metal"] + "\n\n"
        + t.get("size", "") + "\n\n"
        + COMPO + "\n" + BAN
    )


def main():
    only = set(sys.argv[1:]) or None   # 例: python _gen_submit.py liuliu_radiant frost_radiant
    tasks = {}
    for line in ("liuliu", "frost"):
        ref = REF[line]
        assert os.path.exists(ref), "参考图不存在: " + ref
        for tier_key in ("radiant", "gold", "silver"):
            name = "%s_%s" % (line, tier_key)
            if only and name not in only:
                continue
            prompt = build(line, tier_key)
            params = {"prompt": prompt, "model": "gpt", "aspect_ratio": "landscape_16_9"}
            cmd = [sys.executable, GRFAL, "--tool", "generate_image",
                   "--params", json.dumps(params, ensure_ascii=False),
                   "--file", "image=" + ref, "--submit-only"]
            r = subprocess.run(cmd, capture_output=True)
            out = r.stdout.decode("utf-8", "replace")
            tid = None
            try:
                import re
                m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
                if m:
                    tid = m.group(1)
            except Exception:
                pass
            tasks[name] = {"task_id": tid, "tier_cn": TIERS[tier_key]["cn"],
                           "line": line, "raw_head": out[:300]}
            print("%-18s task_id=%s" % (name, tid))
            with open(os.path.join(BASE, "_params_%s.json" % name), "w",
                      encoding="utf-8") as f:
                json.dump(params, f, ensure_ascii=False, indent=1)
    tp = os.path.join(BASE, "_tasks.json")
    merged = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
    merged.update(tasks)              # 只覆盖本轮重跑的，别冲掉没跑的那几张
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in tasks.values() if v["task_id"])
    print("\n提交 %d/%d 成功，task 清单已合并写入" % (ok, len(tasks)))
    return 0 if ok == len(tasks) else 1


if __name__ == "__main__":
    sys.exit(main())
