# -*- coding: utf-8 -*-
"""大富翁线头部付费：每人各族花费。马戏大富翁(102803,07-31起) vs 周年大富翁(102806凌霜,09-07起) 同 D0-D3。"""
import sys, json, io, statistics as st
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
REV=A.REV_EXPR
COMMON = dict(compass=[207104,207106,207108,207110,207112], ticket=[13017,13018,13019,13020,13039], piggy=[280002,280004,280005])
FESTS = {
 "周年大富翁D0-D3": dict(fams=dict(ach=list(range(2801030,2801036))+list(range(2801041,2801047))+list(range(2801052,2801058))+list(range(2801063,2801069)), bp=[130057,130058], **COMMON), sf=A.SERVER_FILTER, d0="2026-09-07", d1="2026-09-10", asof="2026-09-10"),
 "马戏大富翁D0-D3": dict(fams=dict(ach=list(range(2801012,2801023)), bp=[130047,130048], **COMMON), sf=A.SERVER_FILTER_VAL, d0="2026-07-31", d1="2026-08-03", asof="2026-08-03"),
 "马戏大富翁D0-D6": dict(fams=dict(ach=list(range(2801012,2801023)), bp=[130047,130048], **COMMON), sf=A.SERVER_FILTER_VAL, d0="2026-07-31", d1="2026-08-06", asof="2026-08-06"),
}
ids=lambda l: ",".join(f"'{x}'" for x in l)
out={}
for name,f in FESTS.items():
    where=f"o.pay_status=1 AND {A.utc_range_where(f['d0'],f['d1'])} {f['sf']}"
    allids=[x for l in f['fams'].values() for x in l]
    cases=" ".join(f"WHEN o.iap_id IN ({ids(l)}) THEN '{k}'" for k,l in f['fams'].items())
    fam=f"CASE {cases} END"
    cols=",\n".join(f"sum(CASE WHEN {fam}='{k}' THEN {REV} ELSE 0 END) AS {k}, sum(CASE WHEN {fam}='{k}' THEN 1 ELSE 0 END) AS {k}_n" for k in f['fams'])
    sql=f"""WITH b AS (SELECT o.user_id, min(o.server_id) AS sid, {cols}, sum({REV}) AS total, count(*) AS orders
      FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY o.user_id)
    SELECT b.*, {A.RCLASS} AS rb FROM b LEFT JOIN {A.rl_join(f['asof'])} rl ON rl.user_id=b.user_id LEFT JOIN {A.ltv_join(f['asof'])} lt ON lt.user_id=b.user_id ORDER BY total DESC"""
    rows=execute_sql(sql,"TRINO_HF") or []
    pr=(execute_sql(f"SELECT count(distinct o.user_id) AS p FROM v1090.ods_user_order o WHERE {where}","TRINO_HF") or [{}])[0]
    for r in rows:
        for k in list(f['fams'])+["total"]: r[k]=float(r[k] or 0)
    out[name]=dict(rows=rows,payers=int(pr.get("p") or 0),win=f"{f['d0']}~{f['d1']}",fams=list(f['fams']))
json.dump(out,open("mono_top.json","w",encoding="utf-8"),ensure_ascii=False)
def pct(a,b): return f"{100*a/b:.1f}%" if b else "-"
m=lambda v:f"${v:,.0f}"
for name,d in out.items():
    rows=d["rows"]; n=len(rows); vals=[r["total"] for r in rows]; tot=sum(vals)
    top=lambda k:sum(vals[:k]); r21=st.mean(vals[20:60]) if n>60 else (st.mean(vals[20:]) if n>20 else 0)
    q=lambda p: vals[min(n-1,int(p*n))] if n else 0
    print(f"\n===== {name} {d['win']} | 窗内付费人 {d['payers']} =====")
    print(f"买家 {n} ({pct(n,d['payers'])}付费玩家) | 流水 {m(tot)} | ARPPU {m(tot/n)} | 付费玩家ARPU {m(tot/d['payers'])} | 中位 {m(st.median(vals))} | p90 {m(q(.1))} | p99 {m(q(.01))} | max {m(vals[0])}")
    print("家族:"," | ".join(f"{k} {m(sum(r[k] for r in rows))}/{sum(1 for r in rows if r[k]>0)}人/{sum(int(r[k+'_n']) for r in rows)}单" for k in d["fams"]))
    print(f"Top1 {m(top(1))}({pct(top(1),tot)}) | Top10 {m(top(10))}({pct(top(10),tot)}) | Top20 {m(top(20))}({pct(top(20),tot)}) | Top50 {m(top(50))}({pct(top(50),tot)}) | Top20线 {m(vals[19] if n>=20 else 0)} | 排21-60均值 {m(r21)} | 溢价 {m(top(20)-20*r21)}")
    bk=[("<$50",0,50),("$50-100",50,100),("$100-300",100,300),("$300-600",300,600),("$600-1000",600,1000),("$1000+",1000,1e12)]
    print("分布:"," | ".join(f"{lab} {sum(1 for v in vals if lo<=v<hi)}人({pct(sum(1 for v in vals if lo<=v<hi),n)}) {m(sum(v for v in vals if lo<=v<hi))}({pct(sum(v for v in vals if lo<=v<hi),tot)})" for lab,lo,hi in bk))
    rb={}
    for r in rows: k=r.get("rb") or "非R"; rb.setdefault(k,[0,0.0]); rb[k][0]+=1; rb[k][1]+=r["total"]
    print("R级:"," | ".join(f"{k} {v[0]}人 {m(v[1])} ARPPU {m(v[1]/v[0])}" for k,v in sorted(rb.items(),key=lambda x:-x[1][1])))
    print("Top10明细(服,总,"+",".join(d["fams"])+",R):",[(r["sid"],round(r["total"]))+tuple(round(r[k]) for k in d["fams"])+(r.get("rb"),) for r in rows[:10]])
