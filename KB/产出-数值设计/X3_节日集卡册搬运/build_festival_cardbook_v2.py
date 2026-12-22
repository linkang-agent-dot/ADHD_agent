# -*- coding: utf-8 -*-
"""节日集卡册配置 v2（用户 10-28 一天内定的整套，见 数值v1_草案 第十二、十三节）。在 v1（MR !4484 / !4503）基础上改：
- 宝箱 = 4 种品质的「感恩鉴赏宝箱」：蓝 1 张 3★；紫 2 张（随机 3★80/4★20 + 必 4★）；橙 3 张（2×随机 3★70/4★22/5★8 + 必 5★）；
  红 3 张（2×随机 3★60/4★25/5★10/6★5 + 必 6★）。随机槽用 Reward ItemType 3 子包 → 子组 DropType 2 权重抽一个。
  230012=蓝、230013=紫（原感恩宝箱/黑金宝箱，未上线，原地改）；新增 230016=橙、230017=红；230014 自选换回常驻自选图标。
- 重复回收鉴赏星 3★1 / 4★5 / 5★20 / 6★50。普通手册只留特殊格（第 3 章末件给 SLG 加速；第 6 章末件表情待定=暂空）。
- 章节集齐：1~4 章各自选 ×1（3 章 +美酒 ×1）；5 章永久头像框（待外显，暂美酒 ×1 占位）；6 章万能传奇信物 ×1（+中装饰物待外显）。
  全册：至尊装饰物 + 铭牌（待外显，暂美酒 ×3 占位）。
- 收藏贸易中心 1601：鉴赏星 紫 30（日 3）/ 橙 120（日 1）/ 红 200（整期 2，跟商店月刷新）/ 自选 300（日 1）；
  钻石 蓝 80 / 紫 400（日 2）/ 橙 2000（日 1）。通行证 5 折专享区（蓝 40 / 紫 200 / 橙 1000 / 红 5000×3）等通行证礼包做时再配。
- 福箱商店 ActvExchange 1357（勋章 1243）：蓝 5×30 / 紫 20×10；航海商店 1358~1361（航海代币 1202）每期 蓝 10×8 / 紫 60×3。
只追加 + 改本案自己 v1 新增、未上线的行；不动别人的行。用法: python build_festival_cardbook_v2.py <tsv目录> [--dry]
"""
import io, sys, csv, json
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding='utf-8')
T = sys.argv[1].rstrip('/\\') + '/'
DRY = '--dry' in sys.argv
BOOK = '1081002'
WINE, LEGEND_TOKEN, SPEED1H, STAR, DIAMOND, MEDAL, SAIL = '7001', '52003', '11004', '230015', '1002', '1243', '1202'
BLUE, PURPLE, ORANGE, RED, SEL = '230012', '230013', '230016', '230017', '230014'


class F:
    def __init__(s, name):
        s.name = name
        s.raw = io.open(T + name + '.tsv', encoding='utf-8', newline='').read()
        R = list(csv.reader(io.StringIO(s.raw, newline=''), delimiter='\t'))
        hi = next(i for i in range(15) if R[i] and R[i][0] in ('ID', 'Id'))
        s.cols = R[hi]; s.lines = s.raw.split('\n'); assert s.lines[-1] == ''
        s.ids = {}
        for k, l in enumerate(s.lines):
            c = l.split('\t', 1)[0]
            if c and c not in s.ids: s.ids[c] = k
        s.new = []; s.edited = set()
    def ci(s, col): return s.cols.index(col)
    def row(s, id): return s.lines[s.ids[str(id)]].split('\t')
    def add(s, cells):
        assert cells[0] not in s.ids and cells[0] not in [c[0] for c in s.new], (s.name, cells[0]); s.new.append(cells)
    def setc(s, cells, col, val):
        j = s.ci(col)
        while len(cells) <= j: cells.append('')
        cells[j] = str(val)
    def edit(s, id, **kv):
        c = s.row(id)
        for k, v in kv.items(): s.setc(c, k, v)
        s.lines[s.ids[str(id)]] = '\t'.join(c); s.edited.add(str(id))
    def save(s):
        if not s.new and not s.edited: return
        print(f'{s.name}: 改 {len(s.edited)} 行 {sorted(s.edited)[:4]}..., 加 {len(s.new)} 行 {s.new[0][0] + ".." + s.new[-1][0] if s.new else ""}')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write('\n'.join(s.lines) + ('\n'.join('\t'.join(c) for c in s.new) + '\n' if s.new else ''))


