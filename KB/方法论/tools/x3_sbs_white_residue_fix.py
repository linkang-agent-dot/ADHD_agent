# -*- coding: utf-8 -*-
"""SBS 透明视频（左彩右 alpha）去「白底残留 / 白边」——不需要母片，直接改成片。

为什么：AI 抠像出的 SBS 有两类白：①贴着透明区的白色残块/白描边（裙摆下的灰白块、手臂外侧白线）；
②被身体/头发包住、碰不到透明区的白底空隙（叉腰手臂与腰之间）。①按「近白低饱和 + 连通到透明区附近」自动抓；
②给 --roi 框，框内做**白底软抠像**（离白越近越透明，金发高饱和/皮肤金饰暖色自动保留，反预乘去白溢），
  框内不跑①的硬挖、不收边。☠别在框内硬挖连通块（11-11 v1 发丝被挖成黑斑、v2 只挖掉一角且硬边，两次打回）；
  ☠框别盖到胸口等大片浅色皮肤高光（与白底同色，会抠出灰斑）——框按身体部位切小、按帧区间开。
之后：被判背景的像素 alpha=0，周围 1px 羽化；全图 alpha 边缘收 1px（matte choke，只收「从不透明掉到透明」的外缘，
半透明纱裙内部不受影响）；收边带上的近白像素再压 alpha（去白溢）。

用法：
  python x3_sbs_white_residue_fix.py <in_sbs.mp4> <out_sbs.mp4> [--roi x0,y0,x1,y1[@f0-f1] ...] [--near 14] [--crf 18]
  坐标按「左半彩色图」像素；@f0-f1 限定帧区间（如叉腰姿势只在首尾几十帧）。
  --preview N：只处理第 N 帧，输出 <out>_fN_before_after.png（深/浅两底），不写视频。
来源：2026-11-11 星璃 104405 星夜私语 预览 SBS 白边（用户圈叉腰空隙 + 右下裙摆白块）。
"""
import argparse, subprocess, sys
import numpy as np
from scipy import ndimage


def parse_roi(s):
    box, _, fr = s.partition("@")
    x0, y0, x1, y1 = map(int, box.split(","))
    f0, f1 = (map(int, fr.split("-")) if fr else (0, 10 ** 9))
    return (x0, y0, x1, y1, f0, f1)


ROI_RAMP = 10  # ROI 帧区间外淡出帧数
EDGE_CLEAN = True  # 全身外轮廓去浅色点边（边缘色外扩 + 轻抗锯齿）；--no-edge-clean 关
EDGE_BAND = 3      # 轮廓带宽 px
AUTO_OFF = False   # --no-auto：关掉全图自动去白块（角色有银边/白纱等合法浅色描边时用，只靠 --roi 框内软抠）


