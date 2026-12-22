# -*- coding: utf-8 -*-
"""R6 v3：N1/N2 棒读返工——豆包 audio_scene **克隆模式**（audio_urls=R6 已用阿米娜配音 P4_b，同一音色），每句 3 条，
去首尾静音、内部停顿压 ≤0.3s，ASR 核字，按 F0 起伏(半音标准差)挑。输出 配音\<id>v3_<take>.wav + 挑选记录.json 的 <id>v3 / <id>v3_pick。
用法：python gen_voice_clone.py N1 N2
来源：11-11 用户对 R6 v2「前面 10s-20s 那几句台词有点棒读」（leader 7f 转）。
"""
import json, os, re, ssl, subprocess, sys, urllib.request
import numpy as np, librosa

HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "配音")
REF = os.path.join(V, os.environ.get("REF", "P4_b.wav"))  # 克隆参考：P4_b 低沉会把语调带平，N1/N2 改用 P5_b（俏皮上扬）
CALL = os.path.expanduser(r"~\.claude\skills\grfal-api\scripts\call_grfal.py")
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
LINES = {
    "N1": ("偷看多久了？嗯？",
           "慵懒、带笑，像刚发现恋人在身后偷看、一点也不意外。『偷看』轻、慢、拖一点，嘴角带笑；『多久了』句尾上扬；"
           "极短一停，然后一个带笑的鼻音『嗯？』明显上挑、拖长、带挑逗，像在勾人。绝对不要一字一顿念稿，要有气息和笑意。"),
    "N2": ("过来呀，帮我握着，别松手。",
           "低声、贴耳的气声。『过来呀』软、『呀』拖长带撒娇；『帮我握着』更低、更近；『别松手』压低、放慢，一个字一个字，"
           "『松』字轻轻加重，尾音带一口很轻的笑，像在撩人。绝对不要朗读腔，要有呼吸声和气声。"),
}
HEAD = ("【只要干声：不要任何环境音、配乐、音效】@Audio1 是这个角色的声音，严格沿用这个音色。像真人演员和恋人独处时说话，"
        "绝对不要朗读腔、播音腔；有呼吸、气声和笑意，语速有快慢，停顿很短（不超过半秒）。表演指导：")
AF = ("silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.15,areverse,"
      "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-44dB:stop_silence=0.3")
strip = lambda s: re.sub(r"[，。？！、,.?!…\s\[\]a-zA-Z笑嗯]", "", s)
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
recf = os.path.join(V, "挑选记录.json"); res = json.load(open(recf, encoding="utf-8")) if os.path.exists(recf) else {}
for lid in sys.argv[1:]:
    line, acting = LINES[lid]; key = lid + "v3"; res.setdefault(key, []); best = None
    for take in os.environ.get("TAKES", "abc"):
        prompt = HEAD + acting + "\n@Audio1: " + line
        r = subprocess.run([sys.executable, CALL, "--tool", "audio_scene", "--params", json.dumps({"prompt": prompt, "output_format": "mp3"}, ensure_ascii=False),
                            "--file", f"audio_urls={REF}", "--sync"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
        u = re.findall(r'https?://[^"\s]+\.(?:mp3|wav)', r.stdout)
        if not u:
            print(key, take, "FAIL", r.stdout[-200:].replace("\n", " "), flush=True); continue
        raw = os.path.join(V, f"{key}_{take}_raw.mp3"); out = os.path.join(V, f"{key}_{take}.wav")
        with urllib.request.urlopen(u[0], context=ctx) as resp, open(raw, "wb") as f:
            f.write(resp.read())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", AF, "-ar", "44100", "-ac", "1", out], check=True)
        a = subprocess.run([sys.executable, CALL, "--tool", "transcribe_audio", "--params", "{}", "--file", f"audio_path={out}", "--sync"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
        m = re.search(r'"text"\s*:\s*"([^"]*)"', a.stdout); asr = m.group(1) if m else ""
        y, sr = librosa.load(out, sr=16000); f0, _, _ = librosa.pyin(y, fmin=80, fmax=600, sr=sr); f0 = f0[~np.isnan(f0)]
        var = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) else 0
        rec = {"take": take, "asr": asr, "ok": strip(asr) == strip(line), "dur": round(len(y) / sr, 2),
               "f0_med": round(float(np.median(f0))) if len(f0) else 0, "var": round(var, 2)}
        res[key].append(rec); print(key, rec, flush=True)
    oks = [r for r in res[key] if r["ok"]]
    res[key + "_pick"] = max(oks, key=lambda r: r["var"])["take"] if oks else None
    json.dump(res, open(recf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
