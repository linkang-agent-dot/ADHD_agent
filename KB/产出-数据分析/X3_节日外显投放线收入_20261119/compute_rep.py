# -*- coding: utf-8 -*-
"""节日日复购率（11-19 用户要，分 R 级 + 合计）→ gt_rep.json。
日复购率 = 第 N 天买过节日付费件的人里，第 N+1 天又买节日付费件的比例；N=1..5（前 6 天，按开场后第 k 个 24h 对齐，三期同口径）。
  汇总 = Σ(第 N 天买且第 N+1 天也买的人) ÷ Σ(第 N 天买的人)。另给：前 6 天节日买家的购买天数分布（1 天 / 2 天 / ≥3 天）、人均购买天数。
节日付费件 / 服段 / 窗口 = 同 compute.py（gt.json 的 d6 窗口）；R 级 = 同 compute_r.py（节日开始前一天官方快照 + 累充兜底）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute_rep.py <本目录>
"""
import sys, json, os, importlib
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]; KB = r"C:/ADHD_agent/KB/产出-数据分析/"
import x3_blackfriday_daily as B
g = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
FEST = {"周年": dict(mod="x3_anniversary_daily", gt="X3_周年庆_整体回归_20261008", p0="2026-09-03", p1="2026-10-06", asof="2026-09-03"),
        "万圣": dict(mod="x3_halloween_daily", gt="X3_万圣_整体回归_20261109", p0="2026-10-15", p1="2026-11-08", asof="2026-10-15"),
        "黑五": dict(mod="x3_blackfriday_daily", gt=None, p0="2026-11-12", p1="2026-11-20", asof="2026-11-12")}
RB = B.RLEVEL_ORDER
out = {"rlevel_order": RB, "fest": {}}
for name, f in FEST.items():
    m = importlib.import_module(f["mod"])
    mod = json.load(open(KB + f["gt"] + "/gt.json", encoding="utf-8"))["pack_module"] if f["gt"] else m.load_festival_packs()[1]
    ids = ",".join(f"'{k}'" for k in mod)
    H0, H1 = g["fest"][name]["d6"]["window"]
    J = f"LEFT JOIN {B.rl_join(f['asof'])} rl ON o.user_id = rl.user_id LEFT JOIN {B.ltv_join(f['asof'])} lt ON o.user_id = lt.user_id"
    sql = f"""WITH b AS (
      SELECT DISTINCT o.user_id, {B.RCLASS} rb, CAST(floor(date_diff('second', TIMESTAMP '{H0}', o.created_at) / 86400.0) AS integer) + 1 dn
      FROM v1090.ods_user_order o {J}
      WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '{f['p0']}' AND '{f['p1']}'
        AND o.created_at >= TIMESTAMP '{H0}' AND o.created_at < TIMESTAMP '{H1}' AND o.iap_id IN ({ids}) {m.SERVER_FILTER}),
    u AS (SELECT user_id, rb, count(DISTINCT dn) days FROM b GROUP BY 1,2)
    SELECT 'pair' k, a.rb, a.dn, count(*) base, count(n.user_id) rep, 0 days
      FROM b a LEFT JOIN b n ON n.user_id=a.user_id AND n.dn=a.dn+1 WHERE a.dn <= 5 GROUP BY 2,3
    UNION ALL SELECT 'days', rb, 0, count(*), 0, days FROM u GROUP BY 2,6"""
    rows = m.query(sql, 500)
    res = {rb: {"base": 0, "rep": 0, "by_dn": {}, "buyers": 0, "days_hist": {}} for rb in RB + ["合计"]}
    for r in rows:
        for k in (r["rb"], "合计"):
            x = res[k]
            if r["k"] == "pair":
                x["base"] += int(r["base"]); x["rep"] += int(r["rep"])
                d = x["by_dn"].setdefault(str(r["dn"]), [0, 0]); d[0] += int(r["base"]); d[1] += int(r["rep"])
            else:
                x["buyers"] += int(r["base"]); x["days_hist"][str(r["days"])] = x["days_hist"].get(str(r["days"]), 0) + int(r["base"])
    # 对账：买家数 = gt.json d6 节日买家；每档人数 ≤ gt_r 该档付费人数
    assert res["合计"]["buyers"] == g["fest"][name]["d6"]["fest"]["u"], (name, res["合计"]["buyers"], g["fest"][name]["d6"]["fest"]["u"])
    out["fest"][name] = {"window": [H0, H1], "tiers": res}
    print(name, {k: (v["buyers"], v["base"], v["rep"], round(v["rep"] / v["base"], 3) if v["base"] else None) for k, v in res.items()})
json.dump(out, open(os.path.join(OUT, "gt_rep.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
