# -*- coding: utf-8 -*-
"""黑五节日集卡册骨架（X3 CardBook，克隆常驻册 1081001「大收藏家」的行形态）。只追加新行，不改既有行。
册 1081002 / 组 11071017-022 / 卡 11232601-11233109 / 卡包 230012-013 / Reward 组 826130-138、行 16191001+。
卡面 / 组封面 / 册封面 DK 暂借大收藏家现役件（占位，美术到了再换）；组奖 / 册奖照大收藏家组 1~6 与册奖原样（数值待线上数据回来再定）。
解锁宿主 = 预购 106911（黑五 D0 起全程；换宿主改 HOST）。
用法: python build_bf_cardbook.py [--dry]
"""
import io, sys, csv, json
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding="utf-8")
T = r'C:/x3-wt-bf202611/gdconfig/tsv/'
DRY = '--dry' in sys.argv
HOST = 106911
BOOK = '1081002'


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
    def setc(s, cells, col, val, old=None):
        j = s.ci(col)
        while len(cells) <= j: cells.append('')
        if old is not None: assert cells[j] == str(old), (s.name, cells[0], col, cells[j], old)
        cells[j] = str(val)
    def save(s):
        if not s.new: return
        print(f'{s.name}: +{len(s.new)} rows  ({s.new[0][0]} .. {s.new[-1][0]})')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write(s.raw + '\n'.join('\t'.join(c) for c in s.new) + '\n')


BK = F('CardGallaryBook__CardGallaryBook'); GP = F('CardGallaryGroup__CardGallaryGroup'); CD = F('CardGallary__CardGallary')
RW = F('Reward__Reward'); IT = F('Item__Item')
RID = [16191001]
def next_rid():
    RID[0] += 1; return str(RID[0] - 1)

# 组定义：名称、描述、(卡名, 星级)×9（顺序 = 设计 v0.1 第二节）
G = [
    ('丰收晚宴', '感恩节的长桌摆满丰收，每一道菜都盛着一年的好运。',
     [('南瓜派', 3), ('烤玉米串', 3), ('蔓越莓果酱罐', 3), ('热苹果酒杯', 3), ('枫叶餐巾环', 3), ('麦穗花束', 3), ('南瓜灯烛台', 3), ('金烤火鸡大餐盘', 4), ('丰饶之角', 4)]),
    ('黑五集市', '午夜集市灯火通明，最好的珍品只留给眼疾手快的人。',
     [('缎带礼盒', 3), ('纸质购物袋', 3), ('黄铜收银铃', 3), ('包装丝带卷', 3), ('午夜集市提灯', 3), ('银质优惠币', 3), ('丝绒首饰盒', 4), ('金色购物车摆件', 4), ('水晶橱窗音乐盒', 4)]),
    ('巡航宝藏', '骰子落定，罗盘指向下一座藏着惊喜的岛屿。',
     [('象牙骰子', 3), ('黄铜罗盘', 3), ('航海望远镜', 3), ('羊皮藏宝图', 3), ('船舵钥匙扣', 3), ('漂流瓶', 4), ('金币宝箱', 4), ('星盘六分仪', 4), ('黄金船首像', 5)]),
    ('月下猎场', '银叶林间月光如水，女神的猎场只向心意相通的人敞开。',
     [('银叶箭羽', 3), ('皮革箭袋', 3), ('鹿角发饰', 3), ('林间银铃', 3), ('新月吊坠', 4), ('月光圣泉瓶', 4), ('银月猎犬雕像', 4), ('猎手披风扣', 4), ('银月长弓', 5)]),
    ('深海垂钓', '抛下鱼线的那一刻，深海里的珍宝也在等待上钩。',
     [('竹制鱼竿', 3), ('彩羽鱼漂', 3), ('贝壳鱼篓', 3), ('金鳞小鱼', 4), ('珊瑚鱼钩', 4), ('黑珍珠', 4), ('深海灯笼鱼', 4), ('海妖鳞片', 5), ('三叉戟', 5)]),
    ('星夜秘术', '星辰魔典翻到最后一页，命运的筹码在你手中闪光。',
     [('星砂沙漏', 3), ('星图卷轴', 3), ('水晶球', 4), ('魔法墨水瓶', 4), ('星辰筹码', 4), ('月冠', 4), ('钥匙权杖', 5), ('星辰魔典', 5), ('黄金老虎机摆件', 5)]),
]
SRC_GROUPS = ['11071001', '11071002', '11071003', '11071004', '11071005', '11071006']   # 占位 DK / 组奖来源

