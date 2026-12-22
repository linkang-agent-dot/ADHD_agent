# -*- coding: utf-8 -*-
"""黑五大富翁 P3 爱莉希雅克隆（模板 = 万圣大富翁 P3 露娜 102813 全家 + 万圣大富翁通行证 P3 102265）。
由 P2 脚本 ../大富翁P2_克里斯塔尔/clone_bf_voyage_p2.py 改出：源换成万圣 P3（非末期，无 ItemRecycle）；
入口组 173 / 每日豪礼 103911 / 累充说明 16080 是 P1 已建的共用行，这里不再建；
通行证 AO = 102277（原预留 102270 被占）；棋盘背景暂借 bg_elina（爱莉希雅背景待出），入口图标 / 岛屿组 11 用黑五件。
数值 1:1 照万圣 P3。
用法: python clone_bf_voyage_p3.py [--dry]
"""
import io, sys, csv
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding="utf-8")
T = r'C:/x3-wt-bf202611/gdconfig/tsv/'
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

    def row(s, id): return s.lines[s.ids[str(id)]].split('\t')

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
        out = s.raw + '\n'.join('\t'.join(c) for c in s.new) + '\n'
        print(f'{s.name}: +{len(s.new)} rows  ({s.new[0][0]} .. {s.new[-1][0]})')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write(out)


tabs = {}
def t(n):
    if n not in tabs: tabs[n] = F(n)
    return tabs[n]

# ---------------- 期定义（源 = 万圣 P1） ----------------
P = [
    dict(k=3, hero='爱莉希雅', tag='P3 爱莉希雅', card=99, cardname='秋之宁芙',
         prop=('220003', '斗士攻击 <color=#00B309>{0}</color>')),   # 爱莉希雅 1040 Soldier=3 斗士
]
SRC = dict(ao='102813', voy='2813', orgrp='111', card_or='1028133', ach='115',
           packs=[str(2801113 + i) for i in range(6)], exao='101355', exc='1355', pzao='101839', pz='1839',
           pzr='1110', pz_final='1028153', rcao='100648', rcc='627', et='12', gs=['10769', '10770', '10771', '10772'],
           card='95', item='180095', lvgrp='1027', bpao='102265', bp='2267', bprg='173', bppk=['130105', '130106'])
for p in P:
    k = p['k']
    p.update(ao=102814 + k, voy=2814 + k, orgrp=112 + k, card_or=str(1028160 + (k - 1) * 8 + 1),
             ach=130 + k, exao=101357 + k, exc=1357 + k, pzao=101840 + k, pz=1840 + k, pzr=1111 + k,
             pz_final=str(1028160 + (k - 1) * 8 + 8), rcao=100652 + k, rcc=628 + k, item=180096 + k,
             lvgrp=1028 + k, bpao=102277, bp=2273 + k, bprg=175 + k,
             bppk=[str(130116 + (k - 1) * 2), str(130117 + (k - 1) * 2)])
BG = 'DK_img_Activity_voyage_blackfriday_bg_elina'; ICON = 'DK_img_Activity_icon_Monopoly_blackfriday'   # BG 占位：克里斯塔尔背景待出
GROUP = '173'            # 新建入口组「黑五巡航」（克隆万圣巡航 172）
DAILY_AO = '103911'      # 每日豪礼-罗盘 黑五版（克隆 103908）
RULE = '16080'           # 航海累充说明【黑五】（克隆 16070）
RID = [16190151]         # Reward 行号游标（P3 用 16190151+，五分支全空）
def next_rid():
    RID[0] += 1; return str(RID[0] - 1)

AO = t('ActvOnline__ActvOnline'); V = t('ActvVoyage__ActvVoyage'); OR = t('ActvVoyage__ActvVoyageOtherReward')
RW = t('Reward__Reward'); PK = t('Pack__Pack'); AP = t('Pack__AchievePack'); EX = t('ActvExchange__ActvExchange')
PZ = t('ActvPuzzle__ActvPuzzle'); PZR = t('ActvPuzzle__ActvPuzzleReward'); TK = t('ActvTask__ActvTask')
GS = t('ActvOnline__ActvGroupSchedule'); ET = t('ActvOnline__ActvEmbeddedTask'); GR = t('ActvOnline__ActvGroup')
MC = t('MemorialCard__MemorialCard'); ML = t('MemorialCard__MemorialCardLevel'); IT = t('Item__Item')
RT = t('RuleTips__RuleTips'); BPS = t('ActvBattlePassScore__BattlePassScore'); BPR = t('ActvBattlePassScore__BattlePassScoreReward')


