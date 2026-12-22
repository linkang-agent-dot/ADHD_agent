# -*- coding: utf-8 -*-
r"""黑五皮肤阶梯礼包 Q 版包装落库（用户 10-20：「可以试试这个风格」）：入口图标 / 活动背景 / 装饰视频 ×2，替换借用的哈妮件。
图标 → Spirits/Activity、背景 → ActivityImg_Download（Activity ns）、视频 → Video/VideoRes（Video ns），均紧跟哈妮同类件注册。
ChainPack 901/902 第 4 列图标 + 第 9 列视频、AO 106111/106112 ActvIcon / ActvImg 改指新件。
素材 = KB\产出-本地化与美术\X3\黑五阶梯礼包包装_20261020\_FINAL_可落库\。视频提交前过 client/Tools/VideoTools/compress_video.py。
用法: python land_ladder_pack_art.py
"""
import io, os, re, uuid, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'
KB = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五阶梯礼包包装_20261020/_FINAL_可落库/'
def gshow(p): return subprocess.run(['git', '-C', 'C:/x3-project', 'show', 'origin/dev_festival:client/Assets/' + p], capture_output=True, check=True).stdout.decode('utf-8')
allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--', 'client/Assets'], capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g
NEW = []
def put(src, rel, tpl_rel):
    dst = CL + rel; assert not os.path.exists(dst), dst
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); g = ng()
    m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, gshow(tpl_rel + '.meta'), count=1, flags=re.M)
    m = re.sub(r'spriteID: [0-9a-f]+', lambda _: 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m); NEW.append(rel); return g
def reg(ns, key, rel, guid, anchor):
    dp = CL + f'Editor/Config/DisplayKey/Display_{ns}.asset'; D = io.open(dp, encoding='utf-8', newline='').read()
    a = f'  - key: {anchor[3:]}\n'; assert D.count(a) == 1 and f'  - key: {key[3:]}\n' not in D, (ns, anchor)
    i = D.index(a); j = D.find('  - key:', i + len(a)); j = len(D) if j < 0 else j
    D = D[:j] + f'  - key: {key[3:]}\n    type: {ns}\n    desc: \n    guid: {guid}\n    exportCode: 0\n' + D[j:]
    io.open(dp, 'w', encoding='utf-8', newline='').write(D)
    pp = CL + f'Res/Config/DisplayKey/Path_{ns}.asset'; P = io.open(pp, encoding='utf-8', newline='').read()
    k1 = f'    - {anchor}\n'; assert P.count(k1) == 1; P = P.replace(k1, k1 + f'    - {key}\n', 1)
    v1 = f'    - key: {anchor}\n'; i = P.index(v1) + len(v1); i = P.index('\n', i) + 1
    P = P[:i] + f'    - key: {key}\n      objPath: Assets/{rel}\n' + P[i:]
    ks = re.findall(r'^    - (DK_\S+)$', P, re.M); vs = re.findall(r'^    - key: (DK_\S+)$', P, re.M); assert ks == vs, ns
    io.open(pp, 'w', encoding='utf-8', newline='').write(P)

for t in ('crystal', 'elysia'):
    for n, d, ns, anc in ((f'img_Activity_bf_{t}_pack_icon', 'Res/UI/Spirits/Activity/', 'Activity', 'img_Activity_hw_hani_pack_icon'),
                          (f'img_Activity_bf_{t}_pack_bg', 'Res/UI/Spirits/ActivityImg_Download/', 'Activity', 'img_Activity_hw_hani_pack_bg'),
                          (f'video_bf_{t}_pack_decoration', 'Res/Video/VideoRes/', 'Video', 'video_hw_hani_pack_decoration')):
        ext = '.mp4' if n.startswith('video') else '.png'; rel = d + n + ext
        reg(ns, 'DK_' + n, rel, put(KB + n + ext, rel, d + anc + ext), 'DK_' + anc)

def edit(name, fn):
    f = TSV + name + '.tsv'; L = io.open(f, encoding='utf-8', newline='').read().split('\n'); n = 0
    for i, l in enumerate(L):
        c = l.split('\t')
        if fn(c): L[i] = '\t'.join(c); n += 1
    io.open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L)); return n
M = {'901': 'crystal', '902': 'elysia', '106111': 'crystal', '106112': 'elysia'}
def cp(c):
    if c[0] not in ('901', '902'): return False
    assert c[3] == 'DK_img_Activity_hw_hani_pack_icon' and c[8] == 'DK_video_hw_hani_pack_decoration', c[:9]
    c[3] = f'DK_img_Activity_bf_{M[c[0]]}_pack_icon'; c[8] = f'DK_video_bf_{M[c[0]]}_pack_decoration'
    c[-1] = c[-1].replace(';图标/视频暂借哈妮,Q版到了换', ';Q版图标/视频')
    return True
assert edit('Pack__ChainPack', cp) == 2
hdr = next(l for l in io.open(TSV + 'ActvOnline__ActvOnline.tsv', encoding='utf-8').read().split('\n') if l.startswith('ID\t')).split('\t')
ji, jm = hdr.index('ActvIcon'), hdr.index('ActvImg')
def ao(c):
    if c[0] not in ('106111', '106112'): return False
    assert c[ji] == 'DK_img_Activity_hw_hani_pack_icon' and c[jm] == 'DK_img_Activity_hw_hani_pack_bg'
    c[ji] = f'DK_img_Activity_bf_{M[c[0]]}_pack_icon'; c[jm] = f'DK_img_Activity_bf_{M[c[0]]}_pack_bg'; return True
assert edit('ActvOnline__ActvOnline', ao) == 2
io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_new_files_pack.txt'), 'w', encoding='utf-8', newline='\n').write(
    '\n'.join('client/Assets/' + p for p in NEW) + '\n')
print('ok', len(NEW))
