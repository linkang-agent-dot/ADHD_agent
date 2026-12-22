# -*- coding: utf-8 -*-
r"""X3 节日 ARPU 拆解（与 P2 p2_form_profile_overlap.py arpu 同口径，可直接横比）。

用法:
  python -X utf8 x3_festival_arpu_decomp.py [deepsea circus anniversary halloween] [--end-date YYYY-MM-DD] [--rev] [--fine] [--mix]   # --mix：每个花费段内钱花在哪些模块； --fine：$500 内拆 7 档； --rev：模块表输出收入金额而非 $/付费人
口径（全部复用 skills\x3-festival-monitor\x3_<节日>_daily.py，不另起一套）:
  节日礼包 = 该节日累充 RechargePointPackWhitelist（load_festival_packs）；模块 = 日报 PACK_OVERRIDE/PACKTYPE_MODULE；
  服段 = 日报 SERVER_FILTER（iGame 部署单）；窗口 = FESTIVAL_D0 ~ FESTIVAL_END_TS（UTC 日）；收入 = 日报 REV_EXPR（usd 单 actual_charge=pay_price）。
输出:
  ① 节日付费人数 / 窗口总付费人数 / 节日收入 / ARPU(÷节日付费人数，对标 P2) / ARPU(÷总付费人数，X3 日报口径)
  ② 玩家节日花费分层 <$20/$20-99/$100-499/$500-1999/$2000+：人数占比 / 收入占比 / 层内人均
  ③ 各模块对 ARPU 的贡献 = 模块收入 ÷ 节日付费人数
☠ 节日长度不同（深海/马戏 14 天、周年 31 天、万圣进行中），层内人均可比，ARPU 绝对值要看天数。
"""
import importlib, os, sys, collections
from datetime import datetime, timezone, timedelta

MON = r"C:\ADHD_agent\skills\x3-festival-monitor"
sys.path.insert(0, MON)
FEST = {"deepsea": "x3_deepsea_daily", "circus": "x3_circus_daily",
        "anniversary": "x3_anniversary_daily", "halloween": "x3_halloween_daily"}
TIERS = [("<$20", 0, 20), ("$20-99", 20, 100), ("$100-499", 100, 500), ("$500-1999", 500, 2000), ("$2000+", 2000, 1e12)]
# --fine：把 $500 以内拆细（2026-11-02 圣诞分层目标用）
FINE_TIERS = [("<$5", 0, 5), ("$5-19", 5, 20), ("$20-49", 20, 50), ("$50-99", 50, 100), ("$100-199", 100, 200),
              ("$200-299", 200, 300), ("$300-499", 300, 500), ("$500+", 500, 1e12)]
if "--fine" in sys.argv:
    TIERS = FINE_TIERS


