# 第三轮：新卡 1088/1089 表行 + 文本 + 把 P2/P3 所有卡引用改到新卡；背景/拼图回 P1 xmas
import csv, io, re, sys
sys.path.insert(0, 'C:/Users/linkang/AppData/Local/Temp/claude/s/969151208929/scratchpad')
from card_i18n import T
csv.field_size_limit(10**9)
WT = 'D:/X3Worktrees/xmas-monopoly-p2p3-20261210/gdconfig/tsv/'
KB = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/圣诞大富翁P2P3纪念卡_20261210/'
APPLY = '--apply' in sys.argv

class Tab:
    def __init__(s, name):
        s.p = WT + name + '.tsv'
        raw = open(s.p, encoding='utf-8', newline='').read()
        assert '\r\n' not in raw and raw.endswith('\n')
        s.lines = raw[:-1].split('\n')
        s.hdr = s.lines[0].split('\t')
    def idx(s, key, col=0):
        r = [i for i, l in enumerate(s.lines) if (l.split('\t') + [''] * (col + 1))[col] == key]
        return r
    def row(s, key, col=0):
        r = s.idx(key, col); assert len(r) == 1, (s.p, key, r); return s.lines[r[0]].split('\t')
    def set(s, key, row):
        i = s.idx(key); assert len(i) == 1; s.lines[i[0]] = '\t'.join(row)
    def append(s, row):
        assert not s.idx(row[0]), ('dup', s.p, row[0]); s.lines.append('\t'.join(row))
    def save(s):
        if APPLY: open(s.p, 'w', encoding='utf-8', newline='').write('\n'.join(s.lines) + '\n')

def blocks(md):
    txt = open(md, encoding='utf-8').read()
    return [b.strip('\n').split('\n') for b in re.findall(r'```\n(.*?)```', txt, re.S)]

CARDS = [
 dict(tag='P2', cid='1088', grp='1134', item='180115', md=KB + 'P2_弗莱彻/FINAL/接入清单.md', hero='弗莱彻',
      name='炉边的礼物', icon='DK_icon_card_image_xmas_fletcher', old_item='180090', old_name='月下定心',
      voy='8523', ao='10072401', puz='1870', old_note='周年凌霜卡90', stage_grp='98222555', stage_row='98605371',
      rw_ids=range(98605313, 98605371), ex_ids=range(9812671, 9812699), or_grp='138'),
 dict(tag='P3', cid='1089', grp='1135', item='180116', md=KB + 'P3_克利欧佩特拉/FINAL/接入清单.md', hero='克利欧佩特拉',
      name='王后的初雪', icon='DK_icon_card_image_xmas_cleopatra', old_item='180087', old_name='周年私誓',
      voy='8524', ao='10072406', puz='1871', old_note='周年柳柳卡87', stage_grp='98222556', stage_row='98605372',
      rw_ids=range(98605313, 98605371), ex_ids=range(9812671, 9812699), or_grp='139'),
]
MC = Tab('MemorialCard__MemorialCard'); LV = Tab('MemorialCard__MemorialCardLevel'); DL = Tab('Dialogue__Dialogue')
IT = Tab('Item__Item'); TX = Tab('i18n/Text__Text'); RW = Tab('Reward__Reward'); EX = Tab('ActvExchange__ActvExchange')
OR = Tab('ActvVoyage__ActvVoyageOtherReward'); VY = Tab('ActvVoyage__ActvVoyage'); AO = Tab('ActvOnline__ActvOnline')
PZ = Tab('ActvPuzzle__ActvPuzzle')

ref = {'MC': MC.row('1087'), 'DL': DL.row('10850101'), 'IT': IT.row('180114'), 'TX': TX.row('TXT_Item_Name_180114'),
       'RW': RW.row('98601407')}
