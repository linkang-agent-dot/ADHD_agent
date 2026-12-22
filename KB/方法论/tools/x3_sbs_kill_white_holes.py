"""俱乐部/展示 SBS 去「白洞」：透明主稿里没抠干净的背景缝（四肢/辫子之间的不透明纯白块）
会被视频模型当成画面内容一路带下来，绿幕/品红幕抠像抠不掉，成片里就是一块白。
本工具逐帧在 SBS 彩色半边找「近纯白 + 低饱和 + 面积够大」的连通块，把它在彩色半和 alpha 半都清零。

用法: python x3_sbs_kill_white_holes.py <in_sbs.mp4> <out_sbs.mp4> [--min-area 250] [--thr 225]
注意: 角色本身有大面积白/银白（铂金发、白纱）时别用，会被误清；先拿 --dry 看命中面积。
"""
import argparse, os, subprocess, sys
import cv2, numpy as np

FFMPEG = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--min-area", type=int, default=250)
    ap.add_argument("--thr", type=int, default=225)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    c = cv2.VideoCapture(a.src)
    W, H, fps = int(c.get(3)), int(c.get(4)), c.get(5); hw = W // 2
    p = None if a.dry else subprocess.Popen(
        [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
         "-c:v", "libx264", "-crf", "28", "-preset", "slower", "-profile:v", "high", "-level", "4.0", "-refs", "1",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.dst], stdin=subprocess.PIPE)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); hits = []
    while True:
        ok, f = c.read()
        if not ok: break
        col, al = f[:, :hw].astype(int), f[:, hw:, 0]
        w = ((col.min(2) > a.thr) & (col.max(2) - col.min(2) < 18) & (al > 128)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(w, 8)
        m = np.zeros_like(w)
        for i in range(1, n):
            if st[i, 4] >= a.min_area: m[lab == i] = 1
        hits.append(int(m.sum()))
        if m.any():
            m = cv2.dilate(m, k) > 0
            f[:, :hw][m] = 0; f[:, hw:][m] = 0
        if p: p.stdin.write(f.tobytes())
    if p: p.stdin.close(); p.wait()
    print(f"{os.path.basename(a.src)} frames={len(hits)} 命中帧={sum(1 for h in hits if h)} 最大面积={max(hits) if hits else 0}px")


if __name__ == "__main__":
    main()
