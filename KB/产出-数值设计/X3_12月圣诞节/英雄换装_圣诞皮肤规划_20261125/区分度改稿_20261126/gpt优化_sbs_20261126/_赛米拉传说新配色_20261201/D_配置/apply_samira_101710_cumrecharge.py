# -*- coding: utf-8 -*-
"""赛米拉传说新配色「酒红蔷薇」101710 / 5301710 正式入库 + 接圣诞挚礼全程累充 10072147（2026-12-01 夜新拍板）。
- 不做私密皮，不做 $49.99 直购（不写入 Pack 2081009 / ActvOnline 106155 / Reward 826844 及白名单）
- HeroSkin 101710 / Item 5301710 / ItemObtain 965272 / HeroSkinRankCard 101710 / HeroSkinChroma (101706+101710) 正式进表
- Reward 98222293 (seq 98601354): 5304704 -> 5301710
- ActvOnline 10072147 + TXT_ActvOnline_ActvDesc_10072147: 去掉艾琳娜/私密，改为赛米拉限定换装「酒红蔷薇」
- 不碰黑五 100657 / 66059 / 101920，不碰爱莉希雅 104010
"""
import io, os, sys

WT = sys.argv[1]
TSV = os.path.join(WT, 'gdconfig', 'tsv')
out = {}

# 16 languages order: cn, en, sp, fr, id, de, kr, zh, ru, ua, jp, it, pl, po, tr, th
CH_101710 = [
    '酒红蔷薇', 'Burgundy Rose', 'Rosa Borgoña', 'Rose Bordeaux',
    'Mawar Burgundy', 'Burgunderrose', '버건디 로즈', '酒紅薔薇',
    'Бордовая роза', 'Бордова троянда', 'ワインレッドの薔薇', 'Rosa Borgogna',
    'Burgundowa Róża', 'Rosa Borgonha', 'Bordo Gül', 'กุหลาบเบอร์กันดี',
]

