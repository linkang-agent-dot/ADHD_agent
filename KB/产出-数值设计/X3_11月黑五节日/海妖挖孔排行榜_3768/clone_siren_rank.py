# -*- coding: utf-8 -*-
"""X3NEW-3768 黑五海妖挖孔排行榜：一次性克隆配置（10-22）。
用法：python clone_siren_rank.py <worktree根>   （带断言，不可重跑：目标 ID 已存在即报错）

骨架：外壳克隆 106030（ActvType 6 跨服积分榜），名次/奖励克隆挖孔榜 2085，计分 1 分/铲。
依赖占号（美术未出，先借一期件，FINAL 前必换）：
  海妖二期 MechaSkin 40020203 + 解锁道具 54005(永久)/54006(7天)  ← 借 40020202 的视频/头像/模型 DK
  新头衔 Item 82044-82046 / PlayerTitle 133-135                  ← 借深潮 205-207 的图 DK；铭牌 NP_133~135 未做
"""
import io
import os
import sys

WT = sys.argv[1]
T = os.path.join(WT, 'gdconfig', 'tsv')

AO, SCORE, TASK, RANK, RULE = '106031', '6031', '2354', '2097', '16088'
SKIN, ITEM_P, ITEM_7 = '40020203', '54005', '54006'
TITLE_ITEM = {'82021': '82044', '82022': '82045', '82023': '82046'}
TITLE = {'205': '133', '206': '134', '207': '135'}
SKIN_NAME = '提亚马特·深渊加冕'  # 暂名（设计路线 A「深渊加冕」）
TITLE_NAME = {'205': '深渊·璀璨冠', '206': '深渊·黄金冠', '207': '深渊·白银冠'}  # 暂名
GROUP_MAP = {'85301': '85344', '85302': '85345', '85341': '85346', '85303': '85347',
             '85342': '85348', '85343': '85349', '85304': '85350', '85305': '85354'}
SLOT_SRC = ['1005036', '1005037', '1005038', '1005039', '1005040', '1006013', '1006014', '1006015']
SLOT_DST = [str(1009565 + i) for i in range(8)]
REWARD_ROW0 = 16190400
OBTAIN = '黑五海妖排行榜获取'


def load(name):
    p = os.path.join(T, name + '.tsv')
    s = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    return p, s.split(nl), nl


PENDING = []


def save(p, L, nl):
    PENDING.append((p, nl.join(L)))  # 全部断言通过后才落盘，见文件末尾


def row(L, rid, col=0):
    hit = [i for i, l in enumerate(L) if len(l.split('\t')) > col and l.split('\t')[col] == rid]
    assert len(hit) == 1, (rid, len(hit))
    return hit[0]


def absent(L, rid, col=0):
    assert not any(len(c) > col and c[col] == rid for c in (l.split('\t') for l in L[4:] if l)), ('已存在', rid)


def append_after(L, anchor_idx, new_rows):
    L[anchor_idx + 1:anchor_idx + 1] = new_rows


def clone(L, src, dst, edits):
    c = L[row(L, src)].split('\t')
    c[0] = dst
    for k, v in edits.items():
        c[k] = v
    return '\t'.join(c)


# ---------- MechaSkin ----------
p, L, nl = load('Mecha__MechaSkin')
absent(L, SKIN)
c = L[row(L, '40020202')].split('\t')
assert c[6] == '54001|54002'
new = clone(L, '40020202', SKIN, {1: SKIN_NAME, 6: ITEM_P + '|' + ITEM_7})
append_after(L, row(L, '40020202'), [new]); save(p, L, nl)

# ---------- Item：海妖二期解锁道具 + 新头衔道具 ----------
p, L, nl = load('Item__Item')
for d in (ITEM_P, ITEM_7, *TITLE_ITEM.values()):
    absent(L, d)
c = L[row(L, '54001')].split('\t')
i_eff = c.index('40020202|-1')
c7 = L[row(L, '54002')].split('\t')
i_eff7 = c7.index('40020202|604800')
i_obt = c.index('该皮肤暂未开放获取途径')
rows = [
    clone(L, '54001', ITEM_P, {1: SKIN_NAME + '（永久）', 3: '使用后永久解锁' + SKIN_NAME, i_eff: SKIN + '|-1', i_obt: OBTAIN}),
    clone(L, '54002', ITEM_7, {1: SKIN_NAME + '（7天）', 3: '使用后获得7天' + SKIN_NAME + '体验', i_eff7: SKIN + '|604800', i_obt: OBTAIN}),
]
append_after(L, row(L, '54002'), rows)
anchor = row(L, '82023')
trows = []
for s_id, d_id in TITLE_ITEM.items():
    c = L[row(L, s_id)].split('\t')
    t_src = {'82021': '205', '82022': '206', '82023': '207'}[s_id]
    i_eff = c.index(t_src + '|-1')
    i_obt = c.index('挖孔海底探秘排行榜获取')
    nm = TITLE_NAME[t_src]
    trows.append(clone(L, s_id, d_id, {1: nm + '（头衔）', 2: '道具-黑五海妖挖孔榜',
                                       3: c[3].replace('海底探秘排行榜', '黑五海妖排行榜'),
                                       i_eff: TITLE[t_src] + '|-1', i_obt: OBTAIN}))
append_after(L, anchor, trows); save(p, L, nl)

# ---------- PlayerTitle ----------
p, L, nl = load('PlayerTitle__PlayerTitle')
for d in TITLE.values():
    absent(L, d)
