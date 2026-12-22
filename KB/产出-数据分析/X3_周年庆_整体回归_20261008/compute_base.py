"""大盘基线：96 服按 7 天块（对齐 09-04 08:00）拆 节日 / 海妖线 / 其他，看节日是净增还是挪账。追加写入 gt.json 的 base_blocks。
运行同 compute.py。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); cids = list(gt["circus_pack_module"].keys())
inl = lambda a: ",".join(f"'{x}'" for x in a)
blk = "date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)"  # 10-08 修：按天取整会把开场前一天划进第 0 周
fest = (f"((o.iap_id IN ({inl(ids)}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(cids)}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
sql = f"""SELECT floor({blk}/604800.0) b, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
 round(sum(CASE WHEN {fest} THEN o.pay_price ELSE 0 END),0) fest,
 round(sum(CASE WHEN NOT {fest} AND d.iap_type='海妖' THEN o.pay_price ELSE 0 END),0) siren
FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '2026-07-02' AND '2026-10-06'
 AND o.created_at >= TIMESTAMP '2026-07-03 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}
GROUP BY 1 ORDER BY 1"""
rows = m.query(sql, 200)
for r in rows:
    r["b"] = int(float(r["b"])); r["other"] = r["rev"] - r["fest"] - r["siren"]
gt["base_blocks"] = rows
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r)
