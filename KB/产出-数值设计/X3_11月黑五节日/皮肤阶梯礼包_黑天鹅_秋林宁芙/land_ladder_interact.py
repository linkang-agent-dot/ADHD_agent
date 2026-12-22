# -*- coding: utf-8 -*-
r"""黑五「皮肤阶梯礼包」×2 + 女仆俱乐部专属互动落库（照万圣哈妮 103601：ChainPack 717 / AO 106109 / Pack 19374-76 / Reward 15901632-34 / HCI 行 36·58 / Item 1236-37）。
- 克里斯塔尔·黑天鹅 100803（老皮返场，皮肤道具 530594）：专属互动 3 段 + 首帧 / 边框 / 按钮 / 信物图标；层2 名 = TXT_HeroClub_Interact_Wink「眨眼」
- 爱莉希雅·秋林宁芙 104004（新皮，皮肤道具 5304004）：同上 + 俱乐部基础 9 支（RoleF1040_104004_*_sbs.mp4，按文件名约定不走 DK）+ 点击遮罩
号段（10-20 五 ref 核过）：信物 Item 1244/1245（克）1246/1247（爱）——草案里的 1242/1243 在黑五分支已是黑五钥匙 / 勋章；HCI 新行 64/65；
ChainPack 901/902（dev/qa 已到 900）；AO 106111/106112；Pack 19408-19413；Reward 组 15901701-706、行 16190301+。
属性列留空走默认、亲昵档给 2 个信物（用户 10-20：照万圣逻辑）。礼包入口图标 / 背景 / 装饰视频暂借哈妮件（Q 版在出，到了换）；i18n 随黑五整体跑。
素材 = KB\产出-本地化与美术\X3\黑五阶梯皮肤互动_20261020\。用法: python land_ladder_interact.py
"""
import io, os, re, uuid, shutil, subprocess, sys, csv
sys.stdout.reconfigure(encoding="utf-8"); csv.field_size_limit(10**9)
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'
KB = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五阶梯皮肤互动_20261020/'
def gshow(p): return subprocess.run(['git', '-C', 'C:/x3-project', 'show', 'origin/dev_festival:client/Assets/' + p], capture_output=True, check=True).stdout.decode('utf-8')
allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--', 'client/Assets'], capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g
NEW = []   # (相对 Assets 路径, 源文件)
def put(src, rel, tpl_rel):
    dst = CL + rel; assert not os.path.exists(dst), dst
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); g = ng()
    m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, gshow(tpl_rel + '.meta'), count=1, flags=re.M)
    m = re.sub(r'spriteID: [0-9a-f]+', lambda _: 'spriteID: ' + uuid.uuid4().hex, m)
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m); NEW.append(rel); return g
# DK 双写：Display 末尾锚点后插、Path keys / values 同锚同位插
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

H = [dict(tag='krystal', sid='100803', hero='1008', hname='克里斯塔尔', sname='黑天鹅', skin_item='530594', piece='51008',
          tok=('1244', '1245'), tokname=('眨眼', '亲昵'), hci_base='8', hci_new='64', layer2='TXT_HeroClub_Interact_Wink',
          chain='901', ao='106111', packs=('19408', '19409', '19410'), rg=('15901701', '15901702', '15901703'), head='DK_Img_C_H_8_Skin03'),
     dict(tag='elysia', sid='104004', hero='1040', hname='爱莉希雅', sname='秋林宁芙', skin_item='5304004', piece='51040',
          tok=('1246', '1247'), tokname=('耳语', '亲昵'), hci_base='40', hci_new='65', layer2='',
          chain='902', ao='106112', packs=('19411', '19412', '19413'), rg=('15901704', '15901705', '15901706'), head='DK_Img_C_H_40_Skin04')]
