"""第 4 步：视频 → 差分序列帧图集（加亮量 + 变暗比例）。

用法: python extract.py <workdir> <变体> [--fade 秒] [--fps 12] [--band 4] [--band-ymax 画布y] [--out-lum 0.015]
                                         [--loop-start 秒] [--p 3]
默认值来自 job.extract 与 job.video.<变体>：
  --fade        firstlast 模式 0.25，first 模式 0.75（尾段交叉淡化回开头的秒数）
  --loop-start  重画底座（--base 出的视频）1.0（跳过浪花从无到有的第 1 秒），否则 0
  --band-ymax   重画底座时 = 岛不透明包围盒自上而下 65% 处的画布 y（以下留给浪花，以上清掉树冠摆出轮廓的雾晕）；否则不限
  --out-lum     轮廓外只保留亮度 ≥ 此值（线性）的光点，默认 0.015

流程
1. ffmpeg 按 BT.709 解码 seadance 无标签原片（全分辨率）。
2. 视频第 0 帧 ↔ 输入画布配准：搜缩放 + 相位相关（模型首帧会轻微重新取景）。
3. 逐帧稳像（相位相关扣整岛漂移）；4. 尾部跳帧检测（末 0.4s 相邻帧差尖峰则截掉）。
5. 线性空间差分 d_t = lin(frame_t) - lin(frame_0)，扣整体曝光漂移；亮部每次重采样用幂平均保住 2~4 像素的小光点。
6. 循环段交叉淡化 + 24→12fps（亮部时间方向也用幂平均）。
7. 去噪：亮部软阈值 + 轮廓外清零带 + 远处只留亮点；暗部只留成片变暗，存成相对第 0 帧的「变暗比例」。
8. 裁到有动静的包围盒，打 2048² (1x) 与 2048x4096 (2x) 两档图集：RGB = sqrt(加亮量)，A = 变暗比例（线性贴图）。
产物：out/<变体>_1x|_2x/{atlas.png, meta.json, report.json}，out/<变体>_1x/motion_heat.png（哪里在动）。

排除区（job.extract.exclude：画布坐标多边形列表）：视频里实心物体在动的地方（传送带上走的礼物、转动的钥匙、滑梯礼物）
差分表现不了位移，只会在物体到达处留发亮残影、离开处留发暗的坑 —— 这些区域的加亮 / 变暗整块清零（边缘羽化），
保持原画静止。2026-12-04 圣诞工坊两款：整帧版进游戏太糊被否，回到「原画清晰度 + 只做光效」，实心运动按此排除。
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image
from scipy import ndimage

from _common import grad_img, load_job, phase_corr, rpath, save_job
from _common import srgb2lin as srgb_to_lin

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ATLAS = 2048


def probe(path):
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    m = re.search(r"Video: .*?, (\d{3,5})x(\d{3,5})[, ].*?([\d.]+) fps", p.stderr)
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    w, h, fps = int(m.group(1)), int(m.group(2)), float(m.group(3))
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))
    return w, h, fps, dur, p.stderr


def read_frames(path, w, h):
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(path),
           "-vf", f"scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24",
           "-f", "rawvideo", "-"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:  # 解码中途失败时 stdout 只有前半段帧，不查就静默少帧、图集照样打出来
        raise SystemExit(f"ffmpeg 解码失败（{p.returncode}）：{path}\n" + p.stderr.decode("utf-8", "replace")[-800:])
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("variant")
    ap.add_argument("--fade", type=float)
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--band", type=int, default=4, help="轮廓外清零带宽（工作网格像素，1 = 2 画布像素）")
    ap.add_argument("--band-ymax", type=float)
    ap.add_argument("--out-lum", type=float)
    ap.add_argument("--loop-start", type=float)
    ap.add_argument("--p", type=float, default=3.0, help="亮部幂平均指数")
    args = ap.parse_args()
    wd, job = load_job(args.workdir)
    ROOT = wd
    var = args.variant
    vrec = job.get("video", {}).get(var, {})
    is_base = bool(vrec.get("base"))
    itag = vrec.get("tag", "_base" if is_base else "")
    # 首尾帧同图（gen_video --mode firstlast）：整段就是一个循环，不跳开头、不交叉淡化，末帧与第 0 帧重复要去掉
    # （同 extract_full 的 closed 分支；以前要手传 --loop-start 0 --fade 0，漏传会破坏闭环）
    closed = vrec.get("mode") == "firstlast"
    fade_s = args.fade if args.fade is not None else (0.0 if closed else 0.75)
    if args.loop_start is None:
        args.loop_start = 0.0 if closed else (1.0 if is_base else 0.0)
    if args.out_lum is None:
        args.out_lum = float(job.get("extract", {}).get("out_lum", 0.015))
    report = {}

    layout = json.loads((ROOT / "input" / f"layout{itag}.json").read_text(encoding="utf-8"))
    cw, ch = layout["canvas_w"], layout["canvas_h"]
    vid = ROOT / "video" / f"{var}.mp4"
    W, H, src_fps, dur, _ = probe(vid)
    report["video"] = {"w": W, "h": H, "fps": src_fps, "duration": dur}
    vw, vh = W, H                                     # 全分辨率（834x1112 时古堡约 740 宽，半分辨率太低）
    frames = read_frames(vid, vw, vh)
    n = len(frames)
    report["video"]["frames"] = n
    print("video", W, H, src_fps, dur, "frames", n)

    # ---- 2. 第 0 帧 ↔ 画布配准 ----
    first_frame = rpath(layout.get("first_frame", ROOT / "input" / f"first_frame{itag}.png"))
    canvas = np.asarray(Image.open(first_frame).convert("RGB"),
                        np.float32) / 255.0
    canvas_r = np.asarray(Image.fromarray((canvas * 255).astype(np.uint8)).resize((vw, vh), Image.BOX),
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
    s_reg, t_reg, pk_reg = best
    report["register"] = {"scale": round(float(s_reg), 4), "shift_yx_halfres": [round(float(v), 2) for v in t_reg],
                          "peak": round(pk_reg, 4)}
    print("register", report["register"])

    # 首帧贴合度：把画布按配准结果变到视频坐标，和视频第 0 帧比（0~255 MAD，岛内）
    yy, xx = np.mgrid[0:vh, 0:vw].astype(np.float32)
    # 视频坐标 v → 画布缩略坐标 p：p = (v - vc - t)/s + vc
    py = (yy - vc[0] - t_reg[0]) / s_reg + vc[0]
    px = (xx - vc[1] - t_reg[1]) / s_reg + vc[1]
    can_in_v = np.stack([ndimage.map_coordinates(canvas_r[..., c], [py, px], order=1) for c in range(3)], -1)
    src_a = np.asarray(Image.open(rpath(layout["src"])).convert("RGBA"), np.float32)[..., 3] / 255.0
    if args.band_ymax is None:
        if is_base:
            ys_ = np.where(src_a.max(1) > 0.5)[0]
            args.band_ymax = float(layout["off_y"] + ys_.min() + 0.65 * (ys_.max() - ys_.min()))
        else:
            args.band_ymax = 1e9
    report["params"] = {"closed": closed, "fade_s": fade_s, "loop_start": args.loop_start, "band": args.band,
                        "band_ymax": round(args.band_ymax, 1), "out_lum": args.out_lum, "p": args.p, "tag": itag}
    print("params", report["params"])
    alpha_canvas = np.zeros((ch, cw), np.float32)
    alpha_canvas[layout["off_y"]:layout["off_y"] + layout["src_h"], layout["off_x"]:layout["off_x"] + layout["src_w"]] = src_a
    a_r = np.asarray(Image.fromarray((alpha_canvas * 255).astype(np.uint8)).resize((vw, vh), Image.BOX),
                     np.float32) / 255.0
    a_in_v = ndimage.map_coordinates(a_r, [py, px], order=1)
    island_v = a_in_v > 0.9
    mad0 = float(np.abs(can_in_v - frames[0] / 255.0)[island_v].mean() * 255)
    report["first_frame_mad"] = round(mad0, 2)
    print("first frame MAD vs input (0-255, island):", mad0)

    # ---- 3. 逐帧稳像 ----
    shifts = np.zeros((n, 2))
    for i in range(1, n):
        gi = grad_img(frames[i].astype(np.float32).mean(2) / 255.0)
        shifts[i], _ = phase_corr(g0, gi)
    report["stab_shift_max_px"] = round(float(np.abs(shifts).max()), 3)
    print("stabilize max shift (video px):", report["stab_shift_max_px"])

    # ---- 4. 尾部跳帧检测 ----
    small = np.stack([np.asarray(Image.fromarray(f).resize((vw // 4, vh // 4), Image.BOX), np.float32) for f in frames])
    diffs = np.abs(np.diff(small, axis=0)).mean(axis=(1, 2, 3))   # diffs[i] = |f[i+1]-f[i]|
    med = float(np.median(diffs))
    tail = int(round(0.4 * src_fps))
    cut = n
    for i in range(n - 1 - tail, n - 1):
        if diffs[i] > 4 * med and diffs[i] > 1.5:
            cut = i + 1          # 帧 i+1 起是跳变后的画面，截掉
            break
    report["consecutive_diff_median"] = round(med, 3)
    report["consecutive_diff_tail"] = [round(float(v), 2) for v in diffs[-tail:]]
    report["cut_at_frame"] = cut
    print("tail diffs", report["consecutive_diff_tail"], "cut", cut)

    # ---- 5. 线性空间差分（视频坐标求，求完立刻映射到画布工作网格，省内存）----
    work = 0.5                                        # 画布工作分辨率 576x768
    gw, gh = int(cw * work), int(ch * work)
    gy, gx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    # 画布像素 c → 画布缩略 p = c * (vw/cw) → 视频 v = s*(p - vc) + vc + t
    cy, cx = gy / work, gx / work
    vy = s_reg * (cy * (vh / ch) - vc[0]) + vc[0] + t_reg[0]
    vx = s_reg * (cx * (vw / cw) - vc[1]) + vc[1] + t_reg[1]
    # 视频像素约是工作网格的 1.45 倍，映射前先按降采样比例预滤波
    pre = max(0.5 * (vw / cw) / work - 0.5, 0.0) + 0.5

    # 亮部（正差分）每次重采样都用幂平均：孢子只有 2~4 视频像素，普通平均三连（模糊取样 / 两帧平均 / 缩帧）
    # 会把 0.6 的亮点压到 0.05 以下；暗部（负差分）照常线性平均。
    kp = args.p

    def to_work(d):
        p = ndimage.gaussian_filter(np.power(np.maximum(d, 0.0), kp), (pre, pre, 0))
        n = ndimage.gaussian_filter(np.minimum(d, 0.0), (pre, pre, 0))
        mp = np.stack([ndimage.map_coordinates(p[..., c], [vy, vx], order=1, cval=0.0) for c in range(3)], -1)
        mn = np.stack([ndimage.map_coordinates(n[..., c], [vy, vx], order=1, cval=0.0) for c in range(3)], -1)
        return np.power(np.maximum(mp, 0.0), 1.0 / kp), mn

    f0 = srgb_to_lin(frames[0].astype(np.float32) / 255.0)
    # 第 0 帧亮度（工作网格），暗部按「比例」算衰减用
    f0_lum = f0 @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    f0_work_lum = ndimage.map_coordinates(ndimage.gaussian_filter(f0_lum, pre), [vy, vx], order=1, cval=0.0)
    dpos = np.empty((cut, gh, gw, 3), np.float16)
    dneg = np.empty((cut, gh, gw, 3), np.float16)
    drift = []
    for i in range(cut):
        f = frames[i].astype(np.float32) / 255.0
        if np.abs(shifts[i]).max() > 0.25:
            f = ndimage.shift(f, (-shifts[i][0], -shifts[i][1], 0), order=1, mode="nearest")
        d = srgb_to_lin(f) - f0
        m = np.median(d[island_v], axis=0)            # 扣整体曝光漂移
        drift.append(m)
        dpos[i], dneg[i] = to_work(d - m)
    report["exposure_drift_max_lin"] = round(float(np.abs(np.array(drift)).max()), 5)

    # ---- 6. 循环 + 降帧（亮部时间方向也用幂平均）----
    F = int(round(fade_s * src_fps))
    S0 = int(round(args.loop_start * src_fps))        # 循环段起点（跳过浪花从无到有的开头）
    L = cut - S0 - F
    if closed and S0 == 0 and F == 0:
        L -= 1                                        # 末帧 = 首帧同图，留着接缝处会停一帧
    step = int(round(src_fps / args.fps))
    L -= L % step
    N = L // step
    canvas_pos = np.empty((N, gh, gw, 3), np.float32)
    canvas_neg = np.empty((N, gh, gw, 3), np.float32)
    for o in range(N):
        accp = np.zeros((gh, gw, 3), np.float32)
        accn = np.zeros((gh, gw, 3), np.float32)
        for k in range(step):
            t = o * step + k
            if t < F:
                w = t / F
                accp += (1 - w) * dpos[S0 + t + L].astype(np.float32) ** kp + w * dpos[S0 + t].astype(np.float32) ** kp
                accn += (1 - w) * dneg[S0 + t + L].astype(np.float32) + w * dneg[S0 + t].astype(np.float32)
            else:
                accp += dpos[S0 + t].astype(np.float32) ** kp
                accn += dneg[S0 + t].astype(np.float32)
        canvas_pos[o] = (accp / step) ** (1.0 / kp)
        canvas_neg[o] = accn / step
    del dpos, dneg
    report["loop"] = {"start_frame": S0, "fade_frames": F, "loop_src_frames": L, "loop_seconds": round(L / src_fps, 3),
                      "out_frames": N, "out_fps": args.fps}
    print("loop", report["loop"])

    # ---- 7. 画布坐标下分离亮/暗差分、去噪 ----
    a_work = np.asarray(Image.fromarray((alpha_canvas * 255).astype(np.uint8)).resize((gw, gh), Image.BOX),
                        np.float32) / 255.0
    island_w = a_work > 0.9
    noise_p = float(np.median(canvas_pos.max(-1)[:, island_w]))
    noise_n = float(np.median(-canvas_neg.min(-1)[:, island_w]))
    tau_p, tau_n = max(4.0 * noise_p, 0.004), max(4.0 * noise_n, 0.004)
    report["noise_floor_lin"] = {"pos": round(noise_p, 5), "neg": round(noise_n, 5)}
    report["tau_lin"] = {"pos": round(tau_p, 5), "neg": round(tau_n, 5)}

    sil = a_work > 0.05                                           # 岛轮廓（含半透明边）
    keep_w = np.ones((gh, gw), np.float32)                         # 排除区（实心物体运动）：1 = 保留，0 = 清零
    ex_polys = job.get("extract", {}).get("exclude") or []
    if ex_polys:
        from PIL import ImageDraw
        exm = Image.new("L", (gw, gh), 0)
        drw = ImageDraw.Draw(exm)
        for poly in ex_polys:
            drw.polygon([(float(x) * work, float(y) * work) for x, y in poly], fill=255)
        exa = ndimage.gaussian_filter(np.asarray(exm, np.float32) / 255.0, 3.0)
        keep_w = np.clip(1.0 - exa * 1.6, 0.0, 1.0)
    report["exclude_polys"] = len(ex_polys)
    near_sil = ndimage.binary_dilation(sil, iterations=args.band)
    band = near_sil & ~sil                                        # 轮廓外紧贴的一圈
    band &= (np.arange(gh)[:, None] < args.band_ymax * work)      # 只清上半部（树冠摆动）；岩脚一圈留给浪花
    outside = ~near_sil
    lum_w = np.array([0.2126, 0.7152, 0.0722], np.float32)
    pos_all = np.empty((N, gh, gw, 3), np.float16)
    att_all = np.empty((N, gh, gw), np.float16)
    f0s = np.maximum(ndimage.gaussian_filter(f0_work_lum, 2.0), 0.01)
    for i in range(N):
        # 亮差分：软阈值；轮廓外紧贴一圈清零（树叶摆出轮廓 ≠ 发光，叠到海面上会成雾晕）；更远处只留够亮的光点
        p = np.maximum(canvas_pos[i] - tau_p, 0.0)
        p[band] = 0.0
        p[((p @ lum_w) < args.out_lum) & outside] = 0.0
        # 暗差分：只留成片变暗（窗光呼吸变暗、雾散），孤立小点熄灭忽略 —— 否则原图里画的萤火点会被压成黑点。
        # 存成「相对第 0 帧的变暗比例」，shader 里乘到原画上：视频首帧比原画亮（AI 重绘把光晕画亮了）时
        # 按差值硬减会减过头出黑环，按比例乘不会。
        n = ndimage.gaussian_filter(canvas_neg[i], (2.0, 2.0, 0))
        n = np.minimum(n + 1.5 * tau_n, 0.0)
        a = np.clip(-(n @ lum_w) / f0s, 0.0, 0.95)
        a[~sil] = 0.0
        pos_all[i], att_all[i] = p * keep_w[..., None], a * keep_w
    del canvas_pos, canvas_neg

    heat = np.maximum(pos_all.max(0).astype(np.float32).max(-1), att_all.max(0).astype(np.float32) * 0.1)
    ys, xs = np.where(heat > 0.002)
    pad = 6
    x0, x1 = max(int(xs.min()) - pad, 0), min(int(xs.max()) + pad + 1, gw)
    y0, y1 = max(int(ys.min()) - pad, 0), min(int(ys.max()) + pad + 1, gh)
    cwid, chei = x1 - x0, y1 - y0
    crop_canvas = [x0 / work, y0 / work, x1 / work, y1 / work]

    def box(a, w_, h_):
        if a.ndim == 2:
            return np.asarray(Image.fromarray(np.ascontiguousarray(a), "F").resize((w_, h_), Image.BOX))
        return np.stack([box(a[..., c], w_, h_) for c in range(a.shape[-1])], -1)

    # ---- 8. 打图集：1x = 2048²，2x = 2048x4096（单帧分辨率约翻倍、显存翻倍）----
    report["atlas"] = {}
    for tag, ah in (("1x", ATLAS), ("2x", ATLAS * 2)):
        best = None
        for cols in range(1, N + 1):
            rows = -(-N // cols)
            cell_w, cell_h = ATLAS // cols, ah // rows
            sc = min(cell_w / cwid, cell_h / chei)
            if best is None or sc > best[0]:
                best = (sc, cols, rows, cell_w, cell_h)
        sc, cols, rows, cell_w, cell_h = best
        sc = min(sc, 1.0)                              # 不超过工作网格精度（再大也没有新细节）
        fw, fh = max(int(cwid * sc), 1), max(int(chei * sc), 1)
        atlas = np.zeros((ah, ATLAS, 4), np.float32)
        k = args.p
        for i in range(N):
            p = pos_all[i, y0:y1, x0:x1].astype(np.float32)
            a = att_all[i, y0:y1, x0:x1].astype(np.float32)
            # 亮部用幂平均降采样：小光点（孢子 2~3 视频像素）不被平均掉
            rp = np.power(np.maximum(box(np.power(p, k), fw, fh), 0.0), 1.0 / k)
            ra = box(a, fw, fh)
            cy0, cx0 = (i // cols) * cell_h, (i % cols) * cell_w
            atlas[cy0:cy0 + fh, cx0:cx0 + fw, :3] = np.sqrt(np.clip(rp, 0.0, 1.0))
            atlas[cy0:cy0 + fh, cx0:cx0 + fw, 3] = ra
        od = ROOT / "out" / f"{var}_{tag}"
        od.mkdir(parents=True, exist_ok=True)
        Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(od / "atlas.png")
        meta = {"frames": N, "fps": args.fps, "cols": cols, "rows": rows, "cell_w": cell_w, "cell_h": cell_h,
                "frame_w": fw, "frame_h": fh, "atlas_w": ATLAS, "atlas_h": ah, "crop_canvas_px": crop_canvas,
                "canvas": [cw, ch], "src_off": [layout["off_x"], layout["off_y"]],
                "src_size": [layout["src_w"], layout["src_h"]],
                "astc6x6_mb": round(-(-ATLAS // 6) * -(-ah // 6) * 16 / 1048576, 2),
                "encode": "RGB = sqrt(加亮量，线性空间)，A = 变暗比例；shader: col = prem*(1-A) + RGB*RGB（预乘、线性）"}
        (od / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        report["atlas"][tag] = {"cols": cols, "rows": rows, "frame_w": fw, "frame_h": fh,
                                "frame_vs_canvas_scale": round(fw / (cwid / work), 3), "astc6x6_mb": meta["astc6x6_mb"]}
        (od / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    hv = np.clip(np.sqrt(heat / max(heat.max(), 1e-6)), 0, 1)
    heat_rgb = np.stack([hv, hv * 0.9, hv * 0.2], -1)
    base_small = np.asarray(Image.open(first_frame).convert("RGB")
                            .resize((gw, gh), Image.BOX), np.float32) / 255.0
    vis = np.clip(base_small * 0.45 + heat_rgb, 0, 1)
    Image.fromarray((vis * 255).astype(np.uint8)).save(ROOT / "out" / f"{var}_1x" / "motion_heat.png")

    report["crop_canvas_px"] = [round(v, 1) for v in crop_canvas]
    for tag in ("1x", "2x"):
        (ROOT / "out" / f"{var}_{tag}" / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                                                   encoding="utf-8")
    vrec["extract"] = {"params": report["params"], "loop": report["loop"], "first_frame_mad": report["first_frame_mad"],
                       "atlas": report["atlas"], "crop_canvas_px": report["crop_canvas_px"]}
    job.setdefault("video", {})[var] = vrec
    save_job(wd, job)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
