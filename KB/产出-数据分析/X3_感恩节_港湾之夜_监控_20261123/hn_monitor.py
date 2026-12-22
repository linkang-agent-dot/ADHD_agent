"""X3 港湾之夜(ActvType=504, AO 150401)当日监控。用法: python hn_monitor.py [日期 2026-11-23] [iGame单号 15607]
口径: 参与=ods_user_asset reason_id='harbor_nights_reward' distinct;分母=活动服当天登录(ods_user_login);
通行证=ods_user_order iap_id 950401宾客席$9.99/950402主桌$19.99/950403升级$9.99(礼包内容空,asset表无buy_gift行,只能查订单)。
服列表从 iGame /ark/activity/list 按单号取。"""
import sys, json, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\Users\linkang\.claude\skills\igame-skill\scripts")
from _datain_api import execute_sql
import igame_mail_send as m
day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-23"
aid = int(sys.argv[2]) if len(sys.argv) > 2 else 15607
H = m._headers(); H.pop("Content-Type"); srv = None
for pi in (1, 2, 3, 4):
    d = json.loads(urllib.request.urlopen(urllib.request.Request(m.GATEWAY + f"/ark/activity/list?pageIndex={pi}&pageSize=300", headers=H), timeout=120).read()).get("data")
    if not d: break
    for a in d:
        if a["id"] == aid: srv = [s for g in a["servers"] for s in g]
S = ",".join(f"'{s}'" for s in srv); D = f"partition_date='{day}'"
q = lambda s: execute_sql(s, "TRINO_HF")
print(f"活动服 {len(srv)}")
print("DAU", q(f"SELECT count(distinct user_id) u FROM v1090.ods_user_login WHERE {D} AND server_id IN ({S})"))
print("参与", q(f"SELECT count(distinct user_id) u, count(distinct server_id) s, min(created_at) f FROM v1090.ods_user_asset WHERE {D} AND reason_id='harbor_nights_reward' AND server_id IN ({S})"))
print("分小时", q(f"SELECT hour(created_at) h, count(distinct user_id) u FROM v1090.ods_user_asset WHERE {D} AND reason_id='harbor_nights_reward' GROUP BY 1 ORDER BY 1"))
print("奖励", q(f"SELECT asset_id, count(distinct user_id) u, sum(CAST(change_count AS bigint)) s FROM v1090.ods_user_asset WHERE {D} AND reason_id='harbor_nights_reward' GROUP BY 1 ORDER BY 2 DESC LIMIT 12"))
print("通行证", q(f"SELECT iap_id, count(distinct user_id) u, sum(pay_price) usd FROM v1090.ods_user_order WHERE {D} AND pay_status=1 AND iap_id IN ('950401','950402','950403') GROUP BY 1"))