def run(key, end_cap):
    m = importlib.import_module(FEST[key])
    pack_ids, pack_module = m.load_festival_packs()
    end = (datetime.strptime(m.FESTIVAL_END_TS[:10], "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    end = min(end, end_cap)
    days = (datetime.strptime(end, "%Y-%m-%d") - datetime.strptime(m.FESTIVAL_D0, "%Y-%m-%d")).days + 1
    fest = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + m.FEST_TIME_GUARD + ")"
    where = f"o.pay_status=1 AND {m.utc_range_where(m.FESTIVAL_D0, end)} {m.SERVER_FILTER}"
    case = m.build_module_case(pack_module)
    tot = m.query(f"""SELECT count(distinct o.user_id) payers,
        count(distinct CASE WHEN {fest} THEN o.user_id END) fp,
        sum(CASE WHEN {fest} THEN {m.REV_EXPR} END) rev FROM v1090.ods_user_order o WHERE {where}""", limit=10)[0]
    tier_case = " ".join(f"WHEN s < {hi} THEN '{n}'" for n, lo, hi in TIERS)
    tiers = m.query(f"""WITH pu AS (SELECT o.user_id u, sum({m.REV_EXPR}) s FROM v1090.ods_user_order o
        WHERE {where} AND {fest} GROUP BY 1)
        SELECT CASE {tier_case} END t, count(*) n, sum(s) r FROM pu GROUP BY 1""", limit=20)
    mods = m.query(f"""SELECT {case} module, sum({m.REV_EXPR}) r, count(distinct o.user_id) b
        FROM v1090.ods_user_order o WHERE {where} AND {fest} GROUP BY 1""", limit=200)
    return {"name": m.FESTIVAL_NAME, "d0": m.FESTIVAL_D0, "end": end, "days": days,
            "payers": int(tot["payers"]), "fp": int(tot["fp"]), "rev": float(tot["rev"] or 0),
            "tiers": {r["t"]: (int(r["n"]), float(r["r"])) for r in tiers},
            "mods": {r["module"]: (float(r["r"]), int(r["b"])) for r in mods}}


MIX_TIERS = [("<$50", 0, 50), ("$50-99", 50, 100), ("$100-199", 100, 200), ("$200-299", 200, 300),
             ("$300-499", 300, 500), ("$500+", 500, 1e12)]


def run_mix(key, end_cap):
    """--mix（2026-11-02）：每个花费段内钱花在哪些模块（与 P2 p2_form_profile_overlap.py mix 同档位）。"""
    m = importlib.import_module(FEST[key])
    pack_ids, pack_module = m.load_festival_packs()
    end = (datetime.strptime(m.FESTIVAL_END_TS[:10], "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    end = min(end, end_cap)
    fest = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + m.FEST_TIME_GUARD + ")"
    where = f"o.pay_status=1 AND {m.utc_range_where(m.FESTIVAL_D0, end)} {m.SERVER_FILTER}"
    case = m.build_module_case(pack_module)
    tcase = " ".join(f"WHEN s < {hi} THEN '{n}'" for n, lo, hi in MIX_TIERS)
    pu = f"""pu AS (SELECT o.user_id u, sum({m.REV_EXPR}) s FROM v1090.ods_user_order o WHERE {where} AND {fest} GROUP BY 1),
        pt AS (SELECT u, CASE {tcase} END t FROM pu)"""
    rows = m.query(f"""WITH {pu} SELECT pt.t, {case} module, sum({m.REV_EXPR}) r, count(distinct o.user_id) b
        FROM v1090.ods_user_order o JOIN pt ON pt.u=o.user_id WHERE {where} AND {fest} GROUP BY 1,2""", limit=2000)
    ppl = m.query(f"""WITH {pu} SELECT CASE {tcase} END t, count(*) n, sum(s) r FROM pu GROUP BY 1""", limit=20)
    print(f"\n# {m.FESTIVAL_NAME} {m.FESTIVAL_D0}~{end}")
    for n, _, _ in MIX_TIERS:
        pr = next((x for x in ppl if x["t"] == n), None)
        if not pr:
            continue
        pn, prv = int(pr["n"]), float(pr["r"])
        rs = sorted([x for x in rows if x["t"] == n], key=lambda x: -float(x["r"]))
        print(f"\n## {n}  人数 {pn} | 层内人均 ${prv/pn:.0f}\n模块 | 占该段收入 | 该段渗透 | 买家人均")
        for x in rs[:12]:
            r, b = float(x["r"]), int(x["b"])
            print(f"{x['module']} | {r/prv*100:.0f}% | {b/pn*100:.0f}% | ${r/b:.0f}")


def main():
    keys = [a for a in sys.argv[1:] if a in FEST] or list(FEST)
    cap = sys.argv[sys.argv.index("--end-date") + 1] if "--end-date" in sys.argv else \
        (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    if "--mix" in sys.argv:
        for k in keys:
            run_mix(k, cap)
        return
    res = [run(k, cap) for k in keys]
    print("节日 | 窗口 | 天数 | 节日收入 | 节日付费人数 | 窗口总付费人数 | ARPU÷节日付费 | ARPU÷总付费 | "
          + " | ".join(n for n, _, _ in TIERS) + "  (人数占比/收入占比/层内人均)")
    for r in res:
        cells = []
        for n, _, _ in TIERS:
            c, v = r["tiers"].get(n, (0, 0))
            cells.append(f"{c/r['fp']*100:.0f}%/{v/r['rev']*100:.0f}%/${v/c:.0f}" if c else "-")
        print(f"{r['name']} | {r['d0']}~{r['end']} | {r['days']} | ${r['rev']/1e4:.1f}万 | {r['fp']} | {r['payers']} | "
              f"${r['rev']/r['fp']:.0f} | ${r['rev']/r['payers']:.0f} | " + " | ".join(cells))
    allm = collections.Counter()
    for r in res:
        for k, (v, b) in r["mods"].items():
            allm[k] += v
    print("\n模块对 ARPU 的贡献（$/节日付费人；括号=买家数）\n模块 | " + " | ".join(r["name"] for r in res))
    for k, _ in allm.most_common():
        if "--rev" in sys.argv:
            print(k + " | " + " | ".join(
                f"${r['mods'][k][0]:,.0f} ({r['mods'][k][1]})" if k in r["mods"] else "-" for r in res))
        else:
            print(k + " | " + " | ".join(
                f"{r['mods'][k][0]/r['fp']:.1f} ({r['mods'][k][1]})" if k in r["mods"] else "-" for r in res))


if __name__ == "__main__":
    main()
