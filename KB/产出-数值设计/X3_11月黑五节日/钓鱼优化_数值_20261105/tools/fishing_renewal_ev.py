"""固定等级完整三目标循环精算；取Point模5，精确处理1.2/1.6倍率的整批取整。"""
import itertools,collections
import numpy as np
from numba import njit

def triples_and_weights(prob,quality,qweights):
    ids=np.flatnonzero(prob>0);triples=np.array(list(itertools.combinations(map(int,ids),3)),np.int64)
    counts=collections.Counter(map(int,quality[ids]));weights=np.zeros((3,len(triples)))
    for j,triple in enumerate(triples):
        for ordered in itertools.permutations(triple):
            left=counts.copy();p=np.ones(3)
            for f in ordered:
                q=int(quality[f]);den=np.array([sum(qweights[k,c-1] for c,n in left.items() if n) for k in range(3)])
                p*=qweights[:,q-1]/den/left[q];left[q]-=1
            weights[:,j]+=p
    assert np.allclose(weights.sum(axis=1),1,atol=1e-10)
    return triples,weights

@njit(cache=True)
def solve_level(prob,points,triples,weights):
    # mode = batch, numerator, denominator; order matches ordinary EV table.
    batches=np.array([1,5,10,50,1]);nums=np.array([1,6,8,2,2]);dens=np.array([1,5,5,1,1])
    hit=np.array([11,22,45]);last=np.array([12,23,45]);complete=np.array([34,68,135])
    grade_prob=np.array([100.,50.,10.])/160
    # Totals per completed renewal, weighted over round grade and target triples.
    out=np.zeros((5,5)) # draws, ordinary, base hit, completion, total
    mu=(prob*points).sum()
    allmod=np.zeros(5)
    for f in range(len(prob)):allmod[points[f]%5]+=prob[f]
    for ti in range(len(triples)):
        target=triples[ti];pt=prob[target];tp=points[target]
        nonmod=allmod.copy()
        for j in range(3):nonmod[tp[j]%5]-=pt[j]
        dp=np.zeros((8,5));dp[0,0]=1
        for step in range(1,51):
            nxt=np.zeros((8,5))
            for mask in range(8):
                for residue in range(5):
                    mass=dp[mask,residue]
                    for r in range(5):
                        if nonmod[r]>0:nxt[mask,(residue+r)%5]+=mass*nonmod[r]
                    for j in range(3):nxt[mask|(1<<j),(residue+tp[j])%5]+=mass*pt[j]
            dp=nxt
            for mode in range(5):
                if batches[mode]!=step:continue
                num=nums[mode];den=dens[mode]
                for grade in range(3):
                    weight=grade_prob[grade]*weights[grade,ti]
                    if weight==0:continue
                    value=np.zeros((8,5))
                    for old in range(6,-1,-1):
                        transition=np.zeros(8);expected_total=mu*step*num/den;expected_ord=expected_total;expected_complete=0.
                        for present in range(8):
                            new=old|present;fresh=present&(~old);n=0;lost=0
                            for j in range(3):
                                if fresh&(1<<j):n+=1;lost+=tp[j]
                            base=n*hit[grade]+(last[grade]-hit[grade] if new==7 else 0)
                            big=complete[grade] if new==7 else 0
                            delta=base+big-lost
                            mass=dp[present].sum();transition[new]+=mass
                            expected_total+=mass*delta*num/den
                            expected_ord-=mass*lost*num/den
                            expected_complete+=mass*((big*num)//den)
                            for residue in range(5):
                                expected_total-=dp[present,residue]*((num*((residue+delta)%den))%den)/den
                                expected_ord-=dp[present,residue]*((num*((residue-lost)%den))%den)/den
                        immediate=np.array([float(step),expected_ord,expected_total-expected_ord-expected_complete,expected_complete,expected_total])
                        for new in range(old+1,7):immediate+=transition[new]*value[new]
                        value[old]=immediate/(1-transition[old])
                    out[mode]+=weight*value[0]
    return out

def calculate(args,levels):
    _,probs,_,points,quality,_,qweights,*_=args
    modes=['免费竿·单条','×5竿·5条','×10竿·10条','最高竿·50条','最高竿·手动单条']
    rows=[]
    for li,level in enumerate(levels):
        triples,weights=triples_and_weights(probs[li],quality,qweights)
        values=solve_level(probs[li],points,triples,weights)
        for i,row in enumerate(values):
            t,ordinary,base,complete,total=map(float,row)
            assert abs(ordinary+base+complete-total)<1e-7 and t>0
            rows.append({'level':level['level'],'mode':modes[i],'batch':[1,5,10,50,1][i],
                         'multiplier':[1,1.2,1.6,2,2][i],'mean_baits_per_round':t,
                         'ordinary_coin_per_bait':ordinary/t,'base_coin_per_bait':base/t,
                         'completion_coin_per_bait':complete/t,'total_coin_per_bait':total/t,
                         'coin_per_complete_round':total,'target_triples':len(triples),
                         'definition':'fixed-level renewal, three distinct targets, one round per batch, whole-batch floor, no assists/first-catch bait/collection/stages'})
        print('renewal level',level['level'],'L1mode',rows[-5]['total_coin_per_bait'],flush=True)
    return rows
