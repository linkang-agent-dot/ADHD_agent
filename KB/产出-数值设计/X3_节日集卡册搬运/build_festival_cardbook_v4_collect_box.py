# -*- coding: utf-8 -*-
"""节日集卡册配置 v4：藏品宝箱（用户 10-28 定）。
- 新道具「藏品礼盒」蓝 230018 / 紫 230019 / 橙 230020（同名分品质，UseEffect 2 开随机奖池，克隆远航宝箱 1292/1293/1294 行）。
- 奖池照远航宝箱分布：蓝←白银 937202、紫←黄金 937203、橙←史诗 937204，权重不变，数量 ×0.7（四舍五入、最少 1）——用户「降低一点，分布跟远航差不多」。
- 发放：普通手册 CardGallary.FirstGotRewards 按星级 3★蓝 / 4★紫 / 5–6★橙；
        黑金手册 BpFirstGotRewards 高一档 3★紫 / 4★橙 / 5–6★橙×2。
  原有特殊格（普通 11232809→826154；黑金 11233009/108/109→826165/166/167）保留，用 ItemType 3 子礼包与宝箱合成新组。
- 图标：DK_icon_festival_collect_giftbox_blue/purple/orange（礼盒造型，客户端 MR !4594）。
用法: python build_festival_cardbook_v4_collect_box.py <tsv目录> [--dry]
"""
import io, sys, csv
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding='utf-8')
T = sys.argv[1].rstrip('/\\') + '/'
DRY = '--dry' in sys.argv
SCALE = 0.7
BOX = {'blue': '230018', 'purple': '230019', 'orange': '230020'}
SRC_ITEM = {'blue': '1292', 'purple': '1293', 'orange': '1294'}
SRC_POOL = {'blue': '937202', 'purple': '937203', 'orange': '937204'}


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
    def rows_where(s, col, val):
        j = s.ci(col)
        return [l.split('\t') for l in s.lines if l and l.split('\t')[0].isdigit() and len(l.split('\t')) > j and l.split('\t')[j] == val]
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
        print(f'{s.name}: 改 {len(s.edited)} 行, 加 {[c[0] for c in s.new][:6]}{"..." if len(s.new) > 6 else ""}（共 {len(s.new)}）')
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write('\n'.join(s.lines) + ('\n'.join('\t'.join(c) for c in s.new) + '\n' if s.new else ''))


RW = F('Reward__Reward'); IT = F('Item__Item'); CD = F('CardGallary__CardGallary')
RID = [16191076]; GID = [826170]
TPL_FIXED = RW.row('16191001')


def new_group(note, rows):
    """rows: [(item_type, item_id, num)]，组内行号连续（导表校验）。"""
    g = str(GID[0]); GID[0] += 1
    for typ, item, num in rows:
        c = list(TPL_FIXED); rid = str(RID[0]); RID[0] += 1
        c[0] = rid; RW.setc(c, 'RewardID', g); RW.setc(c, 'ItemType', typ); RW.setc(c, 'ItemID', item); RW.setc(c, 'MinNum', num)
        RW.setc(c, '列2', note); RW.setc(c, 'DisplayOrder', rid); RW.setc(c, '列1', '')
        RW.add(c)
    return g


# ── 奖池：克隆远航宝箱奖池，权重不变，数量 ×0.7
POOL = {}
for q in ('blue', 'purple', 'orange'):
    src = RW.rows_where('RewardID', SRC_POOL[q])
    assert src, SRC_POOL[q]
    g = str(GID[0]); GID[0] += 1; POOL[q] = g
    for r in src:
        c = list(r); rid = str(RID[0]); RID[0] += 1
        c[0] = rid; RW.setc(c, 'RewardID', g)
        for col in ('MinNum', 'MaxNum'):
            v = c[RW.ci(col)] if RW.ci(col) < len(c) else ''
            if v.isdigit() and int(v) > 0:
                RW.setc(c, col, max(1, int(int(v) * SCALE + 0.5)))
        RW.setc(c, '列2', f'节日集卡册-藏品宝箱·{q}奖池（照远航 {SRC_POOL[q]} ×{SCALE}）'); RW.setc(c, 'DisplayOrder', rid)
        RW.add(c)

# ── 道具
QNAME = {'blue': '蓝', 'purple': '紫', 'orange': '橙'}
for q in ('blue', 'purple', 'orange'):
    IT.clone(SRC_ITEM[q], BOX[q], Name='藏品礼盒', Desc='使用后，可随机获得以下奖励中的一件。', UseParameter=POOL[q], IsCount=1, Order=9997,
             DK_Icon='DK_icon_festival_collect_giftbox_' + q)

# ── 发放组
G = {'blue': new_group('节日集卡册-普通手册·藏品宝箱蓝', [('1', BOX['blue'], 1)]),
     'purple': new_group('节日集卡册-藏品宝箱紫', [('1', BOX['purple'], 1)]),
     'orange': new_group('节日集卡册-藏品宝箱橙', [('1', BOX['orange'], 1)]),
     'orange2': new_group('节日集卡册-黑金手册·藏品宝箱橙×2', [('1', BOX['orange'], 2)])}
FREE_BY_STAR = {'3': G['blue'], '4': G['purple'], '5': G['orange'], '6': G['orange']}
BP_BY_STAR = {'3': G['purple'], '4': G['orange'], '5': G['orange2'], '6': G['orange2']}

si, fi, bi = CD.ci('Star'), CD.ci('FirstGotRewards'), CD.ci('BpFirstGotRewards')
stat = {'free': {}, 'bp': {}}
for cid in sorted((k for k in CD.ids if k.isdigit() and 11232601 <= int(k) <= 11233199), key=int):
    c = CD.row(cid); star = c[si]
    old_free = c[fi] if fi < len(c) else ''
    old_bp = c[bi] if bi < len(c) else ''
    free = FREE_BY_STAR[star]; bp = BP_BY_STAR[star]
    if old_free not in ('', '0'):   # 特殊格：原奖励 + 宝箱
        free = new_group(f'节日集卡册-普通手册·{cid}特殊格+藏品宝箱', [('3', old_free, 1), ('1', BOX['purple' if star == '4' else ('blue' if star == '3' else 'orange')], 1)])
    if old_bp not in ('', '0'):
        box = {'3': ('purple', 1), '4': ('orange', 1)}.get(star, ('orange', 2))
        bp = new_group(f'节日集卡册-黑金手册·{cid}特殊格+藏品宝箱', [('3', old_bp, 1), ('1', BOX[box[0]], box[1])])
    CD.edit(cid, FirstGotRewards=free, BpFirstGotRewards=bp)
    stat['free'][star] = stat['free'].get(star, 0) + 1

for f in (RW, IT, CD): f.save()
print('奖池', POOL, '发放组', G)
print('Reward groups 826170..', GID[0] - 1, '| rows 16191076..', RID[0] - 1, '| 卡数按星', stat['free'])
