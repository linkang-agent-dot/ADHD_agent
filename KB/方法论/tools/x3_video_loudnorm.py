"""X3 有声视频响度对齐：把 mp4 的音轨拉到项目基线响度，视频流原样拷贝不重编码。

基线（2026-10-16 实测 client/Assets/Res/Video）：放声播放的海妖地牢 CG/礼物视频 105 支，
响度中位 ≈ -20 LUFS（礼物视频几乎全落在 -20.1~-20.5，明显是统一拉过的），真峰值最高 -0.9 dBTP。
⇒ 默认目标 -20 LUFS / 真峰值 ≤ -1.5 dBTP。

做法：先测响度 → 算固定增益 → 只在峰值处用限幅器兜底（不用 loudnorm 动态模式，
那会把动态压扁，阿迪娜宣传 CG 的 LRA 被从 13.7 压到 6.1）。增益不够准时自动微调一轮。

用法：
  python x3_video_loudnorm.py <in.mp4> <out.mp4> [--target -20] [--tp -1.5]
  python x3_video_loudnorm.py --measure <a.mp4> [b.mp4 ...]     # 只测不改
"""
import argparse
import re
import subprocess
import sys


def measure(path):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", tail).group(1).replace("-inf", "-99"))
    return {"I": get("I"), "LRA": get("LRA"), "TP": get("Peak")}


def render(src, dst, gain_db, tp):
    limit = 10 ** (tp / 20)
    af = (f"aresample=192000,volume={gain_db:.2f}dB,"
          f"alimiter=limit={limit:.4f}:attack=1:release=60:level=false,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy", "-af", af,
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dst], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--target", type=float, default=-20.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    a = ap.parse_args()
    if a.measure:
        for p in a.paths:
            m = measure(p)
            print(f"{p}\tI={m['I']} LUFS\tLRA={m['LRA']}\tTP={m['TP']} dBTP")
        return
    if len(a.paths) != 2:
        sys.exit("需要 <in.mp4> <out.mp4>")
    src, dst = a.paths
    m0 = measure(src)
    gain = a.target - m0["I"]
    for _ in range(3):
        render(src, dst, gain, a.tp - 0.3)  # 限幅留 0.3 dB 余量，AAC 编码后真峰值会略回弹
        m = measure(dst)
        if abs(m["I"] - a.target) <= 0.5 and m["TP"] <= a.tp:
            break
        gain += a.target - m["I"]
    print(f"原 I={m0['I']} LRA={m0['LRA']} TP={m0['TP']}  →  新 I={m['I']} LRA={m['LRA']} TP={m['TP']}  (增益 {gain:+.1f} dB)")


if __name__ == "__main__":
    main()