BK = F('CardGallaryBook__CardGallaryBook'); GP = F('CardGallaryGroup__CardGallaryGroup'); CD = F('CardGallary__CardGallary')
RW = F('Reward__Reward'); IT = F('Item__Item'); SH = F('Shop__ShopItemCfg'); EX = F('ActvExchange__ActvExchange')
RID = [16191029]; GID = [826147]
TPL_FIXED = RW.row('16191001')     # v1 建的 ItemType 1 固定道具行
TPL_CARD = [c.split('\t') for c in RW.lines if c.split('\t')[0].isdigit() and len(c.split('\t')) > RW.ci('ExtParams2')
            and c.split('\t')[RW.ci('ItemType')] == '6' and c.split('\t')[RW.ci('ExtParams2')] == BOOK][0]  # v1 本册开包行（ItemType 6）


def new_group(note, rows):
    """rows: [('item', id, num) | ('card', star, weight, drop_type) | ('sub', group)]"""
    g = str(GID[0]); GID[0] += 1
    for r in rows:
        rid = str(RID[0]); RID[0] += 1
        if r[0] == 'card':
            c = list(TPL_CARD); RW.setc(c, 'ExtParams1', r[1]); RW.setc(c, 'DropPara', r[2]); RW.setc(c, 'DropType', r[3]); RW.setc(c, 'ExtParams2', BOOK)
        elif r[0] == 'sub':
            c = list(TPL_FIXED); RW.setc(c, 'ItemType', 3); RW.setc(c, 'ItemID', r[1]); RW.setc(c, 'MinNum', 1)
        else:
            c = list(TPL_FIXED); RW.setc(c, 'ItemID', r[1]); RW.setc(c, 'MinNum', r[2])
        c[0] = rid; RW.setc(c, 'RewardID', g); RW.setc(c, '列2', note); RW.setc(c, 'DisplayOrder', rid); RW.setc(c, '列1', '')
        RW.add(c)
    return g


def pool(note, weights):  # 随机槽：同组权重抽一个
    return new_group(note, [('card', s, w, 2) for s, w in weights])


# ── 宝箱开包
P_PURPLE = pool('节日集卡册-紫宝箱随机槽', [(3, 8000), (4, 2000)])
P_ORANGE = pool('节日集卡册-橙宝箱随机槽', [(3, 7000), (4, 2200), (5, 800)])
P_RED = pool('节日集卡册-红宝箱随机槽', [(3, 6000), (4, 2500), (5, 1000), (6, 500)])
OPEN = {
    BLUE: new_group('节日集卡册-感恩鉴赏宝箱·蓝-开包', [('card', 3, 10000, 1)]),
    PURPLE: new_group('节日集卡册-感恩鉴赏宝箱·紫-开包', [('sub', P_PURPLE), ('card', 4, 10000, 1)]),
    ORANGE: new_group('节日集卡册-感恩鉴赏宝箱·橙-开包', [('sub', P_ORANGE), ('sub', P_ORANGE), ('card', 5, 10000, 1)]),
    RED: new_group('节日集卡册-感恩鉴赏宝箱·红-开包', [('sub', P_RED), ('sub', P_RED), ('card', 6, 10000, 1)]),
}
for c in RW.new:   # ItemType 6 行的 ItemID 填所属宝箱（同 v1 / 常驻册写法）
    if c[RW.ci('ItemType')] == '6':
        g = c[RW.ci('RewardID')]
        owner = {OPEN[BLUE]: BLUE, OPEN[PURPLE]: PURPLE, OPEN[ORANGE]: ORANGE, OPEN[RED]: RED, P_PURPLE: PURPLE, P_ORANGE: ORANGE, P_RED: RED}[g]
        RW.setc(c, 'ItemID', owner)

NAME = '感恩鉴赏宝箱'
CHEST = [(BLUE, '开出 1 件蓝色节日藏品。', 'DK_img_card_v2_pack_festival_t1', 'DK_Bg_CM_Item2'),
         (PURPLE, '开出 2 件节日藏品，必含 1 件紫色藏品。', 'DK_img_card_v2_pack_festival_t2', 'DK_Bg_CM_Item3'),
         (ORANGE, '开出 3 件节日藏品，必含 1 件橙色藏品。', 'DK_img_card_v2_pack_festival_t3', 'DK_Bg_CM_Item4'),
         (RED, '开出 3 件节日藏品，必含 1 件红色藏品。', 'DK_img_card_v2_pack_festival_t4', 'DK_Bg_CM_Item5')]
for iid, desc, dk, bg in CHEST:
    kv = dict(Name=NAME, Desc=desc, DK_Icon=dk, DK_Background=bg, UseParameter=OPEN[iid], IsCount='1')
    if iid in IT.ids: IT.edit(iid, **kv)
    else:
        c = list(IT.row(BLUE)); c[0] = iid
        for k, v in kv.items(): IT.setc(c, k, v)
        IT.add(c)
