import random, statistics as st, sys
L=[('c',i) for i in range(5)]+[('r',i) for i in range(5)]+[('l',i) for i in range(5)]
W={1:(70,25,5),2:(45,45,10),3:(0,65,35),4:(0,0,100)}
SC={1:1,2:10,3:25,4:50}; LUCK={1:5,2:20,3:60,4:150}; RP={'c':1,'r':4,'l':15}
class P:
    def __init__(s): s.own=set();s.rp=0;s.score=0;s.lucky=False;s.usd=0;s.t=set()
    def open(s,tier):
        w=W[tier];x=random.uniform(0,100); k='c' if x<w[0] else ('r' if x<w[0]+w[1] else 'l')
        c=(k,random.randrange(5))
        if c in s.own: s.rp+=RP[k]
        else: s.own.add(c)
        if random.random()<LUCK[tier]/1e4:
            if s.lucky: s.rp+=50
            else: s.lucky=True
        s.score+=SC[tier]
        if s.score>=1150: s.lucky=True
    def n(s,k=None): return sum(1 for c in s.own if k is None or c[0]==k)
    def give(s,l2=0,l3=0,l4=0,l1=0):
        for t,m in((1,l1),(2,l2),(3,l3),(4,l4)):
            for _ in range(m): s.open(t)
TRIG={'old':[(3,4.99,(2,1,0)),(8,19.99,(0,2,1)),(12,29.99,(0,0,3))],
      'new':[(3,4.99,(2,1,0)),(8,19.99,(2,3,1)),(12,29.99,(2,1,3))]}
DAILY=[(0.99,(1,0,0)),(4.99,(1,1,0)),(9.99,(2,0,1))]
def trig(p,ver):
    for i,(th,pr,(a,b,c)) in enumerate(TRIG[ver]):
        if i not in p.t and (p.n()>=th):
            p.t.add(i); p.usd+=pr; p.give(a,b,c)
def anchor_step(p,goal):
    miss={k for k in 'crl' if p.n(k)<5}
    if goal=='full' or (goal=='both' and p.n()<15):
        if 'c' in miss:
            if p.rp>=10: p.rp-=10; p.open(1)
            else: p.usd+=1.99; p.open(2)
            return
        if 'r' in miss: p.usd+=4.99; p.open(3); return
    if p.rp>=80: p.rp-=80; p.open(4)
    else: p.usd+=9.99; p.open(4)
def done(p,goal): return {'full':p.n()>=15,'luck':p.lucky,'both':p.n()>=15 and p.lucky}[goal]
def run(goal,ver,daily,bp=True,days=9):
    p=P(); p.give(l1=22,l2=1); p.rp+=20
    if bp: p.usd+=29.98; p.give(6,3,1); p.rp+=60
    for d in range(days):
        if done(p,goal): break
        if daily:
            for pr,(a,b,c) in DAILY:
                if done(p,goal): break
                p.usd+=pr; p.give(a,b,c); trig(p,ver)
        trig(p,ver)
    while not done(p,goal):
        anchor_step(p,goal); trig(p,ver)
    return p.usd
def rep(name,**k):
    xs=sorted(run(**k) for _ in range(20000)); q=lambda f: xs[int(f*len(xs))-1]
    print(f"{name:44s} mean ${st.mean(xs):6.0f} P50 ${q(.5):6.0f} P90 ${q(.9):6.0f} P99 ${q(.99):6.0f}")
random.seed(3)
for goal,lab in (('full','15/15'),('both','15/15+2003')):
    rep(f"{lab} | 现状(旧触发,无每日)",goal=goal,ver='old',daily=False)
    rep(f"{lab} | 新触发,无每日",goal=goal,ver='new',daily=False)
    rep(f"{lab} | 新触发+每日三档x9天",goal=goal,ver='new',daily=True)
print('--- 固定花法（新触发）：收录均值 / 15全套率 / 2003率 ---')
def fixed(name, bp_p, bp_s, dailies, trig_n, skin=False):
    res=[]
    for _ in range(20000):
        p=P(); p.give(l1=22,l2=1); p.rp+=20
        if bp_p: p.usd+=9.99; p.give(3,1,0); p.rp+=40
        if bp_s: p.usd+=19.99; p.give(3,2,1); p.rp+=20
        if skin: p.usd+=49.99; p.give(l4=5)
        for d in range(9):
            for i in dailies:
                pr,(a,b,c)=DAILY[i]; p.usd+=pr; p.give(a,b,c)
            for i,(th,pr,(a,b,c)) in enumerate(TRIG['new'][:trig_n]):
                if i not in p.t and p.n()>=th: p.t.add(i); p.usd+=pr; p.give(a,b,c)
        while p.rp>=80: p.rp-=80; p.open(4)
        while p.rp>=10 and p.n('c')<5: p.rp-=10; p.open(1)
        res.append((p.n(),p.n()>=15,p.lucky,p.usd))
    print(f"{name:34s} 均花 ${st.mean(r[3] for r in res):6.1f}  收录 {st.mean(r[0] for r in res):5.2f}/15  全套 {100*sum(r[1] for r in res)/len(res):5.1f}%  2003 {100*sum(r[2] for r in res)/len(res):5.1f}%")
random.seed(4)
fixed("零氪",0,0,[],0)
fixed("每日0.99x9",0,0,[0],0)
fixed("每日0.99x9+触发①",0,0,[0],1)
fixed("高级令+每日0.99/4.99x9+触发①",1,0,[0,1],1)
fixed("双令+每日三档x9+触发①②",1,1,[0,1,2],2)
fixed("双令+每日三档x9+全触发+皮肤",1,1,[0,1,2],3,True)
