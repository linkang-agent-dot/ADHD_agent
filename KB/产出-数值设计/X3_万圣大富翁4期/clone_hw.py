# -*- coding: utf-8 -*-
"""万圣大富翁 4 期克隆（模板 = 周年 W4 海盗 102809 全家，数值=ROI 砍后版）。
只追加新行，不改任何既有行。行级操作：按 ID 定位源行 -> 改列 -> 追加到表尾。
"""
import io, sys, csv
csv.field_size_limit(10**9)
T = r'C:/x3p-wt-hwvoy/gdconfig/tsv/'
DRY = '--dry' in sys.argv

class F:
    def __init__(s, name):
        s.name = name
        s.raw = io.open(T + name + '.tsv', encoding='utf-8', newline='').read()
        R = list(csv.reader(io.StringIO(s.raw, newline=''), delimiter='\t'))
        hi = next(i for i in range(10) if R[i] and R[i][0] in ('ID', 'Id'))
        s.cols = R[hi]
        s.lines = s.raw.split('\n')
        assert s.lines[-1] == ''
        s.ids = {}
        for k, l in enumerate(s.lines):
            c = l.split('\t', 1)[0]
            if c and c not in s.ids: s.ids[c] = k
        s.new = []
    def ci(s, col): return s.cols.index(col)
    def row(s, id):
        l = s.lines[s.ids[str(id)]].split('\t')
        return l
    def rows_where(s, col, val):
        j = s.ci(col); out = []
        for l in s.lines:
            p = l.split('\t')
            if len(p) > j and p[j] == str(val) and p[0].isdigit(): out.append(p)
        return out
    def add(s, cells):
        nid = cells[0]
        assert nid not in s.ids and nid not in [c[0] for c in s.new], (s.name, nid)
        s.new.append(cells)
    def setc(s, cells, col, val, old=None):
        j = s.ci(col)
        while len(cells) <= j: cells.append('')
        if old is not None: assert cells[j] == str(old), (s.name, cells[0], col, cells[j], old)
        cells[j] = str(val)
    def save(s):
        if not s.new: return
        body = '\n'.join('\t'.join(c) for c in s.new)
        out = s.raw + body + '\n'
        print(f'{s.name}: +{len(s.new)} rows  ({s.new[0][0]} .. {s.new[-1][0]})')
        if not DRY:
            io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write(out)

tabs = {}
def t(n):
    if n not in tabs: tabs[n] = F(n)
    return tabs[n]

# ---------------- 期定义 ----------------
P = [
  # k, 英雄, 主题词, 背景DK, 卡号, 卡名(占位,待美术agent定稿), troop属性(PropType,备注)
  dict(k=1, hero='夜玫瑰', tag='P1 夜玫瑰', bg='DK_img_Activity_voyage_halloween_bg_nightrose', card=93,
       cardname='血月假面', prop=('220002', '射手攻击 <color=#00B309>{0}</color>')),
  dict(k=2, hero='哈妮', tag='P2 哈妮', bg='DK_img_Activity_voyage_halloween_bg_hani', card=94,
       cardname='魔女茶会', prop=('220011', '猎人防御 <color=#00B309>{0}</color>')),
  dict(k=3, hero='露娜', tag='P3 露娜', bg='DK_img_Activity_voyage_halloween_bg_luna', card=95,
       cardname='星月夜巡', prop=('220001', '猎人攻击 <color=#00B309>{0}</color>')),
  dict(k=4, hero='阿迪娜', tag='P4 阿迪娜', bg='DK_img_Activity_voyage_halloween_bg_adina', card=96,
       cardname='月蚀狩夜', prop=('220003', '斗士攻击 <color=#00B309>{0}</color>')),
]
for p in P:
    k = p['k']
    p.update(ao=102810 + k, voy=2810 + k, exao=101352 + k, exc=1352 + k, pzao=101836 + k, pz=1836 + k,
             rcao=100645 + k, rcc=624 + k, orgrp=108 + k, ach=112 + k, item=180092 + k,
             lvgrp=1024 + k)
HW_GROUP = '149'
ISL_GRP = '10'                      # 万圣共用岛屿组
EVG_MAP = {str(255 + i): str(263 + i) for i in range(8)}   # 255-262 -> 263-270
DAILY_AO = '103908'                 # 每日豪礼-罗盘 万圣版(克隆103904)
ISL_DK = {  # 周年岛屿件 -> 万圣岛屿件
  'DK_img_Activity_voyage_anniversary_island_start': 'DK_img_Activity_voyage_halloween_island_start',
  'DK_img_Activity_voyage_anniversary_island_lucky': 'DK_img_Activity_voyage_halloween_island_lucky',
  'DK_img_Activity_voyage_anniversary_island_treasure': 'DK_img_Activity_voyage_halloween_island_treasure',
  'DK_img_Activity_voyage_anniversary_island_diamond': 'DK_img_Activity_voyage_halloween_island_diamond',
  'DK_img_Activity_voyage_anniversary_island_mystery': 'DK_img_Activity_voyage_halloween_island_mystery',
}
RID = [16150001]   # Reward 行号游标（16110000+ 全分支空段，避开 max+1）
def next_rid():
    RID[0] += 1; return str(RID[0] - 1)

