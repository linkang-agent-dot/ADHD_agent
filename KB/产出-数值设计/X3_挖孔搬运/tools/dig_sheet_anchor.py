# -*- coding: utf-8 -*-
"""页签块定位：**按表头文字找行号，禁止写死行号**。

☠ 2026-09-21 实摔：别人把页签「二、需要你拍板/复核」那 30 条整块删了，
整页往上移 **39 行**。刷页签的脚本如果写死 `A202:Q302` 这种范围，
再跑一次就会把数据写到别人的内容上——而且不会报错。
（当天没出事只是因为那两次写入恰好是"先读后写"，落点是现读的。）

用法：
    from dig_sheet_anchor import find_block
    head = find_block(SID, TAB, '关卡')          # 返回表头所在行号(1-based)
    head = find_block(SID, TAB, '海港补给站 ActvExchange（ContentID 8501）')

找不到 / 找到多处都直接抛错，不猜。
"""
import sys


def _gs():
    sys.path.insert(0, r'C:\ADHD_agent\scripts')
    import gsheet_utils as gs
    return gs


def find_block(sid, tab, anchor, col='A', exact=True):
    """按 col 列的单元格文字定位行号（1-based）。exact=False 时用包含匹配。"""
    gs = _gs()
    vals = gs.get_values(sid, tab, '%s1:%s1000' % (col, col))
    hits = []
    for i, r in enumerate(vals, 1):
        c = (r[0] if r else '').strip()
        if (c == anchor) if exact else (anchor in c):
            hits.append(i)
    if not hits:
        raise SystemExit('[停] 页签里找不到锚点 %r（%s 列）——页签结构可能又被改了，先人工看一眼再跑。' % (anchor, col))
    if len(hits) > 1:
        raise SystemExit('[停] 锚点 %r 命中多行 %s，换一个更唯一的锚点。' % (anchor, hits))
    return hits[0]


def expect(head_row, expected, what=''):
    """把「现在定位到的行」和「脚本里记的旧行号」对一下，不一致就提示（不拦）。"""
    if head_row != expected:
        print('[注意] %s 表头行 %d ≠ 脚本里记的 %d（页签移过位），本次按 %d 写。'
              % (what, head_row, expected, head_row))
    return head_row