new = [clone(L, s, d, {1: TITLE_NAME[s], 5: OBTAIN}) for s, d in TITLE.items()]
append_after(L, row(L, '207'), new); save(p, L, nl)

# ---------- ActvScoreTask / ActvScore ----------
p, L, nl = load('ActvScore__ActvScoreTask')
absent(L, TASK)
append_after(L, row(L, '2352'), [clone(L, '2217', TASK, {2: '1'})]); save(p, L, nl)
p, L, nl = load('ActvScore__ActvScore')
absent(L, SCORE)
c = L[row(L, '6030')].split('\t'); assert c[3] == '2352'
append_after(L, row(L, '6030'), [clone(L, '6030', SCORE, {1: '黑五海妖排行|ScoreGroup留空=无积分目标档位,积分仅用于排行(照觉醒榜6551)', 2: '', 3: TASK})]); save(p, L, nl)

# ---------- RankCfg ----------
p, L, nl = load('Rank__RankCfg')
absent(L, RANK)
c = L[row(L, '2095')].split('\t'); assert c[14] == '430'
append_after(L, row(L, '2096') if any(l.split('\t')[0] == '2096' for l in L) else row(L, '2095'),
             [clone(L, '2095', RANK, {1: '活动-26黑五-海妖挖孔跨服积分榜(消耗打捞铲1个=1分)', 2: '打捞铲积分榜', 14: '1500'})])
save(p, L, nl)

# ---------- Reward ----------
p, L, nl = load('Reward__Reward')
for g in GROUP_MAP.values():
    absent(L, g, 1)
item_map = {'54001': ITEM_P, **TITLE_ITEM}
name_map = {'54001': SKIN_NAME + '(永久)', '82021': TITLE_NAME['205'] + '（头衔）',
            '82022': TITLE_NAME['206'] + '（头衔）', '82023': TITLE_NAME['207'] + '（头衔）'}
rid = REWARD_ROW0
new = []
for src_g, dst_g in GROUP_MAP.items():
    src_rows = [l for l in L[4:] if l and len(l.split('\t')) > 1 and l.split('\t')[1] == src_g]
    assert src_rows, src_g
    for l in src_rows:
        c = l.split('\t')
        absent(L, str(rid))
        c[0] = str(rid); c[1] = dst_g
        if c[3] in item_map:
            c[4] = name_map[c[3]]; c[3] = item_map[c[3]]
        if len(c) > 14 and c[14] == l.split('\t')[0]:
            c[14] = str(rid)
        new.append('\t'.join(c)); rid += 1
last = max(i for i, l in enumerate(L) if l and l.split('\t')[0].isdigit())
append_after(L, last, new); save(p, L, nl)
print('reward rows', REWARD_ROW0, '-', rid - 1)

# ---------- RankRewardSlotCfg ----------
p, L, nl = load('Rank__RankRewardSlotCfg')
for d in SLOT_DST:
    absent(L, d)
new = []
for s, d in zip(SLOT_SRC, SLOT_DST):
    c = L[row(L, s)].split('\t')
    assert c[1] == '2085'
    c[0] = d; c[1] = RANK; c[4] = GROUP_MAP[c[4]]
    c[5] = c[5].replace('海底探秘-挖孔跨服积分排名', '26黑五-海妖挖孔跨服榜').replace('（档位/养成对齐福箱2010）', '（克隆挖孔榜2085，皮换二期）')
    new.append('\t'.join(c))
last = max(i for i, l in enumerate(L) if l and l.split('\t')[0].isdigit())
append_after(L, last, new); save(p, L, nl)

# ---------- RuleTips ----------
p, L, nl = load('RuleTips__RuleTips')
absent(L, RULE)
txt = ('1.活动期间，在海底探秘中每消耗1个打捞铲获得1积分。\\n'
       '2.积分达到1500即可登上跨服排行榜，活动结束后按最终排名发放奖励。\\n'
       '3.前20名可获得' + SKIN_NAME + '（永久）及深渊系列头衔。')
append_after(L, row(L, '16087') if any(l.split('\t')[0] == '16087' for l in L) else row(L, '16073'),
             [clone(L, '16073', RULE, {3: txt})])
save(p, L, nl)

# ---------- ActvOnline ----------
p, L, nl = load('ActvOnline__ActvOnline')
absent(L, AO)
c = L[row(L, '106030')].split('\t')
assert c[4] == '6030' and c[5] == '6' and c[20] == '2095'
edits = {1: '26黑五-海妖挖孔跨服积分榜(消耗打捞铲1个=1分;满1500分上榜;前20=提亚马特二期永久+深渊头衔;段2 11-13~19;UIOverride=累充式橱窗)',
         2: '深渊加冕', 3: '在海底探秘消耗打捞铲登上跨服榜，前20名赢取' + SKIN_NAME + '！',
         4: SCORE, 6: '1', 13: RULE, 20: RANK, 33: '8501001', 38: '168',
         # 图标/背景暂借挖孔 108501 的件（占位，海妖二期包装出来后换）
         21: 'DK_img_Activity_digkey_hud_icon', 22: 'DK_img_Activity_Monopoly_deepsea_bg'}
while len(c) <= 57:
    c.append('')
new = c[:]
new[0] = AO
for k, v in edits.items():
    new[k] = v
new[57] = 'UIActvCumRecharge'
append_after(L, row(L, '106030'), ['\t'.join(new)]); save(p, L, nl)

for _p, _s in PENDING:
    io.open(_p, 'w', encoding='utf-8', newline='').write(_s)
print('ok', len(PENDING), 'files')
