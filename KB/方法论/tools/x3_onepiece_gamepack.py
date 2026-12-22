# -*- coding: utf-8 -*-
# 用途：把 x3_onepiece_build.py 的 plan + 构建出的 _qte.json 打成 6c QTE 播放器要的「游戏包」（规则=互动QTE_20261106\06_时间轴json字段_v1_定稿.md「文件放哪」）。
#   Video/HeroClubVideo/<json.video>                      无定格/无提示/无字幕/无声 的成片（h264 yuv420p 24fps ≤6000k）
#   Audio/HeroClubQte/<skin>/RoleF{hero}_{skin}_interact_{layer}_qte.json
#   Audio/HeroClubQte/<skin>/<bgm/amb/sfx>.ogg            按 plan 里的 lufs 预归一化，json volume 换算成相对值（≤1）
#   Audio/HeroClubQte/<skin>/voice/<lang>/line_NN.ogg      按 json.lines 顺序取 plan.voice.clips；若 line.t > clip.at，裁掉开头差值（让 t 处正好开口）
# 用法: x3_onepiece_gamepack.py <plan.json> <built_qte.json> <out_dir> <hero_id> [layer=intimate] [lang=cn]
# 注意：游戏里整体响度≠审片成片（审片成片最后 loudnorm 到 -20）；各轨之间的相对比例与审片一致。json/音频进包仍要走 DK 注册（x3-dk-register）。
import sys, os, json, subprocess, tempfile, math

def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

def lufs_norm_ogg(src, dst, lufs, trim=0.0):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    af = (f"atrim=start={trim:.3f},asetpts=PTS-STARTPTS," if trim > 0 else "") + f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000"
    ff("-i", src, "-af", af, "-c:a", "libvorbis", "-q:a", "6", dst)

def main():
    plan_p, qte_p, out, hero = sys.argv[1:5]
    layer = sys.argv[5] if len(sys.argv) > 5 else "intimate"
    lang = sys.argv[6] if len(sys.argv) > 6 else "cn"
    plan = json.load(open(plan_p, encoding="utf-8")); tl = json.load(open(qte_p, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(plan_p)); rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    sid = plan.get("skin_id", "SKIN")
    vdir = os.path.join(out, "Video", "HeroClubVideo"); adir = os.path.join(out, "Audio", "HeroClubQte", sid)
    os.makedirs(vdir, exist_ok=True); os.makedirs(adir, exist_ok=True)

    # 1) 无声成片：与 x3_onepiece_build 第 1 步同法拼接（时间轴一致），不做定格/提示/字幕/声音
    tmp = tempfile.mkdtemp(prefix="gamepack_"); parts = []
    for k, vp in enumerate(plan["video_parts"]):
        d = os.path.join(tmp, f"p{k}.mp4")
        tr = f"trim=start={vp.get('ss', 0)}" + (f":end={vp['to']}" if vp.get("to") is not None else "")
        ff("-i", rp(vp["src"]), "-filter_complex", f"[0:v]{tr},setpts=PTS-STARTPTS,scale=720:1280,fps=24[v]", "-map", "[v]",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", d)
        parts.append(d)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    vout = os.path.join(vdir, tl["video"])
    ff("-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "24",
       "-crf", "18", "-maxrate", "5500k", "-bufsize", "11000k", "-movflags", "+faststart", vout)
    import shutil; shutil.rmtree(tmp, ignore_errors=True)

    # 2) bgm / amb：归一化到 plan lufs，json volume=1.0
    for key in ("bgm", "amb"):
        if plan.get(key) and tl.get(key):
            src = rp(plan[key]["clip"]); name = os.path.splitext(os.path.basename(src))[0] + ".ogg"
            lufs_norm_ogg(src, os.path.join(adir, name), plan[key].get("lufs", -24 if key == "bgm" else -36))
            tl[key]["clip"] = name; tl[key]["volume"] = 1.0
    # 3) sfx：同一文件多次使用取最大 lufs 归一化，其它次数用 volume 衰减
    by = {}
    for s in plan.get("sfx", []):
        by.setdefault(s["clip"], []).append(s.get("lufs", -20))
    done = {}
    for clip, ls in by.items():
        name = os.path.splitext(os.path.basename(clip))[0] + ".ogg"; mx = max(ls)
        lufs_norm_ogg(rp(clip), os.path.join(adir, name), mx); done[os.path.basename(clip)] = (name, mx)
    for e, s in zip(tl.get("sfx", []), plan.get("sfx", [])):
        name, mx = done[os.path.basename(s["clip"])]
        e["clip"] = name; e["volume"] = round(10 ** ((s.get("lufs", -20) - mx) / 20), 3)
    # 4) 台词：按顺序对应 voice.clips
    v = plan.get("voice", {}); clips = v.get("clips", []); report = []
    for line, c in zip(tl.get("lines", []), clips):
        trim = max(0.0, line["t"] - c["at"])
        dst = os.path.join(adir, line["voice"].replace("{lang}", lang).replace("/", os.sep))
        lufs_norm_ogg(rp(c["wav"]), dst, v.get("lufs", -16), trim)
        report.append((line["id"], os.path.basename(c["wav"]), round(trim, 3)))
    jname = f"RoleF{hero}_{sid}_interact_{layer}_qte.json"
    json.dump(tl, open(os.path.join(adir, jname), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("video", vout); print("json", os.path.join(adir, jname)); print("voice trims", report)

if __name__ == "__main__":
    main()
