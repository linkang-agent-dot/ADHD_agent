"""第 5 步自查：Edge 无头打开预览页，按指定时刻定帧截「拉到最近」画面，同时出静态原画与原视频同刻帧做对照。

用法: python shot_preview.py <workdir> <预览html文件名> <变体> [--res 1x|2x|full] <秒> [<秒> ...]
例:   python shot_preview.py AIDocs/city-skin-video-shader/AbyssGothic preview_C1.html C1 0.5 1.5 2.5
输出: <workdir>/frames/shot/<变体>_<res>_t<秒>_{near,static,video}.png（694x925 = 1080 宽屏上缩放档 30 的尺寸）
注意（实测）：
- Edge 主进程会先于截图文件写完就退出 → 必须等文件出现且大小稳定（wait_file）。
- 每次截图用独立 user-data-dir，否则上一个实例占着目录，第二张静默不出。
- 内置浏览器面板打不开 file:// 本地页，自查只能走 Edge 无头；给用户看用 Start-Process msedge。
"""
import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

from _common import wait_file, load_job

NEAR_W, NEAR_H = 694, 925


def edge_exe():
    for c in (os.environ.get("EDGE_EXE"), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe", shutil.which("msedge")):
        if c and Path(c).exists():
            return c
    raise SystemExit("找不到 msedge.exe（可用环境变量 EDGE_EXE 指定）")


def shot(url, out):
    out = Path(out)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="csvs-edge-", ignore_cleanup_errors=True) as ud:  # Edge 关得慢时清理会撞锁，忽略
        subprocess.run([edge_exe(), "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                        "--hide-scrollbars", "--window-size=760,1000", "--virtual-time-budget=4000",
                        f"--user-data-dir={ud}", f"--screenshot={out}", url], capture_output=True, timeout=180)
        if not wait_file(out, 120):
            raise SystemExit(f"截图没写出来: {out}")
    Image.open(out).crop((0, 0, NEAR_W, NEAR_H)).save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("html")
    ap.add_argument("variant")
    ap.add_argument("times", nargs="+", type=float)
    ap.add_argument("--res", default="1x")
    a = ap.parse_args()
    wd, _ = load_job(a.workdir)
    page = (wd / a.html).as_uri()
    od = wd / "frames" / "shot"
    od.mkdir(parents=True, exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    for t in a.times:
        base = f"{page}?v={a.variant}&r={a.res}&t={t}&pause=1&shot=1"
        shot(base + "&anim=1", od / f"{a.variant}_{a.res}_t{t:.2f}_near.png")
        shot(base + "&anim=0", od / f"{a.variant}_{a.res}_t{t:.2f}_static.png")
        n = int(round(t * 24))
        raw = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", str(wd / "video" / f"{a.variant}.mp4"),
                              "-vf", f"select=eq(n\\,{n}),scale={NEAR_W}:{NEAR_H}:flags=area", "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == NEAR_W * NEAR_H * 3:
            Image.fromarray(np.frombuffer(raw, np.uint8).reshape(NEAR_H, NEAR_W, 3)).save(
                od / f"{a.variant}_t{t:.2f}_video.png")
        print("ok", a.variant, t, flush=True)
    print("下一步：Read frames/shot/ 下的 near 图逐张自查（与 static 对比看暗部有无黑点/黑环，与 video 对比看光点是否保住）")


if __name__ == "__main__":
    main()