log = []
for c in CARDS:
    b = blocks(c['md']); assert len(b) == 3, len(b)
    mc, lv, dl = b
    # MemorialCard
    assert len(mc) == 1; r = mc[0].split('\t')
    r += [''] * (len(ref['MC']) - len(r)); assert len(r) == len(ref['MC']), (len(r), len(ref['MC']))
    assert r[0] == c['cid'] and r[9] == c['grp'] and r[2] == c['name']
    assert r[3] == T['TXT_MemorialCard_Desc_' + c['cid']][0], '描述与文本不一致'
    MC.append(r); log.append(('MemorialCard', r[0]))
    # Level
    assert len(lv) == 6
    for l in lv:
        r = l.split('\t'); assert r[2] == c['grp'] and r[0] == c['grp'] + '00' + r[3]; LV.append(r); log.append(('Level', r[0]))
    # Dialogue
    assert len(dl) == 12
    for l in dl:
        r = l.split('\t'); assert len(r) == 11 and r[0].startswith(c['cid'])
        assert r[4] == T['TXT_Dialogue_DialogueTxt_' + r[0]][0], ('对白不一致', r[0])
        r += [''] * (len(ref['DL']) - len(r)); DL.append(r); log.append(('Dialogue', r[0]))
    # Item（复制 180114 整行改 7 列）
    r = list(ref['IT']); r[0] = c['item']; r[1] = c['name'] + '（纪念卡）'; r[2] = f"节庆-26圣诞大富翁{c['tag']}"
    r[3] = T['TXT_Item_Desc_' + c['item']][0]; r[8] = c['cid']; r[11] = '圣诞节活动获取'; r[20] = c['icon']
    assert r[1] == T['TXT_Item_Name_' + c['item']][0]
    IT.append(r); log.append(('Item', r[0]))
    # Text：独立 key
    keys = [k for k in T if k.endswith('_' + c['cid']) or k.endswith('_' + c['item']) or k.startswith('TXT_Dialogue_DialogueTxt_' + c['cid'])]
    for k in keys:
        r = [k, 'AI', ''] + T[k]; r += [''] * (len(ref['TX']) - len(r)); TX.append(r); log.append(('Text', k))
    # RoleName 合并键（照 1085），译文抄现网同名行
    src = [l.split('\t') for l in TX.lines if l.split('\t')[3:4] == [c['hero']] and l.startswith('TXT_Dialogue_RoleName_')]
    assert src, c['hero']; s0 = src[0]
    rk = '|'.join(f"TXT_Dialogue_RoleName_{l.split(chr(9))[0]}" for l in dl if l.split('\t')[6] == c['hero'])
    assert rk.count('|') == 5
    r = [rk, 'AI', ''] + s0[3:19]; r += [''] * (len(ref['TX']) - len(r)); TX.append(r); log.append(('Text', rk))
    # 阶段奖励卡包：新 Reward 组（新卡 ×2，照 P1 98222320）
    r = list(ref['RW']); assert r[3] == '9820049' and r[5] == '2'
    r[0] = c['stage_row']; r[1] = c['stage_grp']; r[3] = c['item']; r[4] = f"26圣诞-大富翁{c['tag']}-阶段奖励-{c['name']}（纪念卡）"
    # 插在本分支 Reward 块末尾（98605370）之后，行号连续
    last = RW.idx(str(int(c['stage_row']) - 1)); assert len(last) == 1
    assert not RW.idx(c['stage_row']) and not RW.idx(c['stage_grp'], 1)
    RW.lines.insert(last[0] + 1, '\t'.join(r)); log.append(('Reward', r[0]))
# GetTips / ObtainTips 合并键（cn=圣诞节活动获取，译文抄 180113 那行）
s0 = TX.row('TXT_Item_ObtainTips_180113|TXT_MemorialCard_GetMoreTips_1086|TXT_MemorialCard_GetTips_1086')
gk = '|'.join(f'TXT_Item_ObtainTips_{c["item"]}|TXT_MemorialCard_GetMoreTips_{c["cid"]}|TXT_MemorialCard_GetTips_{c["cid"]}' for c in CARDS)
r = [gk, 'AI', ''] + s0[3:19]; r += [''] * (len(ref['TX']) - len(r)); TX.append(r); log.append(('Text', gk))

# ---- 改本分支自己加的行：卡引用 → 新卡 ----
chg = []
for c in CARDS:
    for t, ids, col_item, col_name in ((RW, c['rw_ids'], 3, 4), (EX, c['ex_ids'], 3, 4)):
        for i in ids:
            ix = t.idx(str(i))
            if not ix: continue
            r = t.lines[ix[0]].split('\t')
            if r[col_item] == c['old_item']:
                r[col_item] = c['item']; r[col_name] = r[col_name].replace(c['old_name'], c['name'])
                assert c['old_name'] not in r[col_name]
                t.lines[ix[0]] = '\t'.join(r); chg.append((t.p.split('/')[-1], str(i)))
    # OtherReward 阶段卡档
    old = {'P2': '62402', 'P3': '62422'}[c['tag']]; n = 0
    for k, l in enumerate(OR.lines):
        r = l.split('\t')
        if r[2] == c['or_grp'] and r[3] == old:
            r[3] = c['stage_grp']; OR.lines[k] = '\t'.join(r); n += 1; chg.append(('OtherReward', r[0]))
    assert n == 4, n
    # 卡预览 + 备注
    r = VY.row(c['voy']); assert r[17] == {'P2': '90', 'P3': '87'}[c['tag']]
    r[17] = c['cid']; r[1] = r[1].replace('纪念卡占位=' + c['old_note'], f"纪念卡={c['cid']}{c['hero']}《{c['name']}》"); VY.set(c['voy'], r); chg.append(('ActvVoyage', c['voy']))
    r = AO.row(c['ao']); i = AO.hdr.index('ActvImg') if 'ActvImg' in AO.hdr else None
    j = [k for k, v in enumerate(r) if v.startswith('DK_img_Activity_voyage_anniversary_bg')]; assert len(j) == 1
    r[j[0]] = 'DK_img_Activity_voyage_xmas_bg'
    r[1] = r[1].replace('纪念卡占位=' + c['old_note'], f"纪念卡={c['cid']}{c['hero']}《{c['name']}》"); AO.set(c['ao'], r); chg.append(('ActvOnline', c['ao']))
    r = PZ.row(c['puz']); assert r[3].startswith('DK_img_Activity_anniv_voyage_puzzle_bg_')
    r[3] = 'DK_img_Activity_xmas_voyage_puzzle_bg_samira'; PZ.set(c['puz'], r); chg.append(('ActvPuzzle', c['puz']))
from collections import Counter
print('新增', Counter(t for t, _ in log)); print('改本分支行', Counter(t for t, _ in chg))
for c in CARDS:
    for t in (RW, EX):
        assert not any(l.split('\t')[3] == c['old_item'] and int(l.split('\t')[0] or 0) in c['rw_ids'] for l in t.lines[1:] if l.split('\t')[0].isdigit())
for t in (MC, LV, DL, IT, TX, RW, EX, OR, VY, AO, PZ): t.save()
print('APPLY' if APPLY else 'dry-run')
