# -*- coding: utf-8 -*-
"""英文台词豆包克隆配音（音色参考 = R6 已用阿米娜中文配音 P5_b），出 2 条，ASR 核字。
用法：python gen_en.py"""
import json, os, re, ssl, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REF = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\第2层剧本R6\配音\P5_b.wav"
CALL = os.path.expanduser(r"~\.claude\skills\grfal-api\scripts\call_grfal.py")
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
LINE = "How long have you been watching? Hm?"
PROMPT = ("[Dry voice only: no music, no ambience, no sound effects.] @Audio1 is this character's voice; keep exactly this timbre, now speaking natural English. "
          "Lazy, amused and teasing, like she caught her lover peeking: 'How long' soft and drawn out with a smile, 'watching' rising; a tiny pause, "
          "then a playful nasal 'Hm?' rising and lingering. Real actress, not reading; breathy, very short pauses.\n@Audio1: " + LINE)
AF = ("silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.15,areverse")
for take in sys.argv[1:] or ["a", "b"]:
    r = subprocess.run([sys.executable, CALL, "--tool", "audio_scene", "--params", json.dumps({"prompt": PROMPT, "output_format": "mp3"}, ensure_ascii=False),
                        "--file", f"audio_urls={REF}", "--sync"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    u = re.findall(r'https?://[^"\s]+\.(?:mp3|wav)', r.stdout)
    if not u:
        print(take, "FAIL", r.stdout[-200:].replace("\n", " ")); continue
    raw = os.path.join(HERE, f"EN_{take}_raw.mp3"); out = os.path.join(HERE, f"EN_{take}.wav")
    with urllib.request.urlopen(u[0], context=ctx) as resp, open(raw, "wb") as f:
        f.write(resp.read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", AF, "-ar", "44100", "-ac", "1", out], check=True)
    a = subprocess.run([sys.executable, CALL, "--tool", "transcribe_audio", "--params", "{}", "--file", f"audio_path={out}", "--sync"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    m = re.search(r'"text"\s*:\s*"([^"]*)"', a.stdout)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(take, round(d, 2), m.group(1) if m else "")
