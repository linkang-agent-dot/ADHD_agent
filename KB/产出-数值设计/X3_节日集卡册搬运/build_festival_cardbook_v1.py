# -*- coding: utf-8 -*-
"""节日集卡册（感恩节 + 黑金黑五，df11）配置 v1。只追加新行，不改既有行。
数值 = KB 数值v1_草案_20261027（第十一节 6★ 版）+ 8d 会话 10-28 给的 8 项默认值；用户 10-28：「配置先开干，数值先用草案，明天细调」。
- 册 1081002 / 组 11071017-022 / 卡 11232601+(章*100+序) / 道具 230012-014 / 自选 CustomCard 2330002
- Reward 组 826130+、行 16191001+ / 商店 1601005-008（收藏贸易中心 1601，活动 106911 开着才能买，单品每日刷新）
- DK = 客户端已注册的 DK_img_card_v2_festival_* / pack_festival_t* / theme_festival_*（client 16af70f1f54）
不做：BP / 每日礼包 / 冲刺（现金礼包，要开发 + IAP）；黑金集齐奖（用户 10-28 删）；黑金奖只留 Reward 数据不挂（要服务端开发）；
      钻石自选 D10 起、星星换自选 D5 起的分天上架（商店只能按活动开关卡，分天要 Timecycle，明天定）；册奖装饰物（没有道具）。
用法: python build_festival_cardbook_v1.py <tsv目录> [--dry]
"""
import io, sys, csv, json
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding='utf-8')
T = sys.argv[1].rstrip('/\\') + '/'
DRY = '--dry' in sys.argv
HOST = 106911
BOOK = '1081002'
WINE, BOOKSKILL, SPEED1H, CELLAR, STAR_COIN, DIAMOND = '7001', '19003', '11004', '9201004', '230007', '1002'
PK_THX, PK_BG, PK_SEL = '230012', '230013', '230014'
CUSTOM = '2330002'


class F:
    def __init__(s, name):
        s.name = name
        s.raw = io.open(T + name + '.tsv', encoding='utf-8', newline='').read()
        R = list(csv.reader(io.StringIO(s.raw, newline=''), delimiter='\t'))
        hi = next(i for i in range(12) if R[i] and R[i][0] in ('ID', 'Id'))
        s.cols = R[hi]; s.lines = s.raw.split('\n'); assert s.lines[-1] == ''
        s.ids = {}
        for k, l in enumerate(s.lines):
            c = l.split('\t', 1)[0]
            if c and c not in s.ids: s.ids[c] = k
        s.new = []
    def ci(s, col): return s.cols.index(col)
    def row(s, id): return s.lines[s.ids[str(id)]].split('\t')
    def rows_where(s, col, val):
        j = s.ci(col)
        return [l.split('\t') for l in s.lines if len(l.split('\t')) > j and l.split('\t')[j] == str(val) and l.split('\t')[0].isdigit()]
    def add(s, cells):
        assert cells[0] not in s.ids and cells[0] not in [c[0] for c in s.new], (s.name, cells[0]); s.new.append(cells)
    def setc(s, cells, col, val):
        j = s.ci(col)
        while len(cells) <= j: cells.append('')
        cells[j] = str(val)
    def save(s):
        if not s.new: return
        print(f'{s.name}: +{len(s.new)} rows  ({s.new[0][0]} .. {s.new[-1][0]})')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write(s.raw + '\n'.join('\t'.join(c) for c in s.new) + '\n')


BK = F('CardGallaryBook__CardGallaryBook'); GP = F('CardGallaryGroup__CardGallaryGroup'); CD = F('CardGallary__CardGallary')
RW = F('Reward__Reward'); IT = F('Item__Item'); CC = F('CustomCard__CustomCard'); SH = F('Shop__ShopItemCfg')

RID = [16191001]; GID = [826130]
TPL_FIXED = RW.rows_where('RewardID', '825253')[1]     # ItemType 1 固定掉落行（美酒×50）
TPL_CARD = RW.rows_where('RewardID', '825248')[0]      # ItemType 6 按星抽卡行


