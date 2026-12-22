# -*- coding: utf-8 -*-
"""节日集卡册配置 v3：每日礼包 + 黑金鉴赏证（通行证）+ 鉴赏家专享商店（用户 10-28 定，数值v1草案第十二、十三节）。
- 每日礼包 = ActvOnline 106113（ActvType 63，ChainPackID=920，PackDailyRefresh=1，每天重置）
  ChainPack 920 组合模式 CustomParameters=[5, 2081004]：三档 2081001 $0.99（蓝6紫1）/ 2081002 $2.99（蓝10紫4橙1）/ 2081003 $4.99（蓝15紫7橙2）；
  一键全买 2081004 $4.99；鉴赏家一键全买 2081005 $2.99（「持有权益换礼包」要开发，先建包）。界面照系统每日特惠布局（8d 会话做）。
- 黑金鉴赏证 2081006 $19.99（PackType 1 推荐礼包，挂 106113.ActivityBoundPacks）→ Privilege 120（type2 解锁 ShopCfg 1602，21 天）。
  不送头像框；冲刺不做（用户 10-28）。黑金手册付费线 + 一键全买换价要服务端开发。
- 鉴赏家专享商店 ShopCfg 1602（ShowType 3=特权），并进收藏贸易中心 ShopGroupCfg 161 页签：
  钻石 蓝 40 / 紫 200（日 2）、橙 1000（日 1）、红 5000（本期 3）。
用法: python build_festival_cardbook_v3_pack.py <tsv目录> [--dry]
"""
import io, sys, csv
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding='utf-8')
T = sys.argv[1].rstrip('/\\') + '/'
DRY = '--dry' in sys.argv
BLUE, PURPLE, ORANGE, RED = '230012', '230013', '230016', '230017'
AO, CHAIN, PRIV, SHOP = '106113', '920', '120', '1602'
PK = {'t1': '2081001', 't2': '2081002', 't3': '2081003', 'all': '2081004', 'all_bp': '2081005', 'bp': '2081006'}
PRICE = {0.99: '101', 2.99: '103', 4.99: '105', 19.99: '111'}   # Pack.Price = 价格档 ID（现役 60100/60102/60001/2023005 实证）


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
    def clone(s, src, nid, **kv):
        c = list(s.row(src)); c[0] = nid
        for k, v in kv.items(): s.setc(c, k, v)
        s.add(c)
    def edit(s, id, **kv):
        c = s.row(id)
        for k, v in kv.items(): s.setc(c, k, v)
        s.lines[s.ids[str(id)]] = '\t'.join(c); s.edited.add(str(id))
    def save(s):
        if not s.new and not s.edited: return
        print(f'{s.name}: 改 {sorted(s.edited)}, 加 {[c[0] for c in s.new]}')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write('\n'.join(s.lines) + ('\n'.join('\t'.join(c) for c in s.new) + '\n' if s.new else ''))


RW = F('Reward__Reward'); PKT = F('Pack__Pack'); CP = F('Pack__ChainPack'); AOT = F('ActvOnline__ActvOnline')
PV = F('Privilege__Privilege'); SC = F('Shop__ShopCfg'); SG = F('Shop__ShopGroupCfg'); SI = F('Shop__ShopItemCfg')
RID = [16191056]; GID = [826162]
TPL_FIXED = RW.row('16191001')


def reward(note, items):
    g = str(GID[0]); GID[0] += 1
    for item, num in items:
        c = list(TPL_FIXED); rid = str(RID[0]); RID[0] += 1
        c[0] = rid; RW.setc(c, 'RewardID', g); RW.setc(c, 'ItemID', item); RW.setc(c, 'MinNum', num)
        RW.setc(c, '列2', note); RW.setc(c, 'DisplayOrder', rid); RW.setc(c, '列1', '')
        RW.add(c)
    return g


# ── 礼包
TIER = [('t1', 0.99, [(BLUE, 6), (PURPLE, 1)]), ('t2', 2.99, [(BLUE, 10), (PURPLE, 4), (ORANGE, 1)]),
        ('t3', 4.99, [(BLUE, 15), (PURPLE, 7), (ORANGE, 2)])]
CLEAR = dict(TriggerType='', TriggerParameter='', TimeCycleID='', PopUp='', MainPackBtnBg='', Head='DK_img_card_v2_pack_festival_t3',
             Icon='DK_img_card_v2_pack_festival_t3', 列2='', 列4='限购1次/天（活动每日刷新）')
for k, usd, items in TIER:
    PKT.clone('19411', PK[k], 列1=f'节日集卡册-每日礼包{usd}', 列5=usd, Price=PRICE[usd], Content=reward(f'节日集卡册-每日礼包{usd}', items),
              BuyCount=1, Name='感恩鉴赏每日礼包', Desc='每日限购，感恩鉴赏宝箱助你集齐节日藏品！', Tag='', Priority=1004, **CLEAR)
for k, usd, note in (('all', 4.99, '一键全买'), ('all_bp', 2.99, '一键全买·鉴赏家价（持权益换包，待开发）')):
    PKT.clone('2023008', PK[k], 列1=f'节日集卡册-每日礼包{note}', 列5=usd, Price=PRICE[usd], Content='', BuyCount=1,
              Name='感恩鉴赏每日礼包', Desc='一键购买今日全部三档礼包。', Tag='', Priority=1004, **CLEAR)
