# -*- coding: utf-8 -*-
r"""周年入口框架五件套收尾：抠绿幕 → 按现役规格落画布 → 横比验收。

## 规格与「内容占多满」都是量现役得出的，不是拍脑袋
| 件 | 画布 | 现役 Egypt 内容 bbox | 占比 | 落法 |
|---|---|---|---|---|
| bar_top | 1080×112 | (0,0,1080,110) | **横向满幅、纵向几乎满** | 拉满宽，纵向按现役占比对齐 |
| bar_bottom | 1080×140 | (0,0,1080,140) | 满幅 | 同上 |
| btn_exit | 184×136 | (36,22,148,119)=112×97 | 61% × 71% | 居中缩到该占比 |
| tab_light | 180×200 | (1,3,179,200) | 近满 | 近满幅居中 |
| tab_dark | 180×200 | (2,3,180,200) | 近满 | 同上 |

## 🪤 横条不能「等比缩进去」
生成图是 16:9 画幅里躺着一条细横条，抠完内容长宽比可能到 20:1；
按等比缩到 1080 宽 ⇒ 高只有 50 来 px，**比现役细一圈**，实机看得出来。
⇒ 横条走 **拉满画布**（允许纵向轻微拉伸）；这是装饰性栏杆，纵向轻拉不失真，
   而"比现役细一圈"是肉眼可见的回归。两害相权取轻。
   本脚本会打印**实际拉伸倍率**，超过 1.6 倍就会告警（那说明生成图太细，该重出而不是硬拉）。

## 明度必须落进现役带
亮页签要明显亮（Egypt 221）、暗页签要明显暗（Egypt 57），**两者差距**比绝对值更重要。
脚本直接打印「亮/暗比值」和现役比值对照。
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
SPR = r"C:\x3-project\client\Assets\Res\UI\Spirits"
D = os.path.join(SPR, "ActivityImg_Download")

# name -> (目标DK名, 画布, 模式, 内容占比(仅 fit 模式用), 现役参考件)
JOBS = {
    "bar_top":    ("img_Activity_anniv_entry_bar_top", (1080, 112), "stretch", None, "img_Activity_Egypt_bg_2"),
    "bar_bottom": ("img_Activity_anniv_entry_bar_bottom", (1080, 140), "stretch", None, "img_Activity_Egypt_bg_1"),
    "btn_exit":   ("img_Activity_anniv_entry_btn_exit", (184, 136), "fit", (0.61, 0.71), "img_Activity_Egypt_btn_3"),
    # ★ 两个页签必须走 box：等比 fit 会让两张按各自生成比例缩，
    #   实机一排页签里「亮的比暗的窄一圈」肉眼可见（实测 156 vs 175）。
    #   ⇒ 强制填满同一个内容框 176×197（照现役 Egypt 的 178×197），尺寸先对齐，轻微形变可接受。
    "tab_light":  ("img_Activity_anniv_entry_tab_light", (180, 200), "box", (176, 197), "img_Activity_Egypt_btn_2"),
    "tab_dark":   ("img_Activity_anniv_entry_tab_dark", (180, 200), "box", (176, 197), "img_Activity_Egypt_btn_1"),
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
    return float(a[:, :, :3][m].astype(float).max(axis=1).mean()) if m.any() else 0.0


def cut(src):
    dst = os.path.join(RAW, os.path.basename(src).replace("_raw", "_cut"))
    r = subprocess.run([sys.executable, os.path.join(S, "chroma_key.py"),
                        "--in", src, "--out", dst, "--tol", "60"], capture_output=True)
    assert r.returncode == 0, "抠图失败: " + r.stdout.decode("utf-8", "replace")[:200]
    im = Image.open(dst).convert("RGBA")
    bb = im.getbbox()
    assert bb, "抠完全透明"
    return im.crop(bb)


def main():
    only = set(sys.argv[1:]) or None
    made = []
    print("=== 生成 ===")
    for name, (dk, canvas, mode, frac, ref) in JOBS.items():
        if only and name not in only:
            continue
        src = os.path.join(RAW, "%s_raw.png" % name)
        if not os.path.exists(src):
            print("  %-12s 🔴 缺原图" % name)
            continue
        art = cut(src)
        w, h = art.size
        note = ""
        if mode == "stretch":
            sx, sy = canvas[0] / w, canvas[1] / h
            ratio = max(sx, sy) / min(sx, sy)          # 纵横拉伸差异倍率
            note = "拉伸差异 %.2f×%s" % (ratio, "  ⚠️>1.6 建议重出" if ratio > 1.6 else "")
            cv = premul_resize(art, canvas)
        elif mode == "box":
            sx, sy = frac[0] / w, frac[1] / h
            ratio = max(sx, sy) / min(sx, sy)
            note = "填满 %dx%d 形变 %.2f×%s" % (frac[0], frac[1], ratio,
                                              "  ⚠️>1.4 该重出" if ratio > 1.4 else "")
            art = premul_resize(art, frac)
            cv = Image.new("RGBA", canvas, (0, 0, 0, 0))
            cv.alpha_composite(art, ((canvas[0] - frac[0]) // 2, (canvas[1] - frac[1]) // 2))
        else:
            tw, th = int(canvas[0] * frac[0]), int(canvas[1] * frac[1])
            sc = min(tw / w, th / h)
            art = premul_resize(art, (max(1, int(round(w * sc))), max(1, int(round(h * sc)))))
            cv = Image.new("RGBA", canvas, (0, 0, 0, 0))
            cv.alpha_composite(art, ((canvas[0] - art.width) // 2, (canvas[1] - art.height) // 2))
        dst = os.path.join(BASE, dk + ".png")
        cv.save(dst)
        assert cv.size == canvas
        ge = green_edge(cv)
        print("  %-12s %-40s %4dx%-4d bbox=%-22s 绿边%.2f%%  %s"
              % (name, dk[:40], canvas[0], canvas[1], str(cv.getbbox()), ge, note))
        made.append((name, dk, dst, ref))

    print()
    # ---- 两条横条：全幅「花不花」硬门线 ----
    # 顶/底条**整条**都是文字底板：顶条左有组名、右半有货币图标+白色数字；
    # 底条整条压着页签标签。⇒ 必须全幅平，不能只看某一段（v2 只修了最左，中段仍 σ≈42）。
    # ★ 只量「文字带」，必须排除上下边缘的装饰金线 —— 那两条线本身 σ 很高但**不遮字**。
    #   我第一次量全高，顶条得 51、尼罗 45，看着都"不合格"，其实是边缘线在拉高数字。
    #   排除边缘后：v3=1~2 / v2 右半=54~78 / 尼罗右半=27~44，一眼看出谁真干净。
    def seg_sigma(path, seg=12, inset=0.20):
        a = np.array(Image.open(path).convert("RGBA"))
        H = a.shape[0]
        y0, y1 = int(H * inset), int(H * (1 - inset))     # 去掉上下各 20%
        al = a[y0:y1, :, 3] > 128
        L = a[y0:y1, :, :3].astype(float).max(axis=2)
        W = a.shape[1]
        out = []
        for i in range(seg):
            s0, s1 = int(W * i / seg), int(W * (i + 1) / seg)
            m = al[:, s0:s1]
            v = L[:, s0:s1][m] if m.any() else np.array([0.0])
            out.append(v.std())
        return out

    bars = [(n, dst) for n, _dk, dst, _r in made if n in ("bar_top", "bar_bottom")]
    if bars:
        # 门线**按尼罗现役实测动态定**，不写死。
        # 🪤 我第一次写死 ≤30，结果尼罗自己（最差 45/46）都过不了 —— 那是门线错了不是图错了。
        # 判据 = 「不差于同位置的尼罗件」，容差 +5。
        print("=== 文字带 σ（排除上下边缘线；门线 = 不差于尼罗现役 +5）===")
        for name, dst in bars:
            segs = seg_sigma(dst)
            ref = "img_Activity_Egypt_bg_2" if name == "bar_top" else "img_Activity_Egypt_bg_1"
            rp = os.path.join(D, ref + ".png")
            gate = None
            if os.path.exists(rp):
                r = seg_sigma(rp)
                gate = max(r) + 5
            ok = (gate is None) or (max(segs) <= gate)
            print("  %-12s 新件 %s  最差%3.0f  %s"
                  % (name, " ".join("%3.0f" % x for x in segs), max(segs),
                     ("✅ 门线%.0f" % gate) if ok and gate else
                     ("🔴 超门线%.0f，仍有段落遮字" % gate if gate else "（无参照）")))
            if gate:
                print("  %-12s 尼罗 %s  最差%3.0f" % ("", " ".join("%3.0f" % x for x in r), max(r)))
        print()

    print("=== 明度横比（现役 Egypt 为基准）===")
    for name, dk, dst, ref in made:
        rp = os.path.join(D, ref + ".png")
        rv = lum(rp) if os.path.exists(rp) else 0
        print("  %-12s 新件 %3.0f   现役%s %3.0f" % (name, lum(dst), ref.replace("img_Activity_", ""), rv))
    d = {n: dst for n, _, dst, _ in made}
    if "tab_light" in d and "tab_dark" in d:
        r_new = lum(d["tab_light"]) / max(1.0, lum(d["tab_dark"]))
        r_ref = lum(os.path.join(D, "img_Activity_Egypt_btn_2.png")) / \
            max(1.0, lum(os.path.join(D, "img_Activity_Egypt_btn_1.png")))
        print("\n  亮/暗页签明度比：新件 %.2f  ｜ 现役 Egypt %.2f  %s"
              % (r_new, r_ref, "✅ 分得开" if r_new >= 1.8 else "⚠️ 太接近，选中态读不出来"))
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main())
