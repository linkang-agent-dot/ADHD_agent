import random, statistics as st
exec(open('sim2.py',encoding='utf-8').read().split("def trig(")[0])
TR=[(3,4.99,(2,1,0)),(8,19.99,(2,3,1)),(12,29.99,(2,1,3))]
def done(p,goal): return {"full":p.n()>=15,"luck":p.lucky,"both":p.n()>=15 and p.lucky}[goal]
def trig(p):
    for i,(th,pr,(a,b,c)) in enumerate(TR):
        if i not in p.t and p.n()>=th: p.t.add(i); p.usd+=pr; p.give(a,b,c)
# shelf rows: (price,(l2,l3,l4),daily limit)
def run(goal, top_lim=1, bp=True, bpg=(6,3,1), free_l2=1):
    p=P(); p.give(l1=22,l2=free_l2); p.rp+=20
    if bp: p.usd+=29.98; p.give(*bpg); p.rp+=100
    day=0
    while not done(p,goal) and day<9:
        rows={0:top_lim,1:top_lim,2:top_lim}; l4x={1:1,5:1,10:1}  # x2 daily2, x5 daily1, x10 daily1
        while not done(p,goal):
            need_cr = (goal!='luck') and p.n()<15 and (p.n('c')<5 or p.n('r')<5)
            if need_cr:
                if p.n('c')<5 and p.rp>=10: p.rp-=10; p.open(1)
                elif rows[0]>0: rows[0]-=1; p.usd+=1.99; p.give(1,0,0)
                elif rows[1]>0: rows[1]-=1; p.usd+=4.99; p.give(0,1,0)
                elif p.rp>=40: p.rp-=40; p.open(2)
                elif rows[2]>0: rows[2]-=1; p.usd+=9.99; p.give(0,0,1)
                else: break           # wait for tomorrow
            else:
                if p.rp>=80: p.rp-=80; p.open(4)
                elif rows[2]>0: rows[2]-=1; p.usd+=9.99; p.give(0,0,1)
                elif l4x[1]>0: l4x[1]-=1; p.usd+=19.99; p.give(l4=2)
                elif l4x[5]>0: l4x[5]-=1; p.usd+=49.99; p.give(l4=5)
                elif l4x[10]>0: l4x[10]-=1; p.usd+=99.99; p.give(l4=10)
                else: break
            trig(p)
        day+=1
    return p.usd, day, done(p,goal)
def rep(name,**k):
    rs=[run(**k) for _ in range(20000)]; xs=sorted(r[0] for r in rs); q=lambda f: xs[int(f*len(xs))-1]
    print(f"{name:28s} mean ${st.mean(xs):5.0f} P50 ${q(.5):5.0f} P90 ${q(.9):5.0f} P99 ${q(.99):5.0f} | days mean {st.mean(r[1] for r in rs):.1f} | 9天内达成 {100*sum(r[2] for r in rs)/len(rs):.1f}%")
random.seed(5)
for tag,k in (("old",dict(bpg=(6,3,1),free_l2=1)),("A",dict(bpg=(6,4,4),free_l2=3)),("B",dict(bpg=(6,5,6),free_l2=3))):
    rep(f"{tag} 15/15",goal='full',top_lim=5,**k)
    rep(f"{tag} 15/15+2003",goal='both',top_lim=5,**k)
    rep(f"{tag} 2003only",goal='luck',top_lim=5,**k)
