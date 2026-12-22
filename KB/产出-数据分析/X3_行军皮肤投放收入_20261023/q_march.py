# -*- coding: utf-8 -*-
"""行军皮肤（Item 使用效果类型=9 船只皮肤）历届投放渠道与收入（全服，2025-06-01 起，数仓最早）。
道具清单 = Item__Item_dev_festival.tsv（origin/dev_festival）UseEffect=9 → march_skin_items.json。
① 获得：ods_user_asset change_type='1'，按 道具 × reason_id × 月 → acq.json
② 直购：reason_id='buy_gift' 发出这些道具的礼包 → 该礼包订单收入（sum(pay_price)，pay_status=1 剔实付0）→ packs.json"""
import sys, json, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
D = os.path.dirname(os.path.abspath(__file__))
items = json.load(open(os.path.join(D, "march_skin_items.json"), encoding="utf-8"))
ids = ",".join(f"'Item_{i['item']}'" for i in items)
acq = json.load(open(os.path.join(D, "acq.json"), encoding="utf-8")) if os.path.exists(os.path.join(D, "acq.json")) else execute_sql(f"""SELECT asset_id, reason_id, substr(partition_date,1,7) mon, count(DISTINCT user_id) u, count(*) n,
   count(DISTINCT reason_sub_id) nsub, max(reason_sub_id) sub_eg, CAST(min(created_at) AS varchar) f, CAST(max(created_at) AS varchar) l
 FROM v1090.ods_user_asset WHERE change_type='1' AND partition_date >= '2025-06-01' AND asset_id IN ({ids})
 GROUP BY 1,2,3 ORDER BY 1,3""", "TRINO_HF")
print("acq rows", len(acq))
json.dump(acq, open(os.path.join(D, "acq.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
gifts = execute_sql(f"""SELECT asset_id, reason_sub_id pack, count(DISTINCT user_id) u FROM v1090.ods_user_asset
 WHERE change_type='1' AND partition_date >= '2025-06-01' AND asset_id IN ({ids}) AND reason_id LIKE 'buy_gift%' GROUP BY 1,2""", "TRINO_HF")
packs = sorted({g["pack"] for g in gifts if g["pack"]})
print("packs", len(packs), packs[:50])
rev = []
if packs:
    rev = execute_sql(f"""SELECT o.iap_id, max(o.pay_price) pr, count(*) n, count(DISTINCT o.user_id) u, sum(o.pay_price) rev,
       CAST(min(o.created_at) AS varchar) f, CAST(max(o.created_at) AS varchar) l, count(DISTINCT o.server_id) srv
     FROM v1090.ods_user_order o
     WHERE o.partition_date >= '2025-06-01' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ({",".join(f"'{p}'" for p in packs)})
     GROUP BY 1""", "TRINO_HF")
json.dump(dict(gifts=gifts, rev=rev), open(os.path.join(D, "packs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rev rows", len(rev))
