# -*- coding: utf-8 -*-
"""圣诞返场换装 5 套 + 凌霜换装直购（活动 C）落表（2026-11-30，配置 agent D）。
用法：python reprise_config.py <worktree根> [--dry-run]
只追加物理行，写前断言新 key 未占用、列数=模板行；按表头英文名定位列。
- HeroSkin ×5 克隆 103603（哈妮黑金），IsHide=1，属性三列+buff备注清空（用户 11-30 拍板）。
- Item ×5 克隆 5303603，ObtainID 空（获取途径待定），ObtainTips=暂无获取渠道。
- HeroSkinChroma 行**不在本脚本写入 df**：配色珠渲染整组 series 不看 ShowReq（UIHeroInfo.Chroma.cs:101-103），
  一加就在原皮卡上露出；改为生成 chroma_rows_staged.tsv，上线时再追加（=临时隐藏开关）。
- 活动 C：Pack 2081008 / ActvOnline 106154 / Reward 826843 克隆 2081007/106153/826181；Reward 先只放皮肤一行，
  其余内容（圣诞鉴藏箱/钻石/VIP）待数值定。
"""
import io, os, sys

WT = sys.argv[1]
DRY = '--dry-run' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(WT, 'gdconfig', 'tsv')
out = {}

def read(rel):
    return out.get(rel) or io.open(os.path.join(TSV, rel), encoding='utf-8', newline='').read()

def hdr(lines):
    return max(i for i, l in enumerate(lines[:300]) if l.split('\t', 1)[0] == 'ID')

def clone(rel, key, sets, keycol=0):
    lines = read(rel).split('\n')
    hi = hdr(lines)
    cm = {n: j for j, n in enumerate(lines[hi].split('\t')) if n}
    hits = [l for l in lines[hi + 1:] if len(l.split('\t')) > keycol and l.split('\t')[keycol] == key]
    assert len(hits) >= 1, (rel, key)
    f = hits[0].split('\t')
    for k, v in sets.items():
        j = k if isinstance(k, int) else cm[k]
        assert j < len(f), (rel, k)
        f[j] = v
    return '\t'.join(f)

def append(rel, rows, keycol=0):
    t = read(rel)
    assert t.endswith('\n')
    keys = set()
    for l in t.split('\n'):
        p = l.split('\t')
        if len(p) > keycol:
            keys.update(p[keycol].split('|') if rel.endswith('Text__Text.tsv') else [p[keycol]])
    for r in rows:
        k = r.split('\t')[keycol]
        for kk in (k.split('|') if rel.endswith('Text__Text.tsv') else [k]):
            assert kk not in keys, (rel, kk)
            keys.add(kk)
    out[rel] = t + ''.join(r + '\n' for r in rows)
    print(rel, '+', len(rows))

# 编号（规格文档「定号结果」）
SETS = [
    # sid, hero, short, base, code, item, cn_chroma, base_name_cn, model, collect(dk,txt,frame)
    ('104305', '1043', '43', '104301', 'frost_skin05', '5304305', '圣夜松翠', '金绣旗袍·凌霜', 'DK_Role_M_43', ('DK_img_heros_card_skin_title3', '史诗', 'DK_img_heros_card_skin_bg3')),
    ('104504', '1045', '45', '104502', 'luna_skin04', '5304504', '霜夜星穹', '月下花魁·露娜', 'DK_Role_M_45', ('DK_img_heros_card_skin_title3', '史诗', 'DK_img_heros_card_skin_bg3')),
    ('104206', '1042', '42', '104205', 'nightrose_skin06', '5304206', '圣夜绯绒', '蓝宝石女公爵·夜玫瑰', 'DK_Role_M_42', ('DK_img_heros_card_skin_title3', '史诗', 'DK_img_heros_card_skin_bg3')),
    ('103003', '1030', '30', '103001', 'fletcher_skin03', '5303003', '霜夜雪莓', '糖杖小红帽·弗莱彻', 'DK_Role_RedHat', ('DK_img_heros_card_skin_title2', '传说', 'DK_img_heros_card_skin_bg2')),
    ('103004', '1030', '30', '103001', 'fletcher_skin04', '5303004', '曜夜甜心', '糖杖小红帽·弗莱彻', 'DK_Role_RedHat', ('DK_img_heros_card_skin_title2', '传说', 'DK_img_heros_card_skin_bg2')),
]
COLORS = {'104305': ('#124836', '#D4AF5E'), '104504': ('#2C4570', '#D9C08A'), '104206': ('#6E0A14', '#E3C08A'),
          '103003': ('#2A78B8', '#F4F7FB'), '103004': ('#17100F', '#D9AE55')}  # B 定稿 + 协调改 103004 副色为金（11-30）
BASE_COLORS = {'104301': ('#652120', '#FFFFFF'), '104502': ('#F3EAE8', '#891416'), '104205': ('#0E204F', '#D6D2D4'),
               '103001': ('#BE1D1D', '#ECE7E0')}  # B 实测原皮色（11-30）

