# -*- coding: utf-8 -*-
"""互动视频「一条成片」审片总装：画面拼接(可在 QTE 停点换接重出的后半段) + QTE 提示示意 + p11 字幕/玩家回应 + 人声/BGM/底噪/音效混音 + 响度对齐。

用法：python x3_onepiece_build.py <plan.json> <out.mp4>
plan.json（时间一律是「画面拼接后、插入 QTE 往返循环之前」的时间轴秒；带 loop 的 QTE 会把后面的字幕/人声/音效自动顺延）：
{
  "video_parts": [{"src": "a.mp4", "ss": 0, "to": 20.5}, {"src": "tail.mp4", "ss": 0.04, "to": null}],
  "qte":   [{"t0": 4.7, "t1": 6.0, "kind": "hold|swipe|tap", "text": "长按 · 解开新月扣", "p0": [300, 520], "p1": [380, 640], "loop": 1}],
           ← freeze=秒：停点定格这么久再继续（现行默认做法，用户 11-11 定）；dir=手势方向说明（只进 json 给播放器/人看）
           ← loop=N：（旧做法，仅留作对比）停点窗口正放后再「倒放+正放」N 次（往返循环，无跳点、零生成成本；游戏里就是这样等玩家操作），审片里等待变长 2N×窗口
  "speaker": "艾琳娜",
  "subs":  [{"t0": 1.0, "t1": 5.4, "text": "你来了……今晚的月光，我只留给你。"}, {"t0": 6.2, "t1": 8.0, "text": "……我来了。", "player": true}],
  "voice": {"mode": "original", "windows": [[0.9, 5.4], ...], "lufs": -16}              ← 用成片自带人声（只留说话窗口，窗口外静音）
        或 {"mode": "clips", "clips": [{"wav": "t01.wav", "at": 1.0, "fit": 4.3}], "lufs": -16}   ← 换配音；fit=把该句变速贴到这么长(秒，可省)
  "bgm":  {"clip": "bgm.wav", "lufs": -24, "duck": 0.71},     ← 说话时乘 duck（0.71≈-3dB），0.3s 淡变
  "amb":  {"clip": "room.wav", "lufs": -36},
  "sfx":  [{"clip": "click.wav", "at": 6.1, "lufs": -20}],   ← 可加 "duck_bgm": 0.3：该音效响时 BGM/环境声乘 0.3（0.4s 淡变）
  "out_lufs": -20
}
环境变量 ONEPIECE_NO_UI=1：定格、声音照旧，但不叠 QTE 提示和字幕（给新 UI 叠层用，见 x3_qte_ui_overlay.py）。
输出：<out.mp4> + <out.mp4>.json（各段时间、响度原值→新值）。QTE 提示只是审片示意（复用 x3_qte_review_hint.py），不是游戏资源。

为什么（2026-11-11）：路线从「十几段拼接」改成「一条成片」后，旧的按段总装脚本（x3_qte_audio_mix.py / build_r6_v3.py）不再适用；
三个角色（星璃/艾琳娜/阿米娜）都要同一套「一条画面 + 时间点挂字幕/QTE/声音」的审片总装，统一成这个脚本。
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
FONT_B, FONT_R = r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def load(p, tempo=None):
    af = [] if not tempo else [f"atempo={tempo:.4f}"]
    cmd = ["ffmpeg", "-v", "error", "-i", p, "-vn"] + (["-af", ",".join(af)] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def lufs_of(x):
    """简化响度：对有声部分(>-50dB 的 0.4s 块)取 RMS，换算成近似 LUFS（K 加权省略，足够用于素材间配平；成片终值用 ffmpeg ebur128 实测）。"""
    m = x.mean(axis=1)
    n = int(SR * 0.4)
    if len(m) < n:
        blocks = [m]
    else:
        blocks = [m[i:i + n] for i in range(0, len(m) - n + 1, n // 2)]
    p = np.array([(b ** 2).mean() for b in blocks])
    p = p[p > 10 ** (-50 / 10)]
    if not len(p):
        return -70.0
    return 10 * np.log10(p.mean()) - 0.691


def to_lufs(x, target):
    cur = lufs_of(x)
    return x if cur <= -69 else x * 10 ** ((target - cur) / 20)


def place(mix, x, at):
    i = int(round(at * SR))
    if i >= len(mix):
        return
    x = x[:len(mix) - i]
    mix[i:i + len(x)] += x


def env_spans(total_n, spans, lo, fade=0.3):
    """spans 内取 lo，外取 1，边界 fade 秒线性淡变。"""
    e = np.ones(total_n, np.float32)
    f = int(fade * SR)
    for a, b in spans:
        i0, i1 = max(0, int(a * SR) - f), min(total_n, int(b * SR) + f)
        seg = np.full(i1 - i0, lo, np.float32)
        k = min(f, len(seg) // 2)
        if k > 0:
            seg[:k] = np.linspace(1, lo, k)
            seg[-k:] = np.linspace(lo, 1, k)
        e[i0:i1] = np.minimum(e[i0:i1], seg)
    return e


def sub_png(text, out, speaker=None):
    """p11 样式：角色句=金色小名字+细线+白字；玩家句=浅蓝灰字、无名字。"""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 720, 1280
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT_R, 30)
    tw = d.textlength(text, font=ft)
    ty = int(H * 0.655)
    col = (255, 255, 255, 255) if speaker else (214, 226, 240, 255)
    if speaker:
        fn = ImageFont.truetype(FONT_B, 24)
        nx = max(40, int(W / 2 - max(tw, 260) / 2) - 20)
        d.text((nx, ty - 46), speaker, font=fn, fill=(232, 199, 122, 255))
        d.line([(nx, ty - 12), (nx + 240, ty - 12)], fill=(232, 199, 122, 170), width=2)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(((W - tw) / 2 + 1, ty + 2), text, font=ft, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    im = Image.alpha_composite(sh, im)
    ImageDraw.Draw(im).text(((W - tw) / 2, ty), text, font=ft, fill=col)
    im.save(out)


def measure(p):
    log = subprocess.run(["ffmpeg", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode("utf-8", "replace")
    tail = log[log.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return (float(i.group(1)) if i else None), (float(tp.group(1)) if tp else None)


def main():
    plan_path, out = sys.argv[1], sys.argv[2]
    plan = json.load(open(plan_path, encoding="utf-8"))
    base_dir = os.path.dirname(os.path.abspath(plan_path))
    rp = lambda p: p if os.path.isabs(p) else os.path.join(base_dir, p)
    tmp = tempfile.mkdtemp(prefix="onepiece_")

    # 1) 画面：各部分裁出来统一规格后拼接
    parts, bounds, t = [], [], 0.0
    for k, vp in enumerate(plan["video_parts"]):
        dst = os.path.join(tmp, f"part{k}.mp4")
        tr = f"trim=start={vp.get('ss', 0)}" + (f":end={vp['to']}" if vp.get("to") is not None else "")
        ff("-i", rp(vp["src"]), "-filter_complex", f"[0:v]{tr},setpts=PTS-STARTPTS,scale=720:1280,fps=24[v]", "-map", "[v]",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", dst)
        d = dur(dst)
        bounds.append((round(t, 3), round(t + d, 3)))
        parts.append(dst)
        t += d
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(tmp, "base.mp4")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", base)
    total = dur(base)

    # 2) QTE 提示：把停点窗口切出来叠提示再拼回去（提示工具只吃整段 mp4）
    qtes = sorted(plan.get("qte", []), key=lambda q: q["t0"])
    if qtes:
        cuts, segs = [0.0], []
        for q in qtes:
            cuts += [q["t0"], q["t1"]]
        cuts.append(total)
        for k in range(len(cuts) - 1):
            a, b = cuts[k], cuts[k + 1]
            if b - a < 0.02:
                continue
            seg = os.path.join(tmp, f"q{k}.mp4")
            ff("-i", base, "-filter_complex", f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v]", "-map", "[v]",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", seg)
            if k % 2 == 1:
                q = qtes[k // 2]
                if q.get("freeze"):      # 定格：停在窗口最后一帧 freeze 秒（用户 11-11：「QTE可以定格」），提示叠在定格上
                    looped = os.path.join(tmp, f"q{k}_freeze.mp4")
                    ff("-i", seg, "-vf", f"tpad=stop_mode=clone:stop_duration={float(q['freeze'])}",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", looped)
                    q["_extra"] = dur(looped) - dur(seg)
                    seg = looped
                elif q.get("loop"):
                    rev = os.path.join(tmp, f"q{k}_rev.mp4")
                    ff("-i", seg, "-vf", "reverse", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", rev)
                    ll = os.path.join(tmp, f"q{k}_loop.txt")
                    open(ll, "w", encoding="utf-8").write(f"file '{seg}'\n" + f"file '{rev}'\nfile '{seg}'\n" * int(q["loop"]))
                    looped = os.path.join(tmp, f"q{k}_loop.mp4")
                    ff("-f", "concat", "-safe", "0", "-i", ll, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", looped)
                    q["_extra"] = dur(looped) - dur(seg)
                    seg = looped
                if os.environ.get("ONEPIECE_NO_UI"):      # 11-12：只出干净底片（定格照做、不叠旧提示），新 UI 另外叠（x3_qte_ui_overlay.py）
                    segs.append(seg); continue
                hinted = os.path.join(tmp, f"q{k}_hint.mp4")
                cmd = [sys.executable, os.path.join(HERE, "x3_qte_review_hint.py"), seg, hinted, "--kind", q["kind"], "--text", q["text"],
                       "--p0", "%d,%d" % tuple(q["p0"])]
                if q.get("p1"):
                    cmd += ["--p1", "%d,%d" % tuple(q["p1"])]
                subprocess.run(cmd, check=True)
                seg = hinted
            segs.append(seg)
        open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in segs))
        base2 = os.path.join(tmp, "base_qte.mp4")
        ff("-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-r", "24", base2)
        base = base2
        total = dur(base)
    extras = [(q["t1"], q.get("_extra", 0.0)) for q in qtes if q.get("_extra")]
    shift = lambda x: x + sum(e for t1, e in extras if x >= t1 - 1e-6)
    src_total = total - sum(e for _, e in extras)

    # 3) 字幕
    subs = plan.get("subs", [])
    if subs and not os.environ.get("ONEPIECE_NO_UI"):
        inputs, fc, last = ["-i", base], [], "[0:v]"
        for k, s in enumerate(subs):
            p = os.path.join(tmp, f"sub{k}.png")
            sub_png(s["text"], p, None if s.get("player") else plan.get("speaker"))
            inputs += ["-loop", "1", "-t", f"{total:.2f}", "-i", p]
            fc.append(f"{last}[{k + 1}:v]overlay=0:0:enable='between(t,{shift(s['t0']):.3f},{shift(s['t1']):.3f})'[v{k}]")
            last = f"[v{k}]"
        subbed = os.path.join(tmp, "subbed.mp4")
        ff(*inputs, "-filter_complex", ";".join(fc), "-map", last, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-t", f"{total:.3f}", subbed)
        base = subbed

    # 4) 声音
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)
    v = plan.get("voice", {})
    spans = []
    if v.get("mode") == "original":
        orig = np.zeros((int(src_total * SR), 2), np.float32)
        for (a, b), vp in zip(bounds, plan["video_parts"]):
            x = load(rp(vp["src"]))
            x = x[int(vp.get("ss", 0) * SR):]
            place(orig, x[:int((b - a) * SR)], a)
        gate = 1 - env_spans(len(orig), [tuple(w) for w in v["windows"]], 0.0, fade=0.12)
        orig = orig * gate[:, None]
        for t1, e in sorted(extras, reverse=True):      # 在每个往返循环处插入等长静音，后面的人声顺延
            i = int(t1 * SR)
            orig = np.concatenate([orig[:i], np.zeros((int(e * SR), 2), np.float32), orig[i:]])
        voice = np.zeros((n, 2), np.float32)
        m_ = min(n, len(orig)); voice[:m_] = orig[:m_]
        spans = [(shift(a), shift(b)) for a, b in v["windows"]]
        mix += to_lufs(voice, v.get("lufs", -16))
    elif v.get("mode") == "clips":
        voice = np.zeros((n, 2), np.float32)
        for c in v["clips"]:
            d0 = dur(rp(c["wav"]))
            tempo = None
            if c.get("fit"):
                tempo = min(1.35, max(0.75, d0 / c["fit"]))
            x = load(rp(c["wav"]), tempo)
            place(voice, x, shift(c["at"]))
            spans.append((shift(c["at"]), shift(c["at"]) + len(x) / SR))
        mix += to_lufs(voice, v.get("lufs", -16))
    # sfx.duck_bgm=系数：该音效响的时候 BGM/环境声再乘这个系数（11-13 星璃长吻音：用户手机外放听不到吻声）
    sfx_duck = np.ones(n, np.float32)
    for s in plan.get("sfx", []):
        if s.get("duck_bgm"):
            sd = s.get("dur") or dur(rp(s["clip"]))
            sfx_duck *= env_spans(n, [(shift(s["at"]), shift(s["at"]) + sd)], s["duck_bgm"], fade=0.4)
    if plan.get("bgm"):
        b = plan["bgm"]
        x = to_lufs(load(rp(b["clip"])), b.get("lufs", -24))
        x = np.tile(x, (n // len(x) + 1, 1))[:n]
        e = env_spans(n, spans, b.get("duck", 0.71)) * sfx_duck
        fi, fo = int(0.8 * SR), int(1.2 * SR)
        e[:fi] *= np.linspace(0, 1, fi)
        e[-fo:] *= np.linspace(1, 0, fo)
        mix += x * e[:, None]
    if plan.get("amb"):
        a = plan["amb"]
        x = to_lufs(load(rp(a["clip"])), a.get("lufs", -36))
        x = np.tile(x, (n // len(x) + 1, 1))[:n]
        mix += x * (env_spans(n, spans, a.get("duck", 1.0)) * sfx_duck)[:, None]      # amb.duck：说话时环境声也轻压（用户 11-11：环境声要听得出，但别盖人声）
    for s in plan.get("sfx", []):
        x = load(rp(s["clip"]))
        pk = np.abs(x).max()
        x = to_lufs(x, s.get("lufs", -20)) if lufs_of(x) > -69 else x / max(pk, 1e-6) * 0.3
        place(mix, x, shift(s["at"]))
    premix = os.path.join(tmp, "premix.wav")
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", premix], stdin=subprocess.PIPE)
    mix *= 0.5      # 留 6dB 余量防削波，终值由后面的 loudnorm 定
    proc.communicate(np.clip(mix, -1, 1).astype(np.float32).tobytes())
    before = measure(premix)
    tgt = plan.get("out_lufs", -20)
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", premix, "-af", f"loudnorm=I={tgt}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True).stderr.decode("utf-8", "replace")
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    ln2 = (f"loudnorm=I={tgt}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ff("-i", base, "-i", premix, "-filter_complex", f"[1:a]{ln2},alimiter=limit=0.7:attack=2:release=40:level=disabled,aresample=48000[a]", "-map", "0:v", "-map", "[a]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", out)
    after = measure(out)
    # 11-12：每次构建在 %TEMP% 留 ~100MB 中间件，攒了 41 个把 C 盘写满；成片写完即删（保留用 env ONEPIECE_KEEP_TMP=1）。
    if not os.environ.get("ONEPIECE_KEEP_TMP"):
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    meta = {"total": round(total, 3), "part_bounds": bounds, "voice_spans": [[round(a, 2), round(b, 2)] for a, b in spans],
            "qte": [dict(q, out_t0=round(shift(q["t0"]) if not q.get("_extra") else q["t0"] + sum(e for t1, e in extras if t1 < q["t1"]), 2)) for q in qtes], "subs": subs, "loudness_before_LUFS_TP": before, "loudness_after_LUFS_TP": after}
    json.dump(meta, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 播放器时间轴草稿（字段照 互动QTE_20261106\06_时间轴json字段_v1_定稿.md）：时间=成片时间（不含定格），坐标归一化，swipe 带 dir(角度)/dist。
    # text/hint 的 key 与资源文件名是占位，落资源时由出片方改成真实文件名、文案进 Text 表；"_zh" 只给人看。
    import math
    sid = plan.get("skin_id", "SKIN")
    tl = {"version": 1, "video": plan.get("video_name", f"{sid}_interact_intimate_qte.mp4"), "duration": round(src_total, 3),
          "lines": [], "replies": [], "sfx": [], "qte": [], "preview": {"stopAtQte": 1}}
    if plan.get("bgm"):
        tl["bgm"] = {"clip": os.path.basename(plan["bgm"]["clip"]), "volume": 0.6, "duckTo": plan["bgm"].get("duck", 0.71), "duckFade": 0.3, "fadeOut": 1.0}
    if plan.get("amb"):
        tl["amb"] = {"clip": os.path.basename(plan["amb"]["clip"]), "volume": 0.3}
    li = ri = 0
    for s_ in subs:
        d_ = round(s_["t1"] - s_["t0"], 2)
        if s_.get("player"):
            ri += 1
            tl["replies"].append({"t": s_["t0"], "text": f"TXT_HeroClubQte_{sid}_R{ri}", "dur": d_, "_zh": s_["text"]})
        else:
            li += 1
            tl["lines"].append({"id": li, "t": s_["t0"], "voice": "voice/{lang}/line_%02d.ogg" % li, "text": f"TXT_HeroClubQte_{sid}_L{li}", "dur": d_, "_zh": s_["text"]})
    for s_ in plan.get("sfx", []):
        tl["sfx"].append({"t": s_["at"], "clip": os.path.basename(s_["clip"]), "volume": 1.0, "_画面": s_.get("_画面", "")})
    for i_, q in enumerate(qtes, 1):
        e = {"id": i_, "kind": q["kind"], "stop": q["t1"], "pos": [round(q["p0"][0] / 720, 3), round(q["p0"][1] / 1280, 3)], "_zh": q["text"]}
        if q["kind"] == "swipe":
            dx, dy = q["p1"][0] - q["p0"][0], q["p1"][1] - q["p0"][1]
            e["dir"] = str(int(round(math.degrees(math.atan2(-dy, dx)) % 360)))      # 0=右 90=上 逆时针；画面 y 向下所以取 -dy
            e["dist"] = round(math.hypot(dx, dy) / 1280, 3)
        if q["kind"] == "hold":
            e["holdSec"] = 1.0
        tl["qte"].append(e)
    json.dump(tl, open(out[:-4] + "_qte.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
