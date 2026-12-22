# -*- coding: utf-8 -*-
r"""英雄展示 SBS 精细抠像 v2：绿幕源片 → 去色溢还原半透明真色 + 去灰雾 + 按现役比例放大人物 → SBS。

为什么有它（2026-10-09 万圣四款，用户在游戏里看后反馈两点）：
1. 「人物偏矮」：AI 出片时给特效留了边，人物只占画高 77~80%；现役展示 SBS（巨斧阿迪娜 / 旗袍凌霜 / 聚光灯夜玫瑰）
   头顶 ~5%、脚底 ~93~95%、人物高 87~90%。⇒ 以脚底为锚裁一圈再放回原尺寸（--fit），不必重新生成。
2. 「特效渐入渐出时脏」：ffmpeg chromakey+despill 只把绿色压成灰，半透明光效（火焰外缘、烟雾旋涡）留一圈灰黑晕，
   极淡的残雾在浅色界面上像脏斑。⇒ 逐像素「解混」：C_fg = (C - (1-a)·K) / a 还原光效本色；
   低透明且又暗又灰的像素判为雾，透明度压到 0（--dehaze）；再加透明度地板（--alpha-floor）。

用法: python x3_sbs_keyer_v2.py <绿幕源片.mp4> <输出_sbs.mp4> [--half 608x1080] [--fit 0.05,0.95] [--max-zoom 1.25]
                                [--alpha-floor 0.06] [--dehaze 1] [--crf 28] [--hold-end 5]
  --fit TOP,BOTTOM  目标头顶/脚底位置（占画高比例），按全片中位数测人物外框后算放大倍数；--fit none 不放大
  --fit shift       不放大只整体上移，头顶对到 --shift-top（默认 0.05）；下方空出的部分填绿幕色＝透明。放大会让特效超框时用它
输出编码对齐现役：H.264 High@L4.0 refs1、30fps、无音轨；左半预乘到黑、右半白模。
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"


def key_color(frame):
    k = 24
    px = np.concatenate([frame[:k, :k], frame[:k, -k:], frame[-k:, :k], frame[-k:, -k:]]).reshape(-1, 3).astype(np.float32)
    return px.mean(0)  # BGR


MODE = "green"   # 按幕布色自动判：green=绿幕 / magenta=品红幕（角色身上有绿/青色时用，10-09 阿迪娜私密墨绿披袍）


def key_excess(f):
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    if MODE == "magenta":
        return np.minimum(r, b) - g                # 品红优势
    return g - np.maximum(r, b)                    # 绿色优势


def alpha_of(f, K):
    ex = key_excess(f)
    kex = float(key_excess(np.asarray(K, np.float32)[None, None, :])[0, 0])
    lo, hi = 0.06 * kex, 0.62 * kex
    return 1.0 - np.clip((ex - lo) / (hi - lo), 0, 1)


def measure(src, K, n=40):
    c = cv2.VideoCapture(src); tot = int(c.get(7)); tops, bots, cxs = [], [], []
    for i in range(n):
        c.set(1, int(i * (tot - 1) / (n - 1))); ok, f = c.read()
        if not ok:
            continue
        a = alpha_of(f.astype(np.float32), K) > 0.5
        ys, xs = np.where(a)
        if len(ys) > 500:
            tops.append(ys.min()); bots.append(ys.max()); cxs.append(np.median(xs))
    H, W = f.shape[:2]
    measure.top_min = float(np.percentile(tops, 2)) / H
    return np.median(tops) / H, np.median(bots) / H, np.median(cxs) / W, W, H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--half", default="608x1080")
    ap.add_argument("--fit", default="0.05,0.95")
    ap.add_argument("--max-zoom", type=float, default=1.25)
    ap.add_argument("--shift-top", type=float, default=0.05, help="--fit shift 时头顶目标位置")
    ap.add_argument("--alpha-floor", type=float, default=0.06)
    ap.add_argument("--dehaze", type=int, default=1, help="0关/1常规/2强（橄榄色烟+零星弱光点也清）")
    ap.add_argument("--crf", default="28")
    ap.add_argument("--hold-end", type=float, default=0.0, help="末帧定格秒数（变身类收尾定格用）")
    ap.add_argument("--hold-mode", default="breathe", choices=["freeze", "breathe"], help="定格方式：breathe=以脚底为锚正弦微缩放的呼吸感（10-09 用户嫌纯定格太死）")
    ap.add_argument("--breathe-amp", type=float, default=0.006, help="呼吸纵向幅度（横向取其 1/3）")
    ap.add_argument("--breathe-period", type=float, default=3.0)
    ap.add_argument("--kill-brown", type=int, default=0, help="1=把暗褐/橄榄色烟（色相黄绿~橙、不饱和、偏暗）整片去掉；主色是红黑白、身上无褐色的角色才开（10-09 夜玫瑰旋涡外圈）")
    ap.add_argument("--edge-fade", type=int, default=0, help="左/右/上边缘 N 像素内透明度渐隐：动作碰边时把一刀直边变成淡出（10-09 阿迪娜私密披袍甩出画外）")
    ap.add_argument("--fill-holes", type=int, default=0, help="N>0：人物外轮廓内（内缩 N px）且原像素不像幕布色的洞补成不透明、取原色。治深色道具/蕾丝被抠穿（10-09 QA：夜玫瑰玫瑰绿茎被绿幕吃掉）")
    ap.add_argument("--white-key-from", type=float, default=-1, help="从第几秒起把纯白无色像素也当背景（首尾帧白底抠图残留的白洞被模型画进视频时用；角色有白色服饰别开）")
    a = ap.parse_args()
    hw, hh = [int(x) for x in a.half.lower().split("x")]

    c = cv2.VideoCapture(a.src); ok, f0 = c.read(); fps = c.get(5) or 24
    K = key_color(f0.astype(np.float32))
    global MODE
    MODE = "magenta" if min(K[0], K[2]) > K[1] + 40 else "green"
    T, B, CX, W, H = measure(a.src, K)
    s = 1.0
    if a.fit not in ("none", "shift", "shiftmax"):
        tt, tb = [float(x) for x in a.fit.split(",")]
        s = min(a.max_zoom, max(1.0, (tb - tt) / (B - T)))
    Hc, Wc = H / s, W / s
    if a.fit == "shift":   # 不放大只上移：头顶对到 --shift-top（10-09 用户：放大后特效超框明显，人物应上移）
        y0 = max(0.0, (T - a.shift_top) * H)
    elif a.fit == "shiftmax":   # 上移但以全片最高点（2 分位）为准，举手/甩马尾不出顶（10-09 QA：阿迪娜私密马尾被平切）
        y0 = max(0.0, (measure.top_min - a.shift_top) * H)
    else:
        y0 = min(max(0, B * H - tb * Hc if a.fit != "none" else 0), H - Hc)
    x0 = min(max(0, CX * W - Wc / 2), W - Wc)
    print(f"mode={MODE} key BGR={K.round(0)} 人物 top={T:.3f} bottom={B:.3f} → 放大 x{s:.3f} 裁窗 x0={x0:.0f} y0={y0:.0f} {Wc:.0f}x{Hc:.0f}")

    enc = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{hw * 2}x{hh}", "-r", str(fps), "-i", "-",
           "-vf", "fps=30,format=yuv420p", "-an", "-c:v", "libx264", "-crf", a.crf, "-preset", "slower",
           "-profile:v", "high", "-level", "4.0", "-refs", "1", "-movflags", "+faststart", a.dst]
    p = subprocess.Popen(enc, stdin=subprocess.PIPE)
    c = cv2.VideoCapture(a.src); n = 0
    M = np.float32([[1 / s * 0 + (hw / Wc), 0, -x0 * hw / Wc], [0, hh / Hc, -y0 * hh / Hc]])
    while True:
        ok, f = c.read()
        if not ok:
            break
        f = cv2.warpAffine(f, M, (hw, hh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=K.tolist()).astype(np.float32)
        al = alpha_of(f, K)
        if a.white_key_from >= 0 and n >= a.white_key_from * fps:
            mx = f.max(-1); mn = f.min(-1)
            wh = np.clip((mn - 200) / 30, 0, 1) * np.clip((40 - (mx - mn)) / 20, 0, 1)   # 越白越无色越透明
            al = al * (1 - wh)
        if a.dehaze >= 2:   # 阴影里变暗的绿幕（烟雾遮挡处）解混解不掉，残成橄榄色边：绿通道占优的像素直接按优势量削透明度
            gex = key_excess(f)
            al = al * np.clip(1 - (gex - 6) / 30, 0, 1)
            if MODE == "green":
                gr = f[..., 1] / (np.maximum(f[..., 0], f[..., 2]) + 8)   # 暗处的橄榄色：绿只比红/蓝略高，按比例判
                al = al * np.clip(1 - (gr - 1.05) / 0.25, 0, 1)
        safe = np.maximum(al, 1e-3)[..., None]
        col = (f - (1 - al)[..., None] * K[None, None, :]) / safe          # 解混还原本色
        col = np.clip(col, 0, 255)
        if MODE == "magenta":   # 去品红溢：红蓝同时高出绿的部分削回去
            sp = np.clip(np.minimum(col[..., 0], col[..., 2]) - col[..., 1] - 12, 0, None)
            col[..., 0] -= sp; col[..., 2] -= sp
        else:
            col[..., 1] = np.minimum(col[..., 1], (col[..., 0] + col[..., 2]) / 2 + 6)   # 去绿溢（解混后残留的绿雾）
        if a.dehaze:
            lum = col.mean(-1); chroma = col.max(-1) - col.min(-1)
            # 半透明且不鲜艳、不够亮的＝烟雾/脏晕：按鲜艳度压透明度；鲜艳的红光橙火、亮白星点保留
            if a.dehaze >= 2:   # 强档（10-09 用户仍嫌变身段脏）：橄榄/褐灰色半透明烟一律压掉，零星弱光点清掉
                haze = (al < 0.95) & (lum < 200)
                olive = (col[..., 1] >= col[..., 2] * 0.75) if MODE == "green" else np.zeros(col.shape[:2], bool)          # 绿≥红×0.75 = 混了绿幕的褐/橄榄色烟
                k = np.clip((chroma - 55) / 60, 0, 1) * np.where(olive, 0.3, 1.0)
                al = np.where(haze, al * k, al)
                weak = (al > 0) & (al < 0.5)
                n_, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.02).astype(np.uint8), connectivity=8)
                small = np.isin(lab, np.where(st[:, cv2.CC_STAT_AREA] < 40)[0][1:])
                al = np.where(weak & small, 0, al)
            else:
                haze = (al < 0.9) & (lum < 170)
                al = np.where(haze, al * np.clip((chroma - 30) / 50, 0, 1), al)
        if a.kill_brown:
            hsv = cv2.cvtColor(np.clip(col, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
            lum = col.mean(-1)
            brown = (hsv[..., 0] >= 8) & (hsv[..., 0] <= 60) & (lum > 18) & (lum < 120) & (hsv[..., 1] < 170)
            brown = cv2.GaussianBlur(brown.astype(np.float32), (0, 0), 1.5)
            al = al * (1 - brown)
        if a.fill_holes > 0:
            solid = (al > 0.5).astype(np.uint8)
            ff = solid.copy(); msk = np.zeros((hh + 2, hw + 2), np.uint8)
            cv2.floodFill(ff, msk, (0, 0), 2)
            inside = (ff != 2).astype(np.uint8)                      # 外轮廓（含内部洞）
            inside = cv2.erode(inside, np.ones((2 * a.fill_holes + 1,) * 2, np.uint8)) > 0
            kex0 = float(key_excess(np.asarray(K, np.float32)[None, None, :])[0, 0])
            notkey = key_excess(f) < 0.5 * kex0                       # 真缝隙会是纯幕布色，不补
            fill = inside & notkey & (al < 0.98)
            al = np.where(fill, 1.0, al)
            fc = f.copy()   # 补洞取原色也要去幕布溢色，否则运动模糊处会补成粉/绿
            if MODE == "magenta":
                sp = np.clip(np.minimum(fc[..., 0], fc[..., 2]) - fc[..., 1] - 12, 0, None); fc[..., 0] -= sp; fc[..., 2] -= sp
            else:
                fc[..., 1] = np.minimum(fc[..., 1], (fc[..., 0] + fc[..., 2]) / 2 + 6)
            col = np.where(fill[..., None], fc, col)
        if a.edge_fade > 0:
            if "ramp" not in dir():
                xr = np.minimum(np.arange(hw), np.arange(hw)[::-1]) / a.edge_fade
                yr = np.arange(hh) / a.edge_fade
                ramp = np.clip(np.minimum(xr[None, :], yr[:, None]), 0, 1) ** 1.5
            al = al * ramp
        al = np.where(al < a.alpha_floor, 0, al)
        left = (col * al[..., None]).astype(np.uint8)                       # 预乘到黑
        right = np.repeat((al * 255).astype(np.uint8)[..., None], 3, -1)
        _l = left.astype(np.int16); _l[..., 1] = np.minimum(_l[..., 1], np.maximum(_l[..., 0], _l[..., 2])); left = _l.astype(np.uint8)  # 压绿：品红去溢后浅发偏绿
        _a = right[..., :1].astype(np.float32) / 255.0  # 反预乘：游戏 UIVideoAlphaMat 是 SrcAlpha/OneMinusSrcAlpha 直通混合，预乘到黑会让半透明处再乘一次而发暗
        left = np.where(_a > 0.02, left.astype(np.float32) / np.maximum(_a, 1e-3), 0).clip(0, 255).astype(np.uint8)
        last = np.hstack([left, right]); p.stdin.write(last.tobytes()); n += 1
    nh = int(round(a.hold_end * fps))
    if nh and a.hold_mode == "breathe":
        L, R = last[:, :hw], last[:, hw:]
        ys = np.where(R[..., 0] > 40)[0]; foot = float(ys.max()) if len(ys) else hh - 1
        xs = np.where(R[..., 0] > 40)[1]; cx = float(xs.mean()) if len(xs) else hw / 2
        for k in range(nh):
            ph = np.sin(2 * np.pi * k / (a.breathe_period * fps))
            sy = 1 + a.breathe_amp * ph; sx = 1 + a.breathe_amp / 3 * ph
            M2 = np.float32([[sx, 0, cx * (1 - sx)], [0, sy, foot * (1 - sy)]])
            l2 = cv2.warpAffine(L, M2, (hw, hh), flags=cv2.INTER_CUBIC, borderValue=0)
            r2 = cv2.warpAffine(R, M2, (hw, hh), flags=cv2.INTER_CUBIC, borderValue=0)
            p.stdin.write(np.hstack([l2, r2]).tobytes())
    else:
        for _ in range(nh):
            p.stdin.write(last.tobytes())
    p.stdin.close(); p.wait()
    print(f"{os.path.basename(a.dst)} {hw * 2}x{hh} frames_in={n} -> 30fps  {os.path.getsize(a.dst) / 1024:.0f}KB")


if __name__ == "__main__":
    main()
