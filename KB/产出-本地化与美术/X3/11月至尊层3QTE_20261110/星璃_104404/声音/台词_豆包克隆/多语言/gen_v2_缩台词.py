# -*- coding: utf-8 -*-
"""星璃四语 v2：用户 11-16「俄语第一段语速太快」「明显太长的可以缩一下」⇒ 5 句缩短重配（豆包克隆，同参考音）。
用法: python gen_v2_缩台词.py submit [变体...]   → 提交，任务 id 写 jobs_v2.json
      python gen_v2_缩台词.py fetch               → 取回到 raw/xingli_{lang}_{L}_v2{x}.wav
"""
import json, os, subprocess, sys, io, re
B = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\声音'
REF = os.path.join(B, '选音色', 'xingli_t01_cast_doubao_看脸.wav')
OUT = os.path.join(B, '台词_豆包克隆', '多语言')
NEW = {"ru_L1": "Звёзды сказали: ты придёшь.", "ru_L2": "Ключ — вот здесь.", "de_L2": "Hier, der Schlüssel.",
       "de_L3": "Er ist dein.", "fr_L1": "Les étoiles disaient : tu viendrais."}
SPEED = {"L1": 1.15, "L2": 1.1, "L3": 1.1}
# v3（同日第二轮）：v2 缩完豆包仍慢（只有 de_L3 1.04×），再缩一档；变体名前缀 3。用法 VER=3 python … submit a b c
if os.environ.get("VER") == "3":
    NEW = {"ru_L1": "Звёзды ждали тебя.", "ru_L2": "Вот он, ключ.", "fr_L1": "Les étoiles t'attendaient.", "de_L2": "Hier, der Schlüssel."}
    SPEED = {"L1": 1.2, "L2": 1.3, "L3": 1.1}
# v4：de_L3 v2a 语速对但 ASR 识别成「Es sei」，其余太慢 ⇒ 同文本提速重抽
if os.environ.get("VER") == "4":
    NEW = {"de_L3": "Er ist dein."}
    SPEED = {"L3": 1.35}
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
jp = os.path.join(OUT, 'jobs_v2.json')
jobs = json.load(io.open(jp, encoding='utf-8')) if os.path.exists(jp) else {}
mode = sys.argv[1]
if mode == 'submit':
    for key, txt in NEW.items():
        lang, k = key.split('_')
        for v in (sys.argv[2:] or ['a', 'b', 'c']):
            name = f'xingli_{lang}_{k}_v{os.environ.get("VER","2")}{v}'
            if name in jobs: continue
            prm = {"prompt": "@Audio1: " + txt, "speed": SPEED[k], "output_format": "wav", "sample_rate": 48000}
            r = subprocess.run([sys.executable, CALL, '--tool', 'audio_scene', '--params', json.dumps(prm, ensure_ascii=False),
                                '--file', 'audio_urls=' + REF, '--submit-only'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            m = re.search(r'audio_scene_[0-9a-f]+_\d+', r.stdout + r.stderr)
            jobs[name] = m.group(0) if m else None
            print(name, jobs[name] or (r.stdout + r.stderr)[-300:])
            io.open(jp, 'w', encoding='utf-8').write(json.dumps(jobs, indent=1))
elif mode == 'fetch':
    import urllib.request, ssl
    pending = 0
    for name, tid in jobs.items():
        dst = os.path.join(OUT, 'raw', name + '.wav')
        if not tid or os.path.exists(dst): continue
        r = subprocess.run([sys.executable, CALL, '--check-task', tid], capture_output=True, text=True, encoding='utf-8', errors='replace')
        t = r.stdout
        urls = re.findall(r'https?://[^\s"\']+\.(?:wav|mp3)', t)
        if urls:
            req = urllib.request.Request(urls[0], headers={"User-Agent": "Mozilla/5.0"})
            open(dst, 'wb').write(urllib.request.urlopen(req, context=ssl.create_default_context()).read())
            print('ok', name)
        else:
            pending += 1
            st = re.search(r'"status"\s*:\s*"(\w+)"', t)
            print('..', name, st.group(1) if st else t[-200:])
    print('pending', pending)
