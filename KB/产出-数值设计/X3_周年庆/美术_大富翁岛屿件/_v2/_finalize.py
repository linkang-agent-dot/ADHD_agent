# -*- coding: utf-8 -*-
r"""周年大富翁岛屿件 v2 收尾：抠绿幕 → 限主体 157×168 → **底边强制对齐 y=203** → 184×224 画布。

## 为什么重出（用户 2026-08-26「建议重出岛屿图」）
v1（现网既有件）两个问题：
1. **底边基线极差 34px**（lucky186 / mystery200 / start209 / treasure217 / diamond220）⇒ 实机浮空错位
2. 配色是**蓝晶**，和柳柳线撞色；凌霜期该走黑金
我先前只做了「重排版对齐基线」，配色没动 ⇒ 本轮按周年主色重出。

## ★ 规格是「容差」不是死值（横比现役各套实测）
| 套 | 底边 y | 极差 |
|---|---|---|
| 尼罗 | 202, 203 | **1px** |
| 马戏 | 199, 201, 205 | 6px |
| 深海 | 196-204 | 8px |
| 周年 v1 | 186-220 | **34px** ← 差一个数量级 |
⇒ 本脚本直接**强制全部对齐 203**（取尼罗基准），极差 0px，比现役任何一套都严。

## 主体限 157×168 的来历
DK 清单记录的岛屿件规格。v1 里 `treasure` 宽 184 顶满画布、`diamond` 高 216，都超了 ⇒
超限一律 premultiplied LANCZOS 等比缩进限内（缩放走 premultiplied，避免透明像素把黑渗进边缘出暗边）。

## 验收
① 五张底边极差必须 0；② 主体不超 157×168；③ 四角 alpha=0；
④ **抠完查残留纯绿边**（`verify_transparency.py` 只管透明度不管色边）；
⑤ 出「原件 vs 新件」并排 + 小尺寸（岛屿在盘面上很小，33% 下要还认得出岛型）。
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
REFDIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvVoyage"
CANVAS = (184, 224)
LIMIT = (157, 168)
BASELINE = 203
NAMES = ["start", "treasure", "mystery", "diamond", "lucky"]


def run(a):
    r = subprocess.run([sys.executable] + a, capture_output=True)
    return r.returncode


def fit(src, dst):
    cut = os.path.join(RAW, os.path.basename(src).replace("_raw", "_cut"))
    if run([os.path.join(S, "chroma_key.py"), "--in", src, "--out", cut, "--tol", "60"]):
        return None, "抠图失败"
    im = Image.open(cut).convert("RGBA")
    a = np.array(im)
    ys, xs = np.where(a[:, :, 3] > 16)
    art = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w, h = art.size
    sc = min(1.0, LIMIT[0] / w, LIMIT[1] / h)
    if sc < 1.0:
        arr = np.array(art).astype(np.float32)
        af = arr[:, :, 3:4] / 255.0
        pre = np.concatenate([arr[:, :, :3] * af, arr[:, :, 3:4]], axis=2)
        t = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), "RGBA") \
                 .resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.LANCZOS)
        o = np.array(t).astype(np.float32)
        a2 = o[:, :, 3:4] / 255.0
        rgb = np.where(a2 > 1e-4, o[:, :, :3] / np.maximum(a2, 1e-4), 0.0)
        art = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), o[:, :, 3:4]],
                                             axis=2).astype(np.uint8), "RGBA")
        w, h = art.size
    cv = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    cv.alpha_composite(art, ((CANVAS[0] - w) // 2, BASELINE - h))   # ★底边钉在 203
    cv.save(dst)
    return cv, "OK"


def green_edge(im):
    """残留纯绿边检查：不透明像素里绿色明显主导的比例。"""
    a = np.array(im).astype(float)
    m = a[:, :, 3] > 32
    if not m.any():
        return 0.0
    r, g, b = a[:, :, 0][m], a[:, :, 1][m], a[:, :, 2][m]
    return float((g - np.maximum(r, b) > 40).mean() * 100)


def main():
    made = []
    for n in NAMES:
        src = os.path.join(RAW, "%s_raw.png" % n)
        if not os.path.exists(src):
            print("  缺原图 %s" % n)
            continue
        dst = os.path.join(BASE, "island_%s.png" % n)
        im, msg = fit(src, dst)
        if im is None:
            print("  %-9s %s" % (n, msg))
            continue
        b = im.getbbox()
        made.append((n, dst, im))
        corners = all(np.array(im)[y, x, 3] == 0 for y, x in
                      ((0, 0), (0, CANVAS[0] - 1), (CANVAS[1] - 1, 0), (CANVAS[1] - 1, CANVAS[0] - 1)))
        print("  %-9s 主体 %3dx%-3d 底边y=%-4d 四角透明=%s 残留绿边 %.2f%%"
              % (n, b[2] - b[0], b[3] - b[1], b[3], corners, green_edge(im)))

    if made:
        ys = [im.getbbox()[3] for _, _, im in made]
        over = [(n, im.getbbox()) for n, _, im in made
                if im.getbbox()[2] - im.getbbox()[0] > LIMIT[0] or im.getbbox()[3] - im.getbbox()[1] > LIMIT[1]]
        print()
        print("  底边极差 = %d px  %s" % (max(ys) - min(ys), "✅" if max(ys) - min(ys) == 0 else "⚠️"))
        print("  超主体限(157x168) = %d 张 %s" % (len(over), over or ""))

    # 对比图：上排现役件 / 中排新件 / 下排新件 33%
    if made:
        W, H = CANVAS
        cv = Image.new("RGB", (len(made) * (W + 10) + 10, H * 2 + int(H * 0.34) + 96), (34, 34, 42))
        d = ImageDraw.Draw(cv)
        d.text((10, 4), "上=现役蓝晶件（基线 186-220）", fill=(240, 150, 150))
        d.text((10, H + 32), "中=新件黑金（基线统一 203）", fill=(150, 230, 170))
        d.text((10, H * 2 + 60), "下=新件 33%（盘面实际观感）", fill=(200, 200, 220))
        for i, (n, _, im) in enumerate(made):
            x = 10 + i * (W + 10)
            old = os.path.join(REFDIR, "img_Activity_voyage_anniversary_island_%s.png" % n)
            for row, src in ((0, old), (1, None)):
                cell = Image.new("RGBA", (W, H), (48, 48, 58, 255))
                cell.alpha_composite(Image.open(src).convert("RGBA") if src else im)
                ImageDraw.Draw(cell).line([(0, BASELINE), (W, BASELINE)], fill=(255, 90, 90, 170))
                y = 20 + row * (H + 30)
                cv.paste(cell.convert("RGB"), (x, y))
                d.text((x, y - 14), n, fill=(225, 228, 236))
            sm = im.resize((int(W * 0.34), int(H * 0.34)), Image.LANCZOS)
            base = Image.new("RGBA", sm.size, (48, 48, 58, 255)); base.alpha_composite(sm)
            cv.paste(base.convert("RGB"), (x, H * 2 + 76))
        out = os.path.join(BASE, "_新旧对比.png")
        cv.save(out)
        print("\n  对比图: %s" % out)
    return 0 if len(made) == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
