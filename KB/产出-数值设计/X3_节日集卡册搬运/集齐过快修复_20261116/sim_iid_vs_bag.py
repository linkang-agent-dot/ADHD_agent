"""集卡册1081002 改前(洗牌袋) vs 改后(同星独立) 集齐箱数模拟。卡池/箱子概率=dev_festival@97574635 配置。
改前取「无他人插抽」边界(=线上低并发连开实况);线上真实值落在改前与改后之间。"""
import random, json, statistics, sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 20000
STARS={3:32,4:13,5:6,6:3}
BOX={'B':[[(3,1)]],'P':[[(4,1)],[(3,.8),(4,.2)]],
     'O':[[(5,1)],[(3,.7),(4,.22),(5,.08)],[(3,.7),(4,.22),(5,.08)]],
     'R':[[(6,1)],[(3,.6),(4,.25),(5,.1),(6,.05)],[(3,.6),(4,.25),(5,.1),(6,.05)]]}
# 单日可买满(同日双店+每日全购+勋章/航海兑换满)：1603钻 B2P2O1 / 1602 B2P2O1R3 / 全购 B31P12O3 / 1357 B30P10 / 1358 B8P3
DAY1=dict(B=2+2+31+30+8,P=2+2+12+10+3,O=1+1+3,R=3)
PAID_ONLY=dict(B=35,P=16,O=5,R=3)     # 2234406 实际买的 59 箱
class Bag:
    def __init__(s,rng):s.rng=rng;s.b={q:[] for q in STARS}
    def draw(s,q):
        if not s.b[q]:s.b[q]=list(range(STARS[q]));s.rng.shuffle(s.b[q])
        return s.b[q].pop()
def pick(rng,slot):
    z=rng.random();a=0
    for q,p in slot:
        a+=p
        if z<a:return q
    return slot[-1][0]
def run(seed,mode,boxes,selects):
    rng=random.Random(seed);bag=Bag(rng);got=set()
    seq=[k for k,n in boxes.items() for _ in range(n)];rng.shuffle(seq)
    for i,k in enumerate(seq,1):
        for slot in BOX[k]:
            q=pick(rng,slot)
            c=bag.draw(q) if mode=='bag' else rng.randrange(STARS[q])
            got.add((q,c))
        if len(got)+selects>=54:return i
    return None
def summary(mode,boxes,selects):
    r=[run(s,mode,boxes,selects) for s in range(N)]
    ok=[x for x in r if x];tot=sum(boxes.values())
    return {'boxes_available':tot,'complete_rate':round(len(ok)/N,4),
            'boxes_to_complete_p10_p50_p90':[sorted(ok)[int(len(ok)*p)] for p in (.1,.5,.9)] if ok else None}
out={}
for name,b in [('玩家实际59箱',PAID_ONLY),('单日买满+兑换满',DAY1)]:
    for sel in (0,4):
        for mode in ('bag','iid'):
            out[f'{name}|自选{sel}|{"改前洗牌袋" if mode=="bag" else "改后独立抽"}']=summary(mode,b,sel)
# 多日:每天重复单日可买(红整期3,兑换整期只一次)看几天集齐
def days(seed,mode,selects):
    rng=random.Random(seed);bag=Bag(rng);got=set()
    for d in range(1,22):
        b=dict(B=35,P=16,O=5,R=3 if d==1 else 0)
        if d==1:b['B']+=38;b['P']+=13
        for k,n in b.items():
            for _ in range(n):
                for slot in BOX[k]:
                    q=pick(rng,slot);got.add((q,bag.draw(q) if mode=='bag' else rng.randrange(STARS[q])))
        if len(got)+selects>=54:return d
    return None
for sel in (0,4):
    for mode in ('bag','iid'):
        r=[days(s,mode,sel) for s in range(N//4)];ok=[x for x in r if x]
        out[f'每日买满·几天集齐|自选{sel}|{mode}']={'complete_rate_21d':round(len(ok)/len(r),4),'day_p10_p50_p90':[sorted(ok)[int(len(ok)*p)] for p in (.1,.5,.9)] if ok else None}
json.dump(out,open('sim_result.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k,v in out.items():print(k,v)
