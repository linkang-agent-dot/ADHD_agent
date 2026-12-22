# -*- coding: utf-8 -*-
r"""各 R 级周付费（钱包） vs 周节日付费（2026-11-02）。
用法: python -X utf8 r_weekly_wallet.py [起始日 YYYY-MM-DD，默认 2026-10-05] [周数，默认 4]
口径: 服段/收入式/万圣节日礼包=复用 skills\x3-festival-monitor\x3_halloween_daily.py（SERVER_FILTER / REV_EXPR / load_festival_packs）；
      周=从起始日起每 7 个 UTC 自然日；R 级=起始日前一天 dl_user_rlevel_all_info 快照（chaoR/daR/zhongR/xiaoR，无快照=未分级）；
      分母=该 R 级在整个窗口内有付费的玩家（固定人群，周付费=该人群当周总付费÷人数，含当周没付费的人）。
☠ 万圣 10-16 15:46 才开，第 1 周（10-05~11）基本是节日前；周年 10-05 08:00 结束，第 1 周首日的周年尾款算节日外。
"""
import sys, importlib
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
m = importlib.import_module("x3_halloween_daily")
start = sys.argv[1] if len(sys.argv) > 1 else "2026-10-05"
weeks = int(sys.argv[2]) if len(sys.argv) > 2 else 4
s0 = datetime.strptime(start, "%Y-%m-%d")
end = (s0 + timedelta(days=7 * weeks - 1)).strftime("%Y-%m-%d")
snap = (s0 - timedelta(days=1)).strftime("%Y-%m-%d")
pack_ids, _ = m.load_festival_packs()
fest = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + m.FEST_TIME_GUARD + ")"
where = f"o.pay_status=1 AND {m.utc_range_where(start, end)} {m.SERVER_FILTER}"
day = "date(o.created_at)"  # UTC 日
sql = f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}'),
od AS (SELECT o.user_id u, CAST(date_diff('day', DATE '{start}', {day}) / 7 AS integer) w,
       {m.REV_EXPR} rev, CASE WHEN {fest} THEN {m.REV_EXPR} ELSE 0 END frev
       FROM v1090.ods_user_order o WHERE {where})
SELECT COALESCE(rl.rlevel,'none') r, od.w, count(distinct od.u) payers, sum(od.rev) rev, sum(od.frev) frev,
       count(distinct CASE WHEN od.frev>0 THEN od.u END) fbuyers
FROM od LEFT JOIN rl ON rl.user_id=od.u GROUP BY 1,2"""
rows = m.query(sql, limit=200)
pop = m.query(f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}')
SELECT COALESCE(rl.rlevel,'none') r, count(distinct o.user_id) n FROM v1090.ods_user_order o LEFT JOIN rl ON rl.user_id=o.user_id
WHERE {where} GROUP BY 1""", limit=20)
N = {r["r"]: int(r["n"]) for r in pop}
LAB = [("chaoR", "超R"), ("daR", "大R"), ("zhongR", "中R"), ("xiaoR", "小R"), ("none", "未分级")]
print(f"窗口 {start}~{end}（{weeks} 周，UTC）· R 快照 {snap} · 万圣节日礼包 {len(pack_ids)} 个")
print("R级 | 人数 | " + " | ".join(f"W{w+1} 周付费 / 节日 / 节日占比" for w in range(weeks)) + " | 4周平均周付费 | 节日周平均节日付费 | 节日周节日占比")
for k, lab in LAB:
    n = N.get(k, 0)
    if not n: continue
    cells, tot, ftot, fw_rev, fw_f = [], 0, 0, 0, 0
    for w in range(weeks):
        x = next((r for r in rows if r["r"] == k and int(r["w"]) == w), None)
        rv, fv = (float(x["rev"]), float(x["frev"] or 0)) if x else (0, 0)
        tot += rv; ftot += fv
        if w >= 1: fw_rev += rv; fw_f += fv
        cells.append(f"${rv/n:.1f} / ${fv/n:.1f} / {fv/rv*100 if rv else 0:.0f}%")
    fwn = weeks - 1
    print(f"{lab} | {n} | " + " | ".join(cells) + f" | ${tot/n/weeks:.1f} | ${fw_f/n/fwn:.1f} | {fw_f/fw_rev*100 if fw_rev else 0:.0f}%")
