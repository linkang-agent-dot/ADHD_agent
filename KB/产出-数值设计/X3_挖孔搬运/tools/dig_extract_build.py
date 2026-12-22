# -*- coding: utf-8 -*-
import csv, io, json, collections
def load(n): return list(csv.reader(io.open('dig/'+n,encoding='utf-8'),delimiter='\t'))
def hdr(rows,key):
    for i,r in enumerate(rows[:12]):
        if key in r: return {n:j for j,n in enumerate(r) if n}, i+1
    return None,None
it=load('Item.tsv'); hi,si=hdr(it,'ID')
NAME={r[0].strip(): r[hi['Name']] for r in it[si:] if r and r[0].strip()}
tr=load('ActvDigKeysTreasure.tsv'); ht,st=hdr(tr,'ID')
TS={}
for r in tr[st:]:
    if r and r[0].strip():
        TS[r[0].strip()]=dict(size=len(r[ht['Shape']].split(';')), shape=r[ht['Shape']],
            dk=r[ht['DK']], key=r[ht['TxtName']], minlv=r[ht['MinLevel']],
            note=r[ht['备注']], grp=r[ht['CollectionGroup']] if len(r)>ht['CollectionGroup'] else '')
rw=load('Reward.tsv'); hr,sr=hdr(rw,'RewardID')
BY=collections.defaultdict(list)
for r in rw[sr:]:
    if len(r)>hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[int(r[hr['RewardID']])].append(r)
def rfmt(rid):
    s=str(rid).strip()
    if not s.isdigit() or int(s)==0: return ''
    return ' + '.join(f"{NAME.get(r[hr['ItemID']].strip(),'?'+r[hr['ItemID']])}×{r[hr['MinNum']]}" for r in BY.get(int(s),[]))

lv=load('ActvDigKeysLevel.tsv'); hl,sl=hdr(lv,'Level')
L=[]
for r in lv[sl:]:
    if not r or not r[0].strip(): continue
    g=lambda k: r[hl[k]] if k in hl and len(r)>hl[k] else ''
    rr,cc=int(g('BoardRows') or 0),int(g('BoardCols') or 0)
    blk=g('BlockedCells').strip(); nblk=len(json.loads(blk)) if blk else 0
    dig=rr*cc-nblk
    pool=json.loads(g('TreasurePool')) if g('TreasurePool').strip() else []
    rand = any(len(e)>4 and int(e[4] or 0)>0 for e in pool)
    if rand:
        sizes=[TS.get(str(e[0]),{}).get('size',0) for e in pool]
        ws=[int(e[4]) for e in pool]; tw=sum(ws) or 1
        tcells=sum(s*w for s,w in zip(sizes,ws))/tw   # 期望
        cnt='随机1件(池%d)'%len(pool)
    else:
        ids=[]; 
        for e in pool: ids += [str(e[0])]*int(e[1] or 1)
        tcells=sum(TS.get(t,{}).get('size',0) for t in ids)
        cnt='%d件'%len(ids)
    cost=int(g('CostNum') or 0)
    L.append(dict(id=g('ID'),lv=int(g('Level')),tp=int(g('LevelType')),cost=cost,board=f'{rr}×{cc}',
        cells=rr*cc,blk=nblk,dig=dig,cnt=cnt,tcells=round(tcells,1),
        mn=round(tcells*cost),mx=dig*cost,rid=g('RewardID'),rtxt=rfmt(g('RewardID')),
        free=g('FreeRewardID'),ftxt=rfmt(g('FreeRewardID')),tip=g('TipNum'),
        tool=g('ToolTrigger'),win=g('RewardWindow'),show=g('RewardShow'),
        pool=json.dumps(pool,separators=(',',':'))))
json.dump(dict(levels=L,treasure=TS),io.open('built.json','w',encoding='utf-8'),ensure_ascii=False)
main=[x for x in L if 0<x['lv']<9000]
print('main',len(main),'min',sum(x['mn'] for x in main),'max',sum(x['mx'] for x in main))
bonus=[x for x in L if x['lv']<0]
print('bonus',len(bonus),'min',sum(x['mn'] for x in bonus),'max',sum(x['mx'] for x in bonus),'free铲',sum(int(x['ftxt'].split('×')[-1]) for x in bonus if x['ftxt']))
