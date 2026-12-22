# -*- coding: utf-8 -*-
"""爱莉希雅传说皮 104006 新配色「冰蓝银霜」104010 + $49.99 直购礼包 落表（2026-12-02，配置 agent D）。
用法：python elysia_chroma_config.py <worktree根> [--dry-run]
对照 df 上已合入的返场凌霜直购（Pack 2081008 / AO 106154 / Reward 826843 / ItemObtain 965273）和赛米拉 101710 的行。
只追加物理行 + 改白名单一格；写前断言新 key 未占用；按表头英文名定位列。
HeroSkinChroma 两行不进 df（104006 原皮自己还隐藏），生成 chroma_rows_staged.tsv 暂存。
"""
import io, os, sys

WT = sys.argv[1]
DRY = '--dry-run' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(WT, 'gdconfig', 'tsv')
out = {}

SID, BASE, HERO, ITEM, PACK, AO, RW, OBT = '104010', '104006', '1040', '5304010', '2081012', '106156', '826845', '965274'
RW_ROW0 = 16191130
CN, BASE_CN = '冰蓝银霜', '冬日公主·爱莉希雅'
NAME_CN = f'{BASE_CN}（{CN}）'
PACK_CN = f'{CN}换装礼包'
DK_HEAD, DK_FULL, DK_CARD = 'DK_Img_C_H_40_Skin10', 'DK_Role_F_40_Skin10', 'DK_Role_C_40_Skin10'
DK_VIDEO = 'DK_video_elysia_skin10_entrance_sbs'
DK_PACK_VIDEO, DK_PACK_COVER = 'DK_video_skin_pack_elysia_icesilver', 'DK_img_skin_pack_elysia_icesilver_cover'
BASE_COLOR, COLOR = ('#F8E5D8', '#790F19'), ('#9FC5EA', '#D3D2DD')  # B 12-02 实测定稿（配色hex.md）；副色备选深宝蓝 #0E398A
WHITELIST_AOS = ['10072147', '10072154', '10072155', '10072158', '10072159']  # = df 上含 2081008 的全部白名单行


def read(rel):
    return out.get(rel) or io.open(os.path.join(TSV, rel), encoding='utf-8', newline='').read()


def hdr(lines):
    return max(i for i, l in enumerate(lines[:300]) if l.split('\t', 1)[0] == 'ID')


def colmap(rel):
    lines = read(rel).split('\n')
    return {n: j for j, n in enumerate(lines[hdr(lines)].split('\t')) if n}


def getrow(rel, key, keycol=0):
    lines = read(rel).split('\n')
    hits = [l for l in lines[hdr(lines) + 1:] if len(l.split('\t')) > keycol and l.split('\t')[keycol] == key]
    assert len(hits) >= 1, (rel, key)
    return hits[0].split('\t')


def clone(rel, key, sets, keycol=0):
    cm = colmap(rel)
    f = getrow(rel, key, keycol)
    for k, v in sets.items():
        j = k if isinstance(k, int) else cm[k]
        assert j < len(f), (rel, k)
        f[j] = v
    return '\t'.join(f)


def append(rel, rows, keycol=0):
    t = read(rel)
    assert t.endswith('\n') and '\r' not in t[-200:]
    istext = rel.endswith('Text__Text.tsv')
    keys = set()
    for l in t.split('\n'):
        p = l.split('\t')
        if len(p) > keycol:
            keys.update(p[keycol].split('|') if istext else [p[keycol]])
    for r in rows:
        for kk in (r.split('\t')[keycol].split('|') if istext else [r.split('\t')[keycol]]):
            assert kk not in keys, (rel, kk)
            keys.add(kk)
    out[rel] = t + ''.join(r + '\n' for r in rows)
    print(rel, '+', len(rows))


def setcell(rel, key, col, fn):
    """只改一行一格：物理行首 = key\\t，其余字节不动。"""
    cm = colmap(rel)
    lines = read(rel).split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith(key + '\t')]
    assert len(idx) == 1, (rel, key, idx)
    f = lines[idx[0]].split('\t')
    old = f[cm[col]]
    f[cm[col]] = fn(old)
    lines[idx[0]] = '\t'.join(f)
    out[rel] = '\n'.join(lines)
    print(rel, key, col, '...' + old[-24:], '->', '...' + f[cm[col]][-32:])