def reward(note, items, card=False):
    """items: [(itemId, num)] 固定掉落；card=True 时 items=[(星级, 权重)] 按星抽本册卡（ItemID 由调用方回填卡包）。返回 RewardID。"""
    g = str(GID[0]); GID[0] += 1
    for a, b in items:
        c = list(TPL_CARD if card else TPL_FIXED); rid = str(RID[0]); RID[0] += 1
        c[0] = rid; RW.setc(c, 'RewardID', g); RW.setc(c, '列2', note); RW.setc(c, 'DisplayOrder', rid); RW.setc(c, '列1', '')
        if card:
            RW.setc(c, 'ExtParams1', a); RW.setc(c, 'DropPara', b); RW.setc(c, 'ExtParams2', BOOK)
        else:
            RW.setc(c, 'ItemID', a); RW.setc(c, 'MinNum', b); RW.setc(c, 'MaxNum', '')
        RW.add(c)
    return g


# ── 卡：章名、章描述、(卡名, 星级)×9（顺序 = 美术清单 / 卡面 DK festival_c{章}_{序}）
G = [
    ('丰收晚宴', '感恩节的长桌摆满丰收，每一道菜都盛着一年的好运。',
     [('烤火鸡大餐盘', 3), ('苹果派', 3), ('蔓越莓果酱罐', 3), ('热苹果酒杯', 3), ('烤玉米串', 3), ('麦穗花束', 3), ('枫叶餐巾环', 3), ('黄油面包篮', 3), ('铜制烛台', 3)]),
    ('秋收集市', '集市的木箱里堆满秋天的馈赠，蜂蜜与苹果的香气飘满街角。',
     [('苹果木箱', 3), ('藤编葡萄篮', 3), ('蜂蜜陶罐', 3), ('秋叶花环', 3), ('集市铜秤', 3), ('格子羊毛围巾', 3), ('手摇咖啡磨', 3), ('干花束', 3), ('丰饶之角', 4)]),
    ('炉火团聚', '炉火噼啪作响，一家人围坐在一起，把温暖留给彼此。',
     [('热可可马克杯', 3), ('针织毛毯', 3), ('松木柴篮', 3), ('铸铁水壶', 3), ('全家福相框', 3), ('烤棉花糖串', 3), ('黄铜油灯', 3), ('怀旧留声机', 4), ('祈福烛台', 4)]),
    ('黑金集市', '午夜集市灯火通明，最好的珍品只留给眼疾手快的人。',
     [('黑金购物袋', 3), ('缎带礼盒', 3), ('黄铜收银铃', 3), ('午夜集市提灯', 3), ('优惠金币', 3), ('包装丝带卷', 3), ('丝绒首饰盒', 4), ('金色购物车摆件', 4), ('水晶橱窗音乐盒', 4)]),
    ('黑金珍藏', '黑丝绒衬底上静静躺着的，是只属于顶级藏家的光芒。',
     [('黑金钢笔', 3), ('珍珠袖扣', 3), ('鎏金怀表', 4), ('黑曜石香水瓶', 4), ('黄金望远镜', 4), ('镶钻手镯', 4), ('蓝钻项链', 5), ('黄金权杖', 5), ('黑金王冠', 6)]),
    ('黑金之夜', '午夜盛典开幕，香槟与烟火之间，传奇藏品悄然登场。',
     [('香槟塔', 4), ('黑金假面', 4), ('蜡封请柬', 4), ('黑金跑车模型', 5), ('黄金老虎机摆件', 5), ('黄金天鹅雕像', 5), ('黑金烟花礼炮', 5), ('黄金竖琴', 6), ('星光水晶吊灯', 6)]),
]
THEME = ['feast', 'market', 'hearth', 'bfmarket', 'bftreasure', 'bfnight']
RECYCLE = {3: 15, 4: 30, 5: 80, 6: 150}          # 重复藏品回收星星（草案第十一节）
FIRST = {s: reward(f'节日集卡册-首得{s}星藏品-星星', [(STAR_COIN, n)]) for s, n in ((3, 15), (4, 25), (5, 50), (6, 80))}
# 黑金奖（买鉴赏证才有，要服务端开发）：先把数据记成独立 Reward 组，暂不挂到任何表
BLACKGOLD = {s: reward(f'节日集卡册-黑金奖{s}星（待开发·未挂）', it) for s, it in
             ((3, [(SPEED1H, 1)]), (4, [(BOOKSKILL, 1)]), (5, [(WINE, 1)]), (6, [(WINE, 1), (BOOKSKILL, 1)]))}

