import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dig_budget_param as B
TARGET_CLEAR=float(sys.argv[1]); TARGET_ROI=float(sys.argv[2])
NEED0=dict(B.NEED); LGEM0=dict(B.LGEM)
def clear_cost():
    lo,hi=500,4000
    while hi-lo>2:
        m=(lo+hi)/2
        if B.run(m,verbose=False)['lvl']>=100: hi=m
        else: lo=m
    return B.run(hi,verbose=False)
print('CostNum distribution:',collections.Counter(x['cost'] for x in B.MAIN))
base=clear_cost(); print(f"now: clear ${base['spent']:.0f} ROI {base['gem']/1000/base['spent']:.2f}x")
# Plan A: scale level rewards
lo,hi=0.5,1.0
for _ in range(30):
    k=(lo+hi)/2
    for l in LGEM0: B.LGEM[l]=LGEM0[l]*k
    r=clear_cost(); roi=r['gem']/1000/r['spent']
    if roi>TARGET_ROI: hi=k
    else: lo=k
k=(lo+hi)/2
for l in LGEM0: B.LGEM[l]=LGEM0[l]*k
r=clear_cost(); r1=B.run(1000,verbose=False)
print(f"A: level rewards x{k:.3f} (-{(1-k)*100:.1f}%): clear ${r['spent']:.0f} ROI {r['gem']/1000/r['spent']:.2f}x | $1000 lvl {r1['lvl']} ROI {r1['gem']/1000/r1['spent']:.2f}x")
for l in LGEM0: B.LGEM[l]=LGEM0[l]
# Plan B: scale shovel need (all levels) and back-half only
for label,rng in (('all L1-100',range(1,101)),('L51-100',range(51,101))):
    lo,hi=1.0,1.6
    for _ in range(25):
        m=(lo+hi)/2
        for l in NEED0: B.NEED[l]=round(NEED0[l]*(m if l in rng else 1))
        c=clear_cost()['spent']
        if c<TARGET_CLEAR: lo=m
        else: hi=m
    m=hi
    for l in NEED0: B.NEED[l]=round(NEED0[l]*(m if l in rng else 1))
    r=clear_cost(); r1=B.run(1000,verbose=False)
    print(f"B[{label}]: shovel need x{m:.3f} (+{(m-1)*100:.1f}%): clear ${r['spent']:.0f} ROI {r['gem']/1000/r['spent']:.2f}x | $1000 lvl {r1['lvl']} ROI {r1['gem']/1000/r1['spent']:.2f}x; total need {sum(NEED0.values())}->{sum(B.NEED.values())}")
    for l in NEED0: B.NEED[l]=NEED0[l]
