import json, os, re, shutil, subprocess

V7_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final"
V7_ASM = os.path.join(V7_ROOT, "_assembly")
MAIN_COMP = os.path.join(V7_ASM, "main_comp_v7_3d.mp4")
END_CLEAN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\endcard_4p25s_tavern_legend_clean.mp4"
RAW_FULL = os.path.join(V7_ASM, "full_raw_v7_3d_clean.mp4")
OUT_KB = os.path.join(V7_ROOT, "X3_上船检疫_海妖伪装_v7_成片_38s.mp4")
OUT_DESK = r"C:\Users\linkang\Desktop\X3_Siren_Quarantine_v7_FINAL.mp4"

main_dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", MAIN_COMP],
    text=True,
).strip())

subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", MAIN_COMP, "-i", END_CLEAN,
    "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
    "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
    RAW_FULL,
], check=True)


def lufs(p):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", p, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))


m1 = lufs(RAW_FULL)
ln = (
    f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:"
    f"measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}:offset={m1['target_offset']}:linear=true"
)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", RAW_FULL,
    "-c:v", "copy", "-af", ln,
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
    "-movflags", "+faststart", OUT_KB,
], check=True)
m2 = lufs(OUT_KB)
shutil.copy2(OUT_KB, OUT_DESK)

dur = subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", OUT_KB],
    text=True,
).strip()
ss = max(0.0, main_dur - 0.14)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-i", OUT_KB,
    "-vf", "select='lt(n,10)',scale=180:320,tile=5x2", "-frames:v", "1",
    os.path.join(V7_ASM, "qc_v7_endcard_seam_clean.jpg"),
], check=True)
print(f"V7_CLEAN_DONE dur={dur}s main={main_dur:.2f}s LUFS={m1['input_i']} -> {m2['input_i']} (TP={m2['input_tp']} dBTP)")