# HeroSkin：克隆赛米拉换装行 101710（同为传说换装），英雄相关列照 104006
b = getrow('Hero__HeroSkin.tsv', BASE)
hc = colmap('Hero__HeroSkin.tsv')
append('Hero__HeroSkin.tsv', [clone('Hero__HeroSkin.tsv', '101710', {
    'ID': SID, '备注': f'节庆-26圣诞-传说换装-{CN}（Chroma Base={BASE}，只换外观无属性，直购礼包{PACK}）', 'Name': NAME_CN, 'Group': HERO, 'IsHide': '1',
    'DK_HeadIcon': DK_HEAD, 'DK_Fullbody': DK_FULL, 'DK_Spine': '', 'DK_Model': b[hc['DK_Model']], 'DK_HeroCard': DK_CARD,
    'ObtainItemID': ITEM, 'PropType': '', 'PropNum': '', 'Power': '', 'buff备注': '',
    'DK_CollectIcon': b[hc['DK_CollectIcon']], 'CollectTxt': b[hc['CollectTxt']], 'DK_SkinListFrame': b[hc['DK_SkinListFrame']],
    'DK_Video': DK_VIDEO})])

# Item：克隆返场凌霜换装道具 5304305（直购口径：通过购买礼包获取 + 跳转）
append('Item__Item.tsv', [clone('Item__Item.tsv', '5304305', {
    'ID': ITEM, 'Name': NAME_CN, 2: f'26圣诞传说换装；永久解锁；无属性（Base {BASE}；直购礼包{PACK}）', 'Desc': f'使用后可永久解锁皮肤：{NAME_CN}。',
    'UseParameter': f'{SID}|-1', 'ObtainID': OBT, 'DK_Icon': DK_HEAD})])

# 获取跳转：克隆 965273
append('ItemObtain__ItemObtain.tsv', [clone('ItemObtain__ItemObtain.tsv', '965273', {
    'ID': OBT, '备注': f'26圣诞-{PACK_CN}直购位(爱莉希雅传说换装{SID}，克隆965273)', 'Sort': '1010', 'Value': AO,
    'ObtainIcon': DK_HEAD, 'ObtainName': PACK_CN})])

# 排行卡取景：照 104006 现值
rc = getrow('Hero__HeroSkinRankCard.tsv', BASE)
append('Hero__HeroSkinRankCard.tsv', ['\t'.join([SID, NAME_CN] + rc[2:])])

# 配色两行暂存（不进 df）
staged = [
    '\t'.join([BASE, BASE, '0', 'TXT_HeroSkinChroma_Original', BASE_COLOR[0], BASE_COLOR[1], '', 'TXT_HeroSkinChroma_Original_UnlockHint']),
    '\t'.join([SID, BASE, '1', f'TXT_HeroSkinChroma_{SID}', COLOR[0], COLOR[1], '', f'TXT_HeroSkinChroma_{SID}_UnlockHint']),
]
io.open(os.path.join(HERE, 'chroma_rows_staged.tsv'), 'w', encoding='utf-8', newline='').write('\n'.join(staged) + '\n')

# 礼包 / 活动 / 奖励：克隆返场凌霜直购
append('Pack__Pack.tsv', [clone('Pack__Pack.tsv', '2081008', {
    'ID': PACK, 2: f'26圣诞-{PACK_CN}（爱莉希雅传说换装{SID}，活动直购位{AO}）', 'Content': RW,
    'Head': DK_HEAD, 'Icon': DK_HEAD, 'RoleImg': DK_PACK_VIDEO, 'MainBg': DK_PACK_COVER,
    'Name': PACK_CN, 'Priority': '1010'})])
append('ActvOnline__ActvOnline.tsv', [clone('ActvOnline__ActvOnline.tsv', '106154', {
    'ID': AO, 1: f'26圣诞-{PACK_CN}直购位（爱莉希雅传说换装{SID}，iGame后台上线，阶段待定）', 'ActvName': PACK_CN,
    'ActvIcon': DK_HEAD, 'ActvImg': DK_PACK_COVER, 'Priority': '1011', 'ActivityBoundPacks': PACK})])
src = [l.split('\t') for l in read('Reward__Reward.tsv').split('\n') if len(l.split('\t')) > 1 and l.split('\t')[1] == '826843']
rcm = colmap('Reward__Reward.tsv')
assert [r[rcm['ItemID']] for r in src] == ['5304305', '230023', '230025', '1002', '2022'], src
rw = []
for i, r in enumerate(src):
    r = list(r)
    rid = str(RW_ROW0 + i)
    r[rcm['ID']], r[rcm['RewardID']], r[11], r[rcm['DisplayOrder']] = rid, RW, f'26圣诞-{PACK_CN}{PACK}', rid
    if i == 0:
        r[rcm['ItemID']], r[4] = ITEM, NAME_CN
    rw.append('\t'.join(r))
append('Reward__Reward.tsv', rw)


def add_pack(old):
    ids = old.split('|')
    assert PACK not in ids and '2081008' in ids, old[-60:]
    return old + '|' + PACK


for ao in WHITELIST_AOS:
    setcell('ActvOnline__ActvOnline.tsv', ao, 'RechargePointPackWhitelist', add_pack)

