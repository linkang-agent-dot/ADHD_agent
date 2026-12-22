"""第 2 步收尾：把选中的重画底座（base/<变体>_rgba.png）只做「缩放 + 平移」摆回原画画框，
让城堡与原画重合，从而沿用原面片 / prefab 位置；再压缩出入工程版。

用法:
  python fit_base.py <workdir> <变体>                          # 自动配准（城堡区域梯度 + 缩放搜索 + 相位相关）
  python fit_base.py <workdir> <变体> --scale 0.67 --ox -2 --oy -154   # 手动指定（新图缩放后左上角落在原画坐标 (ox, oy)）
输出:
  base/<变体>_fit.png        与原画同尺寸的 RGBA（无损）
  base/<变体>_fit_q.png      pngquant 压缩版（85-98，达不到则 65-95；预乘 PSNR < 36dB 则不出，入工程用无损版）
  base/_check_<变体>_align.png  新图半透明叠在原画上的对齐自查图
并写回 job.base.chosen / job.base.fit。
缩放在预乘 alpha 下做（RGBa），避免透明边缘黑边/彩边。
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from _common import grad_img, load_job, phase_corr, rel, rpath, save_job


def prem_gray(im):
    a = np.asarray(im.convert("RGBA"), np.float32) / 255.0
    return (a[..., :3] * a[..., 3:]).mean(-1), a[..., 3]


def place(img_gray, s, shape, d):
    h, w = img_gray.shape
    small = np.asarray(Image.fromarray(img_gray.astype(np.float32), "F").resize(
        (max(1, round(w * s / d)), max(1, round(h * s / d))), Image.BOX))
    out = np.zeros(shape, np.float32)
    hh, ww = min(shape[0], small.shape[0]), min(shape[1], small.shape[1])
    out[:hh, :ww] = small[:hh, :ww]
    return out


def auto_register(orig, new):
    og, oa = prem_gray(orig)
    ng, _ = prem_gray(new)
    ys = np.where(oa.max(1) > 0.5)[0]
    ycut = ys.min() + 0.6 * (ys.max() - ys.min())          # 只用上 60%：城堡/树/城墙，底座两版本来就不同
    best = None
    for d, scales in ((4, np.arange(0.40, 1.2001, 0.01)), (2, None)):
        if scales is None:
            s0 = best[0]
            scales = np.arange(s0 - 0.012, s0 + 0.0121, 0.002)
        H, W = round(og.shape[0] / d), round(og.shape[1] / d)
        o_s = np.asarray(Image.fromarray(og.astype(np.float32), "F").resize((W, H), Image.BOX))
        g_o = grad_img(o_s) * (np.arange(H)[:, None] < ycut / d)
        cand = None
        for s in scales:
            g_n = grad_img(place(ng, s, (H, W), d))
            sh, pk = phase_corr(g_o, g_n)
            if cand is None or pk > cand[2]:
                cand = (float(s), -sh * d, pk)                # g_n(x) ≈ g_o(x - sh) → 新图需平移 -sh
        best = cand
    s, off, pk = best
    return s, float(off[1]), float(off[0]), pk


def compose(new, s, ox, oy, size):
    w, h = new.size
    scaled = new.convert("RGBa").resize((round(w * s), round(h * s)), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.paste(scaled, (round(ox), round(oy)), scaled)
    return canvas


def compress(src, dst):
    exe = shutil.which("pngquant")
    if not exe:
        return None, "没装 pngquant（scoop install pngquant），入工程用无损版"
    a = np.asarray(Image.open(src).convert("RGBA"), np.float32) / 255
    for q in ("85-98", "65-95"):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "q.png"
            r = subprocess.run([exe, f"--quality={q}", "--speed", "1", "--force", "--output", str(tmp), str(src)])
            if r.returncode != 0 or not tmp.exists():
                continue
            b = np.asarray(Image.open(tmp).convert("RGBA"), np.float32) / 255
            mse = ((a[..., :3] * a[..., 3:] - b[..., :3] * b[..., 3:]) ** 2).mean()
            psnr = 10 * np.log10(1 / max(mse, 1e-12))
            if psnr >= 36:
                shutil.copyfile(tmp, dst)
                return dst, f"pngquant {q} 预乘 PSNR {psnr:.1f} dB，{src.stat().st_size // 1024}KB → {dst.stat().st_size // 1024}KB"
            return None, f"pngquant {q} 预乘 PSNR {psnr:.1f} dB < 36，入工程用无损版"
    return None, "pngquant 65-95 仍达不到质量下限，入工程用无损版"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("key")
    ap.add_argument("--scale", type=float)
    ap.add_argument("--ox", type=float)
    ap.add_argument("--oy", type=float)
    a = ap.parse_args()
    if len({a.scale is None, a.ox is None, a.oy is None}) > 1:
        ap.error("--scale / --ox / --oy 要么都给（手动对位），要么都不给（自动配准）")
    wd, job = load_job(a.workdir)
    orig = Image.open(rpath(job["src"]["texture"])).convert("RGBA")
    new = Image.open(wd / "base" / f"{a.key}_rgba.png").convert("RGBA")
    if a.scale is None:
        s, ox, oy, pk = auto_register(orig, new)
        how = f"auto（相关峰 {pk:.3f}，< 0.05 说明没对上，改手动）"
    else:
        s, ox, oy, how = a.scale, a.ox, a.oy, "manual"
    fit = compose(new, s, ox, oy, orig.size)
    out = wd / "base" / f"{a.key}_fit.png"
    fit.save(out, optimize=True)
    bg = Image.new("RGBA", orig.size, (20, 60, 90, 255))
    over = fit.copy()
    over.putalpha(fit.getchannel("A").point(lambda v: v // 2))
    Image.alpha_composite(Image.alpha_composite(bg, orig), over).convert("RGB").resize(
        (orig.width // 2, orig.height // 2), Image.LANCZOS).save(wd / "base" / f"_check_{a.key}_align.png")
    q, qmsg = compress(out, wd / "base" / f"{a.key}_fit_q.png")
    bb = fit.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    job["base"]["chosen"] = a.key
    job["base"]["redraw"] = True
    job["base"]["fit"] = {"scale": round(s, 4), "ox": round(ox, 1), "oy": round(oy, 1), "how": how,
                          "out": rel(out), "out_q": rel(q) if q else None, "opaque_bbox": bb}
    save_job(wd, job)
    print("OK", out, f"scale={s:.4f} offset=({ox:.1f},{oy:.1f})", how)
    print("  ", qmsg)
    print("下一步：Read base/_check_<变体>_align.png 确认城堡对齐；然后 prep_input.py <workdir> --base")


if __name__ == "__main__":
    main()
