"""逐级拆解（单条模式，解析+抽样目标组）：E[每轮奖励]/E[每轮饵数] = 目标币/饵（更新报酬定理）。"""
import json,sys,itertools,random
from sim import *
def pmap(lv):
    pool=DROPS[pool_of[lv]]; tot=sum(w for _,w in pool)
    return {f:w/tot for f,w in pool}
pool_of={int(l['Level']):l['DropPoolID'] for l in LV if l['FarmID']=='21760001'}
def exp_collect(ps):  # 单条逐条：集齐给定几种的期望饵数（容斥）
    e=0
    for k in range(1,len(ps)+1):
        for c in itertools.combinations(ps,k): e+=(-1)**(k+1)/sum(c)
    return e
def analyze(lv, allowq=(1,2,3,4), N=200000, seed=9):
    rng=random.Random(seed); exps={1:0,2:20,3:70,4:170,5:320,6:520,7:820,8:1320}
    p=pmap(lv); EL=ER=Einv=Emaxinv=0
    for _ in range(N):
        while True:
            t,s=gen_targets('21760001',exps[lv],rng)
            if all(int(FISH[f]['Quality']) in allowq for f in s): break
        ps=[p[f] for f in s]
        EL+=exp_collect(ps); ER+=sum(HIT_CUR[int(FISH[f]['Quality'])] for f in s)+COMP_CUR
        Einv+=sum(1/x for x in ps)/len(ps); Emaxinv+=max(1/x for x in ps)
    EL/=N;ER/=N
    qp={q:sum(v for f,v in p.items() if int(FISH[f]['Quality'])==q) for q in (1,2,3,4)}
    ept=sum(v*int(FISH[f]['Point']) for f,v in p.items())
    return dict(lv=lv,species=len(p),qp=qp,point=ept,inv=Einv/N,maxinv=Emaxinv/N,EL=EL,ER=ER,tgt=ER/EL)
if __name__=='__main__':
    out={'levels':[analyze(l) for l in range(1,9)],
         'cf_lv8_only_q12':analyze(8,(1,2)),'cf_lv8_only_q1':analyze(8,(1,))}
    for r in out['levels']+[out['cf_lv8_only_q12'],out['cf_lv8_only_q1']]: print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k!='qp'},{q:round(v*100,2) for q,v in r['qp'].items()})
    json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
