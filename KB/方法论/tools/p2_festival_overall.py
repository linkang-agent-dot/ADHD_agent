# -*- coding: utf-8 -*-
r"""P2 各节日整节收入横比（近一年拉通）。

用法:
  python p2_festival_overall.py --start 2025-10-28 --end 2026-10-28 [--gap-rev 3000] [--merge-gap 2] [--min-days 5]
做法:
  ① 逐日节日收入（iap_type='混合-节日活动'，剔除常驻的挖矿小游戏）→ 日收入 >= gap-rev 的连续日=一个节日窗口，
     间隔 <= merge-gap 天的断档并回去；短于 min-days 的窗口丢掉（如世界杯竞猜那种小件）。
  ② 每个窗口：节日收入(含BP/挖矿) / 天数 / 日均 / 节日付费人数 / 人均 / 全游戏收入与付费人数 / 开局7天节日收入，
     并列出收入前 3 的礼包名，用来认节日名（dim_iap 没有节日字段）。
口径: v1041.ods_user_order × dim_iap，pay_status=1，收入=sum(pay_price)，partition_date 北京日期。
☠ 背靠背的节日（2026 春节→情人节）中间没断档，自动切会并成一段，用 --windows 手动给。
☠ query_trino.py 默认 --limit 100 会静默截断（逐日一年=365 行），本脚本已传大 limit。
☠ 全游戏收入里有非节日大单（2026-06-15 周 ~$1M），节日间横比看节日收入和付费人数。
"""
import argparse, json, subprocess, sys
from datetime import date, timedelta

QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"


def q(sql):
    out = subprocess.run([sys.executable, QT, "--sql", sql, "--limit", "100000"], capture_output=True, text=True,
                         encoding="utf-8", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}).stdout
    j = json.loads(out[out.index("{"):])
    return j.get("rows") or j.get("data") or []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--gap-rev", type=float, default=3000)
    ap.add_argument("--merge-gap", type=int, default=2)
    ap.add_argument("--min-days", type=int, default=5)
    ap.add_argument("--windows", default="", help="手动窗口覆盖自动切分，如 2026-01-13~2026-02-04,2026-02-10~2026-03-05（背靠背的节日自动切不开时用）")
    ap.add_argument("--modules", type=int, default=0, help="再出一张模块×节日收入表，取前 N 个模块")
    ap.add_argument("--labels", default="", help="窗口起始日=节日名，逗号分隔，如 2026-10-21=万圣")
    a = ap.parse_args()

    daily = q(f"""SELECT o.partition_date d, sum(o.pay_price) r FROM v1041.ods_user_order o
      JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
      WHERE o.pay_status=1 AND o.partition_date BETWEEN '{a.start}' AND '{a.end}'
        AND d.iap_type='混合-节日活动' AND d.iap_type2 NOT LIKE '%挖矿%' GROUP BY 1""")
    hot = sorted(date.fromisoformat(r["d"][:10]) for r in daily if r["r"] >= a.gap_rev)
    wins = []
    for d in hot:
        if wins and (d - wins[-1][1]).days <= a.merge_gap + 1:
            wins[-1][1] = d
        else:
            wins.append([d, d])
    wins = [w for w in wins if (w[1] - w[0]).days + 1 >= a.min_days]
    if a.windows:
        wins = [[date.fromisoformat(x.split("~")[0]), date.fromisoformat(x.split("~")[1])] for x in a.windows.split(",")]
    if not wins:
        print("no windows"); return
    vals = ",".join(f"('{s}','{e}')" for s, e in wins)
    rows = q(f"""WITH w(s,e) AS (VALUES {vals}),
      o AS (SELECT w.s, o.user_id, o.pay_price p, d.iap_type t, d.iap_id_name n,
              date_diff('day', date(w.s), date(o.partition_date)) dd
            FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
            LEFT JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
            WHERE o.pay_status=1 AND o.partition_date BETWEEN '{wins[0][0]}' AND '{wins[-1][1]}'),
      nm AS (SELECT s, n, sum(p) r, row_number() OVER (PARTITION BY s ORDER BY sum(p) DESC) k
             FROM o WHERE t='混合-节日活动' GROUP BY s, n)
      SELECT o.s, sum(p) tot, count(distinct user_id) payers,
        sum(CASE WHEN t='混合-节日活动' THEN p END) fest,
        count(distinct CASE WHEN t='混合-节日活动' THEN user_id END) fp,
        sum(CASE WHEN t='混合-节日活动' AND dd<7 THEN p END) fest7,
        (SELECT array_join(array_agg(n), ' / ') FROM nm WHERE nm.s=o.s AND k<=3) top3
      FROM o GROUP BY o.s ORDER BY o.s""")
    ends = {str(s): e for s, e in wins}
    print("窗口 | 天数 | 节日收入 | 日均 | 节日付费人数 | 人均 | 开局7天 | 全游戏收入 | 全游戏付费人数 | 节日占比 | 收入前3礼包")
    for r in rows:
        s = date.fromisoformat(r["s"][:10]); e = ends[str(s)]; n = (e - s).days + 1
        f = r["fest"] or 0
        print(f"{s}~{e} | {n} | ${f/1e4:.1f}万 | ${f/n/1e4:.2f}万 | {r['fp']} | ${f/max(r['fp'],1):.0f} | "
              f"${(r['fest7'] or 0)/1e4:.1f}万 | ${r['tot']/1e4:.1f}万 | {r['payers']} | {f/r['tot']*100:.0f}% | {r['top3']}")
    if a.modules:
        labels = dict(x.split("=", 1) for x in a.labels.split(",") if "=" in x)
        modules(wins, labels, a.modules)


def classify(name, t2):
    import p2_festival_window_arpc as w
    n = (name or "").lower()
    if "挖矿" in (t2 or "") or "挖矿" in n:
        return "节日挖矿(常驻)"
    if "bp" in n or "通行证" in n or "节日BP" in (t2 or ""):
        return "BP/通行证"
    for form, inc, exc in w.ACTIVITY + w.PACK:
        if any(k in n for k in inc) and not any(k in n for k in exc):
            return form
    return "其他"


def modules(wins, labels, top):
    vals = ",".join(f"('{s}','{e}')" for s, e in wins)
    rows = q(f"""WITH w(s,e) AS (VALUES {vals})
      SELECT w.s, d.iap_id_name n, d.iap_type2 t2, sum(o.pay_price) r FROM v1041.ods_user_order o
      JOIN w ON o.partition_date BETWEEN w.s AND w.e JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
      WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
        AND o.partition_date BETWEEN '{wins[0][0]}' AND '{wins[-1][1]}' GROUP BY 1,2,3""")
    piv = {}
    for r in rows:
        f = classify(r["n"], r["t2"]); k = r["s"][:10]
        piv.setdefault(f, {}).setdefault(k, 0); piv[f][k] += r["r"]
    keys = [str(s) for s, _ in wins]
    order = sorted(piv, key=lambda f: -sum(piv[f].values()))
    print("\n== 各模块收入（万美元）\n模块 | 合计 | " +" | ".join(labels.get(k, k) for k in keys))
    for f in order[:top]:
        print(f"{f} | {sum(piv[f].values())/1e4:.1f} | " + " | ".join(
            f"{piv[f].get(k,0)/1e4:.1f}" if piv[f].get(k) else "-" for k in keys))
    rest = {k: sum(piv[f].get(k, 0) for f in order[top:]) for k in keys}
    print(f"其余 | {sum(rest.values())/1e4:.1f} | " + " | ".join(f"{rest[k]/1e4:.1f}" for k in keys))


if __name__ == "__main__":
    main()