def wtxt(s, hero):
    return s.replace('26万圣节', '26黑五节').replace('万圣', '黑五').replace('露娜', hero)


def clone_reward_group(src_gid, new_gid, item, hero):
    rows = RW.rows_where('RewardID', src_gid); assert rows, src_gid
    for r in rows:
        c = list(r); rid = next_rid(); c[0] = rid; c[1] = str(new_gid)
        if c[3] == SRC['item']: c[3] = str(item)
        c[RW.ci('列1')] = wtxt(c[RW.ci('列1')], hero)
        c[RW.ci('DisplayOrder')] = rid
        RW.add(c)

# ---------- 共用：入口组 / 每日豪礼 / 累充说明 ----------
for x, tb in ((GROUP, GR), (DAILY_AO, AO), (RULE, RT)): assert x in tb.ids, ('P1 共用行不在', x)   # P1 已建

gs_id = [10798]; et_id = [22]
def gs(main, child, name_main, name_child):
    c = list(GS.row(SRC['gs'][0])); c[0] = str(gs_id[0]); gs_id[0] += 1
    GS.setc(c, 'MainActvID', main); GS.setc(c, '主活动', name_main)
    GS.setc(c, 'ActvID', child); GS.setc(c, '活动名', name_child); GS.add(c)

for p in P:
    k, tag, hero, card, item = p['k'], p['tag'], p['hero'], p['card'], p['item']
    # 1 主活动
    c = list(AO.row(SRC['ao'])); c[0] = str(p['ao']); c[1] = f'26黑五节-大富翁{tag}(第{k}期/4;克隆万圣102813)'
    AO.setc(c, 'ContentID', p['voy'], old=SRC['voy'])
    AO.setc(c, 'ActvDesc', '掷出骰子踏上黑五狂欢航程，月光照亮的岛屿藏着珍稀大奖！')
    AO.setc(c, 'GroupId', GROUP, old='172')
    AO.setc(c, 'ActvImg', BG)
    AO.setc(c, 'ActvIcon', ICON, old='DK_img_Activity_icon_Monopoly_halloween')
    assert not c[AO.ci('ItemRecycle')], '非末期不该带道具回收'
    AO.add(c)
    # 2 ActvVoyage（岛屿组 10 = 万圣岛屿件，占位）
    c = list(V.row(SRC['voy'])); c[0] = str(p['voy']); c[1] = f'黑五航海之路-{tag}'
    V.setc(c, 'OtherReward', p['orgrp'], old=SRC['orgrp']); V.setc(c, 'IslandGroup', '11', old='10'); V.setc(c, 'MemorialCardPreviewID', card, old=SRC['card']); V.add(c)
    # 3 阶段奖（卡组换新，其余共用组不动）
    clone_reward_group(SRC['card_or'], p['card_or'], item, hero)
    src_or = OR.rows_where('Group', SRC['orgrp'])
    for i, r in enumerate(src_or):
        c = list(r); c[0] = str(1355 + (k - 1) * 13 + i + 1); c[OR.ci('Group')] = str(p['orgrp'])
        c[OR.ci('备注')] = wtxt(c[OR.ci('备注')], hero)
        if c[OR.ci('RewardID')] == SRC['card_or']: c[OR.ci('RewardID')] = p['card_or']
        OR.add(c)
    # 4 成就礼包 6 档
    new_packs = []
    for i, sp in enumerate(SRC['packs']):
        npk = str(2801124 + (k - 1) * 6 + i + 1); new_packs.append(npk)
        src = PK.row(sp); ngrp = str(int(p['card_or']) + 1 + i)
        clone_reward_group(src[PK.ci('Content')], ngrp, item, hero)
        c = list(src); c[0] = npk
        PK.setc(c, 'Content', ngrp); PK.setc(c, '列1', wtxt(src[PK.ci('列1')], hero))
        PK.setc(c, 'Name', wtxt(src[PK.ci('Name')], hero)); PK.add(c)
    c = list(AP.row(SRC['ach'])); c[0] = str(p['ach'])
    j = c.index('|'.join(SRC['packs'])); c[j] = '|'.join(new_packs)
    c[c.index(SRC['voy'])] = str(p['voy']); c[c.index(SRC['ao'])] = str(p['ao'])
    c[-1] = f'26黑五节-大富翁{tag}-成就礼包（独立礼包组，克隆{SRC["ach"]}）'; AP.add(c)
    # 5 集市（内容照万圣，只换卡）
    c = list(AO.row(SRC['exao'])); c[0] = str(p['exao']); c[1] = f'26黑五节-巡游集市-{tag}'
    AO.setc(c, 'ContentID', p['exc'], old=SRC['exc']); AO.setc(c, 'GroupId', GROUP, old='172'); AO.add(c)
    for r in EX.rows_where('ContentID', SRC['exc']):
        c = list(r); c[0] = str(p['exc']) + r[0][-2:]; c[EX.ci('ContentID')] = str(p['exc'])
        if c[EX.ci('ChangeItem')] == SRC['item']:
            c[EX.ci('ChangeItem')] = str(item); c[EX.ci('道具名')] = p['cardname'] + '（纪念卡）'
        EX.add(c)
    # 6 拼图（终奖换卡）
    c = list(AO.row(SRC['pzao'])); c[0] = str(p['pzao']); c[1] = f'26黑五节-巡游拼图-{tag}'
    AO.setc(c, 'ContentID', p['pz'], old=SRC['pz']); AO.setc(c, 'GroupId', GROUP, old='172')
    AO.setc(c, 'ActvImg', BG); AO.add(c)
    clone_reward_group(SRC['pz_final'], p['pz_final'], item, hero)
    src_pzr = PZR.rows_where('Group', SRC['pzr'])
    base = int(src_pzr[0][0])
    for r in src_pzr:
        c = list(r); c[0] = str(1102098 + (k - 1) * 11 + (int(r[0]) - base) + 1); c[PZR.ci('Group')] = str(p['pzr'])
        if c[PZR.ci('RewardID')] == SRC['pz_final']: c[PZR.ci('RewardID')] = p['pz_final']
        PZR.add(c)
    c = list(PZ.row(SRC['pz'])); c[0] = str(p['pz']); PZ.setc(c, 'RewardGroup', p['pzr'], old=SRC['pzr'])
    PZ.setc(c, 'PuzzleName', '黑五巡航拼图'); PZ.add(c)
    # 7 罗盘累充 + 每日豪礼
    c = list(AO.row(SRC['rcao'])); c[0] = str(p['rcao']); c[1] = f'26黑五节-罗盘累充-{tag}(绑大富翁{p["ao"]}·随宿主)'
    AO.setc(c, 'ContentID', p['rcc'], old=SRC['rcc']); AO.setc(c, 'GroupId', GROUP, old='172')
    AO.setc(c, 'ActvRule', RULE, old='16070'); AO.setc(c, 'ActvDesc', '累计充值领取黑五狂欢珍稀奖励！')
    # 白名单：本期成就礼包 + 本期大富翁通行证（其余黑五礼包落完后用 x3_recharge_whitelist_scan.py 再刷）
    AO.setc(c, 'RechargePointPackWhitelist', '|'.join(new_packs + p['bppk'])); AO.add(c)
    for r in TK.rows_where('ContentID', SRC['rcc']):
        c = list(r); c[0] = str(p['rcc'] * 100 + int(r[0]) % 100); c[TK.ci('列1')] = wtxt(c[TK.ci('列1')], hero)
        TK.setc(c, 'ContentID', p['rcc'], old=SRC['rcc']); TK.setc(c, 'Parameter1', p['rcc'], old=SRC['rcc']); TK.add(c)
    c = list(ET.row(SRC['et'])); c[0] = str(et_id[0]); et_id[0] += 1
    ET.setc(c, 'HostActvID', p['rcao'], old=SRC['rcao']); ET.setc(c, 'ChildActvID', DAILY_AO, old='103908'); ET.add(c)
    # 8 绑定（随大富翁自动开，不提单）
    mn = f'黑五航海之路-{tag}'
    gs(p['ao'], p['exao'], mn, f'巡游集市-{tag}'); gs(p['ao'], p['pzao'], mn, f'巡游拼图-{tag}')
    gs(p['ao'], p['rcao'], mn, f'罗盘累充-{tag}'); gs(p['ao'], DAILY_AO, mn, '每日豪礼-罗盘(黑五)')
    # 9 纪念卡（卡面未定稿：图 DK 暂指卡 93，二阶/剧情/动态留空、等级不挂解锁；定稿后补）
    c = list(MC.row(SRC['card'])); c[0] = str(card)
    MC.setc(c, '备注', p['prop'][1]); MC.setc(c, 'Name', p['cardname']); MC.setc(c, 'Desc', f'【待定稿】{hero}黑五纪念卡')
    MC.setc(c, 'GetTips', '黑五节活动获取'); MC.setc(c, 'GetMoreTips', '黑五节活动获取')
    MC.setc(c, 'PropertyGroup', p['lvgrp'], old=SRC['lvgrp'])
    for col in ['PreviewFace2ResourcePath', 'PreviewDynamic2AssetPath', 'DK_ImageBig2', 'DK_Dynamic1', 'DK_Dynamic2',
                'Memory1Dialogue', 'Memory2Dialogue', 'Memory1Title', 'Memory2Title']:
        MC.setc(c, col, '')
    MC.add(c)
    for r in ML.rows_where('Group', SRC['lvgrp']):
        c = list(r); c[0] = str(p['lvgrp'] * 1000 + int(r[0]) % 1000); c[ML.ci('备注')] = p['cardname']
        ML.setc(c, 'Group', p['lvgrp'], old=SRC['lvgrp']); ML.setc(c, 'PropType', p['prop'][0])
        ML.setc(c, '属性备注', p['prop'][1]); ML.setc(c, 'UnlockContents', ''); ML.add(c)
    c = list(IT.row(SRC['item'])); c[0] = str(item)
    IT.setc(c, 'Name', f'{p["cardname"]}（纪念卡）'); IT.setc(c, 'Desc', f'【待定稿】{hero}黑五纪念卡。')
    IT.setc(c, 'UseParameter', card, old=SRC['card']); IT.setc(c, 'ObtainTips', '黑五节活动获取'); IT.add(c)
    # 10 大富翁通行证（随大富翁同窗，独立提单，照万圣先例）
    c = list(AO.row(SRC['bpao'])); c[0] = str(p['bpao']); c[1] = f'26黑五节-大富翁通行证-{tag}(随大富翁{tag}同窗;克隆万圣102265)'
    AO.setc(c, 'ContentID', p['bp'], old=SRC['bp']); AO.setc(c, 'GroupId', GROUP, old='172')
    AO.setc(c, 'ActvDesc', '参与黑五巡航，解锁通行证豪华奖励！'); AO.add(c)
    c = list(BPS.row(SRC['bp'])); c[0] = str(p['bp']); c[1] = f'26黑五节-大富翁通行证-{tag}'
    BPS.setc(c, 'Pack', '|'.join(p['bppk']), old='|'.join(SRC['bppk'])); BPS.setc(c, 'RewardGroup', p['bprg'], old=SRC['bprg']); BPS.add(c)
    for r in BPR.rows_where('Group', SRC['bprg']):
        c = list(r); c[0] = str(p['bprg'] * 100 + int(r[0]) % 100); c[1] = str(p['bprg']); BPR.add(c)
    for i, sp in enumerate(SRC['bppk']):
        c = list(PK.row(sp)); c[0] = p['bppk'][i]
        PK.setc(c, '列1', wtxt(c[PK.ci('列1')], hero))
        PK.setc(c, 'Name', ('黑五巡游高级通行证-' if i == 0 else '黑五巡游至尊通行证-') + hero); PK.add(c)

for f in tabs.values(): f.save()
print('reward rows used up to', RID[0] - 1)
