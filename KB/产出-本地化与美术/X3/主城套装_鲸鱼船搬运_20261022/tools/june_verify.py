import os, re, sys, collections
S = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(sys.argv[1], 'client')
x3 = set()
for line in open(os.path.join(S, 'x3_guids.txt'), encoding='utf-8', errors='replace'):
    x3.add(line.rstrip().rpartition('guid: ')[2])
p2 = {}
for line in open(os.path.join(S, 'p2_guids.txt'), encoding='utf-8', errors='replace'):
    a, _, g = line.rstrip().rpartition(':guid: '); p2[g] = a
new, files = set(), []
for top in ['Assets/Res/Effect/JuneSkin2025', 'Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025', 'Assets/Res/Shader/Effect']:
    for dp, _, fs in os.walk(os.path.join(CL, top)):
        for f in fs:
            p = os.path.join(dp, f)
            if f.endswith('.meta'):
                m = re.search(r'^guid: (\w+)', open(p, encoding='utf-8').read(), re.M); new.add(m.group(1))
            elif 'JuneSkin2025' in p or f.startswith('FX_Fresnel'):
                files.append(p)
BUILTIN = {'0000000000000000f000000000000000', '0000000000000000e000000000000000'}
bad = collections.defaultdict(set); layers = collections.Counter(); scripts = collections.Counter()
for p in files:
    if not p.endswith(('.prefab', '.mat', '.controller', '.anim', '.asset')): continue
    t = open(p, encoding='utf-8', errors='replace').read()
    layers.update(re.findall(r'm_Layer: (\d+)', t))
    for g in set(re.findall(r'guid: ([0-9a-f]{32})', t)):
        if g in BUILTIN or g in x3 or g in new: continue
        bad[g].add(os.path.basename(p))
    for g in re.findall(r'm_Script: \{fileID: \d+, guid: (\w+)', t):
        scripts['OK' if g in x3 else p2.get(g, '?' + g)] += 1
print('files', len(files), 'layers', dict(layers))
print('missing-script refs', {k: v for k, v in scripts.items()})
print('断链 guid', len(bad))
for g, fs in bad.items(): print(' ', g, p2.get(g, '(P2也无)'), sorted(fs)[:3])
