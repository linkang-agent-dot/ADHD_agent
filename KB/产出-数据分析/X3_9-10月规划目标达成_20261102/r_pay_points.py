# -*- coding: utf-8 -*-
r"""某 R 级的付费点拆解（2026-11-02）：钱花在哪些大类/细类/具体礼包，节日内按日报模块归类。
用法: python -X utf8 r_pay_points.py [rlevel=daR] [起始日=2026-10-05] [周数=4]
口径同 r_weekly_wallet.py（万圣部署服 / R 快照=起始日前一天 / 分母=窗口内有付费的该 R 级玩家）。
节日礼包按 x3_halloween_daily 的 PACK_OVERRIDE 归模块；非节日按 dim_iap.iap_type / iap_type2。
"""
import sys, importlib
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
m = importlib.import_module("x3_halloween_daily")
lvl = sys.argv[1] if len(sys.argv) > 1 else "daR"
start = sys.argv[2] if len(sys.argv) > 2 else "2026-10-05"
weeks = int(sys.argv[3]) if len(sys.argv) > 3 else 4
s0 = datetime.strptime(start, "%Y-%m-%d")
end = (s0 + timedelta(days=7 * weeks - 1)).strftime("%Y-%m-%d")
snap = (s0 - timedelta(days=1)).strftime("%Y-%m-%d")
pack_ids, pack_module = m.load_festival_packs()
fest = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + m.FEST_TIME_GUARD + ")"
case = m.build_module_case(pack_module)
where = f"o.pay_status=1 AND {m.utc_range_where(start, end)} {m.SERVER_FILTER}"
base = f"""WITH rl AS (SELECT user_id FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}' AND rlevel='{lvl}'),
od AS (SELECT o.user_id u, o.iap_id, {m.REV_EXPR} rev, CASE WHEN {fest} THEN 1 ELSE 0 END isf,
  CASE WHEN {fest} THEN '节日·' || ({case}) ELSE COALESCE(d.iap_type,'未知') END cat,
  CASE WHEN {fest} THEN '' ELSE COALESCE(d.iap_type2,'未知') END cat2, COALESCE(d.iap_id_name, o.iap_id) nm, d.iap_price price
  FROM v1090.ods_user_order o JOIN rl ON rl.user_id=o.user_id LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id WHERE {where})"""
n = int(m.query(base + " SELECT count(distinct u) n FROM od", limit=5)[0]["n"])
tot = float(m.query(base + " SELECT sum(rev) r FROM od", limit=5)[0]["r"])
print(f"{lvl} · {start}~{end} · {n} 人 · 合计 ${tot:,.0f} · 人均周付费 ${tot/n/weeks:.1f}")
print("\n## 大类（节日按模块）| 金额 | 占比 | 买过人数(渗透) | 买家人均 | 人均周付费")
for r in m.query(base + " SELECT cat, sum(rev) r, count(distinct u) b FROM od GROUP BY 1 ORDER BY 2 DESC", limit=40)[:20]:
    v, b = float(r["r"]), int(r["b"])
    print(f"{r['cat']} | ${v:,.0f} | {v/tot*100:.1f}% | {b}({b/n*100:.0f}%) | ${v/b:.0f} | ${v/n/weeks:.1f}")
print("\n## 非节日细类 前15 | 金额 | 占比 | 渗透 | 买家人均")
for r in m.query(base + " SELECT cat||'/'||cat2 k, sum(rev) r, count(distinct u) b FROM od WHERE isf=0 GROUP BY 1 ORDER BY 2 DESC", limit=60)[:15]:
    v, b = float(r["r"]), int(r["b"])
    print(f"{r['k']} | ${v:,.0f} | {v/tot*100:.1f}% | {b/n*100:.0f}% | ${v/b:.0f}")
print("\n## 具体礼包 前20 | 价格 | 金额 | 买家 | 人均单数")
for r in m.query(base + " SELECT nm, max(price) p, sum(rev) r, count(distinct u) b, count(*) c FROM od GROUP BY 1 ORDER BY 3 DESC", limit=60)[:20]:
    print(f"{r['nm']} | ${float(r['p'] or 0):.2f} | ${float(r['r']):,.0f} | {r['b']} | {int(r['c'])/int(r['b']):.1f}")
print("\n## 单价分布（单笔）| 金额占比 | 单数占比")
pr = m.query(base + """ SELECT CASE WHEN rev<5 THEN '1:<$5' WHEN rev<20 THEN '2:$5-19.99' WHEN rev<50 THEN '3:$20-49.99'
  WHEN rev<100 THEN '4:$50-99.99' ELSE '5:$100+' END b, sum(rev) r, count(*) c FROM od GROUP BY 1 ORDER BY 1""", limit=10)
C = sum(int(x["c"]) for x in pr)
for x in pr: print(f"{x['b'][2:]} | {float(x['r'])/tot*100:.0f}% | {int(x['c'])/C*100:.0f}%")

# --fest（2026-11-02）：只看节日内，按模块 + 具体礼包，看这一层在节日里追什么
if "--fest" in sys.argv:
    ft = float(m.query(base + " SELECT sum(rev) r FROM od WHERE isf=1", limit=5)[0]["r"] or 0)
    fb = int(m.query(base + " SELECT count(distinct u) n FROM od WHERE isf=1", limit=5)[0]["n"])
    print(f"\n\n######## 节日内 · {lvl} · 节日买家 {fb}/{n} 人 · 节日合计 ${ft:,.0f}")
    print("\n## 节日模块 | 金额 | 占节日 | 渗透(÷全部该层付费) | 买家人均 | 人均单数")
    for r in m.query(base + " SELECT cat, sum(rev) r, count(distinct u) b, count(*) c FROM od WHERE isf=1 GROUP BY 1 ORDER BY 2 DESC", limit=60):
        v, b = float(r["r"]), int(r["b"])
        print(f"{r['cat'][3:]} | ${v:,.0f} | {v/ft*100:.0f}% | {b/n*100:.0f}% | ${v/b:.0f} | {int(r['c'])/b:.1f}")
    print("\n## 节日具体礼包 前25 | 模块 | 价格 | 金额 | 买家 | 人均单数")
    for r in m.query(base + " SELECT nm, max(cat) cat, max(price) p, sum(rev) r, count(distinct u) b, count(*) c FROM od WHERE isf=1 GROUP BY 1 ORDER BY 4 DESC", limit=80)[:25]:
        print(f"{r['nm']} | {r['cat'][3:]} | ${float(r['p'] or 0):.2f} | ${float(r['r']):,.0f} | {r['b']} | {int(r['c'])/int(r['b']):.1f}")
