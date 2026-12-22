import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dig_budget_param as B
NEED0=dict(B.NEED); COST={x['lv']:x['cost'] for x in B.MAIN}
def clear_cost():
    lo,hi=500,4000
    while hi-lo>2:
        m=(lo+hi)/2
        if B.run(m,verbose=False)['lvl']>=100: hi=m
        else: lo=m
    return B.run(hi,verbose=False)
seg=lambda a,b:[COST[l] for l in range(a,b+1)]
for a in (1,11,21,31,41,51,61,71,81,91): print(f"L{a}-{a+9} CostNum",seg(a,a+9))
for a in (31,41,51,61,71):
    for l in NEED0: B.NEED[l]=round(NEED0[l]/COST[l]*(COST[l]+1)) if (l>=a and COST[l]>0) else NEED0[l]
    r=clear_cost(); r1=B.run(1000,verbose=False)
    print(f"B CostNum+1 for L{a}-100: total need {sum(NEED0.values())}->{sum(B.NEED.values())} | clear ${r['spent']:.0f} ROI {r['gem']/1000/r['spent']:.2f}x | $1000 lvl {r1['lvl']} ROI {r1['gem']/1000/r1['spent']:.2f}x")
for l in NEED0: B.NEED[l]=NEED0[l]
