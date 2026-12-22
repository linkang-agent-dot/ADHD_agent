# 海妖阶段奖改版 11-04：通关线纪念卡 23 张挪进阶段奖(7档)，空出的10关照前一关补普通奖励
import sys, io
T = r'C:/x3p-wt-siren-stage-v2-20261104/gdconfig/tsv/'
CARD = '180092'
def load(f): return open(T+f, encoding='utf-8', newline='').read().split('\n')
def save(f, L): open(T+f, 'w', encoding='utf-8', newline='').write('\n'.join(L))

# ---------- ActvScoreGroup ----------
f = 'ActvScore__ActvScoreGroup.tsv'; L = load(f)
idx = [i for i, x in enumerate(L) if x.split('\t')[0] == '603102']; assert len(idx) == 1
tmpl = L[idx[0]].split('\t'); assert tmpl[1] == '6031' and len(tmpl) == 5
new_stage = [('603103', '100', '85361'), ('603104', '300', '85362'), ('603105', '1000', '85363'),
             ('603106', '1800', '85364'), ('603107', '2400', '85365')]
assert not any(x.split('\t')[0] in [s[0] for s in new_stage] for x in L)
rows = ['\t'.join([sid, '6031', aim, rg, '黑五海妖阶段奖(11-04改版:通关线纪念卡挪入)']) for sid, aim, rg in new_stage]
L[idx[0]+1:idx[0]+1] = rows
save(f, L)

# ---------- Reward ----------
f = 'Reward__Reward.tsv'; L = load(f)
byid = {x.split('\t')[0]: i for i, x in enumerate(L) if x}
cols = lambda i: L[i].split('\t')
tmpl = cols(byid['16190442']); assert tmpl[3] == '54007' and len(tmpl) == 15
card_name = '紫夜迷航（纪念卡）'
# (rowid, group, count, displayOrder)
add = [('16190443', '85355', 4, 2),  # 650: 原L25+L30
       ('16190444', '85356', 3, 2),  # 1200: 原L40
       ('16190445', '85361', 2, 1),  # 100: 原L5+L10
       ('16190446', '85362', 4, 1),  # 300: 原L15+L20
       ('16190447', '85363', 3, 1),  # 1000: 原L35
       ('16190448', '85364', 3, 1),  # 1800: 原L45
       ('16190449', '85365', 4, 1)]  # 2400: 原L50
for rid, *_ in add: assert rid not in byid
used_groups = {x.split('\t')[1] for x in L[20:] if x}
for g in ['85361', '85362', '85363', '85364', '85365']: assert g not in used_groups, g
newrows = []
for rid, g, n, order in add:
    c = list(tmpl); c[0] = rid; c[1] = g; c[3] = CARD; c[4] = card_name; c[5] = str(n); c[6] = ''
    c[11] = '黑五海妖阶段奖纪念卡(11-04由挖孔通关线挪入,总量62不变)'; c[14] = str(order)
    newrows.append('\t'.join(c))
L[byid['16190442']+1:byid['16190442']+1] = newrows
save(f, L)

# 通关线：10个里程碑关的纪念卡行改成前一关同款奖励
L = load(f); byid = {x.split('\t')[0]: i for i, x in enumerate(L) if x}
lv = [x.split('\t') for x in load('ActvDigKeys__ActvDigKeysLevel.tsv')]
lvmain = {int(c[1]): c[8] for c in lv[6:] if len(c) > 8 and c[2] == '1' and c[0].isdigit()}
grp_rows = {}
for i, x in enumerate(L[20:], 20):
    c = x.split('\t')
    if len(c) > 1: grp_rows.setdefault(c[1], []).append(i)
moved = 0; report = []
for lvl in range(5, 55, 5):
    g = lvmain[lvl]; rs = grp_rows[g]; assert len(rs) == 1, (lvl, g)
    c = L[rs[0]].split('\t'); assert c[3] == CARD, (lvl, c[3])
    pg = lvmain[lvl-1]; prs = grp_rows[pg]; assert len(prs) == 1
    p = L[prs[0]].split('\t')
    moved += int(c[5])
    old = (c[3], c[5])
    c[2], c[3], c[4], c[5], c[6] = p[2], p[3], p[4], p[5], p[6]
    c[9], c[10] = p[9], p[10]
    c[11] = f'挖孔 Level {lvl} 通关奖励；11-04 纪念卡x{old[1]}挪入阶段奖，此关改照 Level {lvl-1} 同款：{p[4]} x{p[5]}'
    L[rs[0]] = '\t'.join(c); report.append((lvl, old[1], p[3], p[4], p[5]))
assert moved == 23, moved
save(f, L)
for r in report: print('L%d 卡x%s -> %s %s x%s' % r)

# ---------- ActvOnline 106031 备注/门槛说明不改；视频 DK 不走 DK_Video(那条按 SBS 透明片播) ----------
print('ok')
