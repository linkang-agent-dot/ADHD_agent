# -*- coding: utf-8 -*-
r"""新皮肤 104004「秋林宁芙·爱莉希雅」（$49.99 史诗档，黑五皮肤阶梯礼包第 1 档）落库：
立绘 / 英雄卡 / 头像三件 → Role/FullLength、Role/HeroCard、Role/Character Portraits（DK 在 Role ns，紧跟 *_40_Skin03 插入，Display + Path 双写）；
HeroSkin 104004 克隆 104003 执教之礼（同史诗档、同斗士攻击 5000 / 战力 40000），不配展示视频；解锁道具 Item 5304004 克隆 5304003。
i18n 随黑五整体跑。素材 = KB\产出-本地化与美术\X3\爱莉希雅_49皮肤_20261020\_FINAL_可落库\派生三件\。用法: python land_skin104004.py
"""
import io, os, re, uuid, shutil, subprocess, sys, csv
sys.stdout.reconfigure(encoding="utf-8"); csv.field_size_limit(10**9)
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'; MAIN = 'C:/x3-project/client/Assets/'
SRC = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/爱莉希雅_49皮肤_20261020/_FINAL_可落库/派生三件/'
NAME = '秋林宁芙·爱莉希雅'; SID = '104004'; IID = '5304004'
FILES = [('Role_F_40_Skin04', 'Res/UI/Spirits/Role/FullLength/'), ('Role_C_40_Skin04', 'Res/UI/Spirits/Role/HeroCard/'),
         ('Img_C_H_40_Skin04', 'Res/UI/Spirits/Role/Character Portraits/')]
allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--', 'client/Assets'],
                      capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g
dp = CL + 'Editor/Config/DisplayKey/Display_Role.asset'; D = io.open(dp, encoding='utf-8', newline='').read()
pp = CL + 'Res/Config/DisplayKey/Path_Role.asset'; P = io.open(pp, encoding='utf-8', newline='').read()
for key, d in FILES:
    old = key.replace('Skin04', 'Skin03'); dst = CL + d + key + '.png'
    assert not os.path.exists(dst), dst
    os.makedirs(CL + d, exist_ok=True); shutil.copyfile(SRC + key + '.png', dst)
    tpl = io.open(MAIN + d + old + '.png.meta', encoding='utf-8').read(); g = ng()
    m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, tpl, count=1, flags=re.M)
    m = re.sub(r'spriteID: [0-9a-f]+', lambda _: 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m)
    a = f'  - key: {old}\n'; assert D.count(a) == 1 and f'  - key: {key}\n' not in D
    i = D.index(a); j = D.index('  - key:', i + len(a))
    D = D[:j] + f'  - key: {key}\n    type: Role\n    desc: \n    guid: {g}\n    exportCode: 0\n' + D[j:]
    k1 = f'    - DK_{old}\n'; assert P.count(k1) == 1; P = P.replace(k1, k1 + f'    - DK_{key}\n', 1)
    v1 = f'    - key: DK_{old}\n'; i = P.index(v1) + len(v1); i = P.index('\n', i) + 1
    P = P[:i] + f'    - key: DK_{key}\n      objPath: Assets/{d}{key}.png\n' + P[i:]
ks = re.findall(r'^    - (DK_\S+)$', P, re.M); vs = re.findall(r'^    - key: (DK_\S+)$', P, re.M); assert ks == vs, 'Path keys/values 错位'
io.open(dp, 'w', encoding='utf-8', newline='').write(D); io.open(pp, 'w', encoding='utf-8', newline='').write(P)

def clone(name, src_id, new_id, sets):
    f = TSV + name + '.tsv'; raw = io.open(f, encoding='utf-8', newline='').read(); L = raw.split('\n')
    R = list(csv.reader(io.StringIO(raw, newline=''), delimiter='\t')); hi = next(i for i in range(12) if R[i] and R[i][0] == 'ID'); cols = R[hi]
    assert not any(l.split('\t', 1)[0] == new_id for l in L), new_id
    k = next(i for i, l in enumerate(L) if l.split('\t', 1)[0] == src_id); c = L[k].split('\t')
    while len(c) < len(cols): c.append('')
    c[0] = new_id
    for col, v in sets.items(): c[cols.index(col) if isinstance(col, str) else col] = v
    L.insert(k + 1, '\t'.join(c)); io.open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
clone('Hero__HeroSkin', '104003', SID, {'备注': '26黑五-$49.99皮肤阶梯礼包第1档(秋之宁芙)', 'Name': NAME, 'DK_HeadIcon': 'DK_Img_C_H_40_Skin04',
      'DK_Fullbody': 'DK_Role_F_40_Skin04', 'DK_HeroCard': 'DK_Role_C_40_Skin04', 'ObtainItemID': IID, 'DK_Video': ''})
clone('Item__Item', '5304003', IID, {'Name': NAME, 2: '26黑五-皮肤阶梯礼包-秋林宁芙·爱莉希雅', 'Desc': '使用后可获得爱莉希雅皮肤——秋林宁芙。',
      'UseParameter': SID + '|-1', 'DK_Icon': 'DK_Img_C_H_40_Skin04'})
print('ok: 3 Role DK + HeroSkin 104004 + Item 5304004')