hs, items, chroma, sort_by_base = [], [], [], {}
for sid, hero, short, base, code, item, cname, bname, model, (cdk, ctxt, cframe) in SETS:
    n = sid[-2:]
    name = f'{bname}（{cname}）'
    hs.append(clone('Hero__HeroSkin.tsv', '103603', {
        'ID': sid, '备注': f'26圣诞-返场换装-{cname}（Chroma Base={base}，只换外观无属性）', 'Name': name, 'Group': hero, 'IsHide': '1',
        'DK_HeadIcon': f'DK_Img_C_H_{short}_Skin{n}', 'DK_Fullbody': f'DK_Role_F_{short}_Skin{n}', 'DK_Spine': '',
        'DK_Model': model, 'DK_HeroCard': f'DK_Role_C_{short}_Skin{n}', 'ObtainItemID': item,
        'PropType': '', 'PropNum': '', 'Power': '', 'buff备注': '',
        'DK_CollectIcon': cdk, 'CollectTxt': ctxt, 'DK_SkinListFrame': cframe, 'DK_Video': f'DK_video_{code}_entrance_sbs'}))
    items.append(clone('Item__Item.tsv', '5303603', {
        'ID': item, 'Name': name, 2: f'26圣诞返场换装；永久解锁；无属性（Base {base}）', 'Desc': f'使用后可永久解锁皮肤：{name}。',
        'UseParameter': f'{sid}|-1', 'ObtainID': '', 'ObtainTips': '暂无获取渠道', 'DK_Icon': f'DK_Img_C_H_{short}_Skin{n}'}))
    sort_by_base[base] = sort_by_base.get(base, 0) + 1
    chroma.append((base, sid, sort_by_base[base]))

append('Hero__HeroSkin.tsv', hs)
append('Item__Item.tsv', items)

# 换装行暂存（不进 df）
staged = []
for base in ['104301', '104502', '104205', '103001']:
    c1, c2 = BASE_COLORS[base]
    staged.append('\t'.join([base, base, '0', 'TXT_HeroSkinChroma_Original', c1, c2, '', 'TXT_HeroSkinChroma_Original_UnlockHint']))
for base, sid, sort in chroma:
    c1, c2 = COLORS[sid]
    staged.append('\t'.join([sid, base, str(sort), f'TXT_HeroSkinChroma_{sid}', c1, c2,
                             'DK_video_frost_skin05_chroma_transition_sbs' if sid == '104305' else '', f'TXT_HeroSkinChroma_{sid}_UnlockHint']))
io.open(os.path.join(HERE, 'chroma_rows_staged.tsv'), 'w', encoding='utf-8', newline='').write('\n'.join(staged) + '\n')
print('staged chroma rows', len(staged))

# 活动 C 骨架
append('Pack__Pack.tsv', [clone('Pack__Pack.tsv', '2081007', {
    'ID': '2081008', 2: '26圣诞-圣夜松翠换装礼包（凌霜换装104305，活动直购位106154）', 'Content': '826843',
    'Head': 'DK_Img_C_H_43_Skin05', 'Icon': 'DK_Img_C_H_43_Skin05', 'RoleImg': 'DK_video_skin_pack_frost_xmaspine',
    'MainBg': 'DK_img_skin_pack_frost_xmaspine_cover', 'BottomBg': 'DK_img_skin_pack_frost_xmaspine_frame',
    'Name': '圣夜松翠换装礼包', 'Tag': '', 'Priority': '1008'})])
append('ActvOnline__ActvOnline.tsv', [clone('ActvOnline__ActvOnline.tsv', '106153', {
    'ID': '106154', 1: '26圣诞-圣夜松翠换装礼包直购位（凌霜换装104305，iGame后台上线，时间待定）', 'ActvName': '圣夜松翠换装礼包',
    'ActvIcon': 'DK_Img_C_H_43_Skin05', 'ActvImg': 'DK_img_skin_pack_frost_xmaspine_cover', 'GroupId': '', 'Priority': '1009',
    'ActivityBoundPacks': '2081008'})])
append('Reward__Reward.tsv', [clone('Reward__Reward.tsv', '16191115', {
    'ID': '16191120', 'RewardID': '826843', 'ItemID': '5304305', 4: '金绣旗袍·凌霜（圣夜松翠）', 11: '26圣诞-圣夜松翠换装礼包2081008',
    'DisplayOrder': '16191120'})])

# Text
sys.path.insert(0, HERE)
from reprise_i18n import build
append(os.path.join('i18n', 'Text__Text.tsv'), build())

if DRY:
    print('dry-run')
else:
    for rel, t in out.items():
        io.open(os.path.join(TSV, rel), 'w', encoding='utf-8', newline='').write(t)
    print('written', len(out))
