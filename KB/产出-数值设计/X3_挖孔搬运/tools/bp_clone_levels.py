# -*- coding: utf-8 -*-
"""挖孔通行证 20 级：BattlePassScoreReward 新组 9203，三轨指向 63500-63559"""
import io, sys

TSV = r'C:\x3\gdconfig-digsel\tsv\ActvBattlePassScore__BattlePassScoreReward.tsv'
SRC_GROUP, DST_GROUP = '165', '9203'
DRY = '--dry-run' in sys.argv

raw = io.open(TSV, encoding='utf-8', newline='').read()
lines = raw.split('\n')
hdr_n = 6

src = [ln.split('\t') for ln in lines[hdr_n:]
       if ln.strip() and len(ln.split('\t')) > 6 and ln.split('\t')[1].strip() == SRC_GROUP]
assert len(src) == 20, '源组 165 应为 20 级，实得 %d' % len(src)

maxid = 0
for ln in lines[hdr_n:]:
    p = ln.split('\t')
    if p and p[0].strip().isdigit():
        maxid = max(maxid, int(p[0]))
ncol = len(src[0])

new = []
for i, p in enumerate(src):
    q = list(p)
    q[0] = str(maxid + 1 + i)
    q[1] = DST_GROUP
    # 三轨指针：福箱 63001+i / 63021+i / 63041+i → 挖孔 63500+i / 63520+i / 63540+i
    q[4] = str(63500 + i)
    q[5] = str(63520 + i)
    q[6] = str(63540 + i)
    if len(q) > 8:
        q[8] = '挖孔通行证 Lv%d（克隆福箱组165，三轨改指 635xx）' % (i + 1)
    new.append(q)
    print('  Lv%-3s 积分=%-6s 免费=%s 高级=%s 至尊=%s 钻价=%s' % (q[2], q[3], q[4], q[5], q[6], q[7]))

print('新行 ID %d-%d，组=%s' % (maxid + 1, maxid + 20, DST_GROUP))
if DRY:
    print('[dry-run] 未写盘')
else:
    anchor = None
    for idx, ln in enumerate(lines):
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip() == SRC_GROUP:
            anchor = idx
    assert anchor is not None
    out = lines[:anchor + 1] + ['\t'.join(r) for r in new] + lines[anchor + 1:]
    io.open(TSV, 'w', encoding='utf-8', newline='').write('\n'.join(out))
    print('[OK] 已插入 20 行（列数 %d）' % ncol)
