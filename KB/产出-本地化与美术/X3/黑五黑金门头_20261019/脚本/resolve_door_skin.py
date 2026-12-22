"""解析一套门头 prefab（Door/Column/Wall）→ 每个 prefab 用到的 FBX、材质、材质主贴图路径。
用法: python resolve_door_skin.py <x3-project/client/Assets> <SkinNN>   → 打印 JSON（路径相对 Assets）
"""
import os, re, sys, json, glob

A, skin = sys.argv[1], sys.argv[2]
guid2path = {}
for root in ('Res/Furniture', 'Res/Model', 'Res/Unit'):
    for m in glob.glob(os.path.join(A, root, '**', '*.meta'), recursive=True):
        try:
            g = re.search(r'guid: (\w+)', open(m, encoding='utf-8', errors='ignore').read(1000)).group(1)
        except Exception:
            continue
        guid2path[g] = m[:-5]
rel = lambda p: p if p.startswith('?') else os.path.relpath(p, A).replace(os.sep, '/')
out = {}
for pf in sorted(glob.glob(os.path.join(A, 'Res/Furniture/Prefabs/Door', skin, '*.prefab'))):
    t = open(pf, encoding='utf-8', errors='ignore').read()
    meshes = sorted({rel(guid2path.get(g, '?' + g)) for g in re.findall(r'm_Mesh: \{fileID: -?\d+, guid: (\w+)', t)})
    src = [rel(guid2path.get(g, '?' + g)) for g in re.findall(r'm_SourcePrefab: \{fileID: \d+, guid: (\w+)', t)]
    mats = [guid2path.get(g, '?' + g) for g in re.findall(r'\{fileID: 2100000, guid: (\w+)', t)]
    tex = {}
    for mp in mats:
        if mp.startswith('?'):
            continue
        mt = open(mp, encoding='utf-8', errors='ignore').read()
        mm = re.search(r'- _(?:BaseMap|MainTex):\s*\n\s*m_Texture: \{fileID: \d+, guid: (\w+)', mt)
        tex[rel(mp)] = rel(guid2path.get(mm.group(1), '?')) if mm else None
    out[os.path.basename(pf)] = {'meshes': meshes, 'source_prefab': src, 'tex': tex}
print(json.dumps(out, ensure_ascii=False, indent=1))
