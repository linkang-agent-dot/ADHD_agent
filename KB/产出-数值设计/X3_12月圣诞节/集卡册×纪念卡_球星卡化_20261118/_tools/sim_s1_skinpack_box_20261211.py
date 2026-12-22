# S1 皮肤礼 5826680（$99.99）里至尊盒 5 个 vs 10 个，对限定卡 2003 / 全套 / 排行积分的影响
# 数值口径 = CollectCardData.cs（分支 feature/xmas-liuliu-skin05-aurora-deer-df-20261211 @ HEAD）+ 纪念令 A2（方案 §8.5）
# 购买策略沿用 sim_s1_bp_generous_20261210.py（单盒每日限 5、批量每日限 1、触发礼达标即买、回收分 80 换至尊盒）
import random, statistics as st, sys
W={1:(70,25,5),2:(45,45,10),3:(0,65,35),4:(0,0,100)}         # 普/稀/传 权重 %
SC={1:1,2:10,3:25,4:50}; LUCK={1:5,2:20,3:60,4:150}; RP={'c':1,'r':4,'l':15}
import os
PITY=int(os.environ.get("PITY","1500"))  # 12-11 用户定必得线 1,150 → 1,500；旧口径用 PITY=1150 复跑
class P:
    def __init__(s,luck=True):
        s.own=set();s.rp=0;s.score=0;s.lucky=False;s.usd=0;s.t=set();s.luckon=luck;s.lucky_by=None
    def open(s,tier):
        w=W[tier];x=random.uniform(0,100); k='c' if x<w[0] else ('r' if x<w[0]+w[1] else 'l')
        c=(k,random.randrange(5))
        if c in s.own: s.rp+=RP[k]
        else: s.own.add(c)
        s.score+=SC[tier]
        if not s.lucky:
            if s.score>=PITY: s.lucky=True; s.lucky_by='pity'
            elif s.luckon and random.random()<LUCK[tier]/1e4: s.lucky=True; s.lucky_by='luck'
    def n(s,k=None): return sum(1 for c in s.own if k is None or c[0]==k)
    def give(s,l2=0,l3=0,l4=0,l1=0):
        for t,m in((1,l1),(2,l2),(3,l3),(4,l4)):
            for _ in range(m): s.open(t)
TR=[(3,4.99,(2,1,0)),(8,19.99,(2,3,1)),(12,29.99,(2,1,3))]
def trig(p):
    for i,(th,pr,(a,b,c)) in enumerate(TR):
        if i not in p.t and p.n()>=th: p.t.add(i); p.usd+=pr; p.give(a,b,c)
def done(p,goal): return {"full":p.n()>=15,"luck":p.lucky,"both":p.n()>=15 and p.lucky}[goal]
def run(goal, skin=None, bp=True, luck=True):
    p=P(luck); p.give(l1=20,l2=3); p.rp+=20                     # 免费：纪念令免费轨(方案A L1×8 L2×2)+登录(L1×6 L2×1)+大富翁集市(L1×6)
    if bp: p.usd+=29.98; p.give(6,4,4); p.rp+=100               # 纪念令 A2 高级+至尊
    if skin is not None: p.usd+=99.99; p.give(l4=skin)          # 皮肤礼 $99.99
    trig(p)
    base=p.usd; got_free=p.lucky
    day=0
    while not done(p,goal) and day<9:
        rows={0:5,1:5,2:5}; l4x={1:1,5:1,10:1}
        while not done(p,goal):
            need_cr=(goal!='luck') and p.n()<15 and (p.n('c')<5 or p.n('r')<5)
            if need_cr:
                if p.n('c')<5 and p.rp>=10: p.rp-=10; p.open(1)
                elif rows[0]>0: rows[0]-=1; p.usd+=1.99; p.give(1,0,0)
                elif rows[1]>0: rows[1]-=1; p.usd+=4.99; p.give(0,1,0)
                elif p.rp>=40: p.rp-=40; p.open(2)
                elif rows[2]>0: rows[2]-=1; p.usd+=9.99; p.give(0,0,1)
                else: break
            else:
                if p.rp>=80: p.rp-=80; p.open(4)
                elif rows[2]>0: rows[2]-=1; p.usd+=9.99; p.give(0,0,1)
                elif l4x[1]>0: l4x[1]-=1; p.usd+=19.99; p.give(l4=2)
                elif l4x[5]>0: l4x[5]-=1; p.usd+=49.99; p.give(l4=5)
                elif l4x[10]>0: l4x[10]-=1; p.usd+=99.99; p.give(l4=10)
                else: break
            trig(p)
        day+=1
    return dict(usd=p.usd, extra=p.usd-base, got_free=got_free, ok=done(p,goal), score=p.score, by=p.lucky_by, base_score=None)
N=20000
def rep(name,goal,skin,luck=True):
    rs=[run(goal,skin,luck=luck) for _ in range(N)]
    xs=sorted(r['usd'] for r in rs); ex=sorted(r['extra'] for r in rs)
    q=lambda a,f: a[int(f*len(a))-1]
    print(f"{name:30s} 总花 均${st.mean(xs):5.0f} P50 ${q(xs,.5):4.0f} P90 ${q(xs,.9):4.0f} 最多 ${xs[-1]:4.0f} | 除BP/皮肤外加花 均${st.mean(ex):5.0f} P90 ${q(ex,.9):4.0f} 最多 ${ex[-1]:4.0f} | 白送就出2003 {100*sum(r['got_free'] for r in rs)/N:4.1f}%")
random.seed(11)
print("== 只追 2003（BP 两轨都买） ==")
for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
    rep(tag,'luck',sk)
print("== 不靠运气、只靠 1,150 积分保底（最坏情况） ==")
for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
    rep(tag,'luck',sk,luck=False)
print("== 15/15 + 2003 ==")
for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
    rep(tag,'both',sk)
print("== 15/15 ==")
for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
    rep(tag,'full',sk)
# 只买 BP + 皮肤礼、不再加花时：拿到 2003 的概率、积分
print("== 只买 BP 两轨 + 皮肤礼，不再加花 ==")
for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
    hits=0; sc=[]
    for _ in range(N):
        p=P(); p.give(l1=20,l2=3); p.rp+=20; p.give(6,4,4); p.rp+=100
        if sk: p.give(l4=sk)
        while p.rp>=80 and not p.lucky: p.rp-=80; p.open(4)
        hits+=p.lucky; sc.append(p.score)
    print(f"{tag:12s} 拿到2003概率 {100*hits/N:5.1f}%  开盒积分均 {st.mean(sc):6.0f}（保底线 {PITY}）")
# ---- 补充口径：不自动买触发礼 / 不买纪念令 ----
if len(sys.argv)>1 and sys.argv[1]=='extra':
    TR_BAK=list(TR)
    random.seed(12)
    print("== 只追 2003，不买触发礼（BP 两轨都买） ==")
    TR.clear()
    for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
        rep(tag,'luck',sk)
    print("== 只追 2003，不买纪念令、不买触发礼 ==")
    for tag,sk in (("不买皮肤礼",None),("皮肤礼 5 盒",5),("皮肤礼 10 盒",10)):
        rs=[run('luck',sk,bp=False) for _ in range(N)]; xs=sorted(r['usd'] for r in rs)
        print(f"{tag:12s} 总花 均${st.mean(xs):5.0f} P90 ${xs[int(.9*N)-1]:4.0f} 最多 ${xs[-1]:4.0f}  白送就出 {100*sum(r['got_free'] for r in rs)/N:4.1f}%")
    TR.extend(TR_BAK)