L3 = ('drink', 'whisper', 'intimate')
for h in H:
    t, s = h['tag'], h['sid']; src = KB + ('克里斯塔尔_100803' if t == 'krystal' else '爱莉希雅_104004') + '/_FINAL_可落库/'; k = f'{t}_{s}'
    for L in L3:
        n = f'video_heroclub_{k}_interact_{L}'; rel = f'Res/Video/HeroClubVideo/{n}.mp4'
        reg('Video', 'DK_' + n, rel, put(src + n + '.mp4', rel, f'Res/Video/HeroClubVideo/video_heroclub_hani_103601_interact_{L}.mp4'), f'DK_video_heroclub_hani_103601_interact_{L}')
        n = f'img_heroclub_{k}_interact_{L}_locked_firstframe'; rel = f'Res/UI/Spirits/Skin/{n}.png'
        reg('UI', 'DK_' + n, rel, put(src + n + '.png', rel, f'Res/UI/Spirits/Skin/img_heroclub_hani_103601_interact_{L}_locked_firstframe.png'),
            f'DK_img_heroclub_hani_103601_interact_{L}_locked_firstframe')
        n = f'img_club_interact_{L}_{t}'; rel = f'Res/UI/Spirits/Club/{n}.png'
        reg('UI', 'DK_' + n, rel, put(src + n + '.png', rel, f'Res/UI/Spirits/Club/img_club_interact_{L}_hani.png'), f'DK_img_club_interact_{L}_hani')
    n = f'img_heroclub_{k}_interact_frame_bg'; rel = f'Res/UI/Spirits/Skin/{n}.png'
    reg('UI', 'DK_' + n, rel, put(src + n + '.png', rel, 'Res/UI/Spirits/Skin/img_heroclub_hani_103601_interact_frame_bg.png'), 'DK_img_heroclub_hani_103601_interact_frame_bg')
    for L in ('whisper', 'intimate'):
        n = f'icon_global_{t}_token_{L}'; rel = f'Res/UI/Spirits/ItemIcons/{n}.png'
        reg('Item', 'DK_' + n, rel, put(src + n + '.png', rel, f'Res/UI/Spirits/ItemIcons/icon_global_hani_token_{L}.png'), f'DK_icon_global_hani_token_{L}')
    if t == 'elysia':   # 俱乐部基础 9 支 + 遮罩：按文件名约定，不注册 DK
        for f in sorted(os.listdir(src + 'HeroClubVideo_基础9支')):
            put(src + 'HeroClubVideo_基础9支/' + f, 'Res/Video/HeroClubVideo/' + f, 'Res/Video/HeroClubVideo/' + f.replace('RoleF1040_104004', 'RoleF1045_104503'))
        put(src + 'RoleF1040_104004_mask.png', 'Res/UI/Spirits/Club/images/mask/RoleF1040_104004_mask.png', 'Res/UI/Spirits/Club/images/mask/RoleF1045_104503_mask.png')

# ---------- 配置 ----------
class T:
    def __init__(s, name):
        s.f = TSV + name + '.tsv'; s.raw = io.open(s.f, encoding='utf-8', newline='').read(); s.L = s.raw.split('\n')
        R = list(csv.reader(io.StringIO(s.raw, newline=''), delimiter='\t')); hi = next(i for i in range(80) if R[i] and R[i][0] in ('ID', 'Id'))
        s.cols = R[hi]
    def idx(s, id_): return next(i for i, l in enumerate(s.L) if l.split('\t', 1)[0] == id_)
    def row(s, id_):
        c = s.L[s.idx(id_)].split('\t'); c += [''] * (len(s.cols) - len(c)); return c
    def ci(s, col): return s.cols.index(col) if isinstance(col, str) else col
    def setrow(s, id_, c): s.L[s.idx(id_)] = '\t'.join(c)
    def add_after(s, anchor, rows):
        for r in rows: assert not any(l.split('\t', 1)[0] == r[0] for l in s.L), (s.f, r[0])
        i = max(k for k, l in enumerate(s.L) if l.split('\t', 1)[0] == anchor); s.L[i + 1:i + 1] = ['\t'.join(r) for r in rows]
    def save(s): io.open(s.f, 'w', encoding='utf-8', newline='').write('\n'.join(s.L))
