"""节日总累充·私密皮 进度分布（12-08 用户要求细查「$800 有没有带动多充」）→ gt.json 的 leichong。
累充口径：ActvOnline 第 49 列白名单包（leichong_whitelist.json，取自 x3-project origin/dev_festival）的 sum(pay_price)，窗口内、服段内按人加总。
黑五 100657（$800，11-13 08:00~12-07 08:00，93 服）；万圣 100661（$600，10-16 08:00~10-27 08:00）+ 100660（$600，10-27 08:00~11-07 08:00），102 服；
另算万圣全节（10-16~11-07，22 天）按人累计，作「同长窗口、假如是一个累充」的对照。⚠ 窗口边界按 08:00 取，iGame 实际时间可能差几小时。"""
import sys, json, os, time
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as mb, x3_halloween_daily as mh
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); gtp = os.path.join(OUT, "gt.json"); gt = json.load(open(gtp, encoding="utf-8"))
WL = json.load(open(os.path.join(OUT, "leichong_whitelist.json")))
def q(sql, n=1000):
    for i in range(4):
        try: return mb.query(sql, n)
        except Exception as ex:
            if i == 3: raise
            print("retry", ex); time.sleep(10)
EDGES = [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200, 1500, 2000, 3000, 5000]
def case():
    s = "CASE " + " ".join(f"WHEN t < {b} THEN {a}" for a, b in zip(EDGES, EDGES[1:])) + f" ELSE {EDGES[-1]} END"
    return s
def dist(key, pids, sf, f, l, pd0, pd1):
    inl = ",".join(f"'{p}'" for p in pids)
    base = (f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '{pd0}' AND '{pd1}' "
            f"AND o.created_at >= TIMESTAMP '{f}' AND o.created_at < TIMESTAMP '{l}' {sf}")
    rows = q(f"WITH u AS (SELECT o.user_id, sum(CASE WHEN o.iap_id IN ({inl}) THEN o.pay_price ELSE 0 END) t, sum(o.pay_price) allp {base} GROUP BY 1) "
             f"SELECT {case()} b, count(*) n, round(sum(t),0) t, round(sum(allp),0) allp FROM u GROUP BY 1 ORDER BY 1", 100)
    print(key, rows); return {"win": [f, l], "bins": rows}
res = {}
SB, SH = mb.SERVER_FILTER, mh.SERVER_FILTER
res["黑五_100657"] = dist("bf", WL["100657"], SB, "2026-11-13 08:00:00", "2026-12-07 08:00:00", "2026-11-12", "2026-12-08")
res["万圣_100661"] = dist("hw1", WL["100661"], SH, "2026-10-16 08:00:00", "2026-10-27 08:00:00", "2026-10-15", "2026-10-28")
res["万圣_100660"] = dist("hw2", WL["100660"], SH, "2026-10-27 08:00:00", "2026-11-07 08:00:00", "2026-10-26", "2026-11-08")
res["万圣_全节"] = dist("hwall", WL["100660"], SH, "2026-10-16 08:00:00", "2026-11-07 08:00:00", "2026-10-15", "2026-11-08")
gt["leichong"] = {"edges": EDGES, "dist": res, "got_skin": {"黑五_100657": 90, "万圣_100661": 38, "万圣_100660": 31}}
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
