"""鲸鱼船 主城 prefab → 船只 prefab，照星际穿越船只版（zhangli 35d431862d8/7ff44c75761/52ae8e889a6）逐节点抄：
根下同名子节点的 rot/pos/scale、碰撞体尺寸照抄；补 MoveEffectRoot/SpeedUpEffectRoot/BuffPoint + NavMeshAgent + BattleUnitConfig。"""
import os, re, sys, uuid, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yamlx import split, root, kids, name_of_tf, comps

WT = sys.argv[1]
U = os.path.join(WT, 'client/Assets/Res/Unit/WorldMap')
SRC = os.path.join(U, 'Homeland/Homeland_JuneSkin2025')
TPL = os.path.join(U, 'Ship/ScienceSuit2025/Prefab')
DST = os.path.join(U, 'Ship/JuneSuit2025/Prefab')
PAIRS = [('JuneSkin2025Lv1', 'ScienceSuit2025L1', 'JuneSuit2025L1'), ('JuneSkin2025Lv2', 'ScienceSuit2025L2', 'JuneSuit2025L2'), ('JuneSkin2025LvALL', 'ScienceSuit2025All', 'JuneSuit2025All')]
ADD = ('MoveEffectRoot', 'SpeedUpEffectRoot', 'BuffPoint')
FIELDS = ('m_LocalRotation', 'm_LocalPosition', 'm_LocalScale', 'm_LocalEulerAnglesHint')

os.makedirs(DST, exist_ok=True)
for src, tpl, new in PAIRS:
    head, d = split(open(os.path.join(SRC, src + '.prefab'), encoding='utf-8').read())
    _, t = split(open(os.path.join(TPL, tpl + '.prefab'), encoding='utf-8').read())
    rtf, rgo = root(d); ttf, tgo = root(t)
    tk = {name_of_tf(t, k): k for k in kids(t, ttf)}
    # 1) 根：名字、缩放照模板（=1）
    d[rgo][1] = re.sub(r'm_Name: .*', 'm_Name: ' + new, d[rgo][1], 1)
    d[rtf][1] = re.sub(r'm_LocalScale: .*', re.search(r'm_LocalScale: .*', t[ttf][1]).group(0), d[rtf][1], 1)
    # 2) 同名子节点 transform 照抄
    done = []
    for k in kids(d, rtf):
        n = name_of_tf(d, k)
        if n not in tk: print('  ! 模板无同名节点', n); continue
        for f in FIELDS:
            m = re.search(f + r': .*', t[tk[n]][1])
            if m: d[k][1] = re.sub(f + r': .*', m.group(0), d[k][1], 1)
        done.append(n)
    # 3) 碰撞体尺寸：根 CapsuleCollider + Collider 节点下 BoxCollider
    for typ, keys in (('136', ('m_Radius', 'm_Height', 'm_Center')), ('65', ('m_Size', 'm_Center'))):
        a = [k for k, (c, b) in d.items() if c == typ]; b_ = [k for k, (c, b) in t.items() if c == typ]
        assert len(a) == len(b_) == 1, (typ, len(a), len(b_))
        for f in keys:
            m = re.search(f + r': .*', t[b_[0]][1]); d[a[0]][1] = re.sub(f + r': .*', m.group(0), d[a[0]][1], 1)
    # 4) 补三个挂点 + 两个组件
    add_ids = []
    for n in ADD:
        tfk = tk[n]; gok = re.search(r'm_GameObject: \{fileID: (-?\d+)', t[tfk][1]).group(1)
        add_ids += [gok, tfk] + [c for c in comps(t, gok) if c != tfk]
    newcomps = [c for c in comps(t, tgo) if t[c][0] == '195' or ('6d9d24cd00ab40f8bbeaa7951200116a' in t[c][1])]
    assert len(newcomps) == 2, newcomps
    for k in add_ids + newcomps:
        assert k not in d, ('fileID 撞号', k)
        d[k] = list(t[k])
        d[k][1] = d[k][1].replace('{fileID: %s}' % ttf, '{fileID: %s}' % rtf).replace('{fileID: %s}' % tgo, '{fileID: %s}' % rgo)
    d[rgo][1] = d[rgo][1].replace('  m_Layer:', ''.join('  - component: {fileID: %s}\n' % c for c in newcomps) + '  m_Layer:', 1)
    tail = ''.join('  - {fileID: %s}\n' % tk[n] for n in ADD)
    d[rtf][1] = re.sub(r'(m_Children:\n(?:  - \{fileID: -?\d+\}\n)*)', lambda m: m.group(1) + tail, d[rtf][1], count=1)
    out = os.path.join(DST, new + '.prefab')
    open(out, 'w', encoding='utf-8', newline='\n').write(head + ''.join(b for _, b in d.values()))
    meta = open(os.path.join(TPL, tpl + '.prefab.meta'), encoding='utf-8').read()
    meta = re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, meta, 1)
    open(out + '.meta', 'w', encoding='utf-8', newline='\n').write(meta)
    print(new, '对齐节点', done)
for p in (os.path.join(U, 'Ship/JuneSuit2025'), DST):
    if not os.path.exists(p + '.meta'):
        open(p + '.meta', 'w', encoding='utf-8', newline='\n').write('fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % uuid.uuid4().hex)
