# -*- coding: utf-8 -*-
"""刷 GSheet 页签第七节「成就礼包 AchievePack 121」= 行 183(表头)~199(合计)。

列沿用原表 A~H，新增 I 列「紫夜迷航（纪念卡）」。数据全部从 snap/ 现读（含合并预览）。
用法：python dig_sheet_ach_block.py [--write]
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
WRITE = '--write' in sys.argv
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D

SID = '15XQwoAnqPYONy13prs-aRRm09wtOcnhrIomsGMW-l7U'
TAB = 'X3-挖孔(异星探索)'
from dig_sheet_anchor import find_block, expect
HEAD_ROW = expect(find_block(SID, TAB, '顺位'), 183, '第七节成就礼包表')
FIRST, LAST = HEAD_ROW + 1, HEAD_ROW + 16
REF = io.open(os.path.join('snap', '_REF.txt'), encoding='utf-8').read().strip()

# (顺位, 门槛关, PackID) —— 顺序＝AchievePack 121 的 PackList
ORDER = [(1, 1, '208516'), (2, 5, '208511'), (3, 10, '208512'), (4, 15, '208513'),
         (5, 20, '208514'), (6, 25, '208515'), (7, 30, '208517'), (8, 35, '208518'),
         (9, 40, '208519'), (10, 45, '208520'), (11, 50, '208521'), (12, 60, '208522'),
         (13, 70, '208523'), (14, 80, '208524'), (15, 85, '208525')]

pk = D.load('Pack__Pack.tsv')
hp, sp = D.hdr(pk, 'ID')
PK = {r[0].strip(): r for r in pk[sp:] if r and r[0].strip()}
pp = D.load('Pack__PackPrice.tsv')
hpp, spp = D.hdr(pp, 'Dollar')
PRICE = {r[0].strip(): float(r[hpp['Dollar']]) / 100.0 for r in pp[spp:] if r and r[0].strip()}

rows = [['顺位', '解锁门槛', 'PackID', '售价(Price行)', '打捞铲', '铲/美元', 'Reward',
         '紫夜迷航（纪念卡）', '备注']]
tot_usd = tot_sh = tot_card = 0.0
for seq, th, p in ORDER:
    r = PK[p]
    rid = r[hp['Content']].strip()
    items = D.BY.get(rid, [])
    usd = PRICE.get(r[hp['Price']].strip(), 0.0)
    sh = sum(n for i, n in items if i == '8501001')
    card = sum(n for i, n in items if i == '180092')
    tot_usd += usd; tot_sh += sh; tot_card += card
    rows.append([seq, '通关%d关' % th, p, '$%.2f (%s)' % (usd, r[hp['Price']].strip()),
                 '%g' % sh, '%.1f' % (sh / usd if usd else 0), rid,
                 ('%g' % card) if card else '—',
                 '带卡档，不加铲' if card else '不放卡档，铲已 +10%'])
rows.append(['合计', '', '', '$%.2f' % tot_usd, '%g 铲' % tot_sh, '%.1f' % (tot_sh / tot_usd),
             '', '%g 张' % tot_card,
             '基线 $99.99=700 / $49.99=350，不放卡的档在基线上 +10%%；集满卡只需买 4 个带卡档 = $%.2f'
             % sum(PRICE.get(PK[p][hp['Price']].strip(), 0) for _, _, p in ORDER
                   if sum(n for i, n in D.BY.get(PK[p][hp['Content']].strip(), []) if i == '180092'))])

for r in rows:
    print(' | '.join(str(c) for c in r))
print('\n数据源 %s' % REF)

if WRITE:
    sys.path.insert(0, r'C:\ADHD_agent\scripts')
    import gsheet_utils as gs
    assert len(rows) == LAST - HEAD_ROW + 1, '行数对不上：%d' % len(rows)
    body = [[str(c) for c in r] + [''] * (9 - len(r)) for r in rows]
    assert gs.update_range(SID, TAB, 'A%d:I%d' % (HEAD_ROW, LAST), body), 'write failed'
    assert gs.update_range(SID, TAB, 'B182:I182',
                           [['数据源 %s · 2026-09-21 重刷（成就礼包改为「4 个带卡档集满纪念卡」结构）' % REF]
                            + [''] * 7]), 'note failed'
    print('WROTE A%d:I%d' % (HEAD_ROW, LAST))
