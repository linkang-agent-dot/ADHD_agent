"""第 4 步（整帧版，2026-12-04 起的标准做法）：视频 → 每帧一张完整画面的序列帧图集，shader 直接逐帧播放。

为什么不用 extract.py 的差分做法：差分 = 静态原画 + 「加亮 / 变暗」叠加，表现不了实心物体的位移
（传送带上走的礼物、转动的发条钥匙、开合的门），且差分单帧只有画布约 1/4 分辨率。整帧版岛上一切都来自视频，
用户审过的视频里有什么动作，游戏里就是什么动作。代价：原画不再参与渲染，岛的画质以视频为准。

用法: python extract_full.py <workdir> <变体> [--fps 24] [--pages 2] [--fade 0.25] [--loop-min 2.0] [--loop-max 3.5]
                                             [--loop-tol 0.1] [--min-scale 0.27] [--atlas 2048|4096]
                                             [--pad 4] [--reach 120] [--reach-fade 60] [--dyn-black 0.004] [--dyn-grow 10] [--dyn-lum 0.012 0.035]
流程
1. 解码（BT.709，全分辨率）；第 0 帧 ↔ 输入画布配准（缩放 + 相位相关）；逐帧稳像；尾部跳帧截掉（同 extract.py）。
2. 闭环视频（gen_video --mode firstlast，首尾帧同图）：整段就是一个循环 —— 从第 0 帧用到倒数第二帧（最后一帧 = 第 0 帧），
   不找循环点、不交叉淡化。用于物体要「循环出」的场景（2026-12-04 雪橇传送带：只给首帧的视频礼物不成周期，
   原片里任何一段首尾都对不上，用户「这里的礼物盒做成循环出才不会穿帮」「本身视频也是同样的问题呢」）。
   普通视频：在「会动的地方」（逐像素亮度时间标准差加权）比较 frame[S0+k] 与 frame[S0+L+k]（k < 交叉淡化帧数），
   误差在最优 (1+loop-tol) 以内的候选里先挑单帧最大的、再挑误差最小的（单页时等价于取最短 L；分两页后多几帧常不降分辨率）。
   L 的上限 = 图集在单帧缩放 ≥ min-scale 时装得下的帧数 × 源帧步长（见 5）。
   传送带 / 滑梯这类匀速运动，首尾物体位置对上了交叉淡化才不出双影。
3. 范围：岛轮廓 ∪ 轮廓外亮度 ≥ out_lum 的光（浪花、光带、星光）的包围盒；轮廓外的光离岛 reach 像素内保留、
   再往外 reach-fade 像素内淡出（画布边缘 / 面片边缘不会出现一刀切的直边，飘得很高的星光也不再把单帧撑大）。
4. 每帧：Lanczos 缩到图集尺寸（默认不锐化，用户 12-04 定；--sharpen 70 可选轻微锐化）；线性空间扣整体曝光漂移；轮廓外只留够亮的光（黑底上的压缩噪点清零，否则海面上会浮一层灰框）。
   RGB = 视频颜色（黑底 = 预乘）；alpha 不逐帧存，单独一张 mask.png：
     R = 原画轮廓（静态）：轮廓内是不透明的岛，轮廓外的浪花 / 光按加亮叠到海面上；
     G = 动态区：实心物体会离开 / 伸出原轮廓的地方（转到侧面的发条钥匙、伸出护栏的礼物、水线一圈），
         这里 alpha 由 shader 按视频亮度逐帧算（黑底透明、物体不透明）。只用静态轮廓的话，钥匙转开后原位置是
         不透明的黑块（2026-12-04 发条 F3 实测出黑色「8」字），转出轮廓的部分又成了半透明。
     动态区自动求：原轮廓内「有的帧是黑底（线性亮度 < dyn-black，且这片黑和岛外黑底连通）、有的帧够亮（> 0.05）」的像素
     （不要求连通时，雪橇传送带下的深色阴影被误判，会透出海面），去噪后外扩 dyn-grow
     像素（覆盖物体扫出轮廓的范围），再羽化。
5. 打图集（工程规范：主城贴图 maxTextureSize 2048 → 每页 2048²；开 mipmap）。单帧**等比**缩到格子能放下的最大
   （不超过视频原生），即等比下的理论最大分辨率；--fill 拉伸填满格子（用户 12-04 定不用）：
   **24fps、用视频的每一帧，分 2 页**（用户 2026-12-04 定：两张 2048² · ASTC 8x8）。帧率演变：抽到 7~9fps「抖动严重」→
   12fps 均匀取帧仍「运动的东西一顿一顿的」（两帧隔 83ms，shader 交叉淡入时运动物体一实一虚）→ 24fps A/B「顺了」。
   不抽帧、不按时间取最近源帧（间隔不均会忽快忽慢）。帧数装不下就缩短循环：循环上限 = 页数 × 每页在单帧缩放 ≥ min-scale
   时能装的帧数；min-scale 默认 0.27（每页 28~36 帧时约 0.27~0.30）。前一半帧在第 1 页、后一半在第 2 页，shader 按帧号选页。
   常用缩放（档 90）岛在屏幕上约 160 像素宽，单帧 0.27 ≈ 岛 230 像素，够用；拉到最近（档 30）约 460~520 像素宽会偏软。
   每格四周留空（pad），开 mipmap 时低级 mip 不串格。
6. 源图：序列帧每页只有 RGB，默认存**无损 PNG**（zlib 最高压缩，--format png；2026-12-04 用户定「就正常无损压缩」，
   游戏里最终画质由 Unity 的 ASTC 决定，源图不再多损一次）；--format jpg 为旧做法（质量 92、4:4:4）。轮廓存 PNG。
   不用 pngquant：① 它把 A=0 处的 RGB 清零（浪花 / 光正好在那，2026-12-04 实测 RGB PSNR 掉到 11dB）；
   ② 视频画面颜色太丰富，256 色达不到 65 分下限。2026-12-04 两款实测 JPG 约 1.2MB、PSNR 41dB（≈285KB/百万像素，
   工程主城贴图中位 622）。
产物 out/<变体>_full/{atlas_p0.png / atlas_p1.png（序列帧两页，入工程；jpg 格式时为 .jpg，另有 atlas_lossless_p*.png 对照）,
                     mask.png（轮廓 alpha，入工程）,
                     meta.json, report.json, strip.png（等间隔 6 帧）, seam.png（循环接缝前后 3 帧）}
shader：材质开 _FXFULL_ON（X3/World/CityVideoFx）：prem = 序列帧 rgb（相邻帧插值），alpha = 轮廓图。
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from _common import grad_img, lin2srgb, load_job, phase_corr, rpath, save_job, srgb2lin
from extract import probe, read_frames

LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
WIDTH = 2048


def register(frames, canvas_rgb, vw, vh):
    """第 0 帧 ↔ 画布：返回 (s, t, peak)。视频坐标 v = s*(p - vc) + vc + t，p = 画布像素 * (vw/cw)。"""
    canvas_r = np.asarray(Image.fromarray((canvas_rgb * 255).astype(np.uint8)).resize((vw, vh), Image.BOX),
                          np.float32) / 255.0
    g_can = grad_img(canvas_r.mean(2))
    g0 = grad_img(frames[0].astype(np.float32).mean(2) / 255.0)
    vc = np.array([(vh - 1) / 2, (vw - 1) / 2])
    best = None
    for s in np.arange(0.94, 1.0601, 0.005):
        z = ndimage.affine_transform(g_can, [1 / s, 1 / s], offset=vc - vc / s, order=1)
        t, pk = phase_corr(z, g0)
        if best is None or pk > best[2]:
            best = (s, t, pk)
    return best[0], best[1], best[2], canvas_r, vc


def stabilize(frames):
    g0 = grad_img(frames[0].astype(np.float32).mean(2) / 255.0)
    shifts = np.zeros((len(frames), 2))
    for i in range(1, len(frames)):
        shifts[i], _ = phase_corr(g0, grad_img(frames[i].astype(np.float32).mean(2) / 255.0))
    return shifts


def tail_cut(frames, fps):
    small = np.stack([np.asarray(Image.fromarray(f).resize((f.shape[1] // 4, f.shape[0] // 4), Image.BOX), np.float32)
                      for f in frames])
    diffs = np.abs(np.diff(small, axis=0)).mean(axis=(1, 2, 3))
    med, n, tail = float(np.median(diffs)), len(frames), int(round(0.4 * fps))
    for i in range(n - 1 - tail, n - 1):
        if diffs[i] > 4 * med and diffs[i] > 1.5:
            return i + 1, med
    return n, med


def sample(frame, vy, vx, shift, blur):
    f = frame.astype(np.float32) / 255.0
    if blur > 0.05:
        f = ndimage.gaussian_filter(f, (blur, blur, 0))
    c = [vy + shift[0], vx + shift[1]]
    return np.stack([ndimage.map_coordinates(f[..., k], c, order=1, mode="constant", cval=0.0) for k in range(3)], -1)


def choose_loop(G, w, S0min, cut, F, Lmin, Lmax, step, tol):
    G, w = G[:, ::2, ::2], w[::2, ::2]                 # 再降一半，只为比位置
    T = len(G)
    flat = G.reshape(T, -1)
    wf = (w / max(w.sum(), 1e-6)).reshape(-1)
    D = np.stack([(np.abs(flat - flat[a]) * wf).sum(1) for a in range(T)])
    cands = []
    ks = np.arange(max(F, 1))
    for S0 in range(S0min, cut):
        for L in range(Lmin, min(Lmax, cut - S0 - F) + 1, step):
            cands.append((float(D[S0 + ks, S0 + L + ks].mean()), S0, L))
    if not cands:
        raise SystemExit(f"视频太短：S0≥{S0min}、L≥{Lmin}、淡化 {F} 帧放不下（可用 {cut} 帧）")
    cands.sort()
    return cands


def grid_fill(N, cw_, ch_, native, h, pad):
    """N 帧排进 WIDTH x h，单帧拉伸填满格子（横竖各自缩放，各自不超过原生分辨率）：返回 (sx, sy, cols, rows)。
    先比短边缩放、再比面积。shader / 预览按 0~1 比例坐标取图，拉伸存储、播放时自动还原，不变形。"""
    best = None
    for cols in range(1, N + 1):
        rows = -(-N // cols)
        sx = min((WIDTH / cols - 2 * pad) / cw_, native)
        sy = min((h / rows - 2 * pad) / ch_, native)
        key = (round(min(sx, sy), 6), sx * sy)
        if best is None or key > best[0]:
            best = (key, sx, sy, cols, rows)
    return best[1:]


def grid_scale(N, cw_, ch_, native, h, pad):
    """N 帧排进 WIDTH x h：返回 (scale, cols, rows)，单帧尽量大、不超过原生分辨率；每格四周留 pad 像素。"""
    best = None
    for cols in range(1, N + 1):
        rows = -(-N // cols)
        sc = min((WIDTH / cols - 2 * pad) / cw_, (h / rows - 2 * pad) / ch_, native)
        if best is None or sc > best[0]:
            best = (sc, cols, rows)
    return best


def max_frames(cw_, ch_, native, h, pad, min_scale, Nhi=96):
    """单帧缩放 ≥ min_scale 时图集最多装几帧。"""
    best = 0
    for N in range(1, Nhi + 1):
        if grid_scale(N, cw_, ch_, native, h, pad)[0] >= min_scale:
            best = N
    return best


def save_png(rgb01, dst):
    """序列帧图集存无损 PNG（RGB，zlib 9），返回 KB。"""
    Image.fromarray((np.clip(rgb01, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(dst, "PNG", optimize=True, compress_level=9)
    return Path(dst).stat().st_size // 1024


def save_jpg(rgb01, dst, quality=92):
    """序列帧图集存 JPG（4:4:4），返回 (KB, PSNR)。"""
    im = Image.fromarray((np.clip(rgb01, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    im.save(dst, "JPEG", quality=quality, subsampling=0, optimize=True)
    back = np.asarray(Image.open(dst).convert("RGB"), np.float32) / 255
    ref = np.asarray(im, np.float32) / 255
    mse = float(((back - ref) ** 2).mean())
    return Path(dst).stat().st_size // 1024, 10 * np.log10(1 / max(mse, 1e-12))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("variant")
    ap.add_argument("--fps", type=int, default=24,
                    help="播放帧率（默认 24 = 用视频的每一帧，不抽帧；2026-12-04 用户对比 12fps 后定 24fps）")
    ap.add_argument("--format", default="png", choices=["png", "jpg"], help="序列帧源图格式：png 无损（默认）/ jpg 质量 92")
    ap.add_argument("--pages", type=int, default=2, help="图集页数（每页 2048²），帧按顺序分页；--native 时自动算")
    ap.add_argument("--native", action="store_true",
                    help="单帧固定为视频原生分辨率，页数按帧数自动算（2026-12-04 用户要看 6fps 原分辨率效果；shader 目前只支持 2 页）")
    ap.add_argument("--speed", type=float, default=1.0,
                    help="播放倍速：每 (源帧率/--fps×speed) 个源帧取 1 帧、按 --fps 播；2 = 整段动作 2 倍速、循环时长减半、帧数减半"
                         "（2026-12-04 用户定 12fps + 2 倍速：帧少了单帧就大，拉近更清楚）")
    ap.add_argument("--fade", type=float, default=0.25, help="循环接缝交叉淡化秒数")
    ap.add_argument("--loop-start", type=float, help="循环段最早起点（秒）；重画底座的视频默认 1.0（跳过浪花起势）")
    ap.add_argument("--loop-min", type=float, default=2.0)
    ap.add_argument("--loop-max", type=float, default=3.5)
    ap.add_argument("--loop-tol", type=float, default=0.1)
    ap.add_argument("--min-scale", type=float, default=0.27,
                    help="单帧缩放（相对画布）下限；决定图集最多装几帧、进而决定循环最长多少秒")
    ap.add_argument("--atlas", default="2048", choices=["2048", "4096"],
                    help="图集高；工程主城贴图上限 2048，4096 只做对比实验，不入工程")
    ap.add_argument("--pad", type=int, default=4, help="每格四周留空像素（mipmap 不串格）")
    ap.add_argument("--fill", action="store_true",
                    help="单帧拉伸填满格子（横竖各自取最大）；默认等比缩放（2026-12-04 用户定「等比压缩」）")
    ap.add_argument("--sharpen", type=float, default=0,
                    help="每帧缩小后的锐化强度（UnsharpMask percent，0 = 不锐化；用户 12-04 定默认不锐化）")
    ap.add_argument("--sharpen-radius", type=float, default=1.0, help="锐化半径（输出像素）")
    ap.add_argument("--out-suffix", default="", help="对比实验用：写到 out/<变体>_full<后缀>（如 24 → out/G1_full24），不覆盖正式产出")
    ap.add_argument("--out-lum", type=float)
    ap.add_argument("--reach", type=float, default=120, help="轮廓外的光离岛多远内完整保留（画布像素）")
    ap.add_argument("--reach-fade", type=float, default=60, help="reach 之外再多远内淡出到 0（画布像素）")
    ap.add_argument("--dyn-black", type=float, default=0.004, help="动态区判「黑底」的线性亮度（≈ sRGB 12/255）")
    ap.add_argument("--dyn-grow", type=int, default=10, help="动态区外扩（输出像素），盖住物体扫出原轮廓的范围")
    ap.add_argument("--dyn-lum", type=float, nargs=2, default=[0.012, 0.035],
                    help="动态区 alpha：线性亮度从 x0（透明）到 x1（不透明）。seadance 会在黑底上留物体的淡影"
                         "（2026-12-04 发条钥匙转开后原位留着亮度 0.005~0.01 的「8」字影），x0 要压过它")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    var = a.variant
    vrec = job.get("video", {}).get(var, {})
    is_base = bool(vrec.get("base"))
    itag = vrec.get("tag", "_base" if is_base else "")
    loop_start = a.loop_start if a.loop_start is not None else (1.0 if is_base else 0.0)
    out_lum = a.out_lum if a.out_lum is not None else float(job.get("extract", {}).get("out_lum", 0.015))
    report = {"mode": "full"}

    layout = json.loads((wd / "input" / f"layout{itag}.json").read_text(encoding="utf-8"))
    cw, ch = layout["canvas_w"], layout["canvas_h"]
    vid = wd / "video" / f"{var}.mp4"
    vw, vh, fps, dur, _ = probe(vid)
    frames = read_frames(vid, vw, vh)
    n = len(frames)
    report["video"] = {"w": vw, "h": vh, "fps": fps, "duration": dur, "frames": n}

    first_frame = rpath(layout.get("first_frame", wd / "input" / f"first_frame{itag}.png"))
    canvas = np.asarray(Image.open(first_frame).convert("RGB"), np.float32) / 255.0
    s, t, pk, canvas_r, vc = register(frames, canvas, vw, vh)
    report["register"] = {"scale": round(float(s), 4), "shift_yx": [round(float(v), 2) for v in t], "peak": round(pk, 4)}

    src_a = np.asarray(Image.open(rpath(layout["src"])).convert("RGBA"), np.float32)[..., 3] / 255.0
    alpha_canvas = np.zeros((ch, cw), np.float32)
    alpha_canvas[layout["off_y"]:layout["off_y"] + layout["src_h"], layout["off_x"]:layout["off_x"] + layout["src_w"]] = src_a

    def to_video(cy, cx):
        return s * (cy * (vh / ch) - vc[0]) + vc[0] + t[0], s * (cx * (vw / cw) - vc[1]) + vc[1] + t[1]

    # 首帧贴合度（岛内 0~255 平均差）
    yy, xx = np.mgrid[0:vh, 0:vw].astype(np.float32)
    py, px = (yy - vc[0] - t[0]) / s + vc[0], (xx - vc[1] - t[1]) / s + vc[1]
    can_in_v = np.stack([ndimage.map_coordinates(canvas_r[..., c], [py, px], order=1) for c in range(3)], -1)
    a_r = np.asarray(Image.fromarray((alpha_canvas * 255).astype(np.uint8)).resize((vw, vh), Image.BOX), np.float32) / 255
    island_v = ndimage.map_coordinates(a_r, [py, px], order=1) > 0.9
    report["first_frame_mad"] = round(float(np.abs(can_in_v - frames[0] / 255.0)[island_v].mean() * 255), 2)

    shifts = stabilize(frames)
    report["stab_shift_max_px"] = round(float(np.abs(shifts).max()), 3)
    cut, med = tail_cut(frames, fps)
    report["cut_at_frame"] = cut
    print("register", report["register"], "MAD", report["first_frame_mad"], "stab", report["stab_shift_max_px"], "cut", cut)

    # ---- 工作网格（画布 1/4）：曝光漂移、运动权重、光的范围 ----
    q = 0.25
    gw, gh = int(cw * q), int(ch * q)
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    wy, wx = to_video((gy + 0.5) / q - 0.5, (gx + 0.5) / q - 0.5)
    blur_w = max(0.5 * (vw / cw / q * s) - 0.5, 0.0)
    a_w = ndimage.map_coordinates(alpha_canvas, [(gy + 0.5) / q - 0.5, (gx + 0.5) / q - 0.5], order=1)
    lin_w = np.stack([srgb2lin(sample(frames[i], wy, wx, shifts[i], blur_w)) for i in range(cut)])
    isl_w = a_w > 0.9
    drift = np.stack([np.median((lin_w[i] - lin_w[0])[isl_w], axis=0) for i in range(cut)])
    report["exposure_drift_max_lin"] = round(float(np.abs(drift).max()), 5)
    lum_w = (lin_w - drift[:, None, None, :]) @ LUM

    step = int(round(fps / a.fps * a.speed))            # 每个输出帧跨几个源帧
    F = int(round(a.fade * fps))
    S0min = int(round(loop_start * fps))
    sd = lum_w[S0min:cut].std(0)
    near = ndimage.binary_dilation(a_w > 0.05, iterations=3)
    w = sd * (near | (lum_w[S0min:cut].max(0) > out_lum))

    # ---- 范围：岛轮廓 ∪ 轮廓外够亮的光（按离岛距离渐隐）----
    dist_w = ndimage.distance_transform_edt(a_w <= 0.05) / q          # 画布像素
    reach_w = np.clip(1.0 - (dist_w - a.reach) / max(a.reach_fade, 1.0), 0.0, 1.0).astype(np.float32)
    edge = np.minimum(np.minimum(gx, gw - 1 - gx), np.minimum(gy, gh - 1 - gy)) / q   # 离画布边（画布像素）
    reach_w *= np.clip((edge - 8.0) / 24.0, 0.0, 1.0)                               # 画布边上的光也淡出，不留切边
    lit = ((lum_w[S0min:cut].max(0) > out_lum) & (reach_w > 0)) | (a_w > 0.05)
    lit = ndimage.binary_opening(lit, iterations=1) | (a_w > 0.05)
    ys, xs = np.where(lit)
    pad = 8
    x0, x1 = max(xs.min() / q - pad, 0.0), min((xs.max() + 1) / q + pad, float(cw))
    y0, y1 = max(ys.min() / q - pad, 0.0), min((ys.max() + 1) / q + pad, float(ch))
    cwid, chei = x1 - x0, y1 - y0
    native = float(s * vw / cw)
    atlas_h = int(a.atlas)
    if a.native:                                      # 原生分辨率：每页能放几帧（等比、原生尺寸 + 留边）
        nat_cols = max(int(WIDTH // (cwid * native + 2 * a.pad)), 1)
        nat_rows = max(int(atlas_h // (chei * native + 2 * a.pad)), 1)
        n_fit = 10 ** 6                               # 页数随帧数增加，不限循环长度
    else:
        n_fit = a.pages * max_frames(cwid, chei, native, atlas_h, a.pad, a.min_scale)
    report["crop_canvas_px"] = [round(v, 1) for v in (x0, y0, x1, y1)]
    Lmin = int(round(a.loop_min * fps)); Lmin += (-Lmin) % step
    Lmax = min(int(round(a.loop_max * fps)), n_fit * step)        # 图集装得下的上限
    closed = vrec.get("mode") == "firstlast"
    if closed:
        G_ = np.sqrt(np.clip(lum_w, 0, 1))
        L = cut - 1
        L -= L % step
        seam = float((np.abs(G_[L] - G_[0]) * (w / max(w.sum(), 1e-6))).sum())
        cands = [(seam, 0, L)]
        S0min, F = 0, 0
    else:
        cands = choose_loop(np.sqrt(np.clip(lum_w, 0, 1)), w, S0min, cut, F, Lmin, Lmax, step, a.loop_tol)
    # 接缝误差在最优 (1+tol) 以内的候选里：先挑单帧最大的（帧数决定每页格子数），再挑误差最小的。
    # 单页时等价于「取最短循环」；分两页后多几帧常常不降分辨率，这时取接缝更好的
    scale_of = lambda L_: round(grid_scale(-(-(L_ // step) // a.pages), cwid, chei, native, atlas_h, a.pad)[0], 4)
    ok = [c for c in cands if c[0] <= cands[0][0] * (1 + a.loop_tol)]
    err, S0, L = max(ok, key=lambda c: (scale_of(c[2]), -c[0]))
    top = cands[:6]
    report["loop"] = {"closed": closed, "start_frame": S0, "loop_src_frames": L, "loop_seconds": round(L / fps, 3), "fade_frames": F,
                      "err": round(err, 4), "top": [[round(e, 4), s_, l_] for e, s_, l_ in top]}
    print("loop", report["loop"])
    N = L // step                                     # 按 --fps 均匀取帧（每 step 个源帧取 1 帧）
    if a.native:
        npages = -(-N // (nat_cols * nat_rows))
        per_page = -(-N // npages)
    else:
        npages = a.pages
        per_page = -(-N // npages)
    if a.native:
        cols = nat_cols
        rows = -(-per_page // cols)
        sc = scx = scy = native
    elif not a.fill:
        sc, cols, rows = grid_scale(per_page, cwid, chei, native, atlas_h, a.pad)
        scx = scy = sc
    else:
        scx, scy, cols, rows = grid_fill(per_page, cwid, chei, native, atlas_h, a.pad)
        sc = min(scx, scy)
    fw, fh = int(cwid * scx), int(chei * scy)
    fps_out = N * fps * a.speed / L                   # 播放帧率（= --fps）；循环播放时长 = 源循环秒数 / speed
    report["loop"].update({"out_frames": N, "out_fps": round(fps_out, 3), "atlas_fit_frames": n_fit,
                           "speed": a.speed, "play_seconds": round(L / fps / a.speed, 3)})
    report["reach"] = {"reach": a.reach, "fade": a.reach_fade}
    print("crop", report["crop_canvas_px"], "frames", N, f"{fps_out:.2f}fps", "frame", fw, fh, "scale x/y", round(scx, 3), round(scy, 3),
          "atlas", npages, "x", WIDTH, atlas_h, cols, rows, "每页", per_page, "帧")

    # ---- 逐帧采样到输出网格 ----
    oy = y0 + (np.arange(fh) + 0.5) / fh * chei - 0.5
    ox = x0 + (np.arange(fw) + 0.5) / fw * cwid - 0.5
    cy, cx = np.meshgrid(oy, ox, indexing="ij")
    alpha = ndimage.map_coordinates(alpha_canvas, [cy, cx], order=1)
    sil = alpha > 0.02
    near_o = ndimage.binary_dilation(sil, iterations=2)
    reach_o = ndimage.map_coordinates(reach_w, [(cy + 0.5) * q - 0.5, (cx + 0.5) * q - 0.5], order=1, mode="nearest")

    # 每帧缩到图集尺寸：Lanczos（按区域整块缩，稳像位移并进取样框）；--sharpen > 0 时再轻微锐化（默认 0 不锐化）。
    # 旧做法「高斯预滤波 + 双线性取样」等于糊两遍，2026-12-04 用户「每一帧的图能提质量吗」后改；同尺寸下边缘明显更利落
    def vbox(c0, c1, scale_v, center, shift_t, shift_s):
        e0 = s * ((c0 - 0.5) * scale_v - center) + center + shift_t + shift_s + 0.5
        e1 = s * ((c1 - 0.5) * scale_v - center) + center + shift_t + shift_s + 0.5
        return e0, e1

    def lin_frame(i):
        l_, r_ = vbox(x0, x1, vw / cw, vc[1], t[1], shifts[i][1])
        t_, b_ = vbox(y0, y1, vh / ch, vc[0], t[0], shifts[i][0])
        box = (max(l_, 0.0), max(t_, 0.0), min(r_, float(vw)), min(b_, float(vh)))
        im = Image.fromarray(frames[i]).resize((fw, fh), Image.LANCZOS, box=box)
        if a.sharpen > 0:
            im = im.filter(ImageFilter.UnsharpMask(radius=a.sharpen_radius, percent=int(a.sharpen), threshold=1))
        x = srgb2lin(np.asarray(im, np.float32) / 255.0) - drift[i][None, None, :]
        return np.clip(x, 0.0, 1.0)

    pages = [np.zeros((atlas_h, WIDTH, 4), np.float32) for _ in range(npages)]
    cell_w, cell_h = WIDTH // cols, atlas_h // rows
    outs = []
    for o in range(N):
        tt = o * step                                  # 均匀取帧（按时间取最近源帧会忽快忽慢，抖）
        if tt < F:
            wgt = tt / F
            x = (1 - wgt) * lin_frame(S0 + tt + L) + wgt * lin_frame(S0 + tt)
        else:
            x = lin_frame(S0 + tt)
        # 轮廓外：只留够亮的光（软阈值），压缩噪点清零
        lum = x @ LUM
        keep = np.clip((lum - out_lum) / out_lum, 0.0, 1.0)
        x = np.where(near_o[..., None], x, x * (keep * reach_o)[..., None])
        rgb = lin2srgb(x)
        pg, lo_ = divmod(o, per_page)
        yy0, xx0 = (lo_ // cols) * cell_h + a.pad, (lo_ % cols) * cell_w + a.pad
        pages[pg][yy0:yy0 + fh, xx0:xx0 + fw, :3] = rgb
        pages[pg][yy0:yy0 + fh, xx0:xx0 + fw, 3] = alpha
        outs.append(rgb)

    od = wd / "out" / f"{var}_full{a.out_suffix}"
    od.mkdir(parents=True, exist_ok=True)
    # 动态区（mask 的 G）：原轮廓内有时黑底、有时够亮的像素 → 去噪、外扩、羽化
    lum_o = np.stack([srgb2lin(r) @ LUM for r in outs])
    lo, hi = lum_o.min(0), lum_o.max(0)
    # 「变黑」必须和岛外黑底连成一片才算露出背景（物体移开）；楼体里封闭的深色阴影不算，否则会变透明露出海面
    seed = np.zeros_like(alpha, bool)
    outside = alpha < 0.02
    for lt in lum_o:
        blk = lt < a.dyn_black
        lab, _ = ndimage.label(blk)
        ext = np.unique(lab[blk & outside])
        seed |= np.isin(lab, ext[ext > 0]) & (alpha > 0.5)
    seed &= hi > 0.05
    seed = ndimage.binary_opening(seed, iterations=1)
    zone = ndimage.binary_dilation(seed, iterations=max(a.dyn_grow, 1))
    zone &= (alpha > 0.02) | (hi > a.dyn_black * 3)          # 轮廓外只收真有东西经过的地方
    dyn = np.clip(ndimage.gaussian_filter(zone.astype(np.float32), 1.5) * 1.5, 0.0, 1.0)
    mask_rgb = np.stack([alpha, dyn, np.zeros_like(alpha)], -1)
    Image.fromarray((np.clip(mask_rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(od / "mask.png", optimize=True)
    report["dynamic_zone"] = {"seed_px": int(seed.sum()), "zone_px": int(zone.sum()),
                              "zone_ratio_of_island": round(float(zone.sum()) / max(float((alpha > 0.5).sum()), 1.0), 4)}

    for old_f in list(od.glob("atlas*.png")) + list(od.glob("atlas*.jpg")):   # 换格式时别留另一种格式的旧图
        old_f.unlink()
    files, kbs, psnrs, lkb = [], [], [], 0
    for k_, pg_ in enumerate(pages):
        if a.format == "png":
            kb_, ps_ = save_png(pg_[..., :3], od / f"atlas_p{k_}.png"), float("inf")
            lkb += kb_
        else:
            Image.fromarray((np.clip(pg_, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(od / f"atlas_lossless_p{k_}.png")
            lkb += (od / f"atlas_lossless_p{k_}.png").stat().st_size // 1024
            kb_, ps_ = save_jpg(pg_[..., :3], od / f"atlas_p{k_}.jpg")
        files.append(f"atlas_p{k_}.{a.format}"); kbs.append(kb_); psnrs.append(ps_)
    kb, psnr = sum(kbs), min(psnrs)
    sea_v = np.array([0.13, 0.25, 0.33], np.float32)
    vis = np.clip(np.asarray(outs[0]) * 0.55 + np.stack([dyn, dyn * 0.2, dyn * 0.9], -1) * 0.6 + sea_v * 0.3 * (1 - alpha[..., None]), 0, 1)
    Image.fromarray((vis * 255).astype(np.uint8)).save(od / "dynamic_zone.png")
    report["compress"] = {"format": a.format, "atlas_kb": kb, "atlas_kb_pages": kbs,
                          "atlas_psnr_db": "lossless" if a.format == "png" else round(psnr, 1),
                          "kb_per_mpix": round(kb / (npages * WIDTH * atlas_h / 1e6)),
                          "mask_png_kb": (od / "mask.png").stat().st_size // 1024, "lossless_png_kb": lkb}
    print("compress", report["compress"])
    blk = 8 if npages > 1 else 6                        # 多页用 ASTC 8x8（用户定），单页 6x6
    astc_mb = npages * (-(-WIDTH // blk)) * (-(-atlas_h // blk)) * 16 / 1048576
    meta = {"mode": "full", "frames": N, "fps": round(fps_out, 4), "speed": a.speed, "cols": cols, "rows": rows, "cell_w": cell_w,
            "cell_h": cell_h, "pad": a.pad, "frame_w": fw, "frame_h": fh, "atlas_w": WIDTH, "atlas_h": atlas_h,
            "crop_canvas_px": [float(x0), float(y0), float(x1), float(y1)], "canvas": [cw, ch],
            "src_off": [layout["off_x"], layout["off_y"]], "src_size": [layout["src_w"], layout["src_h"]],
            "scale_vs_canvas": round(sc, 4), "scale_x": round(scx, 4), "scale_y": round(scy, 4), "fill": a.fill,
            "native_scale": round(native, 4),
            "pages": npages, "page_frames": per_page, "astc": f"{blk}x{blk}",
            "astc_mb": round(astc_mb, 2), "astc_mb_with_mips": round(astc_mb * 4 / 3, 2),
            "atlas_files": files, "mask_file": "mask.png", "mask_size": [fw, fh],
            "dyn_lum": [float(v) for v in a.dyn_lum],
            "encode": "atlas_p*.png/jpg RGB = 视频画面（sRGB，黑底即预乘；帧 < page_frames 在第 1 页，其余第 2 页）；"
                      "mask.png R = 原画轮廓 alpha、G = 动态区（帧内坐标，静态）；"
                      "shader(_FXFULL_ON): prem = rgb，alpha = lerp(R, smoothstep(dyn_lum, 亮度(rgb)), G)"}
    (od / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    # 自查图：等间隔 6 帧、循环接缝前后各 3 帧（末 3 帧 | 首 3 帧）
    sea = np.array([0.13, 0.25, 0.33], np.float32)
    def comp(r):
        lin = srgb2lin(r)
        ad = np.clip(((lin @ LUM) - a.dyn_lum[0]) / (a.dyn_lum[1] - a.dyn_lum[0]), 0.0, 1.0)
        aa = alpha * (1 - dyn) + ad * dyn
        return np.clip(lin2srgb(lin + srgb2lin(sea) * (1 - aa[..., None])), 0, 1)
    idx = [int(round(i * (N - 1) / 5)) for i in range(6)]
    Image.fromarray((np.concatenate([comp(outs[i]) for i in idx], 1) * 255).astype(np.uint8)).save(od / "strip.png")
    seam = [outs[(N - 3 + k) % N] for k in range(6)]
    Image.fromarray((np.concatenate([comp(r) for r in seam], 1) * 255).astype(np.uint8)).save(od / "seam.png")
    report["atlas"] = {k: meta[k] for k in ("pages", "page_frames", "cols", "rows", "frame_w", "frame_h", "atlas_w",
                                            "atlas_h", "scale_vs_canvas", "native_scale", "astc", "astc_mb",
                                            "astc_mb_with_mips")}
    xs_i = np.where((alpha_canvas > 0.5).any(0))[0]
    iw = float(xs_i.max() - xs_i.min() + 1)
    report["island_width"] = {"canvas_px": iw, "atlas_px": round(iw * scx, 1),
                              "screen_px_zoom30": round(iw * 617 / 1024, 1), "screen_px_zoom90": round(iw * 205 / 1024, 1)}
    (od / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    if a.out_suffix:                                  # 对比实验不写回 job
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return
    vrec["extract_full"] = {"loop": report["loop"], "atlas": report["atlas"], "crop_canvas_px": report["crop_canvas_px"],
                            "first_frame_mad": report["first_frame_mad"]}
    job.setdefault("video", {})[var] = vrec
    save_job(wd, job)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
