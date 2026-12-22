# 第二步：85355/85356 行号重排(组内连续) + 106031 DK_Video
T = r'C:/x3p-wt-siren-stage-v2-20261104/gdconfig/tsv/'
f = T + 'Reward__Reward.tsv'
L = open(f, encoding='utf-8', newline='').read().split('\n')
want = [str(16190441 + k) for k in range(9)]
ids = [i for i, x in enumerate(L) if x.split('\t')[0] in want]
assert ids == list(range(ids[0], ids[0] + 9)), ids
rows = [L[i].split('\t') for i in ids]
by = {(r[1], r[3]): r for r in rows}
order = [('85355', '54008'), ('85355', '180092'), ('85356', '54007'), ('85356', '180092'), ('85361', '180092'),
         ('85362', '180092'), ('85363', '180092'), ('85364', '180092'), ('85365', '180092')]
new = []
for k, (g, it) in enumerate(order):
    r = list(by[(g, it)]); r[0] = str(16190441 + k); new.append('\t'.join(r))
L[ids[0]:ids[0] + 9] = new
open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))

f = T + 'ActvOnline__ActvOnline.tsv'
L = open(f, encoding='utf-8', newline='').read().split('\n')
hi = [i for i, x in enumerate(L) if x.startswith('ID\t')]; assert len(hi) == 1
hdr = L[hi[0]].split('\t'); c = hdr.index('DK_Video'); assert hdr.count('DK_Video') == 1
rows = [i for i, x in enumerate(L) if x.split('\t')[0] == '106031']; assert len(rows) == 1
r = L[rows[0]].split('\t')
while len(r) <= c: r.append('')
assert r[c] == ''
r[c] = 'DK_video_siren_gold_tiamat_coronation_idle_v5'
L[rows[0]] = '\t'.join(r)
open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
print('ok2')
