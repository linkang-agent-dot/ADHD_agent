"""稳健性：周年限回马戏同 87 服再算总盘/节日（服数不同只比率，这里补同服段绝对值）。追加 gt.json 的 anniv_on_circus_servers。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
common = sorted(set(m._ANNIV_SERVERS.split(",")) & set(m._CIRCUS_SERVERS.split(",")), key=int)
sf = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(common)})"
cids = list(gt["circus_pack_module"].keys())
sql = f"""SELECT count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
 count(distinct CASE WHEN o.iap_id IN ({inl(ids)}) THEN o.user_id END) fbuyers, round(sum(CASE WHEN o.iap_id IN ({inl(ids)}) THEN o.pay_price ELSE 0 END),0) frev,
 count(distinct o.server_id) servers
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
 AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {sf}"""
gt["common_servers"] = common
gt["anniv_on_common"] = m.query(sql)
csql = sql.replace(inl(ids), inl(cids)).replace("2026-09-03' AND '2026-10-06'", "2026-07-30' AND '2026-08-15'").replace("2026-09-04 08:00:00", "2026-07-31 08:00:00").replace("2026-10-05 08:00:00", "2026-08-14 08:00:00")
gt["circus_on_common"] = m.query(csql)
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(len(common), gt["anniv_on_common"], gt["circus_on_common"])
