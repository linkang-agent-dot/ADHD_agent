# 第三步：54006/54008 Subtitle=7d + 追加到现有 7d 多语言行
T = r'C:/x3p-wt-siren-stage-v2-20261104/gdconfig/tsv/'
f = T + 'Item__Item.tsv'; L = open(f, encoding='utf-8', newline='').read().split('\n')
hi = [i for i, x in enumerate(L) if x.startswith('ID\t')][0]; H = L[hi].split('\t'); s = H.index('Subtitle'); assert H.count('Subtitle') == 1
n = 0
for i, x in enumerate(L):
    c = x.split('\t')
    if c[0] in ('54006', '54008'):
        while len(c) <= s: c.append('')
        assert c[s] == '', (c[0], c[s]); c[s] = '7d'; L[i] = '\t'.join(c); n += 1
assert n == 2
open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
f = T + 'i18n/Text__Text.tsv'; L = open(f, encoding='utf-8', newline='').read().split('\n')
idx = [i for i, x in enumerate(L) if x.split('\t')[0].split('|')[0] == 'TXT_Item_Subtitle_15001']; assert len(idx) == 1
assert not any('TXT_Item_Subtitle_54006' in x or 'TXT_Item_Subtitle_54008' in x for x in L)
c = L[idx[0]].split('\t'); assert c[3] == '7d', c[3]; c[0] += '|TXT_Item_Subtitle_54006|TXT_Item_Subtitle_54008'; L[idx[0]] = '\t'.join(c)
open(f, 'w', encoding='utf-8', newline='').write('\n'.join(L))
print('ok3')