GROUP_REWARD = [[(WINE, 2), (PK_SEL, 1)], [(WINE, 2), (PK_SEL, 1)], [(WINE, 3), (PK_SEL, 1)],
                [(WINE, 3), (CELLAR, 1), (PK_SEL, 1)], [(WINE, 4), (CELLAR, 1)], [(WINE, 5), (CELLAR, 2)]]
TPL_CARD_ROW = CD.row('11231001'); TPL_GROUP = GP.row('11071001')
group_ids = []
for gi, (gname, gdesc, cards) in enumerate(G):
    gid = str(11071017 + gi); group_ids.append(gid)
    assert [s for _, s in cards].count(3) == {0: 9, 1: 8, 2: 7, 3: 6, 4: 2, 5: 0}[gi]
    card_ids = []
    for ci_, (cname, star) in enumerate(cards):
        cid = str(11232601 + gi * 100 + ci_); card_ids.append(cid)
        c = list(TPL_CARD_ROW); c[0] = cid
        CD.setc(c, 'Comment', gname); CD.setc(c, 'Comment2', cname); CD.setc(c, 'Category', gid); CD.setc(c, 'Star', star)
        CD.setc(c, 'DisplayKey', f'DK_img_card_v2_festival_c{gi + 1}_{ci_ + 1}'); CD.setc(c, 'DisplayKey1', 'DK_img_card_v2_frame')
        CD.setc(c, 'LcName', cname); CD.setc(c, 'LcDesc', cname); CD.setc(c, 'DisplayOrder', str(int(cid) + 6000))
        CD.setc(c, 'Recycle', RECYCLE[star]); CD.setc(c, 'FirstGotRewards', FIRST[star])
        CD.add(c)
    frame = 'DK_img_card_v2_festival_frame_' + ('warm' if gi < 3 else 'blackgold')
    c = list(TPL_GROUP); c[0] = gid
    GP.setc(c, 'Comment', gname); GP.setc(c, 'CardID', json.dumps([int(x) for x in card_ids], separators=(',', ':')))
    GP.setc(c, 'DisplayKey', f'DK_img_card_v2_theme_festival_{THEME[gi]}'); GP.setc(c, 'DisplayKey1', frame); GP.setc(c, 'DisplayKey2', frame)
    GP.setc(c, 'LcName', gname); GP.setc(c, 'LcDesc', gdesc); GP.setc(c, 'DisplayOrder', gid)
    GP.setc(c, 'RewardsFirst', reward(f'节日集卡册-{gname}-本章集齐奖', GROUP_REWARD[gi])); GP.setc(c, 'RewardsFollow', '0')
    GP.add(c)

# ── 卡包：感恩宝箱（3★85 / 4★15）、黑金宝箱（4★50 / 5★35 / 6★15），只抽本册（ExtParams2=册号）；IsCount=1 给 BP/任务计数
PACKS = [(PK_THX, '230003', '感恩宝箱', '开出 1 件节日藏品，大概率蓝色、小概率紫色。', 'DK_img_card_v2_pack_festival_t1', [(3, 8500), (4, 1500)]),
         (PK_BG, '230005', '黑金宝箱', '开出 1 件节日藏品，紫色起步，更有机会开出橙色与红色珍藏。', 'DK_img_card_v2_pack_festival_t3', [(4, 5000), (5, 3500), (6, 1500)])]
for nid, sid, name, desc, dk, weights in PACKS:
    rg = reward(f'节日集卡册-{name}-开包', weights, card=True)
    for c in RW.new:
        if c[RW.ci('RewardID')] == rg: RW.setc(c, 'ItemID', nid)
    c = list(IT.row(sid)); c[0] = nid
    IT.setc(c, 'Name', name); IT.setc(c, 'Desc', desc); IT.setc(c, 'UseParameter', rg); IT.setc(c, 'ObtainID', '')
    IT.setc(c, 'IsCount', '1'); IT.setc(c, 'DK_Icon', dk); IT.add(c)