IT, HCI, HS = T('Item__Item'), T('HeroClubInteract__HeroClubInteract'), T('Hero__HeroSkin')
PK, RW, CP, AO = T('Pack__Pack'), T('Reward__Reward'), T('Pack__ChainPack'), T('ActvOnline__ActvOnline')
rid = [16190301]; last_rw = None
def nr(): rid[0] += 1; return str(rid[0] - 1)
for h in H:
    t, s = h['tag'], h['sid']; k = f'{t}_{s}'
    # 信物道具（克隆 1236 / 1237）
    rows = []
    for src_id, nid, L, nm in zip(('1236', '1237'), h['tok'], ('whisper', 'intimate'), h['tokname']):
        c = IT.row(src_id); c[0] = nid; c[IT.ci('Name')] = f'{h["hname"]}·{nm}信物'
        c[IT.ci('Desc')] = f'解锁{h["hname"]}「{h["sname"]}」的专属互动·{nm}。使用后永久生效。'
        c[IT.ci('DK_Icon')] = f'DK_icon_global_{t}_token_{L}'; c[2] = f'26黑五-皮肤阶梯礼包-{h["hname"]}·{nm}信物'; rows.append(c)
    IT.add_after('1239', rows)
    # HCI：英雄基准行挂信物；新增皮肤行（层名 + 按钮图）
    c = HCI.row(h['hci_base']); assert c[22] in ('0', '') and c[23] in ('0', ''), c[:3]; c[22], c[23] = h['tok']; HCI.setrow(h['hci_base'], c)
    c = HCI.row(h['hci_base']); c[0] = h['hci_new']; c[2] = s
    for j in range(22, 28): c[j] = ''
    c[28], c[29], c[30] = '', h['layer2'], ''
    c[31], c[32], c[33] = (f'DK_img_club_interact_{L}_{t}' for L in L3)
    HCI.add_after('63' if t == 'krystal' else '64', [c])
    # HeroSkin 互动列
    c = HS.row(s); vals = [f'DK_img_heroclub_{k}_interact_{L}_locked_firstframe' for L in L3] + [f'DK_img_heroclub_{k}_interact_frame_bg'] + \
                          [f'DK_video_heroclub_{k}_interact_{L}' for L in L3]
    for j, v in zip(range(25, 32), vals): assert c[j] == '', (s, j, c[j]); c[j] = v
    HS.setrow(s, c)
    # 礼包三档（克隆 19374-76 + Reward 15901632-34）
    src_p = ('19374', '19375', '19376'); src_g = ('15901632', '15901633', '15901634'); prow, rrows = [], []
    for i in range(3):
        c = PK.row(src_p[i]); c[0] = h['packs'][i]; c[PK.ci('Content')] = h['rg'][i]
        c[2] = f'{h["hname"]}-{h["sname"]}·' + ('本体', f'{h["tokname"][0]}信物', '亲昵信物')[i]
        c[PK.ci('Head')] = c[PK.ci('Icon')] = h['head']
        c[PK.ci('Name')] = (f'{h["sname"]}·{h["hname"]}', f'{h["hname"]}·{h["tokname"][0]}信物', f'{h["hname"]}·亲昵信物')[i]
        c[PK.ci('Desc')] = ('黑五限定，' + h['sname'] + '典藏外显', f'解锁{h["sname"]}专属互动·{h["tokname"][0]}', f'解锁{h["sname"]}专属互动·亲昵')[i]
        prow.append(c)
        for r in [l.split('\t') for l in RW.L if l.split('\t')[1:2] == [src_g[i]]]:
            c = list(r); n = nr(); c[0] = n; c[1] = h['rg'][i]; c[-1] = n
            m = {'5303601': (h['skin_item'], f'{h["sname"]}·{h["hname"]}'), '1236': (h['tok'][0], f'{h["hname"]}·{h["tokname"][0]}信物'),
                 '1237': (h['tok'][1], f'{h["hname"]}·亲昵信物'), '51036': (h['piece'], f'信物-{h["hname"]}')}
            if c[3] in m: c[3], c[4] = m[c[3]]
            rrows.append(c)
    PK.add_after(str(int(h['packs'][0]) - 1) if h['tag'] == 'elysia' else '19407', prow); RW.add_after('16190237' if t == 'krystal' else last_rw, rrows); last_rw = rrows[-1][0]
    # ChainPack + AO（克隆 717 / 106109）
    c = CP.row('717'); c[0] = h['chain']; c[1] = f'{h["sname"]}-典藏礼包'; c[4] = '|'.join(h['packs'])
    c[-1] = f'26黑五-{h["sname"]}·{h["hname"]}专属互动三档阶梯礼包(克隆717;三档$49.99逐档解锁:皮肤/{h["tokname"][0]}信物/亲昵信物);图标/视频暂借哈妮,Q版到了换'
    CP.add_after('876' if t == 'krystal' else '901', [c])
    c = AO.row('106109'); c[0] = h['ao']; c[1] = f'26黑五-{h["sname"]}-皮肤阶梯礼包'; c[AO.ci('ActvName')] = f'{h["sname"]}典藏'
    c[AO.ci('ActvDesc')] = f'黑五限定，逐档解锁{h["sname"]}·{h["hname"]}皮肤与专属互动信物！'
    c[AO.ci('ContentID')] = h['chain']; c[AO.ci('ChainPackID')] = h['chain']
    AO.add_after('106110' if t == 'krystal' else '106111', [c])
for x in (IT, HCI, HS, PK, RW, CP, AO): x.save()
print('ok: new files', len(NEW), '; reward rows up to', rid[0] - 1)
io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_new_files.txt'), 'w', encoding='utf-8').write('\n'.join('client/Assets/' + p for p in NEW))
