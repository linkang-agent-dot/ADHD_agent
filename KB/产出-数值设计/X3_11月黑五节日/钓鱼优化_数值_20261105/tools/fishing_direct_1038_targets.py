import numpy as np
from numba import njit
@njit(cache=True)
def draw_targets(level,quality,prob,qweights,round_weights):
    u=np.random.random()*round_weights.sum()
    oq=0 if u<round_weights[0] else 1 if u<round_weights[0]+round_weights[1] else 2
    chosen=np.full(3,-1,np.int64)
    for slot in range(3):
        counts=np.zeros(4,np.int64)
        for f in range(32):
            if prob[level,f]<=0:continue
            used=False
            for j in range(slot):
                if chosen[j]==f:used=True
            if not used:counts[quality[f]-1]+=1
        total=0
        for q in range(4):
            if counts[q]>0:total+=qweights[oq,q]
        x=np.random.random()*total;qchosen=0
        for q in range(4):
            if counts[q]>0:
                x-=qweights[oq,q]
                if x<0:qchosen=q;break
        pick=int(np.random.random()*counts[qchosen])
        for f in range(32):
            if prob[level,f]<=0 or quality[f]!=qchosen+1:continue
            used=False
            for j in range(slot):
                if chosen[j]==f:used=True
            if not used:
                if pick==0:chosen[slot]=f;break
                pick-=1
    return oq,chosen
