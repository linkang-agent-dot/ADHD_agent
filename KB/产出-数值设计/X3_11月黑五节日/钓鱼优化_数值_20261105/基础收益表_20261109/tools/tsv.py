import csv,sys,io,os
csv.field_size_limit(10**9)
T='C:/x3p-wt-fishing-opt-20261105/gdconfig/tsv'
def load(name, idcol='ID'):
    with open(os.path.join(T,name+'.tsv'),encoding='utf-8',newline='') as f:
        rows=list(csv.reader(f,delimiter='\t'))
    cand=[i for i,r in enumerate(rows[:15]) if i>=3 and r and r[0]==idcol]
    if not cand:
        cand=[i for i,r in enumerate(rows[:15]) if i>=3 and idcol in r]
    if not cand: return None,None,rows
    i=cand[-1]
    return rows[i],rows[i+1:],rows

_txt=None
def text():
    global _txt
    if _txt is None:
        _txt={}
        _,_,raw=load('i18n/Text__Text')
        for r in raw[4:]:
            if len(r)>3:
                for k in r[0].split('|'):
                    _txt.setdefault(k.strip(),r[3])
    return _txt
def T_(k): return text().get(k,k)
def rows(name,idcol='ID'):
    h,d,_=load(name,idcol)
    out=[]
    for r in d:
        if not r or not r[0].strip(): continue
        out.append({h[i]:(r[i] if i<len(r) else '') for i in range(len(h)) if h[i]})
    return out
_item=None
def item(i):
    global _item
    if _item is None:
        _item={r['ID']:r for r in rows('Item__Item')}
    r=_item.get(str(i))
    return T_(r['Name']) if r else f'未知道具{i}'
_rw=None
def reward(rid):
    global _rw
    if _rw is None:
        _rw={}
        for r in rows('Reward__Reward'):
            _rw.setdefault(r['RewardID'],[]).append(r)
    return _rw.get(str(rid),[])
def rdesc(rid):
    out=[]
    for r in reward(rid):
        nm=item(r['ItemID']) if r['ItemType']=='1' else f"type{r['ItemType']}:{r['ItemID']}"
        q=r['MinNum']+(('~'+r['MaxNum']) if r['MaxNum'] else '')
        extra='' if r['DropType'] in ('','1') and r['DropPara'] in ('','10000') else f"[drop{r['DropType']}/{r['DropPara']}]"
        out.append(f"{nm}({r['ItemID']})x{q}{extra}")
    return '; '.join(out)
