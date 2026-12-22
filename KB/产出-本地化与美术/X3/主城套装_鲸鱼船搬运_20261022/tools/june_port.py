"""P2 JuneSkin2025（深海鲸鱼船套装）三档 Low prefab + 特效依赖 → X3 worktree。
照 zhangli 星际穿越搬法（74b43c0f697 / b1e58e3cef7）：
  根节点只留 Transform + EventTriggerListener，P2 LOD/淡入脚本删，补 CapsuleCollider；
  根下补 SelectPoint / uiMountPoint(Head,Name) / EffectRoot；根缩放取星际穿越同档值。
另：全部 Layer19(X3=Entrance,大地图相机不渲) 刷 0；P2 升级角标 UpgradeIcon 节点置 inactive（资源不搬）。
用法：python -I june_port.py <worktree>   （默认预演，--go 落盘）"""
import os, re, sys, json, shutil, uuid, collections

S = os.path.dirname(os.path.abspath(__file__))
P2 = r'E:\P2\client\client'
WT = sys.argv[1]
GO = '--go' in sys.argv
CL = os.path.join(WT, 'client')
d = json.load(open(os.path.join(S, 'june_closure.json'), encoding='utf-8'))

HOME = 'Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025'
FX = 'Assets/Res/Effect/JuneSkin2025/Common'
SRC = 'Assets/P2/Res/Map/CityBuildingNew/JuneSkin2025'
SCI = os.path.join(CL, 'Assets/Res/Unit/WorldMap/Homeland/Homeland_ScienceSkin2025')
TWIN = {'JuneSkin2025Lv1': 'ScienceSkin2025L1', 'JuneSkin2025Lv2': 'ScienceSkin2025L2', 'JuneSkin2025LvALL': 'ScienceSkin2025All'}
SKIP = ('/UpgradeIcon/', 'LodFadingConfig.asset')

def dst_of(src):
    s = src.replace('\\', '/')
    name = s.rsplit('/', 1)[1]; ext = os.path.splitext(name)[1].lower()
    if s.startswith(SRC + '/Common/Fbx/'): return HOME + '/Fbx/' + name
    if s.startswith(SRC + '/Common/Texture/') or s.startswith(SRC + '/Low/Texture/'): return HOME + '/Texture/' + name
    if s.startswith(SRC + '/Low/Material/'): return HOME + '/Material/' + name
    if s.startswith(SRC + '/Low/') and ext == '.prefab': return HOME + '/' + name
    if s.endswith('.shader'): return 'Assets/Res/Shader/Effect/' + name
    if ext == '.prefab': return FX + '/' + name
    if ext == '.mat': return FX + '/Material/' + name
    if ext in ('.png', '.tga', '.exr', '.psd', '.jpg'): return FX + '/Texture/' + name
    if ext == '.fbx': return FX + '/Fbx/' + name
    if ext in ('.anim', '.controller'): return FX + '/Anim/' + name
    raise SystemExit('未归类: ' + s)

roots = [SRC + '/Low/%s.prefab' % k for k in TWIN]
srcs = [r.replace('/', '\\') for r in roots] + [p for p in d['need'] if not any(k in p.replace('\\', '/') for k in SKIP)]
plan, seen = {}, {}
for s in srcs:
    t = dst_of(s)
    assert t not in seen, ('落点撞名', t, s, seen.get(t))
    seen[t] = s; plan[s] = t
    assert not os.path.exists(os.path.join(r'C:\x3-project\client', t)), ('X3 主仓已有同路径', t)

def split_docs(txt):
    head, *docs = re.split(r'(?m)^(?=--- !u!)', txt)
    out = collections.OrderedDict()
    for doc in docs:
        m = re.match(r'--- !u!(\d+) &(-?\d+)', doc); out[m.group(2)] = [m.group(1), doc]
    return head, out

