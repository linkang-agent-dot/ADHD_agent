# -*- coding: utf-8 -*-
r"""MuMu 模拟器：在当前界面的某个列表区域里反复上滑截图，直到画面不再变化（滚到底），用于抄竞品礼包内容。

用法:
  python mumu_scroll_capture.py --out 目录 --name 前缀 [--x 450 --y1 1300 --y2 950] [--top] [--max 30]
  --top    先往下滑若干次回到列表顶部再开始
  只发 swipe / screencap，不发任何 tap ⇒ 不会误点购买按钮。滑动起止点要放在列表区域内（避开底部购买按钮）。
输出: <out>/<name>_00.png, _01.png …；最后打印帧数。
环境: adb 默认 D:\MuMuPlayer\nx_main\adb.exe，设备 127.0.0.1:16384（MuMu 12 首开实例）。
"""
import argparse, os, subprocess, time
from PIL import Image

ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16384"


def adb(*a, out=None):
    return subprocess.run([ADB, "-s", DEV, *a], capture_output=True, stdout=out).stdout


def shot(path, box):
    with open(path, "wb") as f:
        subprocess.run([ADB, "-s", DEV, "exec-out", "screencap", "-p"], stdout=f, check=True)
    # 只比列表区域：倒计时等会跳动的元素在列表外，整屏 md5 永远不相等
    im = Image.open(path).convert("L").crop(box).resize((60, 80))
    return im.tobytes()


def same(a, b, tol=6):
    return a is not None and sum(abs(x - y) for x, y in zip(a, b)) / len(a) < tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--x", type=int, default=450)
    ap.add_argument("--y1", type=int, default=1300, help="上滑起点（列表内靠下）")
    ap.add_argument("--y2", type=int, default=950, help="上滑终点（列表内靠上）")
    ap.add_argument("--top", action="store_true")
    ap.add_argument("--max", type=int, default=30)
    ap.add_argument("--box", default="60,800,840,1400", help="列表区域 x1,y1,x2,y2，用于判断滚到底")
    ap.add_argument("--sheet", action="store_true", help="另存一张把各帧列表区域竖向拼接的长图 <name>_sheet.png")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    subprocess.run([ADB, "connect", DEV], capture_output=True)
    if a.top:
        for _ in range(8):
            adb("shell", "input", "swipe", str(a.x), str(a.y2), str(a.x), str(a.y1 + 200), "300")
        time.sleep(1)
    box = tuple(int(v) for v in a.box.split(","))
    last = None
    n = 0
    for i in range(a.max):
        h = shot(os.path.join(a.out, f"{a.name}_{i:02d}.png"), box)
        if same(last, h):  # 滚不动了：删掉重复帧
            os.remove(os.path.join(a.out, f"{a.name}_{i:02d}.png"))
            break
        last = h; n += 1
        # 慢速滑动（800ms）避免惯性滑过头漏行
        adb("shell", "input", "swipe", str(a.x), str(a.y1), str(a.x), str(a.y2), "800")
        time.sleep(1.2)
    print(f"{n} frames -> {a.out}")
    if a.sheet and n:
        crops = [Image.open(os.path.join(a.out, f"{a.name}_{i:02d}.png")).crop(box) for i in range(n)]
        w = crops[0].width; hs = sum(c.height for c in crops)
        sheet = Image.new("RGB", (w, hs), "white"); y = 0
        for c in crops:
            sheet.paste(c, (0, y)); y += c.height
        sheet.save(os.path.join(a.out, f"{a.name}_sheet.png"))


if __name__ == "__main__":
    main()
