# -*- coding: utf-8 -*-
"""第6轮 017c468d3ca 配置部分重放到 df 新分支（leader 11-17 拍板版）。每行保留自己的行尾（LF/CRLF 混合）。
- ActvExchange 19 行 / ActvOnline 103792,103794,103795 / RankRewardSlotCfg 37910104~07：按主键整行取 r6（df==基线已核）
- Text：只取 TXT_ActvOnline_ActvName_103792（铭牌 82043~48 以 df 11-16 为准，不搬）
- Item：不动（铭牌以 df 为准）
- Reward：组 379501~379508 删 df 现行，按 r6 内容重写，行号改到 98503951 起连续（原 98503764~804 已被钓鱼 82062183 占）
"""
import io, os, subprocess, sys
WT = sys.argv[1]
T = os.path.join(WT, 'gdconfig', 'tsv')
B, H = 'ead684b61d3', '017c468d3ca'
CR = '\r'


def show(ref, f):
    return subprocess.run(['git', '-C', r'C:\x3-project', 'show', '%s:gdconfig/tsv/%s' % (ref, f)], capture_output=True, check=True).stdout.decode('utf-8')


def cells(l):
    return (l[:-1] if l.endswith(CR) else l).split('\t')


def keyed(text, col=0):
    return {cells(l)[col]: l for l in text.split('\n') if l and len(cells(l)) > col}


def rw(f):
    p = os.path.join(T, f)
    return p, io.open(p, encoding='utf-8', newline='').read().split('\n')


def replace_rows(f, keys):
    base, r6 = keyed(show(B, f)), keyed(show(H, f))
    p, L = rw(f)
    n = 0
    for i, l in enumerate(L):
        if not l:
            continue
        k = cells(l)[0]
        if k in keys:
            assert l == base[k], ('df != base', f, k)
            new = cells(r6[k])
            L[i] = '\t'.join(new) + (CR if l.endswith(CR) else '')
            n += 1
    assert n == len(keys), (f, n, len(keys))
    io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))
    print(f, 'replaced', n)


def changed_keys(f):
    b, h = keyed(show(B, f)), keyed(show(H, f))
    return sorted(k for k in set(b) | set(h) if b.get(k) != h.get(k))


replace_rows('ActvExchange__ActvExchange.tsv', set(changed_keys('ActvExchange__ActvExchange.tsv')))
replace_rows('ActvOnline__ActvOnline.tsv', {'103792', '103794', '103795'})
replace_rows('Rank__RankRewardSlotCfg.tsv', {'37910104', '37910105', '37910106', '37910107'})
replace_rows('i18n/Text__Text.tsv', {'TXT_ActvOnline_ActvName_103792'})

# Reward
f = 'Reward__Reward.tsv'
GROUPS = ['3795%02d' % i for i in range(1, 9)]
r6rows = [l for l in show(H, f).split('\n') if l and len(cells(l)) > 1 and cells(l)[1] in GROUPS]
baserows = [l for l in show(B, f).split('\n') if l and len(cells(l)) > 1 and cells(l)[1] in GROUPS]
p, L = rw(f)
hdr = None
for l in L[:300]:
    c = cells(l)
    if c[0] == 'ID' and 'RewardID' in c:
        hdr = {k: j for j, k in enumerate(c) if k}
        break
cur = [i for i, l in enumerate(L) if l and len(cells(l)) > 1 and cells(l)[1] in GROUPS]
assert sorted(L[i] for i in cur) == sorted(baserows), 'df reward groups != base'
insert_at = cur[0]
tail_cr = L[cur[0]].endswith(CR)
for i in reversed(cur):
    del L[i]
rid = 98503951
out = []
for g in GROUPS:
    k = 0
    for l in r6rows:
        c = cells(l)
        if c[1] != g:
            continue
        k += 1
        c[hdr['ID']] = str(rid)
        c[hdr['DisplayOrder']] = str(k)
        out.append('\t'.join(c) + (CR if tail_cr else ''))
        rid += 1
L[insert_at:insert_at] = out
io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))
print(f, 'removed', len(cur), 'inserted', len(out), 'ids 98503951..%d' % (rid - 1))
