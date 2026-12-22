"""券方案基线：①万圣节日礼包复购（持卡/非持卡×R级）②万圣窗口 SKU 明细（价/买家/单数/持卡买家占比）。只读。"""
import sys, json, io, csv
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
fp = m.load_festival_packs()
ids = sorted({str(x) for x in fp[0]}); MOD = {str(k):v for k,v in fp[1].items()}
print("festival packs", len(ids), type(fp).__name__)
FEST = ",".join("'%s'"%x for x in ids)
A,B_,ASOF = '2026-10-16','2026-11-06','2026-10-15'
W = f"o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{A}' AND '{B_}'"
# 持卡=万圣窗口内或开场前30天买过 30001
HOLD = f"(SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND iap_id='30001' AND partition_date BETWEEN '2026-09-16' AND '{B_}')"
RJ = f"LEFT JOIN {m.rl_join(ASOF)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(ASOF)} lt ON o.user_id=lt.user_id LEFT JOIN {HOLD} h ON o.user_id=h.user_id"
q1 = f"""SELECT rb, hold, count(*) payers, count_if(fo>0) fest_buyers, count_if(fo>=2) b2, count_if(fo>=5) b5, sum(fo) fest_orders,
 round(sum(fs),0) fest_gmv, round(sum(s),0) gmv, sum(fd) fest_days FROM (
 SELECT o.user_id, max({m.RCLASS}) rb, max(CASE WHEN h.user_id IS NOT NULL THEN 1 ELSE 0 END) hold, sum(o.pay_price) s,
  count_if(o.iap_id IN ({FEST})) fo, sum(CASE WHEN o.iap_id IN ({FEST}) THEN o.pay_price ELSE 0 END) fs,
  count(distinct CASE WHEN o.iap_id IN ({FEST}) THEN o.partition_date END) fd
 FROM v1090.ods_user_order o {RJ} WHERE {W} GROUP BY 1) t GROUP BY 1,2"""
q2 = f"""SELECT o.iap_id, round(max(o.pay_price),2) price, count(*) orders, count(distinct o.user_id) buyers, round(sum(o.pay_price),0) gmv,
 count(distinct CASE WHEN h.user_id IS NOT NULL THEN o.user_id END) hold_buyers,
 count(distinct o.partition_date) sale_days, max(CASE WHEN o.iap_id IN ({FEST}) THEN 1 ELSE 0 END) fest
 FROM v1090.ods_user_order o LEFT JOIN {HOLD} h ON o.user_id=h.user_id WHERE {W} GROUP BY 1 HAVING count(distinct o.user_id)>=30"""
r1 = m.query(q1, 100); r2 = m.query(q2, 5000)
# names
names = {}
for line in io.open(r"C:\x3-project\gdconfig\tsv\Pack__Pack.tsv", encoding="utf-8", errors="replace"):
    c = line.rstrip("\n").split("\t")
    if c and c[0].strip().isdigit(): names[c[0].strip()] = c[2].strip() if len(c)>2 else ""
for r in r2: r["name"] = names.get(str(r["iap_id"]), ""); r["mod"] = MOD.get(str(r["iap_id"]), "")
json.dump({"repeat": r1, "sku": r2, "window": [A,B_], "fest_n": len(ids)}, open("coupon_baseline.json","w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("== repeat"); 
for r in sorted(r1, key=lambda x:(str(x["rb"]),x["hold"])): print(json.dumps(r, ensure_ascii=False, default=str))
r2.sort(key=lambda r:-float(r["gmv"]))
print("== sku", len(r2))
for r in r2[:70]:
    o,b=int(r["orders"]),int(r["buyers"])
    print(r["iap_id"], (r["mod"] or r["name"])[:16], r["price"], "buyers",b, "ord/b",round(o/b,2), "gmv",r["gmv"], "hold%",round(100*int(r["hold_buyers"])/b), "fest",r["fest"], "days",r["sale_days"])
