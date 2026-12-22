# -*- coding: utf-8 -*-
"""阿米娜第2层中文三句配音 R2：三模型对比（Gemini 保留 Kore 音色 + 细语气指导 / ElevenLabs v4 表演标签 / xAI）。
用户 11-10：现配音「没有感情、少语气语调、很机械」⇒ 要停顿、气声、语速变化、句尾轻笑/叹气。"""
import json, os, subprocess, sys, urllib.request, ssl
HERE = os.path.dirname(os.path.abspath(__file__))
CALL = os.path.expanduser(r"~\.claude\skills\grfal-api\scripts\call_grfal.py")
PERSONA = ("A mature, confident, flirtatious woman in her late twenties, sitting close to someone she likes on a boat at sunset. "
           "Warm low-mid voice, relaxed and intimate, natural breathing, NOT a narrator, NOT announcing, sounds like a real actress improvising. ")
LINES = {
 1: {"text": "来，帮我握一下。",
     "gem": "Smiling while she speaks, casual and inviting, light and quick on 来, a tiny breath, then 帮我握一下 rising at the end with a soft amused exhale of laughter.",
     "el": "[playfully] 来，[light breath] 帮我握一下～ [soft laugh]",
     "xai": "来～ 帮我握一下。"},
 2: {"text": "另一只手，扶这里。",
     "gem": "Lower and slower, breathy, almost a whisper, intimate; slight pause and a small inhale right before 扶, then 扶这里 soft and lingering, trailing off.",
     "el": "[whispers] 另一只手…… [inhales softly] 扶这里。",
     "xai": "另一只手…… 扶这里。"},
 3: {"text": "那我往前一点？",
     "gem": "Teasing and playful, a little smile in the voice, brief pause after 那我, then 往前一点 with the ending pitch lifting up like a cheeky question, end with a tiny giggle breath.",
     "el": "[teasing] 那我…… 往前一点？ [giggles]",
     "xai": "那我…… 往前一点？"},
}
VARIANTS = {
 "A_gemini": lambda L: {"text": L["text"], "model": "gemini", "voice": "Kore", "style_instructions": PERSONA + L["gem"], "temperature": 1.2, "output_format": "wav", "language_code": "cmn-CN"},
 "B_eleven": lambda L: {"text": L["el"], "model": "elevenlabs", "voice": "Charlotte", "output_format": "mp3"},
 "C_xai":    lambda L: {"text": L["xai"], "model": "xai", "voice": "eve", "language_code": "zh"},
}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
log = {}
only = sys.argv[1:] or list(VARIANTS)
for vk in only:
    for ln, L in LINES.items():
        params = VARIANTS[vk](L)
        r = subprocess.run([sys.executable, CALL, "--tool", "text_to_speech", "--params", json.dumps(params, ensure_ascii=False), "--sync"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        out = r.stdout
        urls = [u for u in __import__("re").findall(r'https?://[^"\s]+\.(?:wav|mp3|ogg)', out)]
        dst = None
        if urls:
            ext = os.path.splitext(urls[0])[1]
            dst = os.path.join(HERE, f"zh_L{ln:02d}_{vk}{ext}")
            with urllib.request.urlopen(urls[0], context=ctx) as resp, open(dst, "wb") as f:
                f.write(resp.read())
        log[f"{vk}_L{ln}"] = {"params": params, "file": dst, "ok": bool(dst), "tail": out[-300:] if not dst else ""}
        print(vk, ln, "OK" if dst else "FAIL", dst or out[-200:])
json.dump(log, open(os.path.join(HERE, f"tts_log_{'_'.join(only)}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
