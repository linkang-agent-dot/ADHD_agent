# -*- coding: utf-8 -*-
r"""X3 连锁/阶梯礼包逐档转化（按 R 级），用于设计阶梯投放（2026-11-02）。
用法: python -X utf8 chain_steps.py <起始日> <结束日> <礼包名1> <礼包名2> ...（按档位顺序）
例: python -X utf8 chain_steps.py 2026-10-16 2026-11-01 万圣礼包1 万圣礼包2 万圣礼包3 万圣礼包4 万圣礼包5
口径: 万圣部署服 SERVER_FILTER（换节日改 import 模块）；R 快照=起始日前一天；按 dim_iap.iap_id_name 精确匹配。
"""
import sys, importlib
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
m = importlib.import_module("x3_halloween_daily")
S, E, names = sys.argv[1], sys.argv[2], sys.argv[3:]
snap = (datetime.strptime(S, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
where = f"o.pay_status=1 AND {m.utc_range_where(S, E)} {m.SERVER_FILTER}"
inl = ",".join("'" + n.replace("'", "''") + "'" for n in names)
rows = m.query(f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}')
SELECT d.iap_id_name nm, max(d.iap_price) p, COALESCE(rl.rlevel,'none') r, count(distinct o.user_id) b, count(*) c
FROM v1090.ods_user_order o JOIN v1090.dim_iap d ON d.iap_id=o.iap_id LEFT JOIN rl ON rl.user_id=o.user_id
WHERE {where} AND d.iap_id_name IN ({inl}) GROUP BY 1,3""", limit=200)
L = ["chaoR", "daR", "zhongR", "xiaoR"]
print("档 | 价 | 买家（上一档→本档） | 超R | 大R | 中R | 小R | 人均单数")
prev = None
for k in names:
    rs = [x for x in rows if x["nm"] == k]
    if not rs:
        print(f"{k} | - | 0"); continue
    b = sum(int(x["b"]) for x in rs); c = sum(int(x["c"]) for x in rs); by = {x["r"]: int(x["b"]) for x in rs}
    print(f"{k} | ${float(rs[0]['p']):.2f} | {b}" + (f"（{b / prev * 100:.0f}%）" if prev else "") + " | "
          + " | ".join(str(by.get(r, 0)) for r in L) + f" | {c / b:.1f}")
    prev = b
