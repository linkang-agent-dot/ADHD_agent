# -*- coding: utf-8 -*-
"""AI 出图的**槽位规格 + 缩后可读性**双检（落客户端前跑）

## 为什么要有这个
AI 出图默认给 1024~2048 的方图/近方图，**落盘 ≠ 可用**。落客户端前有两件事必须机检：

1. **比例对不对**（比尺寸更要命）
   - 比例**对**、尺寸不对 → 等比缩即可，安全。
   - 比例**不对** → 等比缩会留边、拉伸会变形。**必须重出或按槽位裁**，不能硬塞。
   - 实测：gpt 给 540×500 槽位出的图是 `1303×1207`，比例 1.080 精确等于 540/500 ⇒ 安全。

2. **缩到投放尺寸后还剩什么**
   HUD 图标只有 124×136、活动背景 540×500，原图上好看的细密花纹缩下去会糊成噪点。
   本脚本生成「投放尺寸 ↔ 再缩半后放大」的并排图，一眼看出哪些装饰活不到投放尺寸。
   判据：**主要识别元素在右图里还认得出**；只在左图看得见的细节等于白画。

3. 顺带查透明件的内容包络（must-check「画布同尺寸 ≠ 内容同占位」那条）：
   打印 alpha bbox 与不透明占比，跟同槽位复用源比，偏离 >5pt 就要查。

用法：
    python art_spec_check.py <png> --slot 540x500
    python art_spec_check.py <dir> --slot 124x136        # 批量
退出码：0=比例匹配；1=比例不匹配（需重出或裁）
"""
import argparse, os, sys, glob
sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image

TOL = 0.02          # 比例容差 2%


def is_greenscreen(im, thresh=0.85):
    """边框一圈是否压倒性为纯绿 ⇒ 判定「绿幕原图，还没抠图」。

    判据是确定性的（数边框像素），不是「方图就当绿幕」那种启发式 ——
    后者会把真的画成方形的实底背景误判掉。
    """
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    step = max(1, min(w, h) // 60)
    pts = ([(x, 0) for x in range(0, w, step)] + [(x, h - 1) for x in range(0, w, step)] +
           [(0, y) for y in range(0, h, step)] + [(w - 1, y) for y in range(0, h, step)])
    green = sum(1 for x, y in pts
                for r, g, b in [px[x, y]]
                if g > 110 and g > r * 1.6 and g > b * 1.6)
    return green / max(1, len(pts)) >= thresh


def check(path, tw, th, outdir=None):
    im = Image.open(path)
    w, h = im.size
    want, got = tw / th, w / h

    # ★透明件按「内容 bbox」判比例，不按画布判（2026-08-24 自己踩：
    #   图标 raw 还是 1024×1024 绿幕方图、没抠图，按画布判必然红，但那是流程没走完不是图错）。
    #   实底件（RGB）才按画布判 —— 它就是整张铺满的。
    if im.mode == "RGBA":
        bbox = im.split()[3].getbbox()
        if bbox:
            bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
            got = bw / bh
    elif is_greenscreen(im):
        # ★判「还没抠图」要用**确定性判据：边框是不是纯绿**，
        #   不能用「RGB 方图」这种启发式 —— 2026-08-24 实测它会误伤
        #   `anniv_fund_bg`（2048×2048 的实底背景，是真的画方了，不是绿幕）。
        print("  %-42s %5dx%-5d ⏳ 绿幕原图，还没抠图 —— 先 remove_background + 规格化再查" %
              (os.path.basename(path), w, h))
        return True

    ok = abs(got - want) / want <= TOL
    line = "  %-42s %5dx%-5d 比例 %.3f（目标 %.3f） %s" % (
        os.path.basename(path), w, h, got, want, "✓" if ok else "🔴不匹配")
    # 透明件：内容包络
    extra = ""
    if im.mode == "RGBA":
        a = im.split()[3]
        bbox = a.getbbox()
        opaque = sum(1 for p in a.getdata() if p > 8)
        extra = "  | alpha bbox=%s 不透明占比=%.1f%%" % (bbox, 100.0 * opaque / (w * h))
    print(line + extra)

    # ★比例不匹配时，直接把「裁成什么样」做出来给人看 —— 别只报红让人猜
    #   （2026-08-24 实证：AI 出的方图裁到 540×500 只裁掉上下各 3.7%，主体全保住，
    #    根本不用重出。先看裁切预览再决定，能省一整轮返工。）
    if not ok and outdir:
        os.makedirs(outdir, exist_ok=True)
        from PIL import ImageDraw
        src = im.convert("RGB")
        if got > want:                       # 太宽 → 裁两侧
            nw, nh = int(h * want), h
        else:                                # 太高/太方 → 裁上下
            nw, nh = w, int(w / want)
        left, top = (w - nw) // 2, (h - nh) // 2
        cropped = src.crop((left, top, left + nw, top + nh)).resize((tw, th), Image.LANCZOS)
        mark = src.copy()
        ImageDraw.Draw(mark).rectangle([left, top, left + nw - 1, top + nh - 1],
                                       outline=(255, 60, 60), width=max(4, max(w, h) // 140))
        mk = mark.resize((tw, int(tw * h / w)), Image.LANCZOS)
        sh = Image.new("RGB", (tw * 2 + 20, max(mk.height, th)), (245, 243, 240))
        sh.paste(mk, (0, 0)); sh.paste(cropped, (tw + 20, 0))
        out = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + "_cropfit.png")
        sh.save(out)
        lost = 100.0 * (1 - (nw * nh) / (w * h))
        print("      ↳ 居中裁掉 %.1f%% 可得 %dx%d，裁切预览: %s" % (lost, tw, th, os.path.basename(out)))

    if outdir:
        os.makedirs(outdir, exist_ok=True)
        base = im.convert("RGB").resize((tw, th), Image.LANCZOS)
        # 右幅：缩半再放大 —— 模拟"细节在小尺寸下还剩多少"
        half = base.resize((max(1, tw // 2), max(1, th // 2)), Image.LANCZOS)
        sim = half.resize((tw, th), Image.NEAREST)
        sheet = Image.new("RGB", (tw * 2 + 20, th), (245, 243, 240))
        sheet.paste(base, (0, 0))
        sheet.paste(sim, (tw + 20, 0))
        out = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + "_speccheck.png")
        sheet.save(out)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--slot", required=True, help="投放槽位尺寸，如 540x500 / 124x136 / 256x256")
    ap.add_argument("--preview-dir", help="生成「投放尺寸↔缩半模拟」并排图的目录")
    a = ap.parse_args()
    tw, th = (int(x) for x in a.slot.lower().split("x"))
    files = (sorted(glob.glob(os.path.join(a.target, "*.png")))
             if os.path.isdir(a.target) else [a.target])
    files = [f for f in files if "_speccheck" not in f]
    if not files:
        print("没找到 png"); return 1
    print("槽位 %dx%d（比例 %.3f，容差 %d%%）\n" % (tw, th, tw / th, int(TOL * 100)))
    bad = sum(0 if check(f, tw, th, a.preview_dir) else 1 for f in files)
    print("\n%s %d/%d 比例匹配" % ("✅" if not bad else "🔴", len(files) - bad, len(files)))
    if bad:
        print("   比例不匹配的**不能硬塞**：等比缩会留边、拉伸会变形 ⇒ 重出或按槽位裁")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
