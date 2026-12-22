import csv,io,subprocess,re,json
csv.field_size_limit(10**9)
T='C:/x3p-wt-hwvoy/gdconfig/tsv/'
def load(text):
    return list(csv.reader(io.StringIO(text,newline=''),delimiter='\t'))
changed=subprocess.run(['git','-C','C:/x3p-wt-hwvoy','diff','--name-only','origin/dev_festival...HEAD','--','gdconfig/tsv'],capture_output=True,text=True).stdout.split()
# Text table logical rows
tx=io.open(T+'i18n/Text__Text.tsv',encoding='utf-8',newline='').read().split('\n')
head,body=tx[:4],tx[4:]
rows=[];cur=None
for l in body:
    if re.match(r'^(TXT_|Text_|LC_|lc_)',l): rows.append(l)
    elif rows: rows[-1]+='\n'+l
key2row={};cn2row={}
for i,r in enumerate(rows):
    c=r.split('\t')
    for k in c[0].split('|'): key2row[k]=i
    if len(c)>3 and c[3] and all(len(c)>j and c[j] for j in range(4,19)): cn2row.setdefault(c[3],i)
out=[]
for f in changed:
    name=f.split('/')[-1][:-4]
    if name.startswith('i18n') or '/i18n/' in f: continue
    sheet=name.split('__')[1]
    new=load(io.open(T+name+'.tsv',encoding='utf-8',newline='').read())
    old=load(subprocess.run(['git','-C','C:/x3p-wt-hwvoy','show','origin/dev_festival:'+f],capture_output=True).stdout.decode('utf-8'))
    hi=next(i for i in range(10) if new[i] and new[i][0] in('ID','Id'))
    cols=new[hi]; cn=new[hi-1]
    txt=[j for j,x in enumerate(cn) if x.startswith('TXT_')]
    if not txt: continue
    oldmap={r[0]:r for r in old[hi+1:] if r}
    for r in new[hi+1:]:
        if not r or not r[0]: continue
        o=oldmap.get(r[0])
        for j in txt:
            v=r[j] if j<len(r) else ''
            if not v or v.startswith('TXT_'): continue
            if o and j<len(o) and o[j]==v: continue
            k=f'TXT_{sheet}_{cols[j]}_{r[0]}'
            st='exists' if k in key2row else ('reuse' if v in cn2row else 'new')
            out.append(dict(key=k,cn=v,status=st,reuse=cn2row.get(v)))
json.dump(out,io.open('i18n_todo.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
from collections import Counter
print(Counter(x['status'] for x in out)); print(Counter(x['key'].split('_')[1] for x in out))
uniq={x['cn'] for x in out if x['status']=='new'}; print('unique new CN',len(uniq))
for x in out[:5]: print(x)
