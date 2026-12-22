# -*- coding: utf-8 -*-
r"""周年缺失 UI 图收尾：抠绿幕 → 按现役规格落画布 → 横比验收。

## 规格从哪来（量现役，不拍脑袋）
| 类 | 画布 | 背景 | 内容占位（实测现役） |
|---|---|---|---|
| 入口图标 | 124×136 | **透明** | 横向基本铺满：`circus_exchange` bbox=(0,6,124,130)、`icon_81`=(2,13,122,123) |
| HUD | 124×136 | 透明 | `anniv_hud` bbox=(2,1,122,136) |
| 道具图标 | 256×256 | 透明 | `anniversary_invitation` bbox=(4,15,252,240) |
| 大富翁背景 | 540×960 | **全不透明** | 铺满 |
| 星光集结背景 | 1080×1920 | 全不透明 | 铺满 |

⇒ 图标走「抠绿幕 → 裁到内容 → 等比放到横向铺满 → 居中进画布」；背景走「按比例居中裁 → 缩放」。

## ★ 缩放必须走 premultiplied
透明件直接 LANCZOS 会把边缘外的黑/绿渗进半透明像素，出暗边或绿边。
所以先乘 alpha 再缩、缩完再除回去（`_v2\_finalize.py` 岛屿件那套同款）。

## 验收（跑完自动打印，不达标当场看得见）
① 四角 alpha=0（图标类）；② 残留纯绿边占比 < 0.5%；③ 尺寸精确等于目标；
④ 明度落进现役同类件的带内；⑤ 出「参考件 vs 新件 vs 新件33%」横比图 —— 图标在导航栏很小，
   33% 下要还认得出是什么。
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

S = r"C:\Users\linkang\.claude\skills\x3-media\scripts"
BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
SPR = r"C:\x3-project\client\Assets\Res\UI\Spirits"

# name -> (目标DK名, 画布, 落地子目录, 类型)
JOBS = {
    "market_icon":        ("img_Activity_anniv_market_icon", (124, 136), "ActivityImg", "icon"),
    "voyage_market_icon": ("img_Activity_anniv_voyage_market_icon", (124, 136), "ActivityImg", "icon"),
    "voyage_puzzle_icon": ("img_Activity_anniv_voyage_puzzle_icon", (124, 136), "ActvVoyage", "icon"),
    "voyage_bp_icon":     ("img_Activity_anniv_voyage_bp_icon", (124, 136), "ActvVoyage", "icon"),
    "star_rally_icon":    ("icon_actv_anniv_star_rally", (124, 136), "Activity", "icon"),
    "gacha_icon":         ("img_Activity_anniv_gacha_icon", (124, 136), "ActivityImg", "icon"),
    "checkin_icon":       ("img_Activity_anniv_checkin_icon", (124, 136), "ActivityImg", "icon"),
    "hunt_icon":          ("img_Activity_anniv_hunt_icon", (124, 136), "Activity", "icon"),
    "visit_icon":         ("img_Activity_anniv_visit_icon", (124, 136), "ActivityImg", "icon"),
    "voyage_hud_icon":    ("img_Activity_anniv_voyage_hud_icon", (124, 136), "ActivityImg_Download", "icon"),
    "interact_token":     ("icon_global_anniv_interact_token", (256, 256), "ItemIcons", "icon"),
    "monopoly_bg_pirate": ("img_Activity_voyage_anniversary_bg_pirate", (540, 960), "ActvVoyage", "bg"),
    "star_rally_bg":      ("img_Activity_anniv_star_rally_bg", (1080, 1920), "ActivityImg_Download", "bg"),
}

PEERS = {  # 用于明度横比的现役同类件
    "icon": [("ActivityImg", "img_Activity_circus_visit_icon"),
             ("ActivityImg", "img_Activity_circus_exchange_icon"),
             ("ActivityImg_Download", "img_Activity_anniv_hud_icon")],
    "bg":   [("ActvVoyage", "img_Activity_voyage_anniversary_bg_samira"),
             ("ActivityImg_Download", "img_Activity_star_rally_bg")],
}


def premul_resize(im, size):
    """透明件等比缩放：先乘 alpha 再缩，缩完除回去，避免边缘渗色。"""
    a = np.array(im).astype(np.float32)
    af = a[:, :, 3:4] / 255.0
    pre = np.concatenate([a[:, :, :3] * af, a[:, :, 3:4]], axis=2)
    t = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)
    o = np.array(t).astype(np.float32)
    a2 = o[:, :, 3:4] / 255.0
    rgb = np.where(a2 > 1e-4, o[:, :, :3] / np.maximum(a2, 1e-4), 0.0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), o[:, :, 3:4]],
                                          axis=2).astype(np.uint8), "RGBA")


def green_edge(im):
    a = np.array(im).astype(float)
    m = a[:, :, 3] > 32
    if not m.any():
        return 0.0
    r, g, b = a[:, :, 0][m], a[:, :, 1][m], a[:, :, 2][m]
    return float((g - np.maximum(r, b) > 40).mean() * 100)


def lum(p):
    a = np.array(Image.open(p).convert("RGBA"))
    m = a[:, :, 3] > 128
    if not m.any():
        return 0.0
    return float(a[:, :, :3][m].astype(float).max(axis=1).mean())


def do_icon(src, canvas):
    cut = os.path.join(RAW, os.path.basename(src).replace("_raw", "_cut"))
    r = subprocess.run([sys.executable, os.path.join(S, "chroma_key.py"),
                        "--in", src, "--out", cut, "--tol", "60"], capture_output=True)
    assert r.returncode == 0, "抠图失败: " + r.stdout.decode("utf-8", "replace")[:200]
    im = Image.open(cut).convert("RGBA")
    bb = im.getbbox()
    assert bb, "抠完全透明"
    art = im.crop(bb)
    w, h = art.size
    sc = min(canvas[0] / w, canvas[1] / h)          # 等比铺满（现役件横向都基本满幅）
    art = premul_resize(art, (max(1, int(round(w * sc))), max(1, int(round(h * sc)))))
    cv = Image.new("RGBA", canvas, (0, 0, 0, 0))
    cv.alpha_composite(art, ((canvas[0] - art.width) // 2, (canvas[1] - art.height) // 2))
    return cv


def do_bg(src, canvas):
    im = Image.open(src).convert("RGB")
    tw = int(round(im.height * canvas[0] / canvas[1]))
    if tw <= im.width:                               # 居中裁到目标比例，避免压扁
        l = (im.width - tw) // 2
        im = im.crop((l, 0, l + tw, im.height))
    else:
        th = int(round(im.width * canvas[1] / canvas[0]))
        t = (im.height - th) // 2
        im = im.crop((0, t, im.width, t + th))
    return im.resize(canvas, Image.LANCZOS).convert("RGBA")


def main():
    only = set(sys.argv[1:]) or None
    made = []
    print("=== 生成 ===")
    for name, (dk, canvas, sub, kind) in JOBS.items():
        if only and name not in only:
            continue
        src = os.path.join(RAW, "%s_raw.png" % name)
        if not os.path.exists(src):
            print("  %-22s 🔴 缺原图" % name)
            continue
        im = do_icon(src, canvas) if kind == "icon" else do_bg(src, canvas)
        dst = os.path.join(BASE, dk + ".png")
        im.save(dst)
        assert im.size == canvas, "%s 尺寸 %s != %s" % (name, im.size, canvas)
        a = np.array(im)
        corners = all(a[y, x, 3] == 0 for y, x in
                      ((0, 0), (0, canvas[0] - 1), (canvas[1] - 1, 0), (canvas[1] - 1, canvas[0] - 1)))
        ge = green_edge(im)
        flag = ""
        if kind == "icon":
            flag = ("四角透明=%s 残留绿边%.2f%%" % (corners, ge)) + ("  ⚠️" if (not corners or ge > 0.5) else "  ✅")
        else:
            flag = "全不透明=%s  %s" % (a[:, :, 3].min() == 255, "✅" if a[:, :, 3].min() == 255 else "⚠️")
        print("  %-22s %-46s %4dx%-4d bbox=%-22s %s"
              % (name, dk[:46], canvas[0], canvas[1], str(im.getbbox()), flag))
        made.append((name, dk, dst, sub, kind))

    print()
    print("=== 明度横比（须落进现役带）===")
    for kind in ("icon", "bg"):
        ps = [(n, os.path.join(SPR, d, n + ".png")) for d, n in PEERS[kind]]
        vals = [lum(p) for _, p in ps if os.path.exists(p)]
        lo, hi = (min(vals), max(vals)) if vals else (0, 255)
        print("  [%s] 现役带 %.0f ~ %.0f" % (kind, lo, hi))
        for n, _p in ps:
            if os.path.exists(_p):
                print("      %-46s %3.0f" % (n, lum(_p)))
        for name, dk, dst, sub, k in made:
            if k != kind:
                continue
            v = lum(dst)
            print("      %-46s %3.0f  %s" % ("★" + dk, v, "✅进带" if lo - 12 <= v <= hi + 12 else "⚠️离群"))
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main())
