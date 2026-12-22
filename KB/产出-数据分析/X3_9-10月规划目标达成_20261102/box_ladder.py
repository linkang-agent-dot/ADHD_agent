# -*- coding: utf-8 -*-
"""B 中段深度补充：文档2 的 −85%（世界杯 20→3）是「开箱线」花费口径，这里按同口径算周年开箱线 / 万圣福箱线 ≥$300、≥$500 人数。
服段/收入同 rlevel.py。产出 box_ladder.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
import x3_halloween_daily as h
d = load()
an_box = [p for p, m in d["an_mod"].items() if LINE.get(m) == "开箱线"]
hw_box = [p for p, m in d["hw_mod"].items() if m in ("万圣福箱·连锁", "福箱通行证", "万圣福箱·钥匙锚点")]
out = {}
for k, ids, sf, t0, t1, pd in (("周年开箱线", an_box, h._ANNIV_SERVERS, AN0, AN1, ("2026-09-03", "2026-10-06")),
                                ("万圣福箱线", hw_box, h._HW_SERVERS_102, "2026-10-16 15:46:00", HW1, ("2026-10-16", "2026-11-02"))):
    out[k] = q(f"""SELECT count(*) buyers, sum(CASE WHEN s>=200 THEN 1 ELSE 0 END) n200, sum(CASE WHEN s>=300 THEN 1 ELSE 0 END) n300,
      sum(CASE WHEN s>=500 THEN 1 ELSE 0 END) n500 FROM (SELECT o.user_id, sum(o.pay_price) s FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{pd[0]}' AND '{pd[1]}' AND TRY_CAST(o.server_id AS INTEGER) IN ({sf})
      AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' AND o.iap_id IN ({inl(ids)}) GROUP BY 1) t""")[0]
    out[k]["ids"] = ids
    print(k, {x: y for x, y in out[k].items() if x != "ids"})
json.dump(out, open(os.path.join(HERE, "box_ladder.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
