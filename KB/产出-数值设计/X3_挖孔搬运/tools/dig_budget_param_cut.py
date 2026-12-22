# -*- coding: utf-8 -*-
"""方案A：砍每关奖励回到目标通关ROI。默认只砍万能信物52003的数量（整数，四舍五入，最少留1），求系数k。
环境变量同 dig_budget_param.py。用法: python dig_budget_param_cut.py <目标ROI> [--all]  (--all=所有可定价道具等比砍)"""
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dig_budget_param as B
target=float(sys.argv[1]); ALL='--all' in sys.argv
lv=B.load('ActvDigKeys__ActvDigKeysLevel.tsv'); hl,sl=B.hdr(lv,'Level')
PER={}
for r in lv[sl:]:
    if r and r[0].strip() and 0<int(r[hl['Level']] or 0)<9000:
        PER[int(r[hl['Level']])]=(r[hl['RewardID']].strip(),B.BY.get(r[hl['RewardID']].strip(),[]))
def cutmap(k):
    out={}
    for L,(rid,items) in PER.items():
        new=[]
        for i,v in items:
            if (i=='52003' or (ALL and B.GEM.get(i,0)>0)) and i!='8501001':
                nv=max(1,round(v*k)) if v>=1 else v
            else: nv=v
            new.append((i,v,nv))
        out[L]=(rid,new)
    return out
def apply(m):
    for L,(rid,new) in m.items(): B.LGEM[L]=sum(B.GEM.get(i,0)*nv for i,v,nv in new if i!='8501001')
def clear():
    lo,hi=200,4000
    while hi-lo>2:
        x=(lo+hi)/2
        if B.run(x,verbose=False)['lvl']>=100: hi=x
        else: lo=x
    return B.run(hi,verbose=False)
lo,hi=0.0,1.0
for _ in range(25):
    k=(lo+hi)/2; apply(cutmap(k)); r=clear()
    if r['gem']/1000/r['spent']>target: hi=k
    else: lo=k
k=hi; m=cutmap(k); apply(m); r=clear(); r1=B.run(1000,verbose=False); r2=B.run(2000,verbose=False)
print(f"k={k:.3f}  clear ${r['spent']:.0f} ROI {r['gem']/1000/r['spent']:.2f}x | $1000 L{r1['lvl']} {r1['gem']/1000/r1['spent']:.2f}x | $2000 L{r2['lvl']} {r2['gem']/1000/r2['spent']:.2f}x | level gem {int(sum(B.LGEM.values()))}")
for L in sorted(m):
    rid,new=m[L]; ch=[f"{i}:{v:g}->{nv:g}" for i,v,nv in new if nv!=v]
    if ch: print(f"  L{L} Reward {rid}: "+", ".join(ch))
