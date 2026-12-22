import json, os, re, shutil, subprocess

W_DIR = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final\_assembly"
END_SRC = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\endcard_4p5s_tavern_legend.mp4"
END_CLEAN_REF = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\endcard_4p25s_tavern_legend_clean.mp4"
END_NORM = os.path.join(W_DIR, "endcard_norm_clean.mp4")
MAIN_COMP = os.path.join(W_DIR, "tavern_r4_main_comp.mp4")
RAW_FULL = os.path.join(W_DIR, "tavern_r4_full_raw.mp4")
OUT_KB = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final\X3_温情救美_F40酒馆壁炉_终版_38s.mp4"
OUT_DESK = r"C:\Users\linkang\Desktop\X3_F40_Tavern_WarmRescue_FINAL.mp4"

subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-ss", "0.22", "-i", END_SRC,
    "-vf", "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,format=yuv420p",
    "-af", "aresample=48000,aformat=channel_layouts=stereo,afade=t=in:st=0:d=0.04",
    "-c:v", "libx264", "-crf", "17", "-preset", "medium",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
    END_NORM,
], check=True)
shutil.copy2(END_NORM, END_CLEAN_REF)

subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", MAIN_COMP, "-i", END_NORM,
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
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-ss", "34.72", "-i", OUT_KB,
    "-vf", "select='lt(n,10)',scale=180:320,tile=5x2", "-frames:v", "1",
    os.path.join(W_DIR, "qc_endcard_seam_clean.jpg"),
], check=True)
print(f"CLEAN_DONE dur={dur}s LUFS={m1['input_i']} -> {m2['input_i']} (TP={m2['input_tp']} dBTP)")
