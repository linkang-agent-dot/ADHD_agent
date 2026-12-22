import csv
T='C:/x3p-wt-webactv/gdconfig/tsv/'
def load(f):
    rows=list(csv.reader(open(T+f,encoding='utf-8'),delimiter='\t'))
    hi=next(i for i,r in enumerate(rows[:12]) if r and r[0] in('ID','Id'))
    h=rows[hi]; out=[]
    for r in rows[hi+1:]:
        if r and r[0].strip().lstrip('-').isdigit(): out.append(dict(zip(h,r)))
    return out
PACK={r['ID']:r for r in load('Pack__Pack.tsv')}
PRICE={r['Id']:r for r in load('Pack__PackPrice.tsv')}
REW={}
for r in load('Reward__Reward.tsv'): REW.setdefault(r['RewardID'],[]).append(r)
AO=load('ActvOnline__ActvOnline.tsv')
def content(pid):
    p=PACK.get(str(pid)); 
    if not p: return []
    return [(r['ItemType'],r['ItemID'],r['MinNum'],r['MaxNum'],r['DropType']) for r in REW.get(p['Content'],[])]
def dollar(pid):
    p=PACK.get(str(pid)); return PRICE.get(p['Price'],{}).get('Dollar') if p else None
def points(pid):
    p=PACK.get(str(pid)); return PRICE.get(p['Price'],{}).get('Points') if p else None
def whitelisted(pid):
    s=str(pid); res=[]
    for r in AO:
        w=r.get('RechargePointPackWhitelist','')
        if w and s in w.replace(',', '|').replace(';','|').split('|'): res.append(r['ID'])
    return res