IT.edit(SEL, DK_Icon='DK_self_select_card_pack_icon_transparent')
BK.edit(BOOK, CardPackID=f'[{BLUE},{PURPLE},{ORANGE},{RED}]')

# ── 藏品：回收 / 首得（普通手册只留特殊格）
RECYCLE = {3: 1, 4: 5, 5: 20, 6: 50}
SPECIAL = {'11232808': new_group('节日集卡册-手册特殊格·祈福烛台', [('item', SPEED1H, 2)])}   # 第 3 章末件
for gi in range(6):
    for ci_ in range(9):
        cid = str(11232601 + gi * 100 + ci_)
        star = int(CD.row(cid)[CD.ci('Star')])
        CD.edit(cid, Recycle=RECYCLE[star], FirstGotRewards=SPECIAL.get(cid, '0'))

# ── 章节集齐 / 全册
CH = [[('item', SEL, 1)], [('item', SEL, 1)], [('item', SEL, 1), ('item', WINE, 1)], [('item', SEL, 1)],
      [('item', WINE, 1)],                    # 占位：待永久头像框
      [('item', LEGEND_TOKEN, 1)]]           # 待中装饰物
NAMES = ['丰收晚宴', '秋收集市', '炉火团聚', '黑金集市', '黑金珍藏', '黑金之夜']
for gi in range(6):
    GP.edit(str(11071017 + gi), RewardsFirst=new_group(f'节日集卡册-{NAMES[gi]}-本章集齐奖v2', CH[gi]))
BK.edit(BOOK, Rewards=new_group('节日集卡册-集齐全册奖v2（占位：待至尊装饰物+铭牌）', [('item', WINE, 3)]))

# ── 收藏贸易中心 1601（1601005~008 是 v1 本案行，原地改；009 起新增）
def shop(sid, note, item, price, cur, lim, sort, refresh):
    kv = dict(列1=note, Sort=sort, ItemID=item, Price=price, ConsumeItem=cur, BuyMax=lim, Limit=lim, RefreshType=refresh)
    if sid in SH.ids: SH.edit(sid, **kv)
    else:
        c = list(SH.row('1601005')); c[0] = sid
        for k, v in kv.items(): SH.setc(c, k, v)
        SH.add(c)
SHOP = [('1601005', '鉴赏宝箱·紫（鉴赏星）', PURPLE, 30, STAR, 3, 1005, '1'),
        ('1601006', '鉴赏宝箱·橙（鉴赏星）', ORANGE, 120, STAR, 1, 1006, '1'),
        ('1601007', '鉴赏宝箱·红（鉴赏星，整期2）', RED, 200, STAR, 2, 1007, ''),
        ('1601008', '鉴赏自选宝箱（鉴赏星）', SEL, 300, STAR, 1, 1008, '1'),
        ('1601009', '鉴赏宝箱·蓝（钻石）', BLUE, 80, DIAMOND, 2, 1009, '1'),
        ('1601010', '鉴赏宝箱·紫（钻石）', PURPLE, 400, DIAMOND, 2, 1010, '1'),
        ('1601011', '鉴赏宝箱·橙（钻石）', ORANGE, 2000, DIAMOND, 1, 1011, '1')]
for s in SHOP: shop(*s)

# ── 福箱商店 / 航海商店（ActvExchange）
def exch(eid, content, item, need, needn, lim, sort):
    c = list(EX.row(f'{content}01' if content == '1357' else f'{content}00')); c[0] = eid
    for k, v in dict(ContentID=content, ItemType=1, ChangeItem=item, 道具名=NAME, ChangeItemNum=1, NeedItem=need, NeedItemNum=needn,
                     Limit=lim, Sort=sort, SpecialOffers='', Label='', RefreshType='', DiscountCoupon='', ShowType='', ShowValue='').items():
        EX.setc(c, k, v)
    EX.add(c)
exch('135714', '1357', BLUE, MEDAL, 5, 30, 984); exch('135715', '1357', PURPLE, MEDAL, 20, 10, 983)
for content in ('1358', '1359', '1360', '1361'):
    exch(f'{content}13', content, BLUE, SAIL, 10, 8, 984); exch(f'{content}14', content, PURPLE, SAIL, 60, 3, 983)

for f in (BK, GP, CD, RW, IT, SH, EX): f.save()
print('Reward groups', 826147, '..', GID[0] - 1, '| rows', 16191029, '..', RID[0] - 1)
