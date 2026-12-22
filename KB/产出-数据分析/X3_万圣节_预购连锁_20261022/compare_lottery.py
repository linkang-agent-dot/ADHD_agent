# -*- coding: utf-8 -*-
"""预购（19400 $99.99）vs 抽奖（福箱族：连锁716付费档 + 钥匙锚点 + 福箱BP）同窗对比 → cmp_now.json
窗口/服段/R级/收入口径 = README §一（沿用 compute.py 的 gt_now.json）；本脚本只补「单数」一条 SQL。"""
import sys, json, os, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(D, "gt_now.json"), encoding="utf-8"))
m = g["meta"]; rows = g["rows"]
FUBOX_CHAIN = ["212002","212004","212006","212008","212010","212012"]
FUBOX_KEY = [str(i) for i in range(130086,130091)]; FUBOX_BP = ["130084","130085"]
FU = FUBOX_CHAIN + FUBOX_KEY + FUBOX_BP
q = lambda xs: ",".join(f"'{x}'" for x in xs)
cnt = execute_sql(f"""SELECT user_id,
   sum(CASE WHEN iap_id='19400' THEN 1 ELSE 0 END) n_pre,
   sum(CASE WHEN iap_id IN ({q(FU)}) THEN 1 ELSE 0 END) n_fu,
   sum(CASE WHEN iap_id IN ({q(FUBOX_CHAIN)}) THEN 1 ELSE 0 END) n_fc,
   sum(CASE WHEN iap_id IN ({q(FUBOX_KEY)}) THEN 1 ELSE 0 END) n_key,
   sum(CASE WHEN iap_id IN ({q(FUBOX_BP)}) THEN 1 ELSE 0 END) n_bp,
   sum(CASE WHEN iap_id IN ({q(FUBOX_KEY)}) THEN pay_price ELSE 0 END) r_key,
   sum(CASE WHEN iap_id IN ({q(FUBOX_BP)}) THEN pay_price ELSE 0 END) r_bp
 FROM v1090.ods_user_order WHERE partition_date>='2026-10-19' AND pay_status=1 AND actual_charge>0
   AND created_at >= TIMESTAMP '{m['L']}' AND created_at < TIMESTAMP '{m['E']}'
   AND server_id IN ({q(m['servers'])}) AND iap_id IN ({q(FU+['19400'])}) GROUP BY 1""", "TRINO_HF")
print("cnt rows", len(cnt))
C = {r["user_id"]: r for r in cnt}
RL = {"chaoR":"超R","daR":"大R","zhongR":"中R","xiaoR":"小R","none":"快照外"}
ORDER = ["超R","大R","中R","小R","快照外"]
agg = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    if float(r["rev"] or 0) <= 0: continue          # 窗口付费人
    k = RL.get(r["rlevel"], r["rlevel"]); c = C.get(r["user_id"], {})
    pre = float(r["pre_rev"] or 0); fu = float(r["furev"] or 0); fc = float(r["fcrev"] or 0)
    for kk in (k, "合计"):
        a = agg[kk]; a["payers"] += 1; a["rev"] += float(r["rev"]); a["fest"] += float(r["frev"] or 0)
        if pre > 0: a["pre_b"] += 1; a["pre_r"] += pre; a["pre_n"] += int(c.get("n_pre") or 0); a["pre_max"] = max(a["pre_max"], pre)
        if fu > 0: a["fu_b"] += 1; a["fu_r"] += fu; a["fu_n"] += int(c.get("n_fu") or 0); a["fu_max"] = max(a["fu_max"], fu)
        if fc > 0: a["fc_b"] += 1; a["fc_r"] += fc
        if float(c.get("r_key") or 0) > 0: a["key_b"] += 1; a["key_r"] += float(c["r_key"])
        if float(c.get("r_bp") or 0) > 0: a["bp_b"] += 1; a["bp_r"] += float(c["r_bp"])
        if pre > 0 and fu > 0: a["both"] += 1; a["both_fu_r"] += fu
        if pre > 0 and fu == 0: a["pre_only"] += 1
out = {}
for k in ORDER + ["合计"]:
    a = agg[k]; p = a["payers"] or 1
    out[k] = dict(payers=a["payers"], fest_rev=round(a["fest"],2), all_rev=round(a["rev"],2),
      pre=dict(buyers=a["pre_b"], rate=round(a["pre_b"]/p*100,1), rev=round(a["pre_r"],2), arpu=round(a["pre_r"]/p,2),
               arppu=round(a["pre_r"]/a["pre_b"],2) if a["pre_b"] else 0, orders_per=round(a["pre_n"]/a["pre_b"],2) if a["pre_b"] else 0, max=round(a["pre_max"],2)),
      fu=dict(buyers=a["fu_b"], rate=round(a["fu_b"]/p*100,1), rev=round(a["fu_r"],2), arpu=round(a["fu_r"]/p,2),
              arppu=round(a["fu_r"]/a["fu_b"],2) if a["fu_b"] else 0, orders_per=round(a["fu_n"]/a["fu_b"],2) if a["fu_b"] else 0, max=round(a["fu_max"],2),
              chain=dict(buyers=a["fc_b"], rev=round(a["fc_r"],2)), key=dict(buyers=a["key_b"], rev=round(a["key_r"],2)), bp=dict(buyers=a["bp_b"], rev=round(a["bp_r"],2))),
      overlap=dict(both=a["both"], pre_only=a["pre_only"], both_fu_rev=round(a["both_fu_r"],2)))
json.dump(dict(meta=dict(L=m["L"], E=m["E"], hours=m["hours"], n_servers=m["n_servers"], rl_date=m["rl_date"]), by_r=out),
          open(os.path.join(D, "cmp_now.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in ORDER + ["合计"]:
    o = out[k]; print(k, o["payers"], "| 预购", o["pre"], "| 福箱", {x: o["fu"][x] for x in ("buyers","rate","rev","arpu","arppu","orders_per","max")}, "| 重叠", o["overlap"])