AO = t('ActvOnline__ActvOnline'); V = t('ActvVoyage__ActvVoyage')
IS = t('ActvVoyage__ActvVoyageIsland'); EV = t('ActvVoyage__ActvVoyageEvent')
OR = t('ActvVoyage__ActvVoyageOtherReward'); RW = t('Reward__Reward')
PK = t('Pack__Pack'); AP = t('Pack__AchievePack'); EX = t('ActvExchange__ActvExchange')
PZ = t('ActvPuzzle__ActvPuzzle'); PZR = t('ActvPuzzle__ActvPuzzleReward')
TK = t('ActvTask__ActvTask'); GS = t('ActvOnline__ActvGroupSchedule'); ET = t('ActvOnline__ActvEmbeddedTask')
MC = t('MemorialCard__MemorialCard'); ML = t('MemorialCard__MemorialCardLevel'); IT = t('Item__Item')

def clone_reward_group(src_gid, new_gid, card_item, note_prefix):
    rows = RW.rows_where('RewardID', src_gid)
    assert rows, src_gid
    for r in rows:
        c = list(r); rid = next_rid()
        c[0] = rid; c[1] = str(new_gid)
        if c[3] == '180091': c[3] = str(card_item)
        c[RW.ci('列1')] = note_prefix + c[RW.ci('列1')].replace('W4海盗-', '').replace('黑潮旗舰', '纪念卡')
        c[RW.ci('DisplayOrder')] = rid
        RW.add(c)

# ---------- 1) 共用：岛屿组 10 + 事件组 263-270（只换格子图 DK） ----------
for r in IS.rows_where('IslandGroup', '9'):
    c = list(r); c[0] = str(1000 + int(r[0]) - 900); c[IS.ci('IslandGroup')] = ISL_GRP
    c[IS.ci('EventGroupID')] = EVG_MAP[r[IS.ci('EventGroupID')]]
    IS.add(c)
for og, ng in EVG_MAP.items():
    for r in EV.rows_where('EventGroupID', og):
        c = list(r); c[0] = str(int(ng) * 1000 + int(r[0]) % 1000); c[EV.ci('EventGroupID')] = ng
        c[EV.ci('DK_Img')] = ISL_DK[r[EV.ci('DK_Img')]]
        if EV.ci('备注') < len(c): c[EV.ci('备注')] = c[EV.ci('备注')].replace('周年', '万圣').replace('W4海盗', '万圣')
        EV.add(c)

# ---------- 共用：每日豪礼-罗盘 万圣版 ----------
c = list(AO.row('103904')); c[0] = DAILY_AO; c[1] = '26万圣节-每日充值任务(随万圣罗盘累充;克隆103904)'
AO.setc(c, 'GroupId', HW_GROUP, old='147'); AO.add(c)

# ---------- 2) 每期 ----------
src_ach_packs = ['2801063', '2801064', '2801065', '2801066', '2801067', '2801068']
gs_id = [10761]; et_id = [10]
def gs(main, child, name_main, name_child):
    c = list(GS.row('10724')); c[0] = str(gs_id[0]); gs_id[0] += 1
    c[GS.ci('MainActvID')] = str(main); c[GS.ci('主活动')] = name_main
    c[GS.ci('ActvID')] = str(child); c[GS.ci('活动名')] = name_child
    GS.add(c)

