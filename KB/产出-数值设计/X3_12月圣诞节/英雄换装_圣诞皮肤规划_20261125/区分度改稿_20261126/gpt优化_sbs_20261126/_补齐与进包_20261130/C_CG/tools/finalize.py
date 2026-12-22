"""raw 候选 → 1080x1920 24fps h264 High yuv420p + AAC，响度 -20 LUFS/-1.5 dBTP（x3_video_loudnorm 固定增益+限幅），输出 payload。
用法: python finalize.py <raw.mp4> <out.mp4> [--trim START END]"""
import subprocess, sys, os, json
LN = r"C:\ADHD_agent\KB\方法论\tools\x3_video_loudnorm.py"
src, dst = sys.argv[1], sys.argv[2]
trim = []
if "--trim" in sys.argv:
    i = sys.argv.index("--trim"); trim = ["-ss", sys.argv[i+1], "-to", sys.argv[i+2]]
tmp = os.path.join(os.path.dirname(os.path.abspath(src)), os.path.basename(dst).replace(".mp4", "_prenorm_1080.mp4"))
subprocess.run(["ffmpeg", "-v", "error", "-y", *trim, "-i", src,
    "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4:5:5:0.0,fps=24,format=yuv420p",
    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "23", "-maxrate", "3300k", "-bufsize", "6600k",
    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", tmp], check=True)
r = subprocess.run([sys.executable, LN, "--measure", tmp], capture_output=True, text=True, encoding="utf-8", errors="replace")
print("before:", r.stdout.strip())
subprocess.run([sys.executable, LN, tmp, dst], check=True)
r2 = subprocess.run([sys.executable, LN, "--measure", dst], capture_output=True, text=True, encoding="utf-8", errors="replace")
print("after:", r2.stdout.strip())
