"""算 P2 JuneSkin2025 三档 Low prefab 的依赖闭包，分：X3 已有 / 需搬 / 脚本 / P2 也找不到。"""
import re, os, sys, json, collections
S = os.path.dirname(os.path.abspath(__file__))
P2 = r'E:\P2\client\client'
SRC = r'Assets\P2\Res\Map\CityBuildingNew\JuneSkin2025'

def load(fn):
    d = {}
    for line in open(os.path.join(S, fn), encoding='utf-8', errors='replace'):
        p, _, g = line.rstrip('\n').rpartition(':guid: ')
        if g: d[g.strip()] = p[:-5]  # 去 .meta
    return d

p2, x3 = load('p2_guids.txt'), load('x3_guids.txt')
TEXT = ('.prefab', '.mat', '.controller', '.anim', '.asset', '.overrideController', '.playable', '.mask')
roots = [SRC + r'\Low\JuneSkin2025Lv1.prefab', SRC + r'\Low\JuneSkin2025Lv2.prefab', SRC + r'\Low\JuneSkin2025LvALL.prefab']
BUILTIN = {'0000000000000000f000000000000000', '0000000000000000e000000000000000'}
seen, queue = {}, list(roots)
need, have, scripts, missing = {}, {}, {}, collections.Counter()
parent = {}
while queue:
    rel = queue.pop()
    if rel in seen: continue
    seen[rel] = 1
    if not rel.lower().endswith(tuple(t.lower() for t in TEXT)): continue
    txt = open(os.path.join(P2, rel), encoding='utf-8', errors='replace').read()
    for g in set(re.findall(r'guid: ([0-9a-f]{32})', txt)):
        if g in BUILTIN: continue
        if g in p2:
            path = p2[g]
            if path.endswith('.cs') or path.endswith('.dll'):
                scripts[g] = path; continue
            if g in x3:
                have[g] = (path, x3[g]); continue
            if path not in need:
                need[path] = g; parent[path] = rel; queue.append(path)
        elif g in x3:
            have[g] = ('?', x3[g])
        else:
            missing[(g, rel)] += 1

json.dump({'need': need, 'have': have, 'scripts': scripts, 'missing': [list(k) for k in missing], 'parent': parent},
          open(os.path.join(S, 'june_closure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('need', len(need), 'have', len(have), 'scripts', len(scripts), 'missing', len(missing))
byext = collections.Counter(os.path.splitext(p)[1].lower() for p in need)
print(byext)
bydir = collections.Counter(os.path.dirname(p) for p in need)
for d, n in sorted(bydir.items()): print(n, d)
print('--scripts'); [print(' ', p) for p in sorted(set(scripts.values()))]
print('--have sample'); [print(' ', a, '=>', b) for a, b in list(have.values())[:15]]
print('--missing'); [print(' ', k) for k in missing]
