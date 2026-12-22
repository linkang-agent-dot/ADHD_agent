"""寻宝核查：①寻宝相关包订单层实际单价 ②配置里所有发 1228(周年寻宝券)/1208 的礼包在周年窗口的成交。写 gt.json 的 treasure_check。"""
import sys, json, os, csv
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT, SC = sys.argv[1], sys.argv[2]
gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
P = list(csv.reader(open(SC + "/pack.tsv", encoding="utf-8"), delimiter="\t"))
hdr = next(r for r in P[:40] if "Content" in r and "PackType" in r); ci = hdr.index("Content"); cn = hdr.index("Name")
RW = {}
for r in csv.reader(open(SC + "/rw.tsv", encoding="utf-8"), delimiter="\t"):
    if r and r[0].isdigit(): RW.setdefault(r[1], []).append(r[3])
hits = {}
for r in P:
    if r and r[0].isdigit() and len(r) > ci:
        items = set()
        for g in r[ci].replace(",", "|").split("|"):
            items |= set(RW.get(g.strip(), []))
        if items & {"1228", "1208"}: hits[r[0]] = {"name": r[cn], "items": sorted(items & {"1228", "1208"})}
ids = sorted(set(hits) | {"81341", "81343", "81345", "81347", "81349", "130079", "130080", "130081", "130082", "130083", "81323", "81324", "81325"})
inl = ",".join(f"'{x}'" for x in ids)
rows = m.query(f"""SELECT o.iap_id, count(*) n, count(distinct o.user_id) u, round(sum(o.pay_price),2) rev, round(min(o.pay_price),2) pmin, round(max(o.pay_price),2) pmax,
  min(o.created_at) f, max(o.created_at) l
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER} AND o.iap_id IN ({inl}) GROUP BY 1""", 500)
for r in rows: r["cfg"] = hits.get(r["iap_id"], {}); r["in_whitelist"] = r["iap_id"] in gt["pack_module"]
gt["treasure_check"] = {"packs_with_ticket": hits, "sales": rows}
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("含 1228/1208 的礼包", len(hits))
for r in sorted(rows, key=lambda r: -r["rev"]): print(r["iap_id"], r["cfg"].get("name", ""), r["cfg"].get("items", ""), "白名单" if r["in_whitelist"] else "★不在白名单", r["n"], r["u"], r["rev"], r["pmin"], r["pmax"], str(r["f"])[5:16], str(r["l"])[5:16])
