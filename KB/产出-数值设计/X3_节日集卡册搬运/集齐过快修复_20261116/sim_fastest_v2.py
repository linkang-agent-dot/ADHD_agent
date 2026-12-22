"""设计最快集齐 v2：章节门控自选(1~4章各1) + 重复卡回收鉴赏星→星店(紫30×3/日,橙120×1/日,红200整期2,自选300×1/日)
+ 黑金首得轨拿到11233009送红箱1 + 每日买满(1603钻/1602鉴赏家/全购$2.99)+首日兑换满(1357勋章B30P10,1358航海B8P3)。
配置=origin/dev_festival@97574635。mode=bag(改前,无他人插抽边界) / iid(改后)。"""
import random, json, sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 4000
CH=[[3]*9,[3]*8+[4],[3]*7+[4]*2,[3]*6+[4]*3,[3]*2+[4]*4+[5]*2+[6],[4]*3+[5]*4+[6]*2]
CARDS=[(ci,j,s) for ci,ch in enumerate(CH) for j,s in enumerate(ch)]
BYS={s:[c for c in CARDS if c[2]==s] for s in (3,4,5,6)}
REC={3:1,4:5,5:20,6:50}
BOX={'B':[[(3,1)]],'P':[[(4,1)],[(3,.8),(4,.2)]],'O':[[(5,1)],[(3,.7),(4,.22),(5,.08)]]*1+[[(3,.7),(4,.22),(5,.08)]],
     'R':[[(6,1)],[(3,.6),(4,.25),(5,.1),(6,.05)],[(3,.6),(4,.25),(5,.1),(6,.05)]]}
RED6=(4,8,6)  # 11233009
def sim(seed,mode,use_select=True,bp=True,days=21):
    rng=random.Random(seed);bag={s:[] for s in BYS};got=set();stars=0;sel=0;claimed=set();bpred=False;red_star=0;boxes=0;cost_d=0;cost_u=19.99 if bp else 0
    def draw(s):
        if mode=='bag':
            if not bag[s]:bag[s]=BYS[s][:];rng.shuffle(bag[s])
            return bag[s].pop()
        return rng.choice(BYS[s])
    def take(c):
        nonlocal stars
        if c in got:stars+=REC[c[2]]
        else:got.add(c)
    def openb(k):
        nonlocal boxes;boxes+=1
        for slot in BOX[k]:
            z=rng.random();a=0
            for s,p in slot:
                a+=p
                if z<a:take(draw(s));break
            else:take(draw(slot[-1][0]))
        progress()
    def progress():
        nonlocal sel,bpred
        for i in range(4):
            if i not in claimed and all((i,j,s) in got for j,s in enumerate(CH[i])):claimed.add(i);sel+=1
        if bp and not bpred and RED6 in got:bpred=True;openb('R')
        if use_select:
            while sel and len(got)<54:
                miss=[c for c in CARDS if c not in got];c=max(miss,key=lambda c:c[2]);got.add(c);sel-=1
    for d in range(1,days+1):
        buy=dict(B=2,P=2,O=1)
        if bp:buy={'B':4,'P':4,'O':2};cost_u+=2.99;cost_d+=1480
        cost_d+=2960
        buy['B']+=31;buy['P']+=12;buy['O']+=3
        if d==1:
            buy['B']+=38;buy['P']+=13
            if bp:buy['R']=3;cost_d+=15000
        for k,n in buy.items():
            for _ in range(n):
                if len(got)<54:openb(k)
        # 星店
        if len(got)<54:
            while red_star<2 and stars>=200 and any(c not in got for c in BYS[6]):stars-=200;red_star+=1;openb('R')
            if use_select and stars>=300:stars-=300;sel+=1;progress()
            if stars>=120 and any(c not in got for c in BYS[5]):stars-=120;openb('O')
            for _ in range(3):
                if stars>=30 and len(got)<54:stars-=30;openb('P')
        if len(got)>=54:return d,boxes,cost_u,cost_d
    return None,boxes,cost_u,cost_d
def q(xs,p):xs=sorted(xs);return xs[min(len(xs)-1,int(len(xs)*p))]
out={}
for use_select in (True,False):
    for mode in ('bag','iid'):
        r=[sim(s,mode,use_select) for s in range(N)];ok=[x for x in r if x[0]]
        key=f'{"含章节/星店自选" if use_select else "假设无自选"}|{"改前洗牌袋" if mode=="bag" else "改后独立抽"}'
        out[key]={'n':N,'21天集齐率':round(len(ok)/N,4),'D1集齐率':round(sum(1 for x in ok if x[0]==1)/N,4),
          '集齐天数p10/50/90':[q([x[0] for x in ok],p) for p in (.1,.5,.9)] if ok else None,
          '集齐箱数p10/50/90':[q([x[1] for x in ok],p) for p in (.1,.5,.9)] if ok else None,
          '集齐花费中位USD/钻':[q([x[2] for x in ok],.5),q([x[3] for x in ok],.5)] if ok else None}
json.dump({'config_ref':'origin/dev_festival@975746359407','result':out},open('sim_fastest_v2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import io,sys;sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
for k,v in out.items():print(k,v)
