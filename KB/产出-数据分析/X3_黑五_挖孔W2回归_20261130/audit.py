# -*- coding: utf-8 -*-
"""渲染审计：rendered.json 每个值 == 由 gt.json 重算的格式化值，且出现在 HTML 里"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'gt.json'), encoding='utf-8'))
R = json.load(open(os.path.join(HERE, 'rendered.json'), encoding='utf-8'))
H = open(os.path.join(HERE, 'X3黑五_挖孔W2回归_FINAL.html'), encoding='utf-8').read()
def get(path):
    x = G
    for p in path.split('.'):
        x = x[int(p)] if isinstance(x, list) else x[p]
    return x
def fmt(v, k):
    return {'$': lambda: f'${v:,.2f}', '$0': lambda: f'${v:,.0f}', '%': lambda: f'{v*100:.1f}%', 'n': lambda: f'{int(v):,}', 'x': lambda: f'{v:.2f}'}.get(k, lambda: str(v))()
bad = [r for r in R if fmt(get(r['path']), r['kind']) != r['text'] or r['text'] not in H]
ext = [t for t in ['src="http', "src='http", 'href="http', '<link '] if t in H]
print(f'values={len(R)} mismatch={len(bad)} external_refs={ext}')
for b in bad: print('BAD', b)
sys.exit(1 if bad or ext else 0)