def clone_reward(src_gid, new_gid, note, ext2=None):
    rows = RW.rows_where('RewardID', src_gid); assert rows, src_gid
    for r in rows:
        c = list(r); rid = next_rid(); c[0] = rid; c[1] = str(new_gid); c[RW.ci('列2')] = note
        if ext2: RW.setc(c, 'ExtParams2', ext2, old='1081001')
        RW.add(c)

group_ids = []
for gi, (gname, gdesc, cards) in enumerate(G):
    gid = str(11071017 + gi); group_ids.append(gid)
    src = GP.row(SRC_GROUPS[gi]); src_cards = json.loads(src[GP.ci('CardID')])
    card_ids = []
    for ci_, (cname, star) in enumerate(cards):
        cid = str(11232601 + gi * 100 + ci_); card_ids.append(cid)
        c = list(CD.row(src_cards[ci_])); c[0] = cid
        CD.setc(c, 'Comment', gname); CD.setc(c, 'Comment2', cname); CD.setc(c, 'Category', gid); CD.setc(c, 'Star', star)
        CD.setc(c, 'LcName', cname); CD.setc(c, 'LcDesc', cname); CD.setc(c, 'DisplayOrder', str(int(cid) + 6000))
        CD.setc(c, 'Recycle', {3: '1', 4: '5', 5: '10'}[star])   # 照常驻册 3★=1 / 5★=10，4★取中
        CD.add(c)   # DisplayKey 暂借源卡（占位）
    rg = str(826130 + gi); clone_reward(src[GP.ci('RewardsFirst')], rg, f'黑五集卡册-{gname}-组奖')
    c = list(src); c[0] = gid
    GP.setc(c, 'Comment', gname); GP.setc(c, 'CardID', json.dumps([int(x) for x in card_ids], separators=(',', ':')))
    GP.setc(c, 'LcName', gname); GP.setc(c, 'LcDesc', gdesc); GP.setc(c, 'DisplayOrder', gid)
    GP.setc(c, 'RewardsFirst', rg); GP.setc(c, 'RewardsFollow', '0'); GP.add(c)

# 卡包：混星包（克隆 230003 启航宝箱）/ 高星包（克隆 230005 臻选宝箱），抽卡限定本册
PACKS = [('230012', '230003', '826137', '黑五狂欢卡包', '开出 1 张黑五狂欢收藏卡，大概率蓝色、小概率紫色。'),
         ('230013', '230005', '826138', '黑五臻藏卡包', '开出 1 张黑五狂欢收藏卡，大概率紫色、小概率橙色。')]
for nid, sid, rg, name, desc in PACKS:
    s = IT.row(sid); clone_reward(s[IT.ci('UseParameter')], rg, f'黑五集卡册-{name}', ext2=BOOK)
    c = list(s); c[0] = nid
    IT.setc(c, 'Name', name); IT.setc(c, 'Desc', desc); IT.setc(c, 'UseParameter', rg); IT.setc(c, 'ObtainID', '')
    IT.add(c)   # DK_Icon 暂借源卡包（占位）
# 类型 6 行的 ItemID 列在常驻册里填的是卡包本身，跟着换
for c in RW.new:
    if c[2] == '6' and c[3] in ('230003', '230005'): c[3] = {'230003': '230012', '230005': '230013'}[c[3]]

# 册
clone_reward('825253', '826136', '黑五集卡册-集齐全册奖')   # 头像框 230008 占位，待黑五头像框
c = list(BK.row('1081001')); c[0] = BOOK
BK.setc(c, 'Comment', '黑五狂欢收藏册'); BK.setc(c, 'GroupID', json.dumps([int(x) for x in group_ids], separators=(',', ':')))
BK.setc(c, 'LcName', '黑五狂欢收藏册'); BK.setc(c, 'LcDesc', '黑五狂欢限时收藏，集齐全册赢取专属头像框！')
BK.setc(c, 'DisplayOrder', '99999998'); BK.setc(c, 'CardPackID', '[230012,230013]'); BK.setc(c, 'Rewards', '826136')
BK.setc(c, 'OpenReq', json.dumps({"Op": "and", "Args": [{"Op": "ge", "Typ": "actvstart", "Id": HOST, "Val": 1}]}, separators=(',', ':')))
BK.add(c)

for f in (BK, GP, CD, RW, IT): f.save()
print('reward rows used up to', RID[0] - 1)
