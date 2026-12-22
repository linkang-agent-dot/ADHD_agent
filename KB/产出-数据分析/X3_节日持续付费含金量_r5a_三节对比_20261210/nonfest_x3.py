"""X3 节日窗口内「非节日包」的钱花在哪（12-10，capacity.py 的补充）→ nonfest_x3.json"""
import json, os
from fetch import FESTS, q, inl, HERE
out = {}
for fn, F in FESTS.items():
    st, nd = F["start"], F["days"]
    W = (f"partition_date BETWEEN date_format(TIMESTAMP '{st}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{st}' + INTERVAL '{nd+1}' DAY,'%Y-%m-%d') "
         f"AND o.created_at >= TIMESTAMP '{st}' AND o.created_at < TIMESTAMP '{st}' + INTERVAL '{nd}' DAY AND TRY_CAST(o.server_id AS INTEGER) IN ({F['sv']})")
    rows = q(f"""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type) t1, max(d.iap_type2) t3, round(sum(o.pay_price),0) rev, count(DISTINCT o.user_id) b
        FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id = d.iap_id
        WHERE o.pay_status=1 AND o.actual_charge>0 AND {W} AND o.iap_id NOT IN ({inl(F['packs'])}) GROUP BY 1 ORDER BY 5 DESC""", 20000)
    out[fn] = rows; print(fn, len(rows))
json.dump(out, open(os.path.join(HERE, "nonfest_x3.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
