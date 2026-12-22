r"""通行证（reason=activity_battle_pass_score_reward）发放的万能传奇信物 52003 拆节日 / 常驻：按同时间戳共发道具判归属。
规则：含 Item_1226 庆典钥匙=福箱通行证；含 Item_8501001 能量铲=挖孔通行证；含 Item_1057 罗盘=巡游通行证；其余=其他通行证（常驻为主）。
跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> <输出目录>` → bp_52003_split.json"""
import sys, json, collections, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
SF = m.SERVER_FILTER.replace("o.", "a.")
R = "activity_battle_pass_score_reward"
q = f"""WITH t AS (SELECT a.user_id, a.created_at, a.change_count c FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-08-20' AND '2026-10-05'
  AND a.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND a.created_at < TIMESTAMP '2026-10-05 08:00:00' AND a.asset_id='Item_52003' AND a.change_type='1' AND a.reason_id='{R}' {SF}),
 s AS (SELECT t.user_id, t.created_at, t.c, array_join(array_agg(b.asset_id), ',') sig
  FROM t JOIN v1090.ods_user_asset b ON b.user_id=t.user_id AND b.created_at=t.created_at AND b.reason_id='{R}' AND b.change_type='1'
  AND b.partition_date BETWEEN '2026-08-20' AND '2026-10-05' GROUP BY 1,2,3)
SELECT CASE WHEN strpos(sig,'Item_1226')>0 THEN '福箱通行证' WHEN strpos(sig,'Item_8501001')>0 THEN '挖孔通行证' WHEN strpos(sig,'Item_1057')>0 THEN '巡游通行证' ELSE '其他通行证' END cat,
 CASE WHEN created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'P0' WHEN created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1'
 WHEN created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' WHEN created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END ph,
 sum(c) n, count(distinct user_id) u FROM s GROUP BY 1,2"""
ids, mod = m.load_festival_packs()
BPP = {"福箱通行证": [k for k, v in mod.items() if v == "福箱通行证"], "巡游通行证": [k for k, v in mod.items() if v == "巡游通行证"], "挖孔通行证": ["208561", "208562"]}
buyers = "UNION ALL ".join(f"""SELECT DISTINCT '{k}' cat, o.user_id FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' AND o.iap_id IN ({",".join(f"'{x}'" for x in v)}) {m.SERVER_FILTER} """ for k, v in BPP.items())
q2 = q.replace("SELECT CASE WHEN strpos", "SELECT * FROM (SELECT s.user_id, CASE WHEN strpos", 1).replace("sum(c) n, count(distinct user_id) u FROM s GROUP BY 1,2", "c FROM s)")
q2 = f"""WITH x AS ({q2}) SELECT x.cat, (b.user_id IS NOT NULL) buyer, sum(x.c) n, count(distinct x.user_id) u FROM x LEFT JOIN ({buyers}) b ON b.cat=x.cat AND b.user_id=x.user_id
  WHERE x.ph<>'P0' GROUP BY 1,2"""
json.dump(m.query(q2, 1000), open(os.path.join(sys.argv[1], "bp_52003_buyer.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in BPP.items()})
rows = m.query(q, 1000)
json.dump(rows, open(os.path.join(sys.argv[1], "bp_52003_split.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
d = collections.defaultdict(dict)
for r in rows: d[r["cat"]][r["ph"]] = (r["n"], r["u"])
for k, v in d.items():
    print(k, " ".join(f"{p}:{v.get(p,(0,0))[0]}({v.get(p,(0,0))[1]}人)" for p in ["P0", "P1", "P2", "P3", "P4"]), "节日合计", sum(v.get(p, (0, 0))[0] for p in ["P1", "P2", "P3", "P4"]))
