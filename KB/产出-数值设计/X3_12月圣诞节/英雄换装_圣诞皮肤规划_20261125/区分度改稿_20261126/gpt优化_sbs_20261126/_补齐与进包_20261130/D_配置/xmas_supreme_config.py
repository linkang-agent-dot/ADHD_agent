# -*- coding: utf-8 -*-
"""圣诞双至尊皮肤配置落表脚本（2026-11-30，配置 agent D）。
用法：python xmas_supreme_config.py <worktree根> [--dry-run]
只做物理行追加（不经 csv.writer 回写），写前断言新 ID 未占用、列数与模板行一致；不改任何已有行。
编号真源：../规格与分工.md。
"""
import io, os, sys

WT = sys.argv[1]
DRY = '--dry-run' in sys.argv
TSV = os.path.join(WT, 'gdconfig', 'tsv')

def read(rel):
    return io.open(os.path.join(TSV, rel), encoding='utf-8', newline='').read()

def header_and_rows(text):
    lines = text.split('\n')
    hi = max(i for i, l in enumerate(lines[:300]) if l.split('\t', 1)[0] == 'ID')  # 取最后一个 ID 行=英文字段名行
    return lines, hi

def find_line(lines, key):
    hits = [l for l in lines if l.split('\t', 1)[0] == key]
    assert len(hits) == 1, (key, len(hits))
    return hits[0]

def colmap(lines, hi):
    return {n: j for j, n in enumerate(lines[hi].split('\t')) if n}

out = {}
def append_rows(rel, newrows, unique_key=True):
    text = out.get(rel) or read(rel)
    lines = text.split('\n')
    firsts = set(l.split('\t', 1)[0] for l in lines)
    for r in newrows:
        k = r.split('\t', 1)[0]
        if unique_key:
            assert k not in firsts, f'{rel}: {k} 已占用'
        firsts.add(k)
    assert text.endswith('\n')
    out[rel] = text + ''.join(r + '\n' for r in newrows)
    print(f'{rel}: +{len(newrows)}')

def clone(rel, tmpl_key, sets, by_name=True):
    text = out.get(rel) or read(rel)
    lines, hi = header_and_rows(text)
    cm = colmap(lines, hi)
    f = find_line(lines, tmpl_key).split('\t')
    for k, v in sets.items():
        j = cm[k] if (by_name and not isinstance(k, int)) else k
        assert j < len(f), (rel, k, j, len(f))
        f[j] = v
    return '\t'.join(f)

# ---------------- 编号 ----------------
HEROES = {
    'samira': dict(hero='1017', short='17', model='DK_Role_Bartender', prop='220002', buff='射手攻击 <color=#82b03d>{0}</color>',
                   cn='赛米拉', legend='101706', sup='101707', chroma=['101708', '101709'],
                   item_legend='5301706', item_chroma=['5301708', '5301709'], item_comp='5301711', item_frame='5301712',
                   frame_id='10234', titles=['349', '350', '351'], title_items=['82069', '82070', '82071'],
                   rank=('1.211', '-34.4', '142.3'), interact_ids=['67', '68', '69'],
                   base_color=('#C9D7E8', '#FFFFFF'), chroma_color=[('#9B1623', '#E7BC52'), ('#151822', '#F0C35A')]),
    'elysia': dict(hero='1040', short='40', model='DK_Role_M_40', prop='220003', buff='斗士攻击 <color=#82b03d>{0}</color>',
                   cn='爱莉希雅', legend='104006', sup='104007', chroma=['104008', '104009'],
                   item_legend='5304006', item_chroma=['5304008', '5304009'], item_comp='5304011', item_frame='5304012',
                   frame_id='10235', titles=['352', '353', '354'], title_items=['82072', '82073', '82074'],
                   rank=('1.211', '34.6', '74.4'), interact_ids=['70', '71', '72'],
                   base_color=('#A9DCF2', '#FFFFFF'), chroma_color=[('#171825', '#B77BFF'), ('#0D4A37', '#F0CA6C')]),
}
SKINNO = lambda sid: sid[-2:]  # 101706 -> 06
SHOWREQ = '"{""Op"":""ge"",""Typ"":""player_level"",""Val"":10}"'

# 名字（cn）
NAMES = {
    '101706': '霜银·赛米拉', '101707': '圣夜狂猎女王·赛米拉·至尊', '101708': '圣夜绯骑·赛米拉·至尊', '101709': '曜夜猎王·赛米拉·至尊',
    '104006': '冬日公主·爱莉希雅', '104007': '永冬女神·爱莉希雅·至尊', '104008': '极夜星冕·爱莉希雅·至尊', '104009': '圣夜翡翠·爱莉希雅·至尊',
}
SUPNAME = {'samira': '圣夜狂猎女王', 'elysia': '永冬女神'}
CHROMANAME = {'101708': '圣夜绯骑', '101709': '曜夜猎王', '104008': '极夜星冕', '104009': '圣夜翡翠'}
LEGENDSHORT = {'101706': '霜银', '104006': '冬日公主'}
PLATE_PREFIX = {'samira': '狂猎', 'elysia': '永冬'}
FRAME_NAME = {'samira': '狂猎冠环', 'elysia': '永冬霜环'}
TIERS = [('radiant', '璀璨', '2000'), ('gold', '黄金', '1000'), ('silver', '白银', '500')]

