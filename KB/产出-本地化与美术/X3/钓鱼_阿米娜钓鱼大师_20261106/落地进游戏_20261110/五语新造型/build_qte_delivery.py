# -*- coding: utf-8 -*-
"""阿米娜第2层（whisper）QTE 五语片交付构建：段清单 → 全接缝机检 → 转交付规格 → 时间轴 JSON。

用法：
  python build_qte_delivery.py check      # 只跑全部接缝 seam 机检（x3_qte_seam_check.py），出 接缝机检.json
  python build_qte_delivery.py build      # 转规格到 交付\（5:8 裁切→1000×1600/30fps；talk 段带本语种 AAC，其余无音轨）
  python build_qte_delivery.py timeline   # 按 3c 接口 v0.1（新版：wait 无 onTimeout）出 RoleF1020_102004_interact_whisper_qte.json

段顺序（每语种）：L01(talk) → s_jie(bridge) → L02(talk) → s_fuyao(bridge) → s_settle(bridge) → L03(talk) → s_wait_in(bridge) → w01(wait 循环) → end
bridge/wait 段画面每语种不同（起点是该语种说话片的实际尾帧），所以 bridge 也按语种出文件（命名带 _{lang}）。
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.abspath(os.path.join(HERE, "..", ".."))                      # 钓鱼_阿米娜钓鱼大师_20261106
NQ = os.path.join(K, "皮肤互动_QTE_20261106", "主界面同款_尾帧衔接修订_20261110")
V_AUDIO = os.path.join(K, "皮肤互动_QTE_20261106", "五语种制作_20261109", "音频")
SEAM = r"C:\ADHD_agent\KB\方法论\tools\x3_qte_seam_check.py"
OUT = os.path.join(HERE, "交付")
LANGS = ["zh", "en", "ru", "de", "fr"]
SETTLE_PICK = {"zh": "_C", "en": "_B", "de": "_C", "ru": "", "fr": ""}
WAIT = os.path.join(NQ, "视频", "QTE1_主界面同款_SS等待.mp4")


def chain(lang):
    p = lambda *a: os.path.join(HERE, *a)
    wait_in = (os.path.join(NQ, "视频", "说话收口_到QTE实际首帧_SE接段.mp4") if lang == "zh"
               else p("接段", f"{lang}_L03后_SE_收口到等待.mp4"))
    return [
        ("s01", "talk", p("裁剪", f"{lang}_L01.mp4"), 1),
        ("s02", "bridge", p("接段_R3", f"{lang}_L01后_SE_接竿.mp4"), None),
        ("s03", "talk", p("裁剪", f"{lang}_L02.mp4"), 2),
        ("s04", "bridge", p("接段_R4_引手扶腰F", f"{lang}_引手扶腰R4_F.mp4"), None),
        ("s05", "bridge", p("接段_R4_引手扶腰F", f"{lang}_引手扶腰R4后_SE_收到S03{SETTLE_PICK[lang]}.mp4"), None),
        ("s06", "talk", p("裁剪", f"{lang}_L03.mp4"), 3),
        ("s07", "bridge", wait_in, None),
        ("w01", "wait", WAIT, None),
    ]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return (r.stdout + r.stderr).strip().splitlines()


def check():
    res, bad = {}, 0
    for lang in LANGS:
        c = chain(lang)
        for (a, _, fa, _), (b, _, fb, _) in zip(c, c[1:]):
            for f in (fa, fb):
                if not os.path.exists(f):
                    raise SystemExit(f"缺文件: {f}")
            line = run([sys.executable, SEAM, "seam", fa, fb])[-1]
            res[f"{lang}:{a}->{b}"] = line
            bad += ("PASS" not in line)
            print(f"{lang} {a}->{b}: {line}")
        line = run([sys.executable, SEAM, "loop", WAIT])[-1]
        res[f"{lang}:w01 loop"] = line
    json.dump(res, open(os.path.join(HERE, "接缝机检.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("非 PASS 接缝数:", bad)


def build():
    os.makedirs(OUT, exist_ok=True)
    vf = "crop=iw:iw*8/5:0:(ih-iw*8/5)/2,scale=1000:1600:flags=lanczos,fps=30"
    meta = {}
    for lang in LANGS:
        for seg, typ, src, _ in chain(lang):
            name = f"RoleF1020_102004_qte_{seg}_{lang}.mp4"
            dst = os.path.join(OUT, name)
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-c:v", "libx264", "-profile:v", "high",
                   "-pix_fmt", "yuv420p", "-crf", "20"]
            cmd += (["-c:a", "aac", "-b:a", "128k", "-ar", "44100"] if typ == "talk" else ["-an"])
            subprocess.run(cmd + [dst], check=True)
            d = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst])[-1])
            meta[f"{lang}:{seg}"] = {"file": name, "type": typ, "duration": round(d, 3)}
            print(name, round(d, 3))
    json.dump(meta, open(os.path.join(OUT, "交付清单.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def timeline():
    meta = json.load(open(os.path.join(OUT, "交付清单.json"), encoding="utf-8"))
    cuts = {l: {c["line"]: c for c in json.load(open(os.path.join(V_AUDIO, l, "三句切分.json"), encoding="utf-8"))} for l in LANGS}
    segs = {}
    order = [s for s, *_ in chain("zh")]
    for i, (seg, typ, _, line) in enumerate(chain("zh")):
        nxt = order[i + 1] if i + 1 < len(order) else None
        if typ == "talk":
            # 每语种起止不同：subs 里按语种给 t/d（播放器按当前语种取对应项）
            subs = {l: [{"t": cuts[l][line].get("lead", 0.2), "d": cuts[l][line]["voice_duration"],
                         "key": f"TXT_HCQ_102004_S0{line}", "who": "her"}] for l in LANGS}
            segs[seg] = {"type": "talk", "video": f"RoleF1020_102004_qte_{seg}_{{lang}}.mp4", "subs": subs, "next": nxt}
        elif typ == "bridge":
            segs[seg] = {"type": "bridge", "video": f"RoleF1020_102004_qte_{seg}_{{lang}}.mp4", "next": nxt}
        elif typ == "wait":
            segs[seg] = {"type": "wait", "video": f"RoleF1020_102004_qte_{seg}_{{lang}}.mp4",
                         "qte": {"kind": "hold", "anchor": [0.62, 0.62], "hit": 176, "ring": 96, "holdSec": 1.0, "showDelay": 0.3},
                         "onSuccess": "e01"}
    segs["e01"] = {"type": "end", "holdLastFrame": 1.0}
    tl = {"version": 1, "id": "amina_102004_whisper", "canvas": [1000, 1600], "voiceLangs": LANGS, "fallbackLang": "en",
          "entry": "s01", "segments": segs,
          "_note": "开场至第一QTE；QTE 成功后的剧情未制作，先接 end（3c 接口：wait 无 onTimeout，不操作一直循环）。bridge/wait 画面按语种出片故也带 {lang}。anchor 坐标待按 w01 实际手背位置复核。"}
    path = os.path.join(OUT, "RoleF1020_102004_interact_whisper_qte.json")
    json.dump(tl, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path)


def review():
    """每语种按链路拼一条完整审片（720×1280/24fps，带声；等待循环播 1 遍），供 leader/用户审。
    每段先标准化（统一分辨率/帧率/48k 立体声，非 talk 段补静音）再 concat，避免 AAC 分段时间戳累积偏移。"""
    rd = os.path.join(HERE, "审片")
    tmp = os.path.join(rd, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    for lang in LANGS:
        parts = []
        for i, (seg, typ, src, _) in enumerate(chain(lang)):
            dst = os.path.join(tmp, f"{lang}_{i:02d}_{seg}.mp4")
            base = ["ffmpeg", "-v", "error", "-y", "-i", src]
            vf = ["-vf", "scale=720:1280:flags=lanczos,fps=24,setpts=PTS-STARTPTS"]
            enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
            if typ == "talk":
                cmd = base + vf + ["-af", "aresample=48000,asetpts=PTS-STARTPTS"] + enc + ["-shortest", dst]
            else:
                cmd = base + ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"] + vf + ["-map", "0:v", "-map", "1:a"] + enc + ["-shortest", dst]
            subprocess.run(cmd, check=True)
            parts.append(dst)
        lst = os.path.join(tmp, f"{lang}_list.txt")
        open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
        out = os.path.join(rd, f"阿米娜第2层_{lang}_开场至QTE1_审片.mp4")
        # 不用 -c copy：段界 DTS 可能重复（ru 实测 252>=252），整条重编码保证时间戳单调
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-r", "24",
                        "-c:a", "aac", "-ar", "48000", "-ac", "2", out], check=True)
        d = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out])[-1]
        print(out, d)


if __name__ == "__main__":
    {"check": check, "build": build, "timeline": timeline, "review": review}[sys.argv[1]]()
