# -*- coding: utf-8 -*-
"""10 月验收③：宽入口新增买家。团购礼包未上线（万圣iGame提单排期_20261014.md：「团购礼包（没定）」），
故以「万圣白名单内单价 ≤$4.99 的节日礼包」作宽入口代理（对标 P2 黑五小额 $0.99–4.99 单品 5,822 买家）。
新增 = 宽入口买家中，周年窗（09-04 08:00~10-05 08:00）没买过任何周年节日包的人；再拆「节前 30 天全游戏 0 付费」= 纯新付费。
两个服段：成熟服 1000–1870（锁死口径）/ 万圣部署 114 服（规模参照）。产出 newbuyers_oct.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
import x3_halloween_daily as h
d = load()
SEGS = {"成熟服1000-1870": SF, "万圣114服": f"TRY_CAST(o.server_id AS INTEGER) IN ({h._HW_SERVERS_114})"}
out = {}
for name, sf in SEGS.items():
    sql = f"""
WITH hw AS (SELECT o.user_id uid, max(CASE WHEN o.pay_price <= 4.99 THEN 1 ELSE 0 END) small, min(o.pay_price) minp
   FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-10-16' AND '2026-11-02' AND {sf}
   AND o.iap_id IN ({inl(d['hw_ids'])}) AND o.created_at >= TIMESTAMP '{HW0}' AND o.created_at < TIMESTAMP '{HW1}' GROUP BY 1),
an AS (SELECT DISTINCT o.user_id uid FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-04' AND '2026-10-05'
   AND o.iap_id IN ({inl(d['an_ids'])}) AND o.created_at >= TIMESTAMP '{AN0}' AND o.created_at < TIMESTAMP '{AN1}'),
pre AS (SELECT DISTINCT o.user_id uid FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-16' AND '2026-10-15')
SELECT count(*) hw_buyers, sum(small) small_buyers,
  sum(CASE WHEN small=1 AND an.uid IS NULL THEN 1 ELSE 0 END) small_new_vs_anniv,
  sum(CASE WHEN small=1 AND pre.uid IS NULL THEN 1 ELSE 0 END) small_no_pay_30d,
  sum(CASE WHEN an.uid IS NULL THEN 1 ELSE 0 END) all_new_vs_anniv
FROM hw LEFT JOIN an ON hw.uid=an.uid LEFT JOIN pre ON hw.uid=pre.uid"""
    out[name] = q(sql)[0]
    print(name, out[name])
# 宽入口 SKU 明细（成熟服）
sku = q(f"""SELECT o.iap_id, max(o.pay_price) price, count(distinct o.user_id) u, round(sum({USD}),0) rev FROM v1090.ods_user_order o
 WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-10-16' AND '2026-11-02' AND {SF} AND o.pay_price <= 4.99
 AND o.iap_id IN ({inl(d['hw_ids'])}) AND o.created_at >= TIMESTAMP '{HW0}' AND o.created_at < TIMESTAMP '{HW1}' GROUP BY 1 ORDER BY u DESC""")
for r in sku: r["module"] = d["hw_mod"].get(r["iap_id"], "")
out["sku_small_1000_1870"] = sku
json.dump(out, open(os.path.join(HERE, "newbuyers_oct.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in sku[:15]: print(r)