hs_rows, item_rows, title_rows, frame_rows, chroma_rows, rank_rows, hci_rows = [], [], [], [], [], [], []
for ch, h in HEROES.items():
    s = h['short']
    sup = h['sup']
    sup_block = {
        'DK_CollectIcon': f'DK_img_heros_card_skin_title_supreme_{ch}', 'CollectTxt': '至尊',
        'DK_SkinListFrame': f'DK_img_heros_card_skin_frame_{ch}_{sup}',
        'DK_Background': f'DK_img_heros_card_skin_bg_{ch}_{sup}',
        'DK_InteractDrinkLockedFirstFrame': f'DK_img_heroclub_{ch}_{sup}_interact_drink_locked_firstframe',
        'DK_InteractWhisperLockedFirstFrame': f'DK_img_heroclub_{ch}_{sup}_interact_whisper_locked_firstframe',
        'DK_InteractIntimateLockedFirstFrame': f'DK_img_heroclub_{ch}_{sup}_interact_intimate_locked_firstframe',
        'DK_InteractBackground': f'DK_img_heroclub_{ch}_{sup}_interact_frame_bg',
        'DK_InteractDrinkVideo': f'DK_video_heroclub_{ch}_{sup}_interact_drink',
        'DK_InteractWhisperVideo': f'DK_video_heroclub_{ch}_{sup}_interact_whisper',
        'DK_InteractIntimateVideo': f'DK_video_heroclub_{ch}_{sup}_interact_intimate',
    }
    def base2d(sid):
        n = SKINNO(sid)
        return {'DK_HeadIcon': f'DK_Img_C_H_{s}_Skin{n}', 'DK_Fullbody': f'DK_Role_F_{s}_Skin{n}', 'DK_Spine': '',
                'DK_Model': h['model'], 'DK_HeroCard': f'DK_Role_C_{s}_Skin{n}', 'Group': h['hero'],
                'PropType': h['prop'], 'buff备注': h['buff'], 'DK_Video': f'DK_video_{ch}_skin{n}_entrance_sbs',
                'Name': NAMES[sid], 'ID': sid}
    # 传说（模板 104702 黑五传说）
    d = base2d(h['legend']); d.update({'备注': f'节庆-26圣诞-传说-{h["cn"]}', 'IsHide': '', 'ObtainItemID': h['item_legend'],
                                      'PropNum': '10000', 'Power': '120000', 'ShowReq': SHOWREQ})
    hs_rows.append(clone('Hero__HeroSkin.tsv', '104702', d))
    # 至尊默认（模板 104703 黑五至尊）
    d = base2d(sup); d.update(sup_block); d.update({'备注': f'节庆-26圣诞-至尊进阶-{h["cn"]}', 'IsHide': '1', 'ObtainItemID': '',
        'PropNum': '15000', 'Power': '180000', 'ShowReq': '', 'AdvanceFromSkinID': h['legend'],
        'AdvanceCost': f'{h["item_comp"]}|{h["item_frame"]}|{h["title_items"][0]}'})
    hs_rows.append(clone('Hero__HeroSkin.tsv', '104703', d))
    # 至尊换装 A/B（模板 104703 + 103603 的 IsHide/道具；三层互动/首帧/边框/背景显式填默认至尊的 DK，代码无 Chroma 回退）
    for k, cid in enumerate(h['chroma']):
        d = base2d(cid); d.update(sup_block); d.update({'备注': f'节庆-26圣诞-至尊换装{"AB"[k]}-{h["cn"]}（Chroma Base={sup}）',
            'IsHide': '1', 'ObtainItemID': h['item_chroma'][k], 'PropNum': '15000', 'Power': '180000', 'ShowReq': SHOWREQ,
            'AdvanceFromSkinID': '', 'AdvanceCost': ''})
        hs_rows.append(clone('Hero__HeroSkin.tsv', '104703', d))

    # ---- Item ----
    item_rows.append(clone('Item__Item.tsv', '5304702', {'ID': h['item_legend'], 'Name': NAMES[h['legend']], 2: '26圣诞节',
        'Desc': f'使用后可获得{h["cn"]}皮肤——{LEGENDSHORT[h["legend"]]}。', 'UseParameter': f'{h["legend"]}|-1',
        'DK_Icon': f'DK_Img_C_H_{s}_Skin06'}))
    for k, cid in enumerate(h['chroma']):
        item_rows.append(clone('Item__Item.tsv', '5303603', {'ID': h['item_chroma'][k], 'Name': NAMES[cid],
            2: f'26圣诞至尊换装；永久解锁；属性同{sup}', 'Desc': f'使用后可永久解锁皮肤：{NAMES[cid]}。',
            'UseParameter': f'{cid}|-1', 'ObtainID': '', 'ObtainTips': '暂无获取渠道', 'DK_Icon': f'DK_Img_C_H_{s}_Skin{SKINNO(cid)}'}))
    nm = SUPNAME[ch]
    item_rows.append(clone('Item__Item.tsv', '5304711', {'ID': h['item_comp'], 'Name': f'{nm}·高级皮肤', 2: '26圣诞节-至尊套装组件',
        'Desc': f'「{nm}·{h["cn"]}」至尊套装组件。获得后自动解锁至尊形态皮肤。', 'UseParameter': f'{sup}|-1',
        'DK_Icon': f'DK_img_hero_supremeset_icon_skin_{ch}'}))
    item_rows.append(clone('Item__Item.tsv', '5304712', {'ID': h['item_frame'], 'Name': f'{nm}·主题头像框', 2: '26圣诞节-至尊套装组件',
        'Desc': f'「{nm}·{h["cn"]}」至尊套装组件。获得后自动解锁主题头像框。', 'UseParameter': f'{h["frame_id"]}|-1',
        'ObtainTips': '暂无获取渠道', 'DK_Icon': f'DK_Img_Player_AvatarFrame_xmas_{ch}_supreme'}))
    for t, (en, cnt, buffv) in enumerate(TIERS):
        pname = f'{PLATE_PREFIX[ch]}·{cnt}冠'
        item_rows.append(clone('Item__Item.tsv', '82043', {'ID': h['title_items'][t], 'Name': f'{pname}（铭牌）', 2: '道具-圣诞节',
            'Desc': f'使用后可获得传说级铭牌。圣诞庆典的荣耀印记，{cnt}档。',
            'UseParameter': f'{h["titles"][t]}|-1', 'ObtainTips': '圣诞活动获取',
            'DK_Icon': f'DK_icon_global_xmastitle_{ch}_{en}'}))
        title_rows.append(clone('PlayerTitle__PlayerTitle.tsv', '132', {'ID': h['titles'][t], 'Name': pname,
            'DK_Icon': f'DK_img_Activity_xmas_title_{ch}_{en}', 'PositionBuff': f'220000,{buffv}|220010,{buffv}',
            'ObtainDesc': '圣诞活动获取', 'DK_SmallIcon': f'DK_icon_global_xmastitle_{ch}_{en}'}))
    frame_rows.append(clone('Personalize__PersonalizeAvatarFrameCfg.tsv', '10099', {'ID': h['frame_id'],
        'ImgRes': f'DK_Img_Player_AvatarFrame_xmas_{ch}_supreme', 'SourceDesc': '圣诞庆典获取', 'Name': FRAME_NAME[ch]}))

    # ---- Chroma（基础行 Sort=0 必须有：HeroSkinChromaData.GetSeries 以自身行为入口）----
    chroma_rows.append('\t'.join([sup, sup, '0', 'TXT_HeroSkinChroma_Original', h['base_color'][0], h['base_color'][1], '',
                                  f'TXT_HeroSkinChroma_{sup}_UnlockHint']))
    for k, cid in enumerate(h['chroma']):
        c1, c2 = h['chroma_color'][k]
        chroma_rows.append('\t'.join([cid, sup, str(k + 1), f'TXT_HeroSkinChroma_{cid}', c1, c2, '', f'TXT_HeroSkinChroma_{cid}_UnlockHint']))

    # ---- RankCard（先照同英雄现役取景，资源进仓后再测算）----
    for sid in [h['legend'], sup] + h['chroma']:
        rank_rows.append('\t'.join([sid, NAMES[sid]] + list(h['rank'])))

    # ---- HeroClubInteract（至尊默认 + 换装都要有专属行，否则穿换装时三层按钮不显示）----
    for k, sid in enumerate([sup] + h['chroma']):
        r = clone('HeroClubInteract__HeroClubInteract.tsv', '62', {'ID': h['interact_ids'][k], 'HeroCfgID': h['hero'], 'DressCfgID': sid})
        r = r.replace('Text_HCI_1047_', f'Text_HCI_{h["hero"]}_')
        hci_rows.append(r)

append_rows('Hero__HeroSkin.tsv', hs_rows)
append_rows('Item__Item.tsv', item_rows)
append_rows('PlayerTitle__PlayerTitle.tsv', title_rows)
append_rows('Personalize__PersonalizeAvatarFrameCfg.tsv', frame_rows)
append_rows('Hero__HeroSkinChroma.tsv', chroma_rows)
append_rows('Hero__HeroSkinRankCard.tsv', rank_rows)
append_rows('HeroClubInteract__HeroClubInteract.tsv', hci_rows)

# ---------------- i18n ----------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmas_supreme_i18n import build_text_rows
append_rows(os.path.join('i18n', 'Text__Text.tsv'), build_text_rows(HEROES, NAMES))

if DRY:
    print('dry-run，不写盘')
else:
    for rel, text in out.items():
        with io.open(os.path.join(TSV, rel), 'w', encoding='utf-8', newline='') as fp:
            fp.write(text)
    print('written', len(out))
