# 把 Fx_ScienceSkin2025All_Root + 依赖闭包从 P2 拷到 X3（保留 P2 guid，目录按 X3 现有大小写对齐）。
# 目标路径已有同名资源（X3 早年搬过、guid 不同）：内容相同 ⇒ 不拷，引用方材质里的 guid 改指 X3 现有那份；内容不同 ⇒ 改名 _P2 落地。
import json, os, re, shutil, sys
P2 = 'E:/P2/client/client/'
DST = sys.argv[1].rstrip('/\\') + '/'
HERE = os.path.dirname(__file__)
d = json.load(open(os.path.join(HERE, 'p2_fx_closure.json'), encoding='utf-8'))
items = dict(d['missing'])
items['4c35c69ca0c708846af8b26ae88b9ed8'] = ('Assets/P2/Res/Effect/Prefab/CityBuilding/ScienceSkin2025/Common/Fx_ScienceSkin2025All_Root.prefab',
                                             'client/Assets/Res/Effect/ScienceSkin2025/Common/Fx_ScienceSkin2025All_Root.prefab')
B = 'Assets/P2/Res/Effect/Prefab/CityBuilding/ScienceSkin2025/Common/'
for g, n in (('515decffa9f331d4c9ffa51eb8be2296', 'Fx_ScienceSkin2025Lv1_Bone001'), ('240de2dc42c634749bcb22f4b43173dc', 'Fx_ScienceSkin2025Lv1_Root')):
    items[g] = (B + n + '.prefab', 'client/Assets/Res/Effect/ScienceSkin2025/Common/' + n + '.prefab')
CASE = {'/Textures/glow/': '/Textures/Glow/', '/Textures/mask/': '/Textures/Mask/', '/Textures/trail/': '/Textures/Trail/'}
remap, plan = {}, []
for g, (src, dst) in items.items():
    for a, b in CASE.items():
        dst = dst.replace(a, b)
    if dst.endswith('Particle Alpha Blend.shader'):
        dst = 'client/Assets/Res/Shader/P2/Builtin/Particle Alpha Blend.shader'
    t = DST + dst
    if os.path.exists(t) and os.path.exists(t + '.meta'):
        mine = re.search(r'^guid: ([0-9a-f]{32})', open(t + '.meta', encoding='utf-8', errors='replace').read(), re.M).group(1)
        if mine == g:
            plan.append((src, dst, 'already'))     # 上一轮已拷（同 guid）
        elif open(t, 'rb').read() == open(P2 + src, 'rb').read():
            remap[g] = mine
            plan.append((src, dst, 'reuse-x3 %s' % mine[:8]))
        else:
            root, ext = os.path.splitext(dst)
            plan.append((src, root + '_P2' + ext, 'renamed'))
    else:
        plan.append((src, dst, 'new'))
copied = []
for src, dst, how in plan:
    if how.startswith('reuse') or how == 'already':
        if how == 'already':
            copied.append(dst)
        continue
    for ext in ('', '.meta'):
        s, t = P2 + src + ext, DST + dst + ext
        assert not open(s, 'rb').read(60).startswith(b'version https://git-lfs'), s
        os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copyfile(s, t)
    copied.append(dst)
# 引用方（拷进来的文本资源）里把 P2 guid 换成 X3 已有资源的 guid
fixed = 0
for dst in copied:
    if not dst.lower().endswith(('.mat', '.prefab', '.asset')):
        continue
    p = DST + dst
    txt = open(p, encoding='utf-8', errors='replace').read()
    new = txt
    for a, b in remap.items():
        new = new.replace('guid: ' + a, 'guid: ' + b)
    if new != txt:
        open(p, 'w', encoding='utf-8', newline='').write(new)
        fixed += 1
json.dump({'copied': sorted(copied), 'remap': remap, 'plan': plan}, open(os.path.join(HERE, 'p2_fx_port_list.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('copied', len(copied), 'reuse-x3', len(remap), 'renamed', sum(1 for p in plan if p[2] == 'renamed'), 'refs fixed in', fixed)
for p in plan:
    if p[2] not in ('new', 'already'):
        print(' ', p[2], p[1])