# Text（16 语种，状态 AI；列序 cn en sp fr id de kr zh ru ua jp it pl po tr th；行宽 28）
CH = ['冰蓝银霜', 'Ice-Blue Silverfrost', 'Escarcha Azul Plateada', 'Givre Bleu Argenté', 'Embun Beku Biru Perak', 'Eisblauer Silberfrost', '아이스블루 실버 프로스트', '冰藍銀霜', 'Льдисто-голубой серебряный иней', 'Крижано-блакитна срібна паморозь', 'アイスブルーの銀霜', 'Brina Azzurro Argento', 'Lodowobłękitny Srebrny Szron', 'Geada Azul-Prateada', 'Buz Mavisi Gümüş Kırağı', 'น้ำค้างแข็งเงินฟ้าน้ำแข็ง']
PACK_T = ['{}换装礼包', '{} Outfit Pack', 'Paquete de atuendo {}', 'Pack de tenue {}', 'Paket Busana {}', 'Outfit-Paket „{}“', '{} 의상 패키지', '{}換裝禮包', 'Набор нарядов «{}»', 'Набір вбрання «{}»', '{}着せ替えパック', 'Pacchetto abito {}', 'Pakiet stroju {}', 'Pacote de traje {}', '{} Kıyafet Paketi', 'แพ็กชุด{}']
HINT_T = ['可通过{}换装礼包获取', 'Available in the {} Outfit Pack.', 'Disponible en el paquete de atuendo {}.', 'Disponible dans le pack de tenue {}.', 'Tersedia di Paket Busana {}.', 'Im Outfit-Paket „{}“ erhältlich.', '{} 의상 패키지에서 획득할 수 있습니다.', '可透過{}換裝禮包取得', 'Доступно в наборе нарядов «{}».', 'Доступно в наборі вбрання «{}».', '{}着せ替えパックで入手できます。', 'Disponibile nel pacchetto abito {}.', 'Dostępne w pakiecie stroju {}.', 'Disponível no pacote de traje {}.', '{} Kıyafet Paketi’nde bulunur.', 'รับได้จากแพ็กชุด{}']
PAREN = [('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')')]
TEXT = read(os.path.join('i18n', 'Text__Text.tsv'))


def existing(key):
    for l in TEXT.split('\n'):
        f = l.split('\t')
        if key in f[0].split('|'):
            v = f[3:19]
            assert len(v) == 16 and all(v), key
            return v
    raise KeyError(key)


def row(key, vals, width=28):
    assert len(vals) == 16 and all(v and '\t' not in v and '\n' not in v and '"' not in v for v in vals), key
    f = [key, 'AI', ''] + vals
    return '\t'.join(f + [''] * (width - len(f)))


bn = existing(f'TXT_HeroSkin_Name_{BASE}')
assert bn[0] == BASE_CN
name = [bn[i] + PAREN[i][0] + CH[i] + PAREN[i][1] for i in range(16)]
ref = existing('TXT_HeroSkin_Name_104305')   # 取现役「永久解锁皮肤」句式：把 5304305 描述里的皮肤名换成本皮
desc_ref = existing('TXT_Item_Desc_5304305')
desc = []
for i in range(16):
    assert ref[i] in desc_ref[i], (i, ref[i], desc_ref[i])
    desc.append(desc_ref[i].replace(ref[i], name[i]))
append(os.path.join('i18n', 'Text__Text.tsv'), [
    row(f'TXT_HeroSkin_Name_{SID}|TXT_Item_Name_{ITEM}', name),
    row(f'TXT_HeroSkin_CollectTxt_{SID}', existing(f'TXT_HeroSkin_CollectTxt_{BASE}')),
    row(f'TXT_Item_Desc_{ITEM}', desc),
    row(f'TXT_Item_ObtainTips_{ITEM}', existing('TXT_Item_ObtainTips_5304305')),
    row(f'TXT_HeroSkinChroma_{SID}', CH),
    row(f'TXT_HeroSkinChroma_{SID}_UnlockHint', [HINT_T[i].format(CH[i]) for i in range(16)]),
    row(f'TXT_Pack_Name_{PACK}|TXT_ActvOnline_ActvName_{AO}|TXT_ItemObtain_ObtainName_{OBT}', [PACK_T[i].format(CH[i]) for i in range(16)]),
    row(f'TXT_ItemObtain_ObtainDesc_{OBT}', existing('TXT_ItemObtain_ObtainDesc_965273')),
    row(f'TXT_Pack_Tag_{PACK}', existing('TXT_Pack_Tag_2081008')),
])

if DRY:
    print('dry-run')
else:
    for rel, t in out.items():
        io.open(os.path.join(TSV, rel), 'w', encoding='utf-8', newline='').write(t)
    print('written', len(out))
