# -*- coding: utf-8 -*-
"""挖孔通行证：照福箱 63001-63060 克隆三轨奖励，钥匙1226→能量铲8501001（按 $0.25→$0.20 等价换算 ×1.25）"""
import io, sys

REPO = r'C:\x3\gdconfig-digsel'
TSV = REPO + r'\tsv\Reward__Reward.tsv'
SRC_LO, SRC_HI = 63001, 63060      # 福箱三轨
DST_LO = 63500                     # 挖孔三轨（三分支全空）
SEQ_START = 41003974               # Reward col0 起始（挖孔段末行 41003973 之后）
KEY_ITEM, SHOVEL = '1226', '8501001'
RATE = 0.25 / 0.20                 # 钥匙$0.25 → 铲$0.20，等价换算 ×1.25
DRY = '--dry-run' in sys.argv

raw = io.open(TSV, encoding='utf-8', newline='').read()
lines = raw.split('\n')
hdr_n = 6

# 收集源行（按组聚合，保持组内顺序）
src = {}
for ln in lines[hdr_n:]:
    if not ln.strip():
        continue
    p = ln.split('\t')
    if len(p) < 6 or not p[1].strip().isdigit():
        continue
    g = int(p[1])
    if SRC_LO <= g <= SRC_HI:
        src.setdefault(g, []).append(p)

ncol = len(lines[hdr_n].split('\t'))
new_rows = []
seq = SEQ_START
report = []
for i, g in enumerate(range(SRC_LO, SRC_HI + 1)):
    dst_g = DST_LO + i
    items = []
    for p in src.get(g, []):
        q = list(p)
        q[0] = str(seq); seq += 1
        q[1] = str(dst_g)
        if q[3].strip() == KEY_ITEM:                    # 钥匙 → 能量铲
            q[3] = SHOVEL
            q[4] = '能量铲'
            try:
                q[5] = str(max(1, int(round(float(q[5]) * RATE))))
            except Exception:
                pass
        note_i = 11 if ncol > 11 else len(q) - 1
        q[note_i] = '挖孔通行证 三轨奖励（克隆福箱 %d，钥匙→能量铲 x%.2f）' % (g, RATE)
        if len(q) != ncol:
            q = (q + [''] * ncol)[:ncol]
        items.append(q)
        report.append('%d→%d  %s x%s' % (g, dst_g, q[4], q[5]))
    new_rows.extend(items)

print('源组 %d 个 → 新组 %d 个，共 %d 行，seq %d-%d' % (len(src), SRC_HI - SRC_LO + 1, len(new_rows), SEQ_START, seq - 1))
for r in report[:6]:
    print('   ', r)
print('    ...')
for r in report[-4:]:
    print('   ', r)

if DRY:
    print('[dry-run] 未写盘')
else:
    # 插在挖孔段末行（seq 41003973）之后，纯物理行插入，不经 csv.writer
    anchor = None
    for idx, ln in enumerate(lines):
        if ln.startswith('41003973\t'):
            anchor = idx; break
    assert anchor is not None, '找不到锚点行 41003973'
    out = lines[:anchor + 1] + ['\t'.join(r) for r in new_rows] + lines[anchor + 1:]
    io.open(TSV, 'w', encoding='utf-8', newline='').write('\n'.join(out))
    print('[OK] 已插入 %d 行（列数统一 %d）' % (len(new_rows), ncol))