def fix_building(txt, twin_path):
    head, docs = split_docs(txt)
    _, tw = split_docs(open(twin_path, encoding='utf-8').read())
    root = [k for k, (c, b) in docs.items() if c == '4' and 'm_Father: {fileID: 0}' in b][0]
    go = re.search(r'm_GameObject: \{fileID: (-?\d+)', docs[root][1]).group(1)
    troot = [k for k, (c, b) in tw.items() if c == '4' and 'm_Father: {fileID: 0}' in b][0]
    tgo = re.search(r'm_GameObject: \{fileID: (-?\d+)', tw[troot][1]).group(1)
    # 1) 根组件：留 Transform + EventTriggerListener(1da2a900)，其余删
    keep_guid = '1da2a900e79078449848779d2f553a64'
    comps = re.findall(r'component: \{fileID: (-?\d+)\}', docs[go][1])
    for c in comps:
        if c == root: continue
        if keep_guid in docs[c][1]: continue
        del docs[c]
        docs[go][1] = re.sub(r'  - component: \{fileID: %s\}\n' % c, '', docs[go][1])
    # 2) 照星际穿越同档补 CapsuleCollider + 根下新增节点
    col = [k for k, (c, b) in tw.items() if c == '136' and ('m_GameObject: {fileID: %s}' % tgo) in b]
    assert len(col) == 1
    add_ids = []
    want = ('SelectPoint', 'uiMountPoint', 'EffectRoot', 'Head', 'Name')
    for k, (c, b) in tw.items():
        if c == '1' and re.search(r'm_Name: (%s)\s*$' % '|'.join(want), b, re.M):
            tf = re.search(r'component: \{fileID: (-?\d+)\}', b).group(1)
            add_ids += [k, tf]
    for k in col + add_ids:
        assert k not in docs, ('fileID 撞号', k)
        docs[k] = list(tw[k])
    for k in col:
        docs[k][1] = docs[k][1].replace('m_GameObject: {fileID: %s}' % tgo, 'm_GameObject: {fileID: %s}' % go)
    docs[go][1] = docs[go][1].replace('  m_Layer:', '  - component: {fileID: %s}\n  m_Layer:' % col[0], 1)
    kids = [k for k in add_ids if tw[k][0] == '4' and ('m_Father: {fileID: %s}' % troot) in tw[k][1]]
    for k in kids:
        docs[k][1] = docs[k][1].replace('m_Father: {fileID: %s}' % troot, 'm_Father: {fileID: %s}' % root)
    rb = docs[root][1]
    tail = ''.join('  - {fileID: %s}\n' % k for k in kids)
    rb = re.sub(r'(m_Children:\n(?:  - \{fileID: -?\d+\}\n)*)', lambda m: m.group(1) + tail, rb, 1)
    tscale = re.search(r'm_LocalScale: .*', tw[troot][1]).group(0)
    rb = re.sub(r'm_LocalScale: .*', tscale, rb, 1)
    docs[root][1] = rb
    # 3) P2 升级角标置 inactive
    for k, (c, b) in docs.items():
        if c == '1' and re.search(r'm_Name: UpgradeIcon(Shadow)?\s*$', b, re.M):
            docs[k][1] = b.replace('m_IsActive: 1', 'm_IsActive: 0')
    return head + ''.join(b for _, b in docs.values()), len(kids), tscale

def new_folder_meta(path):
    return ('fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n'
            '  userData: \n  assetBundleName: \n  assetBundleVariant: \n') % uuid.uuid4().hex

report = collections.Counter()
for s, t in plan.items():
    sp = os.path.join(P2, s.replace('/', '\\')); tp = os.path.join(CL, t)
    report[os.path.dirname(t)] += 1
    if not GO: continue
    os.makedirs(os.path.dirname(tp), exist_ok=True)
    if t.endswith('.prefab'):
        txt = open(sp, encoding='utf-8').read()
        name = os.path.splitext(os.path.basename(t))[0]
        if name in TWIN:
            txt, n, sc = fix_building(txt, os.path.join(SCI, TWIN[name] + '.prefab'))
            print('  改造', name, '新增子节点', n, sc)
        txt = txt.replace('m_Layer: 19', 'm_Layer: 0')
        open(tp, 'w', encoding='utf-8', newline='\n').write(txt)
    else:
        shutil.copyfile(sp, tp)
    shutil.copyfile(sp + '.meta', tp + '.meta')

if GO:  # 新建文件夹补 folder meta
    for t in plan.values():
        p = os.path.dirname(t)
        while p.count('/') > 2:
            fp = os.path.join(CL, p)
            if not os.path.exists(fp + '.meta') and not os.path.exists(os.path.join(r'C:\x3-project\client', p + '.meta')):
                open(fp + '.meta', 'w', encoding='utf-8', newline='\n').write(new_folder_meta(fp))
            p = os.path.dirname(p)
for k, v in sorted(report.items()): print(v, k)
print('合计', sum(report.values()), '预演' if not GO else '已落盘')
