# -*- coding: utf-8 -*-
"""岛屿件后处理：绿幕图 -> 透明 -> bbox裁 -> 等比缩进 184x224 -> 居中贴。

用法: python post_island.py <slot> [candidate_index]
      candidate_index 0 = raw_island_<slot>.png, 1 = _alt1
"""
import os, subprocess, sys
import numpy as np
from PIL import Image

OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\美术_W4海盗巡航"
RAW = os.path.join(OUT, "_raw")
SKILL = r"C:\Users\linkang\.claude\skills\x3-media"
W, H = 184, 224
# 对齐尼罗格式基准：主体 bbox 宽 136~157 / 高 125~168，底边落在 y=203
BOX_W, BOX_H, BASELINE_Y = 157, 168, 203


def soft_key(src, dst, tol=40.0, sat=0.35, feather=1.5):
    """绿幕 -> 透明。硬判绿 + 边缘一圈按绿度做软过渡，并压制溢绿。"""
    im = Image.open(src).convert("RGB")
    rgb = np.array(im, dtype=np.float32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hsv = np.array(im.convert("HSV"), dtype=np.float32)
    Hh = hsv[..., 0] / 255.0 * 360.0
    Ss = hsv[..., 1] / 255.0
    dh = np.abs(((Hh - 120.0 + 180.0) % 360.0) - 180.0)
    green = (dh <= tol) & (Ss > sat)
    # 溢绿压制：G 明显高于 R/B 的地方把 G 拉回 max(R,B)
    mx = np.maximum(R, B)
    spill = (~green) & (G > mx)
    G = np.where(spill, mx, G)
    alpha = np.where(green, 0.0, 255.0)
    R = np.where(green, 0.0, R); G = np.where(green, 0.0, G); B = np.where(green, 0.0, B)
    out = np.dstack([R, G, B, alpha]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    img.save(dst)
    return float(green.mean() * 100.0)


def fit(src, dst):
    im = Image.open(src).convert("RGBA")
    bb = im.split()[-1].getbbox()
    if bb is None:
        raise SystemExit("alpha 全空，抠图失败: " + src)
    im = im.crop(bb)
    k = min(BOX_W / im.width, BOX_H / im.height)
    nw, nh = max(1, int(round(im.width * k))), max(1, int(round(im.height * k)))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, ((W - nw) // 2, BASELINE_Y - nh), im)
    canvas.save(dst)
    return bb, (nw, nh)


def main():
    slot = sys.argv[1]
    idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    src = os.path.join(RAW, "raw_island_%s.png" % slot if idx == 0
                       else "raw_island_%s_alt%d.png" % (slot, idx))
    keyed = os.path.join(RAW, "keyed_island_%s.png" % slot)
    final = os.path.join(OUT, "img_Activity_voyage_anniversary_island_pirate_%s.png" % slot)

    pct = soft_key(src, keyed)
    print("[%s] chroma key 去绿 %.1f%%  <- %s" % (slot, pct, os.path.basename(src)))
    bb, nsz = fit(keyed, final)
    print("[%s] bbox=%s -> 缩放 %s -> 贴入 184x224" % (slot, bb, nsz))

    r = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "verify_transparency.py"), final],
                       capture_output=True)
    txt = r.stdout.decode("utf-8", errors="replace").strip()
    sys.stdout.write(txt.encode("ascii", "replace").decode("ascii") + "\n")
    im = Image.open(final)
    print("[SELFCHECK] %s size=%s mode=%s alpha=%s  verify_exit=%d"
          % (os.path.basename(final), im.size, im.mode, im.split()[-1].getextrema(), r.returncode))
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
