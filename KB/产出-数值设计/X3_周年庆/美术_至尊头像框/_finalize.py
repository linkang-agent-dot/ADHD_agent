# -*- coding: utf-8 -*-
r"""至尊头像框收尾：抠绿幕 → 256×256 → **硬校验中央真镂空** → 横比。

## 规格（量现役 99 张所得）
256×256 透明底，圆环结构，正中圆形镂空。

## ★ 中央镂空要校验，但门线**按现役实测定**，别拍脑袋要求全 0
头像框叠在玩家头像**之上**，中央被挡住会糊住头像。但"必须 alpha 全 0"过严 ——
实测现役 98 张里：71 张中心圆完全干净，其余 27 张有装饰探入，
**最脏的到 1628 个不透明像素**（`AFD` 1628 / `tavern01-03` 各 ~1440 / `winemaking` ~860）。
（校验圆 = 中心直径 45%，共 10429 像素。）
⇒ 门线取 **≤ 900 个**（低于现役上限、也低于 tavern 那几张，留足余量）。
   我第一版写死"必须全 0"，把两张只探入 20 / 344 像素的好图拒了 —— 那是门线错了不是图错了。

## 外圈也要留白
环外四角必须透明（否则叠上去会出方块底）。同样硬校验。
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

S = r"C:\Users\linkang\.claude\skills\x3-media\scripts"
BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
AF = r"C:\x3-project\client\Assets\Res\UI\Spirits\Personalise\AvatarFrame"
CANVAS = (256, 256)
CENTER_FRAC = 0.45          # 中心镂空校验直径占比
# 门线按现役 98 张实测定：71 张全 0，最脏 1628px（AFD）/ ~1440px（tavern）。取 900 留余量。
CENTER_MAX_PX = 900

JOBS = {
    "frost": "Img_Player_AvatarFrame_anniv_frost_supreme",
    "liuliu": "Img_Player_AvatarFrame_anniv_liuliu_supreme",
}


def premul_resize(im, size):
    a = np.array(im).astype(np.float32)
    af = a[:, :, 3:4] / 255.0
    pre = np.concatenate([a[:, :, :3] * af, a[:, :, 3:4]], axis=2)
    t = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)
    o = np.array(t).astype(np.float32)
    a2 = o[:, :, 3:4] / 255.0
    rgb = np.where(a2 > 1e-4, o[:, :, :3] / np.maximum(a2, 1e-4), 0.0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), o[:, :, 3:4]],
                                          axis=2).astype(np.uint8), "RGBA")


def center_alpha_max(im, frac=CENTER_FRAC):
    a = np.array(im)[:, :, 3]
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = min(h, w) * frac / 2.0
    mask = (xx - w / 2.0) ** 2 + (yy - h / 2.0) ** 2 <= r * r
    return int(a[mask].max()), int((a[mask] > 16).sum())


def main():
    only = set(sys.argv[1:]) or None
    made, bad = [], []
    print("=== 生成 ===")
    for name, dk in JOBS.items():
        if only and name not in only:
            continue
        src = os.path.join(RAW, "%s_raw.png" % name)
        if not os.path.exists(src):
            print("  %-8s 🔴 缺原图" % name)
            continue
        cut = os.path.join(RAW, "%s_cut.png" % name)
        r = subprocess.run([sys.executable, os.path.join(S, "chroma_key.py"),
                            "--in", src, "--out", cut, "--tol", "60"], capture_output=True)
        assert r.returncode == 0, "抠图失败: " + r.stdout.decode("utf-8", "replace")[:200]
        im = Image.open(cut).convert("RGBA")
        bb = im.getbbox()
        assert bb, "抠完全透明"
        art = im.crop(bb)
        # 环是圆的 ⇒ 直接等比撑满方画布（不留边，现役件也是满幅）
        art = premul_resize(art, CANVAS)
        cmax, cnt = center_alpha_max(art)
        corners = all(np.array(art)[y, x, 3] == 0 for y, x in
                      ((0, 0), (0, CANVAS[0] - 1), (CANVAS[1] - 1, 0), (CANVAS[1] - 1, CANVAS[0] - 1)))
        ok = cnt <= CENTER_MAX_PX and corners
        tag = ("✅ 中心探入 %d px（门线 %d）" % (cnt, CENTER_MAX_PX)) if ok else               ("🔴 中心探入 %d px 超门线 %d（会挡住头像）" % (cnt, CENTER_MAX_PX) if cnt > CENTER_MAX_PX
               else "🔴 四角不透明")
        print("  %-8s %-46s %s" % (name, dk[:46], tag))
        if not ok:
            bad.append((name, dk, art, cmax, cnt))
            continue
        dst = os.path.join(BASE, dk + ".png")
        art.save(dst)
        made.append((name, dk, dst))

    if bad:
        print()
        print("  🔴 %d 张未达标，**未落地**（门线 %d px，按现役实测定）。" % (len(bad), CENTER_MAX_PX))
        print("     处置：改 prompt 再出一轮（强调中央纯绿、不许任何东西跨过中心），")
        print("     或对这几张做一次中心圆强制打透（但那会切掉跨过中心的装饰，先看图再决定）。")

    # 横比图：现役两张 + 新件，中灰底看透明区
    cells = [("现役 anniversary", os.path.join(AF, "Img_Player_AvatarFrame_anniversary.png")),
             ("现役 05", os.path.join(AF, "Img_Player_AvatarFrame_05.png"))]
    cells += [("★" + n, p) for n, _dk, p in made]
    ths = []
    for tag, p in cells:
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGBA").resize((220, 220), Image.LANCZOS)
        c = Image.new("RGBA", (220, 220), (96, 96, 110, 255))
        c.alpha_composite(im)
        ths.append((tag, c.convert("RGB")))
    for n, dk, art, _c, _k in bad:
        c = Image.new("RGBA", (220, 220), (96, 96, 110, 255))
        c.alpha_composite(art.resize((220, 220), Image.LANCZOS))
        ths.append(("🔴" + n, c.convert("RGB")))
    if ths:
        cv = Image.new("RGB", (len(ths) * 230 + 10, 250), (28, 28, 36))
        d = ImageDraw.Draw(cv)
        x = 10
        for tag, t in ths:
            d.text((x, 4), tag[:26], fill=(235, 235, 245))
            cv.paste(t, (x, 22))
            x += 230
        out = os.path.join(BASE, "_横比.png")
        cv.save(out)
        print("\n  横比图: %s" % out)
    return 1 if bad or not made else 0


if __name__ == "__main__":
    sys.exit(main())
