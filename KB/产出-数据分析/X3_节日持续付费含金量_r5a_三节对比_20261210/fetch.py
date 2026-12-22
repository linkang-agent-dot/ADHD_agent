"""r5a 节日持续付费含金量 · 取数（周年 / 万圣 / 黑五）。口径见同目录 README.md。
跑法：python -X utf8 fetch.py   → raw.json（玩家×日 明细：全游戏付费 / 节日包付费 / 大富翁线付费、登录日、R 级）
复用：服清单 = x3_blackfriday_daily 三份第一批清单；节日包 = 三节整体回归 gt.json 的 pack_module；大富翁包 = mod_line=='大富翁线'。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
HERE = os.path.dirname(os.path.abspath(__file__)); KB = os.path.join(HERE, "..")
def g(d): return json.load(open(os.path.join(KB, d, "gt.json"), encoding="utf-8"))
AN, HW, BF = g("X3_周年庆_整体回归_20261008"), g("X3_万圣_整体回归_20261109"), g("X3_黑五_整体回归_20261208")
def mono(G): return [p for p, md in G["pack_module"].items() if G["mod_line"].get(md) == "大富翁线"]
FESTS = {
 "周年": dict(start="2026-09-04 08:00:00", days=31, asof="2026-09-03", sv=m._ANNIV_SERVERS, packs=list(AN["pack_module"]), mono=mono(AN),
            mono_ph=[("P1", "2026-09-07", 7), ("P2", "2026-09-16", 5), ("P3", "2026-09-21", 7), ("P4", "2026-09-28", 7)]),
 "万圣": dict(start="2026-10-16 08:00:00", days=22, asof="2026-10-15", sv=m._HW_SERVERS_102, packs=list(HW["pack_module"]), mono=mono(HW),
            mono_ph=[("P1", "2026-10-19", 5), ("P2", "2026-10-24", 5), ("P3", "2026-10-29", 4), ("P4", "2026-11-02", 5)]),
 "黑五": dict(start="2026-11-13 08:00:00", days=24, asof="2026-11-12", sv=m._BF_SERVERS, packs=list(BF["pack_module"]), mono=mono(BF),
            mono_ph=[("P1", "2026-11-16", 5), ("P2", "2026-11-21", 4), ("P3", "2026-11-25", 5), ("P4", "2026-11-30", 7)]),
}
inl = lambda a: ",".join(f"'{x}'" for x in a)
def q(sql, lim=400000):
    rows = m.query(sql, lim); assert len(rows) < lim, "截断"; return rows
def main():
  out = {}
  for fn, F in FESTS.items():
      st, nd = F["start"], F["days"]
      DAY = f"CAST(floor(date_diff('second', TIMESTAMP '{st}', {{c}})/86400.0) AS INTEGER)"
      W = (f"partition_date BETWEEN date_format(TIMESTAMP '{st}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{st}' + INTERVAL '{nd+1}' DAY,'%Y-%m-%d') "
           f"AND {{c}} >= TIMESTAMP '{st}' AND {{c}} < TIMESTAMP '{st}' + INTERVAL '{nd}' DAY AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']})")
      orders = q(f"""SELECT user_id uid, {DAY.format(c='created_at')} d, round(sum(pay_price),2) a,
          round(sum(CASE WHEN iap_id IN ({inl(F['packs'])}) THEN pay_price ELSE 0 END),2) f,
          round(sum(CASE WHEN iap_id IN ({inl(F['mono'])}) THEN pay_price ELSE 0 END),2) mo
          FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND {W.format(c='created_at')} GROUP BY 1,2""")
      print(fn, "orders", len(orders))
      logins = q(f"""SELECT uid, array_join(array_agg(d), ',') ds FROM (SELECT DISTINCT user_id uid, {DAY.format(c='created_at')} d FROM v1090.ods_user_login WHERE {W.format(c='created_at')}
          AND user_id IN (SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND {W.format(c='created_at')})
          ) t GROUP BY 1""")
      print(fn, "logins", len(logins))
      rl = q(f"""SELECT u.uid, {m.RCLASS} rb FROM (SELECT DISTINCT user_id uid FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND {W.format(c='created_at')}) u
          LEFT JOIN {m.rl_join(F['asof'])} rl ON u.uid = rl.user_id LEFT JOIN {m.ltv_join(F['asof'])} lt ON u.uid = lt.user_id""")
      print(fn, "rl", len(rl))
      out[fn] = {"meta": {k: v for k, v in F.items() if k not in ("sv", "packs", "mono")} | {"n_packs": len(F["packs"]), "n_mono": len(F["mono"]), "n_sv": len(F["sv"].split(","))},
                 "orders": orders, "logins": logins, "rl": rl}
  json.dump(out, open(os.path.join(HERE, "raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
  print("ok")

if __name__ == "__main__":
    main()
