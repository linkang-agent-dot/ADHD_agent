# -*- coding: utf-8 -*-
"""通行证至尊轨拉到 $80：铲子 148 → 650，并把「同道具拆两行」合并成一行。
幂等：已改过（纯铲级已是 37）则直接退出。
纯铲级 14 个 × 37 + 铲钻级 6 个 × 22 = 518 + 132 = 650 铲
价值 = 650×100钻 + 钻石15,000 = 80,000 钻 = $80.00
"""
import io, sys

TSV = r'C:\x3\gdconfig-digsel\tsv\Reward__Reward.tsv'
LO, HI = 63540, 63559
SHOVEL, DIAMOND = '8501001', '1002'
N_PURE, N_GEM = 37, 22
DRY = '--dry-run' in sys.argv

raw = io.open(TSV, encoding='utf-8', newline='').read()
lines = raw.split('\n')

# 收集至尊轨各组的行号
groups = {}
for idx, ln in enumerate(lines):
    p = ln.split('\t')
    if len(p) > 5 and p[1].strip().isdigit():
        g = int(p[1])
        if LO <= g <= HI:
            groups.setdefault(g, []).append(idx)

assert len(groups) == 20, '至尊轨应有 20 组，实得 %d' % len(groups)

# 幂等检查
first = lines[groups[LO][0]].split('\t')
if first[5].strip() == str(N_PURE):
    print('[skip] 已经改过（第一组铲数已是 %d）' % N_PURE); sys.exit(0)

drop = set(); tot = 0; rep = []
for g in sorted(groups):
    idxs = groups[g]
    has_gem = any(lines[i].split('\t')[3].strip() == DIAMOND for i in idxs)
    n = N_GEM if has_gem else N_PURE
    done = False
    for i in idxs:
        p = lines[i].split('\t')
        if p[3].strip() == SHOVEL:
            if not done:
                p[5] = str(n); lines[i] = '\t'.join(p); tot += n; done = True
            else:
                drop.add(i)          # 同组第二条铲子行 → 合并掉
    rep.append('  组%d  %s  铲x%d%s' % (g, '铲+钻' if has_gem else '纯铲', n,
                                        '  (合并冗余行)' if len(idxs) > 1 and not has_gem else ''))

print('\n'.join(rep[:4])); print('  ...'); print('\n'.join(rep[-3:]))
print('至尊轨铲子总计 %d（目标 650）' % tot)
print('价值 = %d×100 + 钻石15,000 = %s 钻 = $%.2f' % (tot, '{:,}'.format(tot*100+15000), (tot*100+15000)/1000))

if DRY:
    print('[dry-run] 未写盘'); sys.exit(0)
out = [l for i, l in enumerate(lines) if i not in drop]
io.open(TSV, 'w', encoding='utf-8', newline='').write('\n'.join(out))
print('[OK] 已写盘，合并掉 %d 条冗余行' % len(drop))
