import random, statistics as st
C=[('c',i) for i in range(5)];R=[('r',i) for i in range(5)];L=[('l',i) for i in range(5)]
W={1:(70,25,5),2:(45,45,10),3:(0,65,35),4:(0,0,100)}
SC={1:1,2:10,3:25,4:50}; LUCK={1:5,2:20,3:60,4:150}; RP={'c':1,'r':4,'l':15}
class P:
    def __init__(s): s.own=set();s.rp=0;s.score=0;s.lucky=False;s.usd=0;s.t=set()
    def open(s,tier,count_score=True):
        w=W[tier];x=random.uniform(0,100)
        pool=C if x<w[0] else (R if x<w[0]+w[1] else L)
        c=random.choice(pool)
        if c in s.own: s.rp+=RP[c[0]]
        else: s.own.add(c)
        if random.random()<LUCK[tier]/10000:
            if s.lucky: s.rp+=50
            else: s.lucky=True
        s.score+=SC[tier]
        if s.score>=1150 and not s.lucky: s.lucky=True
    def n(s): return len(s.own)
    def recycle(s):
        while s.rp>=80: s.rp-=80; s.open(4)
def free(p):
    for _ in range(22): p.open(1)
    p.open(2); p.rp+=20
def triggers(p, mode):
    # code version
    T=[(3,4.99,dict(l2=2,l3=1)),(8,19.99,dict(l3=2,l4=1)),(12,29.99,dict(l4=3))]
    if mode=='plan': T=[('c5',4.99,dict(l2=2,l3=1)),('r5',19.99,dict(l2=2,l3=2,l4=1)),('all',29.99,dict(l4=3))]
    for i,(th,price,b) in enumerate(T):
        if i in p.t: continue
        ok = (p.n()>=th) if isinstance(th,int) else (
             sum(1 for c in p.own if c[0]=='c')>=5 if th=='c5' else
             sum(1 for c in p.own if c[0]=='r')>=5 if th=='r5' else (p.n()>=15 and not p.lucky))
        if ok:
            p.t.add(i); p.usd+=price
            for _ in range(b.get('l2',0)): p.open(2)
            for _ in range(b.get('l3',0)): p.open(3)
            for _ in range(b.get('l4',0)): p.open(4)
def run(goal, mode='code', bp=True, skin=True):
    p=P(); free(p)
    if bp:
        p.usd+=29.98
        for t in [2]*6+[3]*3+[4]: p.open(t)
        p.rp+=60
    if skin: p.usd+=49.99; [p.open(4) for _ in range(5)]
    triggers(p,mode); p.recycle()
    while not goal(p):
        p.usd+=9.99; p.open(4); triggers(p,mode); p.recycle()
        if p.usd>3000: break
    return p.usd
def rep(name,goal,**k):
    xs=sorted(run(goal,**k) for _ in range(20000))
    q=lambda f: xs[int(f*len(xs))-1]
    print(f"{name:38s} mean ${st.mean(xs):7.1f}  P50 ${q(.5):7.1f}  P90 ${q(.9):7.1f}  max ${xs[-1]:7.1f}")
random.seed(1)
full=lambda p:p.n()>=15; luck=lambda p:p.lucky; both=lambda p:p.n()>=15 and p.lucky
rep("15/15 code, BP+skin+trig+L4",full)
rep("15/15 code, no skin",full,skin=False)
rep("lucky2003 code, BP+skin+trig+L4",luck)
rep("lucky2003 code, no skin",luck,skin=False)
rep("lucky2003 code, no BP no skin",luck,bp=False,skin=False)
rep("15/15+2003 code",both)
rep("lucky2003 plan-trigger version",luck,mode='plan')

print("--- smart buyer: buy the cheapest box that can drop what is missing ---")
def smart(goal, mode='code', bp=True, skin=True, cap=None):
    p=P(); free(p)
    if bp:
        p.usd+=29.98
        for t in [2]*6+[3]*3+[4]: p.open(t)
        p.rp+=60
    if skin: p.usd+=49.99; [p.open(4) for _ in range(5)]
    triggers(p,mode)
    while not goal(p):
        miss={k for k in 'crl' if sum(1 for c in p.own if c[0]==k)<5}
        if goal is full or (p.n()<15 and goal is both):
            if 'c' in miss:
                if p.rp>=10: p.rp-=10; p.open(1)
                else: p.usd+=1.99; p.open(2)
            elif 'r' in miss: p.usd+=4.99; p.open(3)
            else:
                if p.rp>=80: p.rp-=80; p.open(4)
                else: p.usd+=9.99; p.open(4)
        else:
            if p.rp>=80: p.rp-=80; p.open(4)
            else: p.usd+=9.99; p.open(4)
        triggers(p,mode)
        if p.usd>5000: break
    return p.usd
def rep2(name,goal,**k):
    xs=sorted(smart(goal,**k) for _ in range(20000))
    q=lambda f: xs[int(f*len(xs))-1]
    print(f"{name:38s} mean ${st.mean(xs):7.1f}  P50 ${q(.5):7.1f}  P75 ${q(.75):7.1f}  P90 ${q(.9):7.1f}  P99 ${q(.99):7.1f}")
random.seed(2)
rep2("15/15 BP+skin",full)
rep2("15/15 BP only",full,skin=False)
rep2("15/15 no BP no skin",full,bp=False,skin=False)
rep2("15/15 + 2003 BP+skin",both)
rep2("15/15 + 2003 BP only",both,skin=False)
