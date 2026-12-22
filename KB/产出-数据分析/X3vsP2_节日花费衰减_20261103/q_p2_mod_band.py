# -*- coding: utf-8 -*-
"""P2 节日前 17 天：层(节前90天付费) × 节日花费区间 × 模块 的花费，及 层×区间 人数。给按模块付费面图用。
用法：python -X utf8 q_p2_mod_band.py [音乐节|周年庆]  → p2_mod_band_<节日>.json
模块按礼包名关键词归类（MOD 从上往下先命中先得），iap_type='混合-节日活动'，pay_price，北京时间。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
from collections import Counter
OUT = os.path.dirname(os.path.abspath(__file__))
FEST = {"音乐节": "2026-09-22", "周年庆": "2026-08-12", "7月节": "2026-07-14"}
F = sys.argv[1] if len(sys.argv) > 1 else "音乐节"; d0 = FEST[F]; T0 = f"{d0} 00:00:00"
TIER = "CASE WHEN pre>=5000 THEN '超R' WHEN pre>=2000 THEN '大R' WHEN pre>=300 THEN '中R' ELSE '小R' END"
EDGES = [50, 100, 200, 300, 500, 800, 1300]
BAND = "CASE " + " ".join(f"WHEN tot<{b} THEN {i}" for i, b in enumerate(EDGES)) + f" ELSE {len(EDGES)} END"
KW = [("掉落", "掉落合成"), ("猜酒杯", "猜酒杯"), ("深海探宝", "深海探宝"), ("斗士抽奖", "斗士抽奖"), ("GACHA每日", "斗士抽奖"),
      ("挖孔", "挖孔"), ("老虎机", "老虎机"), ("贬值转盘", "贬值转盘"), ("海战棋", "海战棋"), ("大富翁", "大富翁"),
      ("宴会", "节日宴会"), ("组件GACHA", "组件GACHA"), ("RPG", "RPG宝箱"), ("限时抢购", "限时抢购"), ("挖矿", "节日挖矿"),
      ("预购", "预购连锁"), ("省省卡", "省省卡"), ("英雄连锁", "英雄连锁"), ("对对碰", "对对碰")]
MOD = ("CASE " + " ".join(f"WHEN nm LIKE '%{k}%' THEN '{v}'" for k, v in KW) +
       " WHEN m2='混合-节日活动-节日BP' OR lower(nm) LIKE '%bp%' OR nm LIKE '%通行证%' THEN '通行证/BP'"
       " WHEN m2='混合-节日活动-节日皮肤' OR nm LIKE '%行军特效%' OR nm LIKE '%头像框%' OR nm LIKE '%行军表情%' OR nm LIKE '%装饰%' OR nm LIKE '%许愿%' THEN '外显直售'"
       " ELSE '其他' END")
BASE = f"""WITH p AS (SELECT o.user_id u, sum(o.pay_price) pre FROM v1041.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{d0}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1),
o AS (SELECT o.user_id u, d.iap_type2 m2, d.iap_id_name nm, o.pay_price v FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
  WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
  AND o.partition_date BETWEEN '{d0}' AND CAST(date(TIMESTAMP '{T0}' + INTERVAL '17' DAY) AS varchar)
  AND o.created_at >= TIMESTAMP '{T0}' AND o.created_at < TIMESTAMP '{T0}' + INTERVAL '17' DAY),
t AS (SELECT u, sum(v) tot FROM o GROUP BY 1 HAVING sum(v)>0),
x2 AS (SELECT t.u, t.tot, COALESCE(p.pre,0) pre FROM t LEFT JOIN p ON p.u=t.u),
x3 AS (SELECT u, tot, {TIER} tier, {BAND} b FROM x2)"""
rows = execute_sql(BASE + f" SELECT x3.tier, x3.b, {MOD} mod, round(sum(o.v),0) s, count(distinct o.u) n FROM o JOIN x3 ON x3.u=o.u GROUP BY 1,2,3", "TRINO_AWS") or []
cnt = execute_sql(BASE + " SELECT tier, b, count(*) n, round(sum(tot),0) s FROM x3 GROUP BY 1,2", "TRINO_AWS") or []
oth = execute_sql(BASE + f" SELECT nm, round(sum(v),0) s FROM o WHERE ({MOD})='其他' GROUP BY 1 ORDER BY 2 DESC LIMIT 15", "TRINO_AWS") or []
json.dump({"fest": F, "d0": d0, "rows": rows, "cnt": cnt, "other_top": oth}, open(os.path.join(OUT, f"p2_mod_band_{F}.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
c = Counter()
for r in rows: c[r["mod"]] += float(r["s"])
print(F, len(rows), sum(int(r["n"]) for r in cnt)); print(c.most_common()); print("其他 top:", [(r["nm"], r["s"]) for r in oth[:8]])
