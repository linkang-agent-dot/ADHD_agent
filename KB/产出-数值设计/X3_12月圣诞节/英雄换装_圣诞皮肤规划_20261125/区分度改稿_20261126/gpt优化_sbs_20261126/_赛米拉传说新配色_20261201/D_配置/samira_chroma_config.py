# -*- coding: utf-8 -*-
"""圣诞传说皮新配色两套（赛米拉 101706→101710 酒红蔷薇；爱莉希雅 104006→104010 冰蓝银霜）+ 各一个 $49.99 直购礼包 落表（2026-12-01，配置 agent D）。
用法：python samira_chroma_config.py <worktree根> [--dry-run] [--placeholder-dk]
只追加物理行 + 改两行累充白名单一格；写前断言新 key 未占用、列数 = 模板行；按表头英文名定位列。
HeroSkinChroma 行不写入 df（配色珠渲染整组、不看 ShowReq，一加就在原皮卡上露出），生成 chroma_rows_staged.tsv 暂存。
"""
import io, os, sys

WT = sys.argv[1]
DRY = '--dry-run' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(WT, 'gdconfig', 'tsv')
out = {}

PLACEHOLDER = '--placeholder-dk' in sys.argv
SETS = [
    # 临时代号, SkinID, 原皮, 英雄, 短号, 道具, 礼包, 活动, 奖励组, 奖励行首号, 换装名, 原皮中文名, 英文代号, 礼包DK词, 活动优先级, 礼包优先级, 原色(主,副), 新色(主,副), 暂存目录
    dict(SID='101710', BASE='101706', HERO='1017', SHORT='17', ITEM='5301710', PACK='2081009', AO='106155', RW='826844', RW_ROW0=16191125,
         CN='酒红蔷薇', BASE_CN='霜银·赛米拉', CODE='samira', PACKWORD='samira_winerose', AO_PRI='1010', PACK_PRI='1009',
         BASE_COLOR=('#1E2C55', '#C8CCD6'), COLOR=('#6A1030', '#D9A08F'), STAGE_DIR=HERE),
    dict(SID='104010', BASE='104006', HERO='1040', SHORT='40', ITEM='5304010', PACK='2081012', AO='106156', RW='826845', RW_ROW0=16191130,
         CN='冰蓝银霜', BASE_CN='冬日公主·爱莉希雅', CODE='elysia', PACKWORD='elysia_icesilver', AO_PRI='1011', PACK_PRI='1010',
         BASE_COLOR=('#F2EBDD', '#7A1C2E'), COLOR=('#8EBBE2', '#E4EAF4'),
         STAGE_DIR=os.path.join(HERE, '..', '..', '_爱莉希雅传说新配色_20261201', 'D_配置')),
]

def read(rel):
    return out.get(rel) or io.open(os.path.join(TSV, rel), encoding='utf-8', newline='').read()


def hdr(lines):
    return max(i for i, l in enumerate(lines[:300]) if l.split('\t', 1)[0] == 'ID')


def colmap(rel):
    lines = read(rel).split('\n')
    return {n: j for j, n in enumerate(lines[hdr(lines)].split('\t')) if n}


def getrow(rel, key, keycol=0):
    lines = read(rel).split('\n')
    hi = hdr(lines)
    hits = [l for l in lines[hi + 1:] if len(l.split('\t')) > keycol and l.split('\t')[keycol] == key]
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
        k = r.split('\t')[keycol]
        for kk in (k.split('|') if istext else [k]):
            assert kk not in keys, (rel, kk)
            keys.add(kk)
    out[rel] = t + ''.join(r + '\n' for r in rows)
    print(rel, '+', len(rows))


def setcell(rel, key, col, fn):
    """只改一行一格：物理行首 = key\\t，其余字节不动。"""
    t = read(rel)
    cm = colmap(rel)
    lines = t.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith(key + '\t')]
    assert len(idx) == 1, (rel, key, idx)
    f = lines[idx[0]].split('\t')
    old = f[cm[col]]
    f[cm[col]] = fn(old)
    lines[idx[0]] = '\t'.join(f)
    out[rel] = '\n'.join(lines)
    print(rel, key, col, '...' + old[-24:], '->', '...' + f[cm[col]][-32:])


