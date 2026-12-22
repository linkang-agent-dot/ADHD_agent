import io,re,json
from tr_hw2 import TR
P='C:/x3p-wt-hwvoy/gdconfig/tsv/i18n/Text__Text.tsv'
raw=io.open(P,encoding='utf-8',newline='').read()
L=raw.split('\n'); assert L[-1]==''
starts=[i for i in range(4,len(L)-1) if re.match(r'^(TXT_|Text_|LC_|lc_)',L[i])]
o=json.load(io.open('i18n_todo.json',encoding='utf-8'))
# rebuild logical rows in same order as scan (index -> physical start line)
assert len(starts)>20000
# recompute cn->start line for complete rows
full={}
keys=set()
for n,s in enumerate(starts):
    e=starts[n+1] if n+1<len(starts) else len(L)-1
    row='\n'.join(L[s:e]); c=row.split('\t')
    for k in c[0].split('|'): keys.add(k)
    if len(c)>18 and c[3] and all(c[j] for j in range(4,19)): full.setdefault(c[3],s)
add_to={}; new={}
for x in o:
    if x['key'] in keys: continue
    if x['cn'] in full: add_to.setdefault(full[x['cn']],[]).append(x['key'])
    else: new.setdefault(x['cn'],[]).append(x['key'])
for s,ks in add_to.items():
    f,rest=L[s].split('\t',1); L[s]=f+'|'+'|'.join(ks)+'\t'+rest
ncol=len(L[starts[-1]].split('\t'))
out=[]
for cn,ks in new.items():
    t=TR[cn]; row=['|'.join(ks),'AI','',cn]+t
    row+=['']*(ncol-len(row)); out.append('\t'.join(row[:max(ncol,19)]))
L=L[:-1]+out+['']
io.open(P,'w',encoding='utf-8',newline='').write('\n'.join(L))
print('merged into',len(add_to),'rows; new rows',len(out),'ncol',ncol)
