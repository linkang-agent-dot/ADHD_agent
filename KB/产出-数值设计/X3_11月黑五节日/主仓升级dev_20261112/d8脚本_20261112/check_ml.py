# -*- coding: utf-8 -*-
import json, io, os, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
O = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\声音\台词_豆包克隆\多语言'
MAX = {'L1': 1.47, 'L2': 0.96, 'L3': 0.79}
FIT = r'C:\ADHD_agent\KB\方法论\tools\x3_voice_line_fit.py'
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
T = os.path.join(O, '_trial'); os.makedirs(T, exist_ok=True)
pat = sys.argv[1] if len(sys.argv) > 1 else '*'

def asr(p, lang):
    a = subprocess.run([sys.executable, CALL, '--tool', 'transcribe_audio', '--params', json.dumps({'language': lang}),
                        '--file', 'audio_path=' + p, '--sync'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    s = a.stdout
    i = s.find('{')
    while i >= 0:
        try:
            d = json.loads(s[i:]); break
        except Exception:
            i = s.find('{', i + 1)
    else:
        return 'ASRERR ' + (s + a.stderr)[-150:]
    def find(x):
        if isinstance(x, dict):
            if isinstance(x.get('text'), str) and 'words' in x: return x['text']
            for v in x.values():
                r = find(v)
                if r: return r
        return None
    return find(d) or 'ASR?'

def one(p):
    n = os.path.basename(p)[:-4]; lang, k = n.split('_')[1], n.split('_')[2]
    r = subprocess.run([sys.executable, FIT, p, os.path.join(T, n + '.ogg'), '--max', str(MAX[k]), '--maxtempo', '1.6'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        s = r.stdout; f = json.loads(s[s.find('{'):])
    except Exception:
        f = {'err': (r.stdout + r.stderr)[-200:]}
    return n, f, asr(p, lang)

res = list(ThreadPoolExecutor(6).map(one, sorted(glob.glob(os.path.join(O, 'raw', f'xingli_{pat}.wav')))))
prev = {}
cp = os.path.join(O, '_trial_check.json')
if os.path.exists(cp): prev = {x['name']: x for x in json.load(io.open(cp, encoding='utf-8'))}
for n, f, t in res:
    prev[n] = {'name': n, 'fit': f, 'asr': t}
    print(f"{n:16s} src={f.get('src_dur')} tight={f.get('tight_dur')} tempo={f.get('tempo')} out={f.get('out_dur')} max={f.get('max')} warn={f.get('warn')} | {t}")
io.open(cp, 'w', encoding='utf-8').write(json.dumps(list(prev.values()), ensure_ascii=False, indent=1))