for S in SETS:
    SID, BASE, ITEM, PACK, AO, RW, RW_ROW0, CN = S['SID'], S['BASE'], S['ITEM'], S['PACK'], S['AO'], S['RW'], S['RW_ROW0'], S['CN']
    NAME_CN = f"{S['BASE_CN']}（{CN}）"
    PACK_CN = f'{CN}换装礼包'
    n, sh = SID[-2:], S['SHORT']
    DK_HEAD, DK_FULL, DK_CARD = f'DK_Img_C_H_{sh}_Skin{n}', f'DK_Role_F_{sh}_Skin{n}', f'DK_Role_C_{sh}_Skin{n}'
    DK_VIDEO = f"DK_video_{S['CODE']}_skin{n}_entrance_sbs"
    DK_PACK_VIDEO, DK_PACK_COVER = f"DK_video_skin_pack_{S['PACKWORD']}", f"DK_img_skin_pack_{S['PACKWORD']}_cover"
    if PLACEHOLDER:  # 资源未入库前：DK 列先指向原皮 / 黑五礼包的现役 DK，保证导表能过；资源到了去掉该参数重做即换回正式 DK
        b2 = BASE[-2:]
        DK_HEAD, DK_FULL, DK_CARD = f'DK_Img_C_H_{sh}_Skin{b2}', f'DK_Role_F_{sh}_Skin{b2}', f'DK_Role_C_{sh}_Skin{b2}'
        DK_VIDEO = f"DK_video_{S['CODE']}_skin{b2}_entrance_sbs"
        DK_PACK_VIDEO, DK_PACK_COVER = 'DK_video_skin_pack_honey_blackgold', 'DK_img_skin_pack_honey_blackgold_cover'
    # HeroSkin：克隆 103603 结构；档位三列照 101706（传说）；属性清零
    src06 = getrow('Hero__HeroSkin.tsv', BASE)
    hc = colmap('Hero__HeroSkin.tsv')
    append('Hero__HeroSkin.tsv', [clone('Hero__HeroSkin.tsv', '103603', {
        'ID': SID, '备注': f'节庆-26圣诞-传说换装-{CN}（Chroma Base={BASE}，只换外观无属性）', 'Name': NAME_CN, 'Group': S['HERO'], 'IsHide': '1',
        'DK_HeadIcon': DK_HEAD, 'DK_Fullbody': DK_FULL, 'DK_Spine': '', 'DK_Model': src06[hc['DK_Model']], 'DK_HeroCard': DK_CARD,
        'ObtainItemID': ITEM, 'PropType': '', 'PropNum': '', 'Power': '', 'buff备注': '',
        'DK_CollectIcon': src06[hc['DK_CollectIcon']], 'CollectTxt': src06[hc['CollectTxt']], 'DK_SkinListFrame': src06[hc['DK_SkinListFrame']],
        'DK_Video': DK_VIDEO})])

    # Item：克隆 5303603；获取跳转先空（活动没开，不新建 ItemObtain）
    append('Item__Item.tsv', [clone('Item__Item.tsv', '5303603', {
        'ID': ITEM, 'Name': NAME_CN, 2: f'26圣诞传说换装；永久解锁；无属性（Base {BASE}）', 'Desc': f'使用后可永久解锁皮肤：{NAME_CN}。',
        'UseParameter': f'{SID}|-1', 'ObtainID': '', 'DK_Icon': DK_HEAD})])

    # 排行卡取景：照 101706 的值
    rc = getrow('Hero__HeroSkinRankCard.tsv', BASE)
    append('Hero__HeroSkinRankCard.tsv', ['\t'.join([SID, NAME_CN] + rc[2:])])

    # 配色行暂存（不进 df）；颜色初定
    staged = [
        '\t'.join([BASE, BASE, '0', 'TXT_HeroSkinChroma_Original', S['BASE_COLOR'][0], S['BASE_COLOR'][1], '', 'TXT_HeroSkinChroma_Original_UnlockHint']),
        '\t'.join([SID, BASE, '1', f'TXT_HeroSkinChroma_{SID}', S['COLOR'][0], S['COLOR'][1], '', f'TXT_HeroSkinChroma_{SID}_UnlockHint']),
    ]
    os.makedirs(S['STAGE_DIR'], exist_ok=True)
    io.open(os.path.join(S['STAGE_DIR'], 'chroma_rows_staged.tsv'), 'w', encoding='utf-8', newline='').write('\n'.join(staged) + '\n')

    # 礼包 / 活动 / 奖励
    append('Pack__Pack.tsv', [clone('Pack__Pack.tsv', '2081007', {
        'ID': PACK, 2: f'26圣诞-{PACK_CN}（传说换装{SID}，活动直购位{AO}）', 'Content': RW,
        'Head': DK_HEAD, 'Icon': DK_HEAD, 'RoleImg': DK_PACK_VIDEO, 'MainBg': DK_PACK_COVER,
        'Name': PACK_CN, 'Tag': '2300%', 'Priority': S['PACK_PRI']})])
    append('ActvOnline__ActvOnline.tsv', [clone('ActvOnline__ActvOnline.tsv', '106153', {
        'ID': AO, 1: f'26圣诞-{PACK_CN}直购位（传说换装{SID}，iGame后台上线，阶段待定）', 'ActvName': PACK_CN,
        'ActvIcon': DK_HEAD, 'ActvImg': DK_PACK_COVER, 'GroupId': '10024', 'Priority': S['AO_PRI'],
        'ActivityBoundPacks': PACK})])
    note = f'26圣诞-{PACK_CN}{PACK}'
    rw = []
    for i, (src_row, item, nm, num) in enumerate([('16191115', ITEM, NAME_CN, '1'), ('16191118', '1002', '钻石', '25000'), ('16191119', '2022', '100 VIP点数', '250')]):
        rid = str(RW_ROW0 + i)
        rw.append(clone('Reward__Reward.tsv', src_row, {'ID': rid, 'RewardID': RW, 'ItemID': item, 4: nm, 'MinNum': num, 11: note, 'DisplayOrder': rid}))
    append('Reward__Reward.tsv', rw)



# 两个累充白名单追加新礼包号
def add_pack(old):
    ids = [x for x in old.split('|') if x]
    new = [S['PACK'] for S in SETS]
    assert not set(new) & set(ids) and '5826522' in ids, old[:60]
    return old.rstrip('|') + '|' + '|'.join(new)


for ao in ('10072154', '10072158'):
    setcell('ActvOnline__ActvOnline.tsv', ao, 'RechargePointPackWhitelist', add_pack)

# Text
sys.path.insert(0, HERE)
from samira_chroma_i18n import build
append(os.path.join('i18n', 'Text__Text.tsv'), build(read(os.path.join('i18n', 'Text__Text.tsv')), SETS))

if DRY:
    print('dry-run')
else:
    for rel, t in out.items():
        io.open(os.path.join(TSV, rel), 'w', encoding='utf-8', newline='').write(t)
    print('written', len(out))
