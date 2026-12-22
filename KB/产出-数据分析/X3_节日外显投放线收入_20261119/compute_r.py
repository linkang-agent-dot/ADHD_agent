# -*- coding: utf-8 -*-
"""投放线 × R级（超R/大R/中R/小R/非R）→ gt_r.json。窗口、服段、付费件、归线全部沿用 compute.py / gt.json，只多一个 R 级维度。
R 级口径＝节日日报同一套：官方快照 v1090.dl_user_rlevel_all_info 取「节日开始前一天」(<= 该日最近一份)，快照漏掉的按截至该日累充兜底
（x3_blackfriday_daily.RCLASS / rl_join / ltv_join）。☠ 官方档位区间有重叠（中R 里也有累充上万的），只比同档跨节日，不读成「付得起/付不起」。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute_r.py <本目录>
"""
import sys, json, os, importlib
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]
KB = r"C:/ADHD_agent/KB/产出-数据分析/"
from _placement_line import LINE
import x3_blackfriday_daily as B   # RCLASS / rl_join / ltv_join 三期共用同一套 SQL
g = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
FEST = {  # 与 compute.py 一致；asof＝节日开始前一天
    "周年": dict(mod="x3_anniversary_daily", gt="X3_周年庆_整体回归_20261008", p0="2026-09-03", p1="2026-10-06", asof="2026-09-03"),
    "万圣": dict(mod="x3_halloween_daily", gt="X3_万圣_整体回归_20261109", p0="2026-10-15", p1="2026-11-08", asof="2026-10-15"),
    "黑五": dict(mod="x3_blackfriday_daily", gt=None, p0="2026-11-12", p1="2026-11-20", asof="2026-11-12"),
}
RB = B.RLEVEL_ORDER
out = {"rlevel_order": RB, "rclass_sql": B.RCLASS, "fest": {}}
for name, f in FEST.items():
    m = importlib.import_module(f["mod"])
    mod = json.load(open(KB + f["gt"] + "/gt.json", encoding="utf-8"))["pack_module"] if f["gt"] else m.load_festival_packs()[1]
    case = "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{LINE.get(v, '未归线:' + v)}'" for k, v in mod.items()) + " END"
    J = f"LEFT JOIN {B.rl_join(f['asof'])} rl ON o.user_id = rl.user_id LEFT JOIN {B.ltv_join(f['asof'])} lt ON o.user_id = lt.user_id"
    res = {"asof": f["asof"]}
    for tag in ("d6", "full"):
        H0, H1 = g["fest"][name][tag]["window"]
        base = (f"FROM v1090.ods_user_order o {J} WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '{f['p0']}' AND '{f['p1']}' "
                f"AND o.created_at >= TIMESTAMP '{H0}' AND o.created_at < TIMESTAMP '{H1}' {m.SERVER_FILTER}")
        inner = f"SELECT {B.RCLASS} rb, {case} ln, o.user_id uid, o.pay_price r, o.created_at ts {base}"
        # 分 R 档：该线买家/收入；(rb) 汇总行＝该档窗口总付费人数（分母）
        # GROUPING SETS 里 (rb) 汇总行与 ln IS NULL(非节日单) 行都是 ln=None → 用 grouping() 区分
        rows = m.query(f"SELECT rb, ln, grouping(ln) gl, count(distinct uid) u, round(sum(r),0) rev FROM ({inner}) t "
                       f"GROUP BY GROUPING SETS ((rb, ln), (rb))", 500)
        assert len(rows) < 500
        tiers = {rb: {"payers": 0, "rev_all": 0, "lines": {}} for rb in RB}
        for r in rows:
            rb = r["rb"]; assert rb in tiers, rb
            if int(r["gl"]) == 1:
                tiers[rb]["payers"] = int(r["u"]); tiers[rb]["rev_all"] = float(r["rev"] or 0)
            elif r["ln"] is not None:
                tiers[rb]["lines"][r["ln"]] = {"u": int(r["u"]), "rev": float(r["rev"] or 0)}
        tot = g["fest"][name][tag]["total"]["payers"]
        s = sum(t["payers"] for t in tiers.values())
        assert s == tot, (name, tag, "5档合计≠总付费人数", s, tot)
        for ln_row in g["fest"][name][tag]["lines"]:   # 每线 5 档收入合计 = gt.json 该线收入
            ln = ln_row["ln"]; sr = sum(t["lines"].get(ln, {}).get("rev", 0) for t in tiers.values())
            assert abs(sr - ln_row["rev"]) <= 5, (name, tag, ln, sr, ln_row["rev"])
        if tag == "full":   # 自窗口分母：每条线自己的首单~末单内，各档总付费人数
            lines = [l for l in g["fest"][name]["full"]["lines"] if "own_t0" in l]
            cols = ", ".join(f"count(distinct CASE WHEN ts >= TIMESTAMP '{l['own_t0']}:00' AND ts <= TIMESTAMP '{l['own_t1']}:59.999' THEN uid END) c{i}"
                             for i, l in enumerate(lines))
            for r in m.query(f"SELECT rb, {cols} FROM ({inner}) t GROUP BY rb", 20):
                for i, l in enumerate(lines):
                    tiers[r["rb"]]["lines"].setdefault(l["ln"], {"u": 0, "rev": 0})["own_payers"] = int(r[f"c{i}"])
            for l in lines:   # 自窗口 5 档人数合计 vs gt.json own_payers（这里窗口按分钟取整，允许 ±1%）
                s = sum(t["lines"].get(l["ln"], {}).get("own_payers", 0) for t in tiers.values())
                assert abs(s - l["own_payers"]) <= max(3, 0.01 * l["own_payers"]), (name, l["ln"], s, l["own_payers"])
        res[tag] = tiers
        print(name, tag, {rb: (t["payers"], len(t["lines"])) for rb, t in tiers.items()})
    out["fest"][name] = res
json.dump(out, open(os.path.join(OUT, "gt_r.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("ok")
