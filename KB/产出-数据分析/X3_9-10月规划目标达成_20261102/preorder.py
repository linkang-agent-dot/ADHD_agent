# -*- coding: utf-8 -*-
"""10 月 A：预购连锁 19400（唯一付费档 $99.99 限购 1）到数据截止的付费率 / ARPPU。窗口 = 10-19 21:15:21（放行）~ 截止；服段 = 万圣 W1 102 服；
分母 = 同窗同服段全游戏付费人数。收入 pay_price、actual_charge>0。产出 preorder.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
import x3_halloween_daily as h
r = q(f"""SELECT count(distinct o.user_id) payers, count(distinct CASE WHEN o.iap_id='19400' THEN o.user_id END) buyers,
  round(sum(CASE WHEN o.iap_id='19400' THEN o.pay_price ELSE 0 END),2) rev, max(o.created_at) last_t
  FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-19' AND '2026-11-02'
  AND TRY_CAST(o.server_id AS INTEGER) IN ({h._HW_SERVERS_102}) AND o.created_at >= TIMESTAMP '2026-10-19 21:15:21'""")[0]
r["payrate"] = round(r["buyers"] / r["payers"] * 100, 2); r["arppu"] = round(float(r["rev"]) / r["buyers"], 2) if r["buyers"] else 0
print(r); json.dump(r, open(os.path.join(HERE, "preorder.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
