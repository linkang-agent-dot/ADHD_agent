# -*- coding: utf-8 -*-
"""刷 GSheet 页签「累计里程碑」表（行 90 表头 ~ 103 备注）。

改口径（2026-09-21 用户指出）：原表「累计消费」是 **铲数 × 直售锚 $0.20** 的标价，
不是玩家真花的钱。真实付费要走**最优买法模拟**（BP+成就+连锁+累充贪心），
两者差很多：满 100 关 标价 $3,079，实付约 **$1,790**。
本表两个口径并列，倍数以**实付**为准。

用法：python dig_sheet_milestone_block.py [--write]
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
HEAD_ROW = expect(find_block(SID, TAB, '累计里程碑'), 90, '累计里程碑表')
LAST = HEAD_ROW + 13
MARKS = [5, 10, 20, 26, 30, 40, 50, 60, 70, 80, 90, 100]
REF = io.open(os.path.join('snap', '_REF.txt'), encoding='utf-8').read().strip()

_cache = {}


def sim(b):
    if b not in _cache:
        _cache[b] = D.run(float(b), verbose=False)
    return _cache[b]


def min_budget(level, step=10, cap=4000):
    b = step
    while b <= cap:
        if sim(b)['lvl'] >= level:
            return sim(b)
        b += step
    return None


rows = [['累计里程碑', '通关到第N关', '累计实付$（最优买法）', '累计标价$（铲×$0.20）',
         '累计奖励价值$', '倍数@实付', '倍数@标价']]
cum_sh = 0
sh_by_lv = {}
for L in range(1, 101):
    cum_sh += D.NEED[L]
    sh_by_lv[L] = cum_sh
for L in MARKS:
    r = min_budget(L)
    val = sum(D.LGEM[i] for i in range(1, L + 1)) / D.GPU
    listed = sh_by_lv[L] * D.SHOVEL_USD
    paid = r['spent'] if r else 0
    rows.append(['', '第%d关' % L, '$%.2f' % paid, '$%.2f' % listed, '$%.2f' % val,
                 '%.2fx' % (val / paid) if paid else '—', '%.2fx' % (val / listed)])
rows.append(['', '', '', '', '',
             '实付口径全程 %s' % ('、'.join('%d关%.2fx' % (L, float(rows[i + 1][5][:-1]))
                                            for i, L in enumerate(MARKS) if L in (10, 50, 100))),
             '☠「累计消费」原来写的是标价（铲×$0.20），不是玩家真花的钱；实付走最优买法模拟。数据源 %s' % REF])

for r in rows:
    print(' | '.join(str(c) for c in r))

if WRITE:
    sys.path.insert(0, r'C:\ADHD_agent\scripts')
    import gsheet_utils as gs
    assert len(rows) == LAST - HEAD_ROW + 1, '行数对不上 %d' % len(rows)
    body = [[str(c) for c in r] + [''] * (7 - len(r)) for r in rows]
    assert gs.update_range(SID, TAB, 'A%d:G%d' % (HEAD_ROW, LAST), body), 'write failed'
    print('WROTE A%d:G%d' % (HEAD_ROW, LAST))