# 节日自选藏品：克隆 230006 + CustomCard 2330001，选择范围 = 本册
c = list(IT.row('230006')); c[0] = PK_SEL
IT.setc(c, 'Name', '鉴赏自选宝箱'); IT.setc(c, 'Desc', '开启后可从节日藏品中任选一件，补齐你的收藏。')
IT.setc(c, 'UseParameter', CUSTOM); IT.setc(c, 'IsCount', '1'); IT.setc(c, 'DK_Icon', 'DK_img_card_v2_pack_festival_t2'); IT.add(c)
c = list(CC.row('2330001')); c[0] = CUSTOM
CC.setc(c, 'ItemID', PK_SEL); CC.setc(c, 'ChoiceGroupId', BOOK); CC.add(c)

# ── 册：全册奖 = 英雄美酒 ×7（草案 #5；黑金至尊装饰物还没有道具，待补）
c = list(BK.row('1081001')); c[0] = BOOK
BK.setc(c, 'Comment', '节日集卡册·金秋黑金'); BK.setc(c, 'GroupID', json.dumps([int(x) for x in group_ids], separators=(',', ':')))
BK.setc(c, 'DisplayKey', 'DK_img_card_v2_festival_emblem'); BK.setc(c, 'DisplayKey1', 'DK_img_card_v2_festival_emblem')
BK.setc(c, 'DisplayKey2', 'DK_img_card_v2_festival_header'); BK.setc(c, 'DisplayKey3', 'DK_img_card_v2_festival_cover')
BK.setc(c, 'LcName', '金秋黑金鉴藏册'); BK.setc(c, 'LcDesc', '集齐感恩与黑金两季藏品，赢取黑金至尊大奖！')
BK.setc(c, 'DisplayOrder', '99999998'); BK.setc(c, 'CardPackID', f'[{PK_THX},{PK_BG}]')
BK.setc(c, 'Rewards', reward('节日集卡册-集齐全册奖', [(WINE, 7)]))
BK.setc(c, 'OpenReq', json.dumps({"Op": "and", "Args": [{"Op": "ge", "Typ": "actvstart", "Id": HOST, "Val": 1}]}, separators=(',', ':')))
BK.add(c)

# ── 商店：收藏贸易中心 1601 加 4 个单品（每日刷新；宿主活动开着才能买）
REQ = json.dumps({"Op": "eq", "Typ": "actvstart", "Id": HOST, "Val": 1}, separators=(',', ':'))
SHOP = [('1601005', '感恩宝箱（节日）', PK_THX, 300, DIAMOND, 5, 1005), ('1601006', '黑金宝箱（节日）', PK_BG, 1000, DIAMOND, 1, 1006),
        ('1601007', '鉴赏自选宝箱（钻石）', PK_SEL, 3000, DIAMOND, 2, 1007), ('1601008', '鉴赏自选宝箱（星星）', PK_SEL, 150, STAR_COIN, 3, 1008)]
for sid, note, item, price, cur, lim, sort in SHOP:
    c = list(SH.row('1601001')); c[0] = sid
    SH.setc(c, '列1', note); SH.setc(c, 'Sort', sort); SH.setc(c, 'ItemID', item); SH.setc(c, 'item 查询', '')
    SH.setc(c, 'Price', price); SH.setc(c, 'ConsumeItem', cur); SH.setc(c, 'BuyMax', lim); SH.setc(c, 'Limit', lim)
    SH.setc(c, 'RequirementPurchase', REQ); SH.setc(c, 'RefreshType', '1'); SH.add(c)

for f in (BK, GP, CD, RW, IT, CC, SH): f.save()
print('Reward groups', 826130, '..', GID[0] - 1, '| rows', 16191001, '..', RID[0] - 1)
print('黑金奖组（未挂）:', BLACKGOLD)