PKT.clone('2014001', PK['bp'], 列1='节日集卡册-黑金鉴赏证（通行证）', 列5=19.99, Price=PRICE[19.99], PackType=1, ContentID='', Content='',
          TriggerType='', TriggerParameter='', TimeCycleID='6001', BuyCount=1, Icon='DK_img_card_v2_festival_emblem',  # PackType1 导表要求 type5 周期；实际有效期按 106113 活动时间（CreateActivityBoundGift）
          Name='黑金鉴赏证', Desc='解锁黑金手册、鉴赏家专享商店（钻石宝箱5折、红色宝箱）与每日礼包一键全买特价。', Tag='', Priority=1006,
          Privilege=PRIV)

CP.clone('902', CHAIN, Name='感恩鉴赏每日礼包', Icon='DK_img_card_v2_pack_festival_t3', Video='',
         PackList='|'.join(PK[k] for k in ('t1', 't2', 't3')), CustomParameters=f'5|{PK["all"]}',
         备注='节日集卡册每日礼包：组合模式三档+一键全买 2081004；鉴赏家价 2081005 待开发换包')
AOT.clone('106112', AO, 列1='26黑五-节日集卡册-每日礼包（每日刷新）', ActvName='感恩鉴赏每日礼包', ActvDesc='每日限购感恩鉴赏宝箱，集齐节日藏品！',
          ContentID=CHAIN, ChainPackID=CHAIN, PackDailyRefresh=1, ActivityBoundPacks=PK['bp'], ActvRule='', DailyPopup='',
          ActvIcon='DK_img_card_v2_festival_emblem', ActvImg='DK_img_card_v2_festival_cover', GroupId=168)

# ── 权益 + 专享商店
PV.clone('105', PRIV, PrivilegeType=2, PrivilegeName2='鉴赏家专享商店', PrivilegeUnlockDesc='', DK_DisplayKey='', EffectParam=SHOP,
         DurationType=1, Duration='21d')
SC.clone('1601', SHOP, ShopName='鉴赏家专享', RefreshType=3, ShowType=3, 备注='节日集卡册-黑金鉴赏证权益商店（Privilege 120 解锁）')
SG.edit('161', Content=f'1601|{SHOP}')
for sid, note, item, price, lim, refresh in (('1602001', '鉴赏宝箱·蓝（鉴赏家5折）', BLUE, 40, 2, '1'), ('1602002', '鉴赏宝箱·紫（鉴赏家5折）', PURPLE, 200, 2, '1'),
                                             ('1602003', '鉴赏宝箱·橙（鉴赏家5折）', ORANGE, 1000, 1, '1'), ('1602004', '鉴赏宝箱·红（仅鉴赏家，本期3）', RED, 5000, 3, '')):
    SI.clone('1601009', sid, ShopType=SHOP, 列1=note, Sort=int(sid[-1]) + 1000, ItemID=item, Price=price, ConsumeItem='1002',
             BuyMax=lim, Limit=lim, RefreshType=refresh, RequirementPurchase='{}')


# ── 修 v2 手册特殊格错位：祈福烛台是第 3 章第 9 件 11232809（v2 误写成 11232808 怀旧留声机）
CD = F('CardGallary__CardGallary')
CD.edit('11232808', FirstGotRewards='0'); CD.edit('11232809', FirstGotRewards='826154')

# ── 黑金手册：CardGallary 新增列 BpFirstGotRewards（8d 手册读这一列展示；领取协议待服务端开发）
WINE, LEGEND_TOKEN, SPEED1H = '7001', '52003', '11004'
BP_CELL = {'11233009': reward('节日集卡册-黑金手册·黑金王冠', [(WINE, 1), (RED, 1)]),          # 第 5 章 6★
           '11233108': reward('节日集卡册-黑金手册·黄金竖琴', [(WINE, 1)]),                    # 第 6 章 6★
           '11233109': reward('节日集卡册-黑金手册·星光水晶吊灯', [(WINE, 1), (LEGEND_TOKEN, 1), (SPEED1H, 2)])}  # 第 6 章末件 6★
BP_PREVIEW = reward('节日集卡册-黑金手册奖励预览（汇总，仅展示）', [(WINE, 3), (RED, 1), (LEGEND_TOKEN, 1), (SPEED1H, 2)])
# 末尾加列：按「记录尾」追加，不重写其他单元格（表头含多行引号单元格）
rd = csv.reader(io.StringIO('\n'.join(CD.lines), newline=''), delimiter='\t'); ends = []; recs = []
for rec in rd: ends.append(rd.line_num - 1); recs.append(rec)
HDR = {0: 'cs', 1: 'int', 2: '', 3: '黑金手册（集卡册付费线）首次获得该卡的奖励 Reward 组，0=无', 4: '黑金手册奖励', 5: 'BpFirstGotRewards'}
for i, (e, rec) in enumerate(zip(ends, recs)):
    if not rec and i > 5: continue
    v = HDR.get(i, BP_CELL.get(rec[0], '0') if rec and rec[0].isdigit() else '')
    CD.lines[e] += '\t' + v
CD.edited.add('BpFirstGotRewards列')

for f in (RW, PKT, CP, AOT, PV, SC, SG, SI, CD): f.save()
print('黑金手册预览汇总 gid', BP_PREVIEW)
print('Reward groups', 826162, '..', GID[0] - 1, '| rows', 16191056, '..', RID[0] - 1)
