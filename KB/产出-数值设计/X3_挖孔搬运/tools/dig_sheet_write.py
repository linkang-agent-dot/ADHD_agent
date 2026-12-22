# -*- coding: utf-8 -*-
"""把 dig_sheet_rows.py 生成的 rows.json 写进周年庆数值总表的挖孔页签。
用法：先跑 dig_extract_build.py → dig_sheet_rows.py（产出 rows.json）→ 本脚本。
坑：① 页签不存在要先 add_tab（ensure_grid/update_range 都不会自动建）
    ② 每批检查 update_range 返回值，False = 整块没落地
    ③ 重写前先用空行覆盖旧内容，否则新版比旧版短时会残留旧行
"""
import sys, json, io
sys.path.insert(0, r'C:\ADHD_agent\scripts')
import gsheet_utils as gs

SID = '15XQwoAnqPYONy13prs-aRRm09wtOcnhrIomsGMW-l7U'
TAB = 'X3-挖孔(异星探索)'
BATCH = 300

R = json.load(io.open('rows.json', encoding='utf-8'))
W = len(R[0])
print('rows', len(R), 'cols', W)

assert gs.add_tab(SID, TAB, rows=len(R) + 60, cols=W + 2), 'add_tab failed'
assert gs.ensure_grid(SID, TAB, rows=len(R) + 60, cols=W + 2), 'ensure_grid failed'

# 清旧内容（覆盖写时防残留）
old = gs.get_values(SID, TAB, 'A1:L2000')
clear_n = max(len(old), len(R)) + 5
assert gs.update_range(SID, TAB, 'A1:L%d' % clear_n, [[''] * 12 for _ in range(clear_n)]), 'clear failed'

ok = True
for i in range(0, len(R), BATCH):
    ch = R[i:i + BATCH]
    a1 = 'A%d:%s%d' % (i + 1, chr(64 + W), i + len(ch))
    r = gs.update_range(SID, TAB, a1, ch)
    print(a1, r)
    ok = ok and r
print('ALL OK' if ok else 'FAILED')
