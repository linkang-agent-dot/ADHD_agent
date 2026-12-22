import json, importlib.util, collections as C
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
src=open(spec.origin,encoding="utf-8").read().split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest","")
g={"__file__":spec.origin};exec(src,g)
PO=dict(g["PACK_OVERRIDE"]);PT=g["PACKTYPE_MODULE"]
PO.update({"211120":"开箱豪礼连锁","231612":"弹珠直购连锁"})
P=json.load(open("pack_names.json",encoding="utf-8"))
d=json.load(open("q2.json",encoding="utf-8"))
FORM={"开箱豪礼连锁":"玩法付费","钥匙锚点":"玩法付费","大富翁成就礼包":"玩法付费","存钱罐":"玩法付费","大富翁罗盘连锁":"玩法付费",
"航海抽奖券":"玩法付费","弹珠直购连锁":"玩法付费","扭蛋券礼包":"玩法付费","许愿池":"玩法付费","寻宝豪礼阶梯":"玩法付费","寻宝门票特惠":"玩法付费",
"巡游通行证":"通行证/订阅","福箱通行证":"通行证/订阅","星光巡演BP":"通行证/订阅","节日周卡":"通行证/订阅",
"每日礼包":"直购礼包","皮肤礼包":"直购礼包","限时抢购":"直购礼包","拜访礼包":"直购礼包","装饰礼包":"直购礼包"}
LINE={"开箱豪礼连锁":"福箱(开箱)","钥匙锚点":"福箱(开箱)","福箱通行证":"福箱(开箱)",
"大富翁成就礼包":"大富翁","存钱罐":"大富翁","大富翁罗盘连锁":"大富翁","航海抽奖券":"大富翁","巡游通行证":"大富翁",
"弹珠直购连锁":"弹珠","星光巡演BP":"弹珠","扭蛋券礼包":"扭蛋机","许愿池":"许愿池",
"每日礼包":"货架礼包","限时抢购":"货架礼包","节日周卡":"货架礼包","皮肤礼包":"皮肤直售","拜访礼包":"外显直售(家具)","装饰礼包":"外显直售(家具)"}
def mod(i):
    p=P.get(i,{}); return PO.get(i) or PT.get(p.get("ptype",""),"其他")
def usd(i):
    try: return float(P[i]["usd"])
    except: return None
R=["超R","大R","中R","小R"]
rt={x["rb"]:x for x in d["r_tot"]}
tot_payers=sum(int(x["payers"]) for x in d["r_tot"]); tot_rev=sum(float(x["rev"]) for x in d["r_tot"])
fest_rev=sum(float(x["rev"]) for x in d["iap_r"])
agg=lambda: C.defaultdict(lambda: C.defaultdict(float))
M=agg(); F=agg(); Ln=agg(); PR=agg(); unk=C.Counter()
for x in d["iap_r"]:
    i=str(x["iap_id"]); m=mod(i); rb=x["rb"]; v=float(x["rev"])
    u=usd(i)
    if u is None:
        u=round(v/int(x["orders"]),2)
    tier="≤$4.99" if u<5 else "$9.99" if u<10 else "$19.99" if u<20 else "$29.99-49.99" if u<50 else "$99.99"
    for T,k in ((M,m),(F,FORM.get(m,"?"+m)),(Ln,LINE.get(m,"?"+m)),(PR,tier)):
        T[k][rb]+=v; T[k]["ALL"]+=v
    if m not in FORM: unk[i+" "+m]+=v
out={"tot_rev":tot_rev,"tot_payers":tot_payers,"fest_rev":fest_rev,"r_tot":rt,"unk":dict(unk)}
for name,T in (("module",M),("form",F),("line",Ln),("price",PR)):
    out[name]={k:dict(v) for k,v in T.items()}
# user distribution
us=d["user"]; bands=[(0,50),(50,200),(200,585),(585,1000),(1000,2000),(2000,1e9)]
dist=[]
for a,b in bands:
    s=[float(u["rev"]) for u in us if a<=float(u["rev"])<b]
    dist.append({"band":f"${a}-{b}","n":len(s),"rev":round(sum(s))})
out["user_dist"]=dist; out["fest_buyers"]=len(us)
json.dump(out,open("agg.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# pretty
L=[]
L.append(f"总流水 {tot_rev:.0f} 付费人数 {tot_payers} 节日 {fest_rev:.0f} ({fest_rev/tot_rev:.1%}) 节日买家 {len(us)}")
for x in R: t=rt[x]; L.append(f"{x}: payers {t['payers']} fest_payers {t['fest_payers']} 全游戏{float(t['rev']):.0f} 节日{float(t['fest_rev']):.0f} 节日占比{float(t['fest_rev'])/float(t['rev']):.1%}")
def table(name,T):
    L.append(f"\n## {name}  (列=占该R节日流水%, ALL$)")
    rsum={r:sum(T[k].get(r,0) for k in T) for r in R}
    for k,v in sorted(T.items(), key=lambda kv:-kv[1]["ALL"]):
        L.append(f"{k:14s} ALL ${v['ALL']:>8.0f} {v['ALL']/fest_rev:5.1%} | "+" ".join(f"{r}{v.get(r,0)/rsum[r]:6.1%}" for r in R))
    L.append("R节日合计 "+" ".join(f"{r} ${rsum[r]:.0f}" for r in R))
for n,T in (("付费形式",F),("玩法线",Ln),("价位",PR),("模块",M)): table(n,T)
L.append("\n用户分布"); L+= [str(x) for x in dist]
L.append("未归类 "+str(dict(unk)))
open("agg.txt","w",encoding="utf-8").write("\n".join(L))
