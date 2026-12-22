"""QTE 互动审片混音：把段视频按顺序拼起来，叠 BGM（说话段自动压低）、QTE 成功 sfx、环境底噪，响度统一。

用法：python x3_qte_audio_mix.py <plan.json> <out.mp4>
plan.json = {
  "segments": [ {"video": "t01.mp4", "kind": "talk"}, {"video": "w01.mp4", "kind": "wait", "repeat": 2},
                {"video": "a01.mp4", "kind": "action", "sfx": [{"clip": "q1.mp3", "delay": 0.0, "gain_db": 0}]} , ...],
  "bgm": {"clip": "bgm.wav", "lufs": -20, "duck_db": -12, "fade": 0.3, "fadeout": 1.0},
  "ambience": {"clip": "room_loop.mp3", "lufs": -34},   (可选)
  "sfx_lufs": -18,  "voice_lufs": -16
}
- 段视频统一转 720x1280/24fps/yuv420p 后 concat；talk 段保留自带人声（归一到 voice_lufs），其他段视频原声丢弃。
- sfx 挂在所属段起点 + delay；每条先归一到 sfx_lufs 再加 gain_db。
- BGM 归一到 bgm.lufs 后循环铺满全片；talk 段时间内压低 duck_db，边界 fade 秒淡变；结尾 fadeout 淡出。
- 输出 H.264 + AAC 192k；同时打印每段起止时间，便于对照验收。

为什么（2026-11-10）：用户要求「整段互动都应该有BGM，其次是一些触碰动作后的环境声」，需要在中文审片里一起听；
BGM 不能烧进段视频（段间会断），所以审片混音和播放器逻辑一致：独立 BGM＋按段压低＋sfx 打点。
"""
import json
import os
import subprocess
import sys
import tempfile


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


def norm(src, lufs, dst):
    ff("-i", src, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", dst)


def main():
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    tmp = tempfile.mkdtemp(prefix="qtemix_")
    vlist, t, talks, sfx_events, voice_parts = [], 0.0, [], [], []
    for i, s in enumerate(plan["segments"]):
        for r in range(int(s.get("repeat", 1))):
            v = os.path.join(tmp, f"v{i}_{r}.mp4")
            ff("-i", s["video"], "-vf", "scale=720:1280,fps=24,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "18", v)
            d = dur(v)
            vlist.append(v)
            if s["kind"] == "talk" and r == 0:
                a = os.path.join(tmp, f"voice{i}.wav")
                norm(s["video"], plan.get("voice_lufs", -16), a)
                voice_parts.append((t, a))
                talks.append((t, t + d))
            if r == 0:
                for e in s.get("sfx", []):
                    sfx_events.append((t + e.get("delay", 0.0), e["clip"], e.get("gain_db", 0)))
            print(f"{os.path.basename(s['video'])}#{r}  {t:6.2f} → {t + d:6.2f}  ({s['kind']})")
            t += d
    total = t
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{p}'\n" for p in vlist)
    video = os.path.join(tmp, "video.mp4")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)

    inputs, filters, mix = [], [], []
    b = plan["bgm"]
    bgm = os.path.join(tmp, "bgm.wav")
    norm(b["clip"], b.get("lufs", -20), bgm)
    inputs += ["-stream_loop", "-1", "-i", bgm]
    duck = 10 ** (b.get("duck_db", -12) / 20)
    fade = b.get("fade", 0.3)
    expr = "1"
    for (s0, s1) in talks:
        expr = (f"if(between(t,{s0 - fade},{s1 + fade}),"
                f"{duck}+(1-{duck})*max(0,max(({s0}-t)/{fade},(t-{s1})/{fade})),{expr})")
    filters.append(f"[0:a]atrim=0:{total},volume='{expr}':eval=frame,afade=t=out:st={max(0, total - b.get('fadeout', 1.0))}:d={b.get('fadeout', 1.0)}[bgm]")
    mix.append("[bgm]")
    idx = 1
    if plan.get("ambience"):
        am = os.path.join(tmp, "amb.wav")
        norm(plan["ambience"]["clip"], plan["ambience"].get("lufs", -34), am)
        inputs += ["-stream_loop", "-1", "-i", am]
        filters.append(f"[{idx}:a]atrim=0:{total}[amb]")
        mix.append("[amb]")
        idx += 1
    for (st, a) in voice_parts:
        inputs += ["-i", a]
        filters.append(f"[{idx}:a]adelay={int(st * 1000)}:all=1[vo{idx}]")
        mix.append(f"[vo{idx}]")
        idx += 1
    for (st, clip, g) in sfx_events:
        n = os.path.join(tmp, f"sfx{idx}.wav")
        norm(clip, plan.get("sfx_lufs", -18), n)
        inputs += ["-i", n]
        filters.append(f"[{idx}:a]volume={g}dB,adelay={int(st * 1000)}:all=1[s{idx}]")
        mix.append(f"[s{idx}]")
        idx += 1
    filters.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{total}[mix]")
    audio = os.path.join(tmp, "mix.wav")
    ff(*inputs, "-filter_complex", ";".join(filters), "-map", "[mix]", "-ar", "48000", audio)
    ff("-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out)  # 不用 -shortest：配 -c:v copy 会丢末尾几帧（2026-11-10 星璃 t02 闭嘴帧被吞）
    print(f"total {total:.2f}s → {out}")


if __name__ == "__main__":
    main()
