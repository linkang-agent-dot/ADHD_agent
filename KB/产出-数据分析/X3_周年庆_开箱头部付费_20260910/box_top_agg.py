# -*- coding: utf-8 -*-
import json, sys, io, statistics as st
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = json.load(open("box_top.json", encoding="utf-8"))
WALL = 584.9  # 连锁买光墙 4.99+9.99+19.99+49.99+5x99.99
def pct(a,b): return f"{100*a/b:.1f}%" if b else "-"
def m(v): return f"${v:,.0f}"
res = {}
for name, d in D.items():
    rows = d["rows"]; tot = sum(r["total"] for r in rows); n=len(rows)
    vals = [r["total"] for r in rows]
    top = lambda k: sum(vals[:k])
    r21_60 = vals[20:60]; r21m = st.mean(r21_60) if r21_60 else 0
    prem = top(20) - 20*r21m
    fam = {k:(sum(r[k] for r in rows), sum(1 for r in rows if r[k]>0)) for k in ("chain","anchor","bp")}
    buckets = [("<$50",0,50),("$50-100",50,100),("$100-300",100,300),("$300-585",300,WALL),("$585-1000",WALL,1000),("$1000-2000",1000,2000),(">$2000",2000,1e12)]
    bk = [(lab, sum(1 for v in vals if lo<=v<hi), sum(v for v in vals if lo<=v<hi)) for lab,lo,hi in buckets]
    wall = [r for r in rows if r["chain"]>=WALL-1]
    anchor_heavy = [r for r in rows if r["anchor"]>=100]
    rb = {}
    for r in rows:
        k=r.get("rb") or "非R"; rb.setdefault(k,[0,0.0]); rb[k][0]+=1; rb[k][1]+=r["total"]
    # 榜首服务器分布 top20
    top20 = rows[:20]
    q = lambda p: vals[min(n-1,int(p*n))] if n else 0
    res[name]=dict(win=d["win"], servers=d["servers"], payers=d["payers"], buyers=n, total=tot,
        arppu=tot/n if n else 0, payer_arpu=tot/d["payers"] if d["payers"] else 0, payrate=n/d["payers"] if d["payers"] else 0,
        median=st.median(vals) if vals else 0, p90=q(0.10), p99=q(0.01), mx=vals[0] if vals else 0,
        top1=top(1), top3=top(3), top10=top(10), top20=top(20), top50=top(50), r21_60_mean=r21m, premium=prem,
        top20_line=vals[19] if n>=20 else 0, top50_line=vals[49] if n>=50 else 0,
        fam=fam, buckets=bk, wall_n=len(wall), wall_rev=sum(r["total"] for r in wall),
        anchor_heavy_n=len(anchor_heavy), anchor_heavy_rev=sum(r["total"] for r in anchor_heavy),
        rb=rb, top20_detail=[(r["sid"], round(r["total"]), round(r["chain"]), round(r["anchor"]), round(r["bp"]), r.get("rb")) for r in top20])
    print(f"\n===== {name} {d['win']} | {d['servers']}服 | 窗内总付费人 {d['payers']} =====")
    print(f"买家 {n} (占付费玩家 {pct(n,d['payers'])}) | 流水 {m(tot)} | ARPPU {m(tot/n)} | 付费玩家ARPU {m(tot/d['payers'])} | 中位 {m(st.median(vals))} | p90 {m(q(0.10))} | p99 {m(q(0.01))} | max {m(vals[0])}")
    print(f"家族: 连锁 {m(fam['chain'][0])}/{fam['chain'][1]}人 | 锚点(无限购) {m(fam['anchor'][0])}/{fam['anchor'][1]}人 | BP {m(fam['bp'][0])}/{fam['bp'][1]}人")
    print(f"Top1 {m(top(1))}({pct(top(1),tot)}) | Top3 {m(top(3))}({pct(top(3),tot)}) | Top10 {m(top(10))}({pct(top(10),tot)}) | Top20 {m(top(20))}({pct(top(20),tot)}) | Top50 {m(top(50))}({pct(top(50),tot)})")
    print(f"Top20线 {m(vals[19] if n>=20 else 0)} | Top50线 {m(vals[49] if n>=50 else 0)} | 排21-60均值 {m(r21m)} | 冲榜溢价(Top20-20x均值) {m(prem)} ({pct(prem,tot)})")
    print(f"碰连锁墙(≥$585) {len(wall)}人 {m(sum(r['total'] for r in wall))} | 锚点≥$100 {len(anchor_heavy)}人 {m(sum(r['total'] for r in anchor_heavy))} ({pct(len(anchor_heavy),n)}人/{pct(sum(r['total'] for r in anchor_heavy),tot)}钱)")
    print("花费分布:", " | ".join(f"{lab} {c}人({pct(c,n)}) {m(rv)}({pct(rv,tot)})" for lab,c,rv in bk))
    print("R级:", " | ".join(f"{k} {v[0]}人 {m(v[1])} ARPPU {m(v[1]/v[0])}" for k,v in sorted(rb.items(), key=lambda x:-x[1][1])))
    print("Top20明细(服,总,连锁,锚点,BP,R级):", res[name]["top20_detail"])
json.dump(res, open("box_top_agg.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
