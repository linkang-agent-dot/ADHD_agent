# 阿米娜钓鱼大师皮肤 引用资源追链（只读 origin/dev_festival）
import subprocess, re, json, sys
REF = 'origin/dev_festival'
def show(p):
    return subprocess.run(['git','-C','C:/x3-project','show',f'{REF}:{p}'],capture_output=True).stdout.decode('utf-8','replace')
def table(name):
    t=show(f'gdconfig/tsv/{name}.tsv').split('\n'); return t
def rows(name, pred):
    t=table(name); hdr=[l.split('\t') for l in t[:6]]
    out=[]
    for l in t[6:]:
        c=l.split('\t')
        if c and pred(c): out.append(c)
    return hdr,out
res={'tables':{}}
def keep(name,pred):
    hdr,rs=rows(name,pred)
    names=None
    for h in hdr:
        if sum(1 for x in h if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$',x))>len(h)*0.5: names=h; break
    res['tables'][name]={'hdr':hdr,'names':names,'rows':rs}
    return names,rs
keep('Hero__HeroSkin',lambda c:c[0] in('102004','102090'))
keep('Item__Item',lambda c:c[0] in('5302004','180112','1249'))
keep('MemorialCard__MemorialCard',lambda c:c[0]=='101')
keep('MemorialCard__MemorialCardLevel',lambda c:len(c)>1 and (c[0].startswith('101') or c[1]=='101'))
keep('HeroClubInteract__HeroClubInteract',lambda c:'102004' in c or (len(c)>1 and c[0] in('20','66')))
keep('ActvPuzzle__ActvPuzzle',lambda c:c[0]=='1846')
json.dump(res,open('D:/AminaRes/rows.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
dks=set()
for n,t in res['tables'].items():
    for r in t['rows']:
        for v in r:
            for m in re.findall(r'DK_[A-Za-z0-9_]+',v): dks.add(m)
print(len(dks)); print('\n'.join(sorted(dks)))
