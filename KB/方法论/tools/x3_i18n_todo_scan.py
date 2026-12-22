# X3 新配置行的 i18n 待办扫描：对比 <base> 与工作区，找出改动/新增行里「表头中文名以 TXT_ 开头」列的非空文本，
# 生成 key=TXT_<Sheet>_<Col>_<ID>，并判 exists(Text 已有该 key)/reuse(同 CN 已有完整 16 语行，可把 key 并进去)/new(要翻)。
# 用法: python x3_i18n_todo_scan.py <repo或worktree根> [base=origin/dev_festival] [out.json]
import csv,io,subprocess,re,json,sys
REPO=sys.argv[1] if len(sys.argv)>1 else REPO; BASE=sys.argv[2] if len(sys.argv)>2 else 'origin/dev_festival'; OUT=sys.argv[3] if len(sys.argv)>3 else OUT
csv.field_size_limit(10**9)
T=REPO.rstrip('/')+'/gdconfig/tsv/'
def load(text):
    return list(csv.reader(io.StringIO(text,newline=''),delimiter='\t'))
changed=subprocess.run(['git','-C',REPO,'diff','--name-only',BASE+'...HEAD','--','gdconfig/tsv'],capture_output=True,text=True).stdout.split()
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
    old=load(subprocess.run(['git','-C',REPO,'show',BASE+':'+f],capture_output=True).stdout.decode('utf-8'))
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
json.dump(out,io.open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
from collections import Counter
print(Counter(x['status'] for x in out)); print(Counter(x['key'].split('_')[1] for x in out))
uniq={x['cn'] for x in out if x['status']=='new'}; print('unique new CN',len(uniq))
for x in out[:5]: print(x)