PAREN = [
    ('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'),
    (' (', ')'), (' (', ')'), (' (', ')'), ('（', '）'),
    (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'),
    (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'),
]

# ActvDesc for 10072147 (using official 16-lang Samira name + Burgundy Rose)
ACTV_DESC_10072147 = [
    '累计充值，赢取赛米拉限定换装「酒红蔷薇」！',
    'Accumulate top-ups to win Samira\'s limited outfit "Burgundy Rose"!',
    '¡Acumula recargas para ganar el atuendo limitado de Samira "Rosa Borgoña"!',
    'Cumulez les recharges pour gagner la tenue limitée de Samira « Rose Bordeaux » !',
    'Kumpulkan isi ulang untuk memenangkan busana terbatas Semira "Mawar Burgundy"!',
    'Sammle Aufladungen, um Samiras limitiertes Outfit „Burgunderrose“ zu gewinnen!',
    '누적 충전하고 세밀라의 한정 의상 「버건디 로즈」를 획득하세요!',
    '累計儲值，贏取賽米拉限定換裝「酒紅薔薇」！',
    'Накапливайте пополнения и получите лимитированный наряд Самиры «Бордовая роза»!',
    'Накопичуйте поповнення та отримайте лімітоване вбрання Саміри «Бордова троянда»!',
    '累計チャージでサミラの限定着せ替え「ワインレッドの薔薇」を手に入れよう！',
    'Accumula ricariche per vincere l\'abito limitato di Samira "Rosa Borgogna"!',
    'Zbieraj doładowania, aby zdobyć limitowany strój Samiry „Burgundowa Róża”!',
    'Acumule recargas para ganhar o traje limitado de Samira "Rosa Borgonha"!',
    'Yüklemeleri biriktir ve Samira\'nın sınırlı kıyafeti "Bordo Gül"ü kazan!',
    'สะสมยอดเติมเงินเพื่อรับชุดลิมิเต็ดของซามิรา "กุหลาบเบอร์กันดี"!',
]

# UnlockHint for 101710: 通过圣诞挚礼活动获取 (using official ActvName_10072147)
UNLOCK_HINT_101710 = [
    '通过圣诞挚礼活动获取',
    'Available in the Christmas Treasured Gifts event.',
    'Disponible en el evento Regalos Preciados de Navidad.',
    'Disponible lors de l\'événement Présents Précieux de Noël.',
    'Tersedia di acara Hadiah Berharga Natal.',
    'Im Event „Weihnachts-Kostbarkeiten“ erhältlich.',
    '크리스마스 특별 선물 이벤트에서 획득할 수 있습니다.',
    '通過聖誕摯禮活動獲取',
    'Доступно в событии «Дары Рождества».',
    'Доступно в події «Дари Різдва».',
    '「クリスマス特別ギフト」イベントで入手できます。',
    'Disponibile nell\'evento Doni Preziosi di Natale.',
    'Dostępne w wydarzeniu Skarby Bożego Narodzenia.',
    'Disponível no evento Presentes Preciosos de Natal.',
    'Noel Özel Hediyeleri etkinliğinden edinilebilir.',
    'รับได้จากกิจกรรมของขวัญล้ำค่าคริสต์มาส',
]

# UnlockHint for 101706 original: 通过圣诞福箱活动获取 (using official ActvName_10072142)
UNLOCK_HINT_101706 = [
    '通过圣诞福箱活动获取',
    'Available in the Christmas Lucky Box event.',
    'Disponible en el evento Caja de la Suerte de Navidad.',
    'Disponible lors de l\'événement Boîte Chance de Noël.',
    'Tersedia di acara Kotak Keberuntungan Natal.',
    'Im Event „Weihnachts-Glücksbox“ erhältlich.',
    '크리스마스 행운 상자 이벤트에서 획득할 수 있습니다.',
    '通過聖誕福箱活動獲取',
    'Доступно в событии «Счастливый сундук Рождества».',
    'Доступно в події «Щасливий сундук Різдва».',
    '「クリスマスラッキーボックス」イベントで入手できます。',
    'Disponibile nell\'evento Scatola Fortunata di Natale.',
    'Dostępne w wydarzeniu Skrzynia Szczęścia Bożego Narodzenia.',
    'Disponível no evento Caixa da Sorte de Natal.',
    'Noel Şans Kutusu etkinliğinden edinilebilir.',
    'รับได้จากกิจกรรมกล่องนำโชคคริสต์มาส',
]


def read(rel):
    return out.get(rel) if rel in out else io.open(os.path.join(TSV, rel), encoding='utf-8', newline='').read()


def hdr_idx(lines):
    for key in ('ID', 'SkinID'):
        hits = [i for i, l in enumerate(lines[:300]) if l.split('\t', 1)[0] == key]
        if hits:
            return max(hits)
    raise RuntimeError('header not found')


def colmap(rel):
    lines = read(rel).split('\n')
    return {n: j for j, n in enumerate(lines[hdr_idx(lines)].split('\t')) if n}


def getrow(rel, key, keycol=0):
    lines = read(rel).split('\n')
    hi = hdr_idx(lines)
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


def append_rows(rel, rows, keycol=0):
    t = read(rel)
    assert t.endswith('\n') and '\r' not in t, f'line ending error in {rel}'
    istext = rel.endswith('Text__Text.tsv')
    keys = set()
    for l in t.split('\n'):
        p = l.split('\t')
        if len(p) > keycol:
            keys.update(p[keycol].split('|') if istext else [p[keycol]])
    for r in rows:
        assert '\r' not in r, rel
        k = r.split('\t')[keycol]
        for kk in (k.split('|') if istext else [k]):
            assert kk not in keys, f'duplicate key in {rel}: {kk}'
            keys.add(kk)
    out[rel] = t + ''.join(r + '\n' for r in rows)
    print(f'APPEND {rel}: +{len(rows)}')


def replace_row(rel, match_prefix, transform):
    t = read(rel)
    assert '\r' not in t, f'CRLF in {rel}'
    lines = t.split('\n')
    idxs = [i for i, l in enumerate(lines) if l.startswith(match_prefix)]
    assert len(idxs) == 1, (rel, match_prefix, idxs)
    idx = idxs[0]
    f = lines[idx].split('\t')
    new_f = transform(f)
    assert len(new_f) == len(f), (rel, len(new_f), len(f))
    lines[idx] = '\t'.join(new_f)
    out[rel] = '\n'.join(lines)
    print(f'UPDATE {rel}: line {idx + 1} ({match_prefix.strip()})')


def existing_text(text_str, key):
    for l in text_str.split('\n'):
        f = l.split('\t')
        if key in f[0].split('|'):
            v = f[3:19]
            assert len(v) == 16 and all(v), key
            return v
    raise KeyError(key)


def make_text_row(key, vals, width=28):
    assert len(vals) == 16 and all(v and '\t' not in v and '\n' not in v and '\r' not in v for v in vals), key
    esc = ['"' + v.replace('"', '""') + '"' if '"' in v else v for v in vals]
    f = [key, 'AI', ''] + esc
    return '\t'.join(f + [''] * (width - len(f)))


def item_desc_16(name16):
    return [
        f'使用后可永久解锁皮肤：{name16[0]}。',
        f'Permanently unlocks the skin: {name16[1]}.',
        f'Desbloquea permanentemente la apariencia: {name16[2]}.',
        f'Débloque définitivement l’apparence : {name16[3]}.',
        f'Membuka skin secara permanen: {name16[4]}.',
        f'Schaltet den Skin dauerhaft frei: {name16[5]}.',
        f'스킨을 영구적으로 해제합니다: {name16[6]}.',
        f'使用後可永久解鎖皮膚：{name16[7]}。',
        f'Навсегда открывает облик: {name16[8]}.',
        f'Назавжди відкриває образ: {name16[9]}.',
        f'スキン「{name16[10]}」を永久に解放します。',
        f'Sblocca permanentemente la skin: {name16[11]}.',
        f'Odblokowuje na stałe skórkę: {name16[12]}.',
        f'Desbloqueia permanentemente a aparência: {name16[13]}.',
        f'Şu kostümü kalıcı olarak açar: {name16[14]}.',
        f'ปลดล็อกสกินถาวร: {name16[15]}',
    ]


SID = '101710'
BASE = '101706'
ITEM = '5301710'
OBTAIN_ID = '965272'
NAME_CN = '霜银·赛米拉（酒红蔷薇）'

# 1. Hero__HeroSkin.tsv
src06 = getrow('Hero__HeroSkin.tsv', BASE)
hc = colmap('Hero__HeroSkin.tsv')
append_rows('Hero__HeroSkin.tsv', [clone('Hero__HeroSkin.tsv', '103603', {
    'ID': SID,
    '备注': '节庆-26圣诞-传说换装-酒红蔷薇（Chroma Base=101706，只换外观无属性，圣诞挚礼10072147 $800大奖）',
    'Name': NAME_CN,
    'Group': '1017',
    'IsHide': '1',
    'DK_HeadIcon': 'DK_Img_C_H_17_Skin10',
    'DK_Fullbody': 'DK_Role_F_17_Skin10',
    'DK_Spine': '',
    'DK_Model': src06[hc['DK_Model']],
    'DK_HeroCard': 'DK_Role_C_17_Skin10',
    'ObtainItemID': ITEM,
    'PropType': '',
    'PropNum': '',
    'Power': '',
    'buff备注': '',
    'DK_CollectIcon': src06[hc['DK_CollectIcon']],
    'CollectTxt': src06[hc['CollectTxt']],
    'DK_SkinListFrame': src06[hc['DK_SkinListFrame']],
    'DK_Video': 'DK_video_samira_skin10_entrance_sbs',
})])

# 2. ItemObtain__ItemObtain.tsv (clone 101920 -> 965272 pointing to 10072147)
append_rows('ItemObtain__ItemObtain.tsv', [clone('ItemObtain__ItemObtain.tsv', '101920', {
    'ID': OBTAIN_ID,
    1: '26圣诞-圣诞挚礼(霜银·赛米拉·酒红蔷薇，克隆101920，禁止跳黑五)',
    'Sort': '1008',
    'Value': '10072147',
    'ObtainIcon': 'DK_img_Activity_ice_Christmas_icon_2',
    'ObtainName': '圣诞挚礼',
    'ObtainDesc': '通过活动获取',
})])

# 3. Item__Item.tsv (clone 5303603 -> 5301710)
append_rows('Item__Item.tsv', [clone('Item__Item.tsv', '5303603', {
    'ID': ITEM,
    'Name': NAME_CN,
    2: '26圣诞传说换装；永久解锁；无属性（Base 101706；圣诞挚礼10072147）',
    'Desc': f'使用后可永久解锁皮肤：{NAME_CN}。',
    'UseParameter': f'{SID}|-1',
    'ObtainID': OBTAIN_ID,
    'ObtainTips': '通过活动获取',
    'DK_Icon': 'DK_Img_C_H_17_Skin10',
})])

# 4. Hero__HeroSkinRankCard.tsv (copy 101706)
rc = getrow('Hero__HeroSkinRankCard.tsv', BASE)
append_rows('Hero__HeroSkinRankCard.tsv', ['\t'.join([SID, NAME_CN] + rc[2:])])

# 5. Hero__HeroSkinChroma.tsv (formally write 101706 Sort0 + 101710 Sort1 using 配色hex.md measured values)
chroma_rows = [
    '\t'.join([BASE, BASE, '0', 'TXT_HeroSkinChroma_Original', '#1E2758', '#DCE1EF', '', f'TXT_HeroSkinChroma_{BASE}_UnlockHint']),
    '\t'.join([SID, BASE, '1', f'TXT_HeroSkinChroma_{SID}', '#5C0F27', '#E6A196', '', f'TXT_HeroSkinChroma_{SID}_UnlockHint']),
]
append_rows('Hero__HeroSkinChroma.tsv', chroma_rows)

# 6. Reward__Reward.tsv: RewardID 98222293 (seq 98601354) 5304704 -> 5301710
rcm = colmap('Reward__Reward.tsv')
def update_reward(f):
    assert f[rcm['RewardID']] == '98222293' and f[rcm['ItemID']] == '5304704', f
    f[rcm['ItemID']] = ITEM
    f[4] = NAME_CN
    f[11] = '26圣诞-圣诞挚礼·赛米拉传说换装酒红蔷薇$800'
    return f
replace_row('Reward__Reward.tsv', '98601354\t98222293\t', update_reward)

# 7. ActvOnline__ActvOnline.tsv: 10072147 remove Elena/Intimate wording
acm = colmap('ActvOnline__ActvOnline.tsv')
def update_ao(f):
    assert f[acm['ID']] == '10072147' and f[acm['ActvImg']] == 'DK_img_Activity_xmas_cumrecharge_scene', f[:25]
    f[1] = '26圣诞第1包-圣诞挚礼（全程12-08至01-07；独立$800累充大奖：赛米拉传说换装·酒红蔷薇 101710/5301710）'
    f[acm['ActvDesc']] = ACTV_DESC_10072147[0]
    return f
replace_row('ActvOnline__ActvOnline.tsv', '10072147\t', update_ao)

# 8. i18n/Text__Text.tsv
text_rel = os.path.join('i18n', 'Text__Text.tsv')
text_raw = read(text_rel)

# 8a. Update standalone TXT_ActvOnline_ActvDesc_10072147
def update_actv_desc_text(f):
    assert f[0] == 'TXT_ActvOnline_ActvDesc_10072147', f[0]
    width = len(f)
    esc = ['"' + v.replace('"', '""') + '"' if '"' in v else v for v in ACTV_DESC_10072147]
    nf = [f[0], 'AI', ''] + esc + [''] * (width - 19)
    return nf
replace_row(text_rel, 'TXT_ActvOnline_ActvDesc_10072147\t', update_actv_desc_text)

# 8b. Append new 9 rows (all 16 languages)
base_name16 = existing_text(text_raw, f'TXT_HeroSkin_Name_{BASE}')
assert base_name16[0] == '霜银·赛米拉', base_name16[0]
name16 = [base_name16[i] + PAREN[i][0] + CH_101710[i] + PAREN[i][1] for i in range(16)]
collect16 = existing_text(text_raw, f'TXT_HeroSkin_CollectTxt_{BASE}')
obtain_tips16 = existing_text(text_raw, 'TXT_Item_ObtainTips_5304704')
actv_name_10072147_16 = existing_text(text_raw, 'TXT_ActvOnline_ActvName_10072147')
obtain_desc_965271_16 = existing_text(text_raw, 'TXT_ItemObtain_ObtainDesc_965271')

new_text_rows = [
    make_text_row(f'TXT_HeroSkin_Name_{SID}|TXT_Item_Name_{ITEM}', name16),
    make_text_row(f'TXT_HeroSkin_CollectTxt_{SID}', collect16),
    make_text_row(f'TXT_Item_Desc_{ITEM}', item_desc_16(name16)),
    make_text_row(f'TXT_Item_ObtainTips_{ITEM}', obtain_tips16),
    make_text_row(f'TXT_HeroSkinChroma_{BASE}_UnlockHint', UNLOCK_HINT_101706),
    make_text_row(f'TXT_HeroSkinChroma_{SID}', CH_101710),
    make_text_row(f'TXT_HeroSkinChroma_{SID}_UnlockHint', UNLOCK_HINT_101710),
    make_text_row(f'TXT_ItemObtain_ObtainName_{OBTAIN_ID}', actv_name_10072147_16),
    make_text_row(f'TXT_ItemObtain_ObtainDesc_{OBTAIN_ID}', obtain_desc_965271_16),
]
append_rows(text_rel, new_text_rows)

# Write all modified tsv files
for rel, content in out.items():
    io.open(os.path.join(TSV, rel), 'w', encoding='utf-8', newline='').write(content)
print(f'DONE: wrote {len(out)} tsv files.')
