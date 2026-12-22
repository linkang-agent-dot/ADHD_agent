# -*- coding: utf-8 -*-
"""星璃 104404 四语配音：豆包 Seed-Audio 克隆提交（submit-only），任务 id 写 jobs.json。"""
import json, os, subprocess, sys, io
B = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\声音'
REF = os.path.join(B, '选音色', 'xingli_t01_cast_doubao_看脸.wav')
OUT = os.path.join(B, '台词_豆包克隆', '多语言')
os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
L = {"en": {"L1": "The star chart said you'd come tonight.", "L2": "The key... is right here.", "L3": "...It's yours."},
     "ru": {"L1": "Звёздная карта сказала, что ты придёшь сегодня ночью.", "L2": "Ключ... здесь.", "L3": "...Теперь он твой."},
     "de": {"L1": "Die Sternenkarte sagte, du kommst heute Nacht.", "L2": "Der Schlüssel... ist hier.", "L3": "...Er gehört dir."},
     "fr": {"L1": "La carte des étoiles disait que tu viendrais ce soir.", "L2": "La clé... est ici.", "L3": "...Elle est à toi."}}
io.open(os.path.join(OUT, 'lines.json'), 'w', encoding='utf-8').write(json.dumps(L, ensure_ascii=False, indent=1))
SPEED = {"L1": 1.3, "L2": 1.15, "L3": 1.15}
import os as _o
if _o.environ.get("FAST"): SPEED = {"L1": 1.6, "L2": 1.5, "L3": 1.4}
if _o.environ.get("SPD"): SPEED = {k: float(_o.environ["SPD"]) for k in SPEED}
ONLY = set(filter(None, _o.environ.get("ONLY", "").split(",")))
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
jp = os.path.join(OUT, 'jobs.json')
jobs = json.load(io.open(jp, encoding='utf-8')) if os.path.exists(jp) else {}
variants = sys.argv[1:] or ['a', 'b']
for lang, d in L.items():
    for k, txt in d.items():
        for v in variants:
            name = f'xingli_{lang}_{k}_{v}'
            if name in jobs or (ONLY and f'{lang}_{k}' not in ONLY): continue
            prm = {"prompt": "@Audio1: " + (txt.replace("...", " ").replace("……"," ").strip() if _o.environ.get("FAST") else txt.lstrip('.').strip()), "speed": SPEED[k], "output_format": "wav", "sample_rate": 48000}
            r = subprocess.run([sys.executable, CALL, '--tool', 'audio_scene', '--params', json.dumps(prm, ensure_ascii=False),
                                '--file', 'audio_urls=' + REF, '--submit-only'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            import re
            m = re.search(r'audio_scene_[0-9a-f]+_\d+', r.stdout + r.stderr)
            jobs[name] = m.group(0) if m else None
            print(name, jobs[name] or (r.stdout + r.stderr)[-300:])
            io.open(jp, 'w', encoding='utf-8').write(json.dumps(jobs, indent=1))
