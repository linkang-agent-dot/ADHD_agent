# -*- coding: utf-8 -*-
r"""X3 一次性外显的价位 → 买家数（按 R 级），评估「行军皮肤 $100」定价效果（2026-11-02）。
用法: python -X utf8 cosmetic_price_curve.py [起始日=2026-10-16] [结束日=2026-11-01]
口径: 万圣部署服（x3_halloween_daily.SERVER_FILTER）；R 快照=起始日前一天；SKU 按 dim_iap.iap_id_name 关键词；
      分母=窗口内有付费的该 R 级玩家（渗透=买家/分母）。
"""
import sys, importlib
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
m = importlib.import_module("x3_halloween_daily")
S = sys.argv[1] if len(sys.argv) > 1 else "2026-10-16"
E = sys.argv[2] if len(sys.argv) > 2 else "2026-11-01"
snap = (datetime.strptime(S, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
SKU = [("海妖·塞德娜", "%塞德娜%"), ("英雄皮·哈妮典藏", "%魔女·哈妮%"), ("英雄皮·露娜典藏", "%花祭·露娜%"),
       ("预购·万圣主城皮", "%万圣主城皮肤%"), ("万圣之约·南瓜糖果屋", "%南瓜糖果屋%"), ("至尊通行证", "至尊通行证"),
       ("星光集结·至尊包厢票", "%至尊包厢票%")]
case = "CASE " + " ".join(f"WHEN d.iap_id_name LIKE '{p}' THEN '{n}'" for n, p in SKU) + " END"
where = f"o.pay_status=1 AND {m.utc_range_where(S, E)} {m.SERVER_FILTER}"
base = f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}'),
od AS (SELECT o.user_id u, COALESCE(rl.rlevel,'none') r, {case} k, d.iap_price p, {m.REV_EXPR} v
  FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id LEFT JOIN rl ON rl.user_id=o.user_id WHERE {where})"""
den = {x["r"]: int(x["n"]) for x in m.query(base + " SELECT r, count(distinct u) n FROM od GROUP BY 1", limit=10)}
rows = m.query(base + " SELECT k, r, max(p) p, count(distinct u) b, sum(v) v, count(*) c FROM od WHERE k IS NOT NULL GROUP BY 1,2", limit=200)
L = [("chaoR", "超R"), ("daR", "大R"), ("zhongR", "中R"), ("xiaoR", "小R")]
print(f"窗口 {S}~{E} · 分母(有付费)：" + " / ".join(f"{lab} {den.get(k, 0)}" for k, lab in L))
print("SKU | 单价 | 买家合计 | " + " | ".join(f"{lab} 买家(渗透)" for _, lab in L) + " | 收入 | 人均单数")
for n, _ in SKU:
    rs = [x for x in rows if x["k"] == n]
    if not rs:
        continue
    b = sum(int(x["b"]) for x in rs); v = sum(float(x["v"]) for x in rs); c = sum(int(x["c"]) for x in rs)
    p = max(float(x["p"] or 0) for x in rs)
    cells = []
    for k, lab in L:
        x = next((y for y in rs if y["r"] == k), None)
        bb = int(x["b"]) if x else 0
        cells.append(f"{bb}({bb / den[k] * 100:.1f}%)" if den.get(k) else "-")
    print(f"{n} | ${p:.2f} | {b} | " + " | ".join(cells) + f" | ${v:,.0f} | {c / b:.1f}")