for p in P:
    k = p['k']; tag = p['tag']; card = p['card']; item = p['item']
    pre = f'26万圣节-大富翁{tag}-'
    # 2.1 主活动 AO
    c = list(AO.row('102809')); c[0] = str(p['ao']); c[1] = f'26万圣节-大富翁{tag}(第{k}期/4;克隆102809)'
    AO.setc(c, 'ContentID', p['voy'], old='2809')
    AO.setc(c, 'ActvDesc', '掷出骰子踏上万圣夜航程，南瓜灯照亮的岛屿藏着珍稀大奖！')
    AO.setc(c, 'ActvImg', p['bg'], old='DK_img_Activity_voyage_anniversary_bg_pirate')
    AO.setc(c, 'ActvIcon', 'DK_img_Activity_icon_Monopoly_halloween', old='DK_img_Activity_icon_Monopoly_6')
    AO.setc(c, 'GroupId', HW_GROUP, old='147')
    if k != 4: AO.setc(c, 'ItemRecycle', '', old='1057,4200100|1058,4200101')   # 只末期回收
    AO.add(c)
    # 2.2 ActvVoyage
    c = list(V.row('2809')); c[0] = str(p['voy']); c[1] = f'万圣航海之路-{tag}'
    V.setc(c, 'IslandGroup', ISL_GRP, old='9'); V.setc(c, 'OtherReward', p['orgrp'], old='108')
    V.setc(c, 'MemorialCardPreviewID', card, old='91'); V.add(c)
    # 2.3 阶段奖 OtherReward：卡奖励组 62432 -> 新组（其余共用组不动=已砍版阶梯）
    card_or_grp = str(1028130 + k)
    clone_reward_group('62432', card_or_grp, item, pre)
    for r in OR.rows_where('Group', '108'):
        c = list(r); c[0] = str(1303 + (k - 1) * 13 + (OR.rows_where('Group', '108').index(r) + 1))
        c[OR.ci('Group')] = str(p['orgrp']); c[OR.ci('备注')] = pre + '阶段奖励'
        if c[OR.ci('RewardID')] == '62432': c[OR.ci('RewardID')] = card_or_grp
        OR.add(c)
    # 2.4 成就礼包：6 档 Pack + Reward 组 + AchievePack
    new_packs = []
    for i, sp in enumerate(src_ach_packs):
        npk = str(2801100 + (k - 1) * 6 + i + 1); new_packs.append(npk)
        src = PK.row(sp); ngrp = str(1028100 + (k - 1) * 6 + i + 1)
        clone_reward_group(src[PK.ci('Content')], ngrp, item, pre)
        c = list(src); c[0] = npk
        PK.setc(c, 'Content', ngrp)
        PK.setc(c, '列1', f'{pre}成就礼包第{i+1}档')
        PK.setc(c, 'Name', src[PK.ci('Name')].replace('周年', '万圣').replace('-W4海盗', f'-{p["hero"]}'))
        PK.add(c)
    c = list(AP.row('111')); c[0] = str(p['ach'])
    j_packs = c.index('2801063|2801064|2801065|2801066|2801067|2801068'); c[j_packs] = '|'.join(new_packs)
    j_voy = c.index('2809'); c[j_voy] = str(p['voy'])
    j_ao = c.index('102809'); c[j_ao] = str(p['ao'])
    c[-1] = f'{pre}成就礼包（独立礼包组，克隆111）'
    AP.add(c)
    # 2.5 集市（统一 = W4 内容，只换卡）
    c = list(AO.row('101351')); c[0] = str(p['exao']); c[1] = f'26万圣节-巡游集市-{tag}'
    AO.setc(c, 'ContentID', p['exc'], old='1351'); AO.setc(c, 'GroupId', HW_GROUP, old='147'); AO.add(c)
    for r in EX.rows_where('ContentID', '1351'):
        c = list(r); c[0] = str(135000 + p['exc'] * 100 - 135100 + int(r[0]) % 100) if False else str(int(str(p['exc']) + r[0][-2:]))
        c[EX.ci('ContentID')] = str(p['exc'])
        if c[EX.ci('ChangeItem')] == '180091':
            c[EX.ci('ChangeItem')] = str(item); c[EX.ci('道具名')] = c[EX.ci('道具名')].replace('黑潮旗舰', p['cardname'])
        EX.add(c)
    # 2.6 拼图（终奖换卡）
    c = list(AO.row('101836')); c[0] = str(p['pzao']); c[1] = f'26万圣节-巡游拼图-{tag}'
    AO.setc(c, 'ContentID', p['pz'], old='1836'); AO.setc(c, 'GroupId', HW_GROUP, old='147')
    AO.setc(c, 'ActvImg', p['bg'], old='DK_img_Activity_voyage_anniversary_bg_pirate'); AO.add(c)
    pzr_grp = str(1107 + k); pz_final = str(1028150 + k)
    clone_reward_group('62732', pz_final, item, pre + '拼图终奖-')
    for r in PZR.rows_where('Group', '1107'):
        c = list(r); c[0] = str(1102054 + (k - 1) * 11 + (int(r[0]) - 1102043)); c[PZR.ci('Group')] = pzr_grp
        if c[PZR.ci('RewardID')] == '62732': c[PZR.ci('RewardID')] = pz_final
        PZR.add(c)
    c = list(PZ.row('1836')); c[0] = str(p['pz']); PZ.setc(c, 'RewardGroup', pzr_grp, old='1107')
    PZ.setc(c, 'PuzzleName', '万圣巡航拼图'); PZ.add(c)   # PuzzleImg 暂沿用海盗拼图底图，待美术
    # 2.7 罗盘累充（W4 砍后档位）+ 每日豪礼挂载
    c = list(AO.row('100623')); c[0] = str(p['rcao']); c[1] = f'26万圣节-罗盘累充-{tag}(绑大富翁{p["ao"]}·随宿主)'
    AO.setc(c, 'ContentID', p['rcc'], old='614'); AO.setc(c, 'GroupId', HW_GROUP, old='147')
    AO.setc(c, 'ActvName', '万圣累充'); AO.setc(c, 'ActvDesc', '累计充值领取万圣节珍稀奖励！')
    wl = AO.row('100614')[AO.ci('RechargePointPackWhitelist')].split('|')
    allp = [x for p2 in P for x in [str(2801100 + (p2['k'] - 1) * 6 + i + 1) for i in range(6)]]
    AO.setc(c, 'RechargePointPackWhitelist', '|'.join(wl + allp))
    AO.add(c)
    for r in TK.rows_where('ContentID', '614'):
        c = list(r); c[0] = str(p['rcc'] * 100 + int(r[0]) % 100)
        c[TK.ci('列1')] = f'26万圣节-罗盘累充-{tag}-第{int(r[0]) % 10}档'
        TK.setc(c, 'ContentID', p['rcc'], old='614'); TK.setc(c, 'Parameter1', p['rcc'], old='614'); TK.add(c)
    c = list(ET.row('6')); c[0] = str(et_id[0]); et_id[0] += 1
    ET.setc(c, 'HostActvID', p['rcao'], old='100623'); ET.setc(c, 'ChildActvID', DAILY_AO, old='103904'); ET.add(c)
    # 2.8 绑定（随大富翁自动开，不提单）
    mn = f'万圣航海之路-{tag}'
    gs(p['ao'], p['exao'], mn, f'巡游集市-{tag}')
    gs(p['ao'], p['pzao'], mn, f'巡游拼图-{tag}')
    gs(p['ao'], p['rcao'], mn, f'罗盘累充-{tag}')
    gs(p['ao'], DAILY_AO, mn, '每日豪礼-罗盘(万圣)')
    # 2.9 纪念卡：MemorialCard / Level / Item
    c = list(MC.row('91')); c[0] = str(card)
    MC.setc(c, '备注', p['prop'][1]); MC.setc(c, 'Name', p['cardname'])
    MC.setc(c, 'Desc', f'【待定稿】{p["hero"]}万圣纪念卡')
    MC.setc(c, 'DK_ImageSmall', f'DK_img_memorial_card_{card}_face1'); MC.setc(c, 'DK_ImageBig', f'DK_img_memorial_card_{card}_face1')
    MC.setc(c, 'DK_ImageBig2', f'DK_img_memorial_card_{card}_face2')
    MC.setc(c, 'GetTips', '万圣节活动获取'); MC.setc(c, 'GetMoreTips', '万圣节活动获取')
    MC.setc(c, 'PropertyGroup', p['lvgrp'], old='1023')
    for col in ['PreviewFace2ResourcePath', 'PreviewDynamic2AssetPath', 'DK_Dynamic1', 'DK_Dynamic2',
                'Memory1Dialogue', 'Memory2Dialogue', 'Memory1Title', 'Memory2Title']:
        MC.setc(c, col, '')     # 视频/剧情本期不做，留空（与卡 83/84 同形态）
    MC.add(c)
    for r in ML.rows_where('Group', '1023'):
        c = list(r); c[0] = str(p['lvgrp'] * 1000 + int(r[0]) % 1000); c[ML.ci('备注')] = p['cardname']
        ML.setc(c, 'Group', p['lvgrp'], old='1023'); ML.setc(c, 'PropType', p['prop'][0], old='220001')
        ML.setc(c, '属性备注', p['prop'][1]); ML.add(c)
    c = list(IT.row('180091')); c[0] = str(item)
    IT.setc(c, 'Name', f'{p["cardname"]}（纪念卡）'); IT.setc(c, 'Desc', f'【待定稿】{p["hero"]}万圣纪念卡。')
    IT.setc(c, 'UseParameter', card, old='91'); IT.setc(c, 'ObtainTips', '万圣节活动获取')
    IT.setc(c, 'DK_Icon', f'DK_icon_card_image_{card}', old='DK_icon_card_image_91'); IT.add(c)

for f in tabs.values(): f.save()
print('reward rows used up to', RID[0] - 1)