def fix_frame(fr, idx, rois, near):
    H, W2, _ = fr.shape
    W = W2 // 2
    c = fr[:, :W].astype(np.float32)
    a = fr[:, W:, 0].astype(np.float32) / 255.0
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    mn, mx = c.min(-1), c.max(-1)
    whitish = (mn > 140) & ((mx - mn) < 28) & (a > 0.05) & ~((r - b) > 30)
    lab, n = ndimage.label(whitish)
    nearT = ndimage.binary_dilation(a < 0.1, iterations=near)
    ids = np.unique(lab[nearT & whitish])
    bgm = np.isin(lab, ids[ids > 0])
    # ROI（被头发/身体围住的白空隙）：框内**只**走下面的大块规则，自动规则、choke、去白溢都不进框
    # ——11-11 星璃首版框内也跑了自动规则 + 小碎块≥8px，发丝高光/发丝缝被挖成全透明黑斑（leader 打回）。
    roi_any = np.zeros_like(bgm)
    roi_wmap = np.zeros(bgm.shape, np.float32)
    for x0, y0, x1, y1, f0, f1 in rois:
        # 帧区间外按 ROI_RAMP 帧线性淡出，避免开关那一帧「啪」地跳变
        d = 0 if f0 <= idx <= f1 else min(abs(idx - f0), abs(idx - f1))
        wf = max(0.0, 1.0 - d / ROI_RAMP)
        if wf > 0:
            roi_any[y0:y1, x0:x1] = True
            roi_wmap[y0:y1, x0:x1] = np.maximum(roi_wmap[y0:y1, x0:x1], wf)
    bgm &= ~roi_any
    if AUTO_OFF:
        bgm[:] = False
    bgm = ndimage.binary_closing(bgm, iterations=1)
    a2 = a.copy()
    # 自动去掉的白块做软边（v4：硬置 0 在手指缝等处成了方块黑洞）
    if bgm.any():
        msk = np.clip(ndimage.gaussian_filter(bgm.astype(np.float32), 0.9) * 1.8, 0, 1)
        a2 *= (1 - msk)
    c_out = c
    if roi_any.any():
        # v3 软抠像（leader 11-11：连通块挖法要么挖不全要么硬边）：框内按「离白有多近」给透明度。
        #   饱和度低 + 亮度高 ⇒ 越白越透明；金发(饱和高)、皮肤/金臂环(暖色 r-b 大)自然保留；
        #   框边界高斯过渡，避免出现框形接缝；半透明像素对白底反预乘去白溢。
        sat = mx - mn
        k_sat = np.clip((sat - 18) / 30.0, 0, 1)      # sat≤18 全透，≥48 全留
        k_bri = np.clip((185 - mn) / 45.0, 0, 1)      # mn≥185 可透，≤140 全留（暗部/阴影不动）
        k_skin = np.clip(((r - b) - 22) / 18.0, 0, 1)  # 暖色（皮肤/金饰）护住
        keep = np.maximum(np.maximum(k_sat, k_bri), k_skin)
        keep = ndimage.gaussian_filter(keep, 1.0)  # 压掉源片压缩块噪声造成的马赛克透明
        w = ndimage.gaussian_filter(roi_wmap, 3)  # 框内≈帧权重，框外 0，边界渐变
        k = 1 - w * (1 - keep)
        a2 = a2 * k
        # 去白溢：观测色 = k*C + (1-k)*白 ⇒ C = (观测 - (1-k)*255)/k，只对部分透明像素做
        part = (k > 0.08) & (k < 0.98)
        kk = k[part][:, None]
        cc = c.copy()
        cc[part] = np.clip((c[part] - (1 - kk) * 255.0) / kk, 0, 255)
        c_out = cc
    out_roi = ~roi_any
    # matte choke：外缘 1px（邻域里有透明像素的边缘点取 3x3 最小值）
    edge = ndimage.binary_dilation(a2 < 0.05, iterations=1) & (a2 >= 0.05) & out_roi
    a2[edge] = np.minimum(a2[edge], ndimage.minimum_filter(a2, size=3)[edge] + 0.35 * a2[edge])
    # 去白溢：边缘 2px 带上的近白像素压 alpha
    band = ndimage.binary_dilation(a2 < 0.05, iterations=2) & (a2 >= 0.05) & out_roi
    wb = band & (mn > 150) & ((mx - mn) < 35)
    a2[wb] *= 0.25
    if EDGE_CLEAN:
        # v4 全身外轮廓（leader 11-11 第 4 轮：用户「还是白边」不给位置 ⇒ 全片扫出是整圈锯齿状浅色点边）：
        #   ① 边缘色外扩：轮廓带(离透明≤EDGE_BAND px)的 RGB 换成最近「实心内部」像素的颜色——不管浅点是什么色相都去掉；
        #      纱裙内部 alpha 低、附近没有实心像素 ⇒ 距离>EDGE_BAND 的不换，纱裙不受影响；
        #   ② 轮廓 alpha 轻微高斯（σ0.7，只在带内混合）抗锯齿，只收不扩（取 min）。
        solid = a2 > 0.85
        if solid.any():
            dist, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
            bandE = ndimage.binary_dilation(a2 < 0.05, iterations=EDGE_BAND) & (a2 >= 0.05) & (dist <= EDGE_BAND + 1) & (dist > 0)
            co = c_out.copy()
            co[bandE] = c_out[iy[bandE], ix[bandE]]
            c_out = co
            sm = ndimage.gaussian_filter(a2, 0.7)
            a2 = np.where(bandE, np.minimum(a2, sm), a2)
    out = fr.copy()
    out[:, :W] = c_out.clip(0, 255).astype(np.uint8)
    out[:, W:, :] = (a2 * 255).clip(0, 255).astype(np.uint8)[..., None]
    return out, int(bgm.sum())


def comp(fr, bg):
    W = fr.shape[1] // 2
    c = fr[:, :W].astype(np.float32)
    a = fr[:, W:, :1].astype(np.float32) / 255
    return (c * a + np.array(bg, np.float32) * (1 - a)).clip(0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--roi", action="append", default=[])
    ap.add_argument("--near", type=int, default=14)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preview", type=int, default=-1)
    ap.add_argument("--no-edge-clean", action="store_true")
    ap.add_argument("--no-auto", action="store_true")
    ap.add_argument("--edge-band", type=int, default=3)
    A = ap.parse_args()
    global EDGE_CLEAN, EDGE_BAND, AUTO_OFF
    AUTO_OFF = A.no_auto
    EDGE_CLEAN = not A.no_edge_clean
    EDGE_BAND = A.edge_band
    rois = [parse_roi(s) for s in A.roi]
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                            "stream=width,height,r_frame_rate", "-of", "csv=p=0", A.inp],
                           capture_output=True, text=True).stdout.strip().split(",")
    Wd, Hd, fps = int(probe[0]), int(probe[1]), probe[2]
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", A.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = None
    if A.preview < 0:
        enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{Wd}x{Hd}", "-r", fps, "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow",
                                "-crf", str(A.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", A.out],
                               stdin=subprocess.PIPE)
    sz = Wd * Hd * 3
    i = 0
    tot = 0
    while True:
        buf = dec.stdout.read(sz)
        if len(buf) < sz:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(Hd, Wd, 3)
        if A.preview >= 0 and i != A.preview:
            i += 1
            continue
        o, k = fix_frame(fr, i, rois, A.near)
        tot += k
        if A.preview >= 0:
            from PIL import Image
            tiles = [comp(fr, (40, 30, 25)), comp(o, (40, 30, 25)), comp(fr, (200, 210, 200)), comp(o, (200, 210, 200))]
            Image.fromarray(np.concatenate(tiles, 1)).save(A.out.rsplit(".", 1)[0] + f"_f{i}_before_after.png")
            break
        enc.stdin.write(o.tobytes())
        i += 1
    dec.stdout.close()
    if enc:
        enc.stdin.close(); enc.wait()
    print(f"frames={i if A.preview < 0 else 1} removed_px_total={tot}")


if __name__ == "__main__":
    main()
