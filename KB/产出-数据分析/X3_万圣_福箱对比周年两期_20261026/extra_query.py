# -*- coding: utf-8 -*-
r"""追加取数 → extra_raw.json：
① 限时抢购三次（周年 W1 / 周年 W3 / 万圣 A）逐档：收入/买家/单数 + 窗口付费人数
② 万圣挚礼(100661) 累充白名单付费：每人累计、过 $800 的 UTC 日
③ 10-20~10-25 每日逐礼包收入（解释 10-23~25 增量）
用法：在 C:\ADHD_agent\skills\x3-festival-monitor 下跑。"""
import sys, io, json, os, re, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A, x3_halloween_daily as H
HERE = os.path.dirname(os.path.abspath(__file__))
S94 = re.search(r'S94 = "([0-9,]+)"', open(r"C:\Users\linkang\.claude\skills\igame-x3-activity-deploy\deploy_anniv_w3_20260918.py", encoding="utf-8").read()).group(1)
UTC = "(o.created_at - INTERVAL '8' HOUR)"
def ids(l): return ",".join(f"'{x}'" for x in l)
def win(a, b, srv): return f"{UTC} >= TIMESTAMP '{a}' AND {UTC} <= TIMESTAMP '{b}' AND TRY_CAST(o.server_id AS INTEGER) IN ({srv})"
out = {}
FS = {
 "周年W1抢购": (A._ANNIV_SERVERS, "2026-09-11 00:00:00", "2026-09-13 23:59:59", [211126,211130,211131,211132,211133,211143,211151,211152,211153]),
 "周年W3抢购": (S94, "2026-09-26 00:00:00", "2026-09-27 23:59:59", [211134,211138,211139,211140,211141,211144,211148,211149,211150]),
 "万圣A抢购": (H._HW_SERVERS_102, "2026-10-24 00:00:00", "2026-10-25 23:59:59", [211154,211155,211156,211157,211158,211159,211160,211161,211162]),
}
fs = {}
for k, (srv, a, b, packs) in FS.items():
    w = win(a, b, srv)
    sku = execute_sql(f"""SELECT o.iap_id, date_format({UTC},'%Y-%m-%d') d, sum(o.pay_price) rev, count(distinct o.user_id) u, count(*) n
        FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {w} AND o.iap_id IN ({ids(packs)}) GROUP BY 1,2""", "TRINO_HF") or []
    tot = execute_sql(f"""SELECT count(distinct o.user_id) u, sum(o.pay_price) rev FROM v1090.ods_user_order o
        WHERE o.pay_status=1 AND {w} AND o.iap_id IN ({ids(packs)})""", "TRINO_HF")[0]
    den = execute_sql(f"SELECT count(distinct o.user_id) payers, sum(o.pay_price) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {w}", "TRINO_HF")[0]
    fs[k] = dict(win=[a, b], n_srv=len(srv.split(",")), sku=sku, tot=tot, den=den)
    print(k, tot, den, file=sys.stderr)
out["flashsale"] = fs
# ② 万圣挚礼累充：白名单 = 100614 白名单（= 100661 白名单），不含强制并入的 11 包
ids_all, _ = H.load_festival_packs()
wl = [p for p in ids_all if p not in H.ALWAYS_INCLUDE_PACKS]
rec = execute_sql(f"""SELECT o.user_id, max(o.server_id) sid, date_format({UTC},'%Y-%m-%d') d, sum(o.pay_price) rev
    FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win('2026-10-16 00:00:00', '2026-10-26 23:59:59', H._HW_SERVERS_102)}
    AND o.iap_id IN ({ids(wl)}) GROUP BY 1,3""", "TRINO_HF") or []
out["recharge"] = dict(whitelist_n=len(wl), rows=rec)
print("recharge rows", len(rec), file=sys.stderr)
# ③ 10-20~10-25 每日逐礼包
dl = execute_sql(f"""SELECT o.iap_id, date_format({UTC},'%Y-%m-%d') d, sum(o.pay_price) rev, count(distinct o.user_id) u
    FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win('2026-10-20 00:00:00', '2026-10-25 23:59:59', H._HW_SERVERS_102)}
    GROUP BY 1,2""", "TRINO_HF") or []
dp = execute_sql(f"""SELECT date_format({UTC},'%Y-%m-%d') d, count(distinct o.user_id) payers, sum(o.pay_price) rev
    FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win('2026-10-20 00:00:00', '2026-10-25 23:59:59', H._HW_SERVERS_102)} GROUP BY 1""", "TRINO_HF") or []
out["jump"] = dict(rows=dl, daily=dp, festival_ids=ids_all)
json.dump(out, open(os.path.join(HERE, "extra_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("ok")
