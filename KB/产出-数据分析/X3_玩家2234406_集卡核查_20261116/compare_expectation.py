import json,sys,collections,math
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
def coupon(n,k):
    p=[1.0]+[0.0]*n
    for _ in range(k):
        q=[0.0]*(n+1)
        for j,a in enumerate(p):
            q[j]+=a*j/n
            if j<n:q[j+1]+=a*(n-j)/n
        p=q
    return dict(expected_unique=sum(j*x for j,x in enumerate(p)),full_probability=p[n])
observed={3:(32,58),4:(13,23),5:(6,7),6:(3,3)}
conditional={str(s):dict(pool=n,draws=k,**coupon(n,k)) for s,(n,k) in observed.items()}
states={(0,0,0):1.0}
# Extra slot 3-star = unchanged tuple, or increments to 4/5/6 stars.
for times,mix in [(16,{3:.8,4:.2}),(10,{3:.7,4:.22,5:.08}),(6,{3:.6,4:.25,5:.1,6:.05})]:
    for _ in range(times):
        nxt=collections.defaultdict(float)
        for key,p in states.items():
            for s,w in mix.items():
                k=list(key)
                if s>3:k[s-4]+=1
                nxt[tuple(k)]+=p*w
        states=nxt
lookup={s:{k:coupon(n,k) for k in range(100)} for s,n in [(3,32),(4,13),(5,6),(6,3)]}
full=0; ex_unique=0; no_others=0
for (e4,e5,e6),prob in states.items():
    ns={3:35+32-e4-e5-e6,4:16+e4,5:5+e5,6:3+e6}
    full+=prob*math.prod(lookup[s][k]['full_probability'] for s,k in ns.items())
    ex_unique+=prob*sum(lookup[s][k]['expected_unique'] for s,k in ns.items())
    if all(ns[s]>=observed[s][0] for s in ns):no_others+=prob
result=dict(method='Exact finite dynamic programming, no Monte Carlo',packs={'230012':35,'230013':16,'230016':5,'230017':3},cards=91,iid_original_model={'expected_unique':ex_unique,'full_probability':full},shuffle_fresh_no_other_players={'full_probability':no_others,'limitation':'Only a boundary scenario: fresh full quality decks and no other player draws. Not an estimate of live completion rate.'},iid_given_observed_star_counts={'by_star':conditional,'expected_unique':sum(v['expected_unique'] for v in conditional.values()),'full_probability':math.prod(v['full_probability'] for v in conditional.values())})
assert abs(sum(states.values())-1)<1e-10
assert abs(no_others-(1-.92**10*.9**6))<1e-10
(P/'expectation_comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
