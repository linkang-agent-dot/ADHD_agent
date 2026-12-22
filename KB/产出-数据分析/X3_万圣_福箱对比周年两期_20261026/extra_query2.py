# -*- coding: utf-8 -*-
r"""复检后补数 → extra2_raw.json：
① 周年 W1 抢购按真实部署口径（09-11 灰度 10 服 / 09-12 其余 86 服，每服 1 天）重算分母
② 10-20~10-25 每人每日每礼包付费（算模块去重买家）
③ 三次抢购 $99.99 钥匙档买家 user_id（和各自福箱冲榜人群对照）
在 C:\ADHD_agent\skills\x3-festival-monitor 下跑。"""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, "C:/ADHD_agent/skills/ai-to-sql/scripts"); sys.path.insert(0, "C:/ADHD_agent/skills/x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A, x3_halloween_daily as H
HERE = os.path.dirname(os.path.abspath(__file__))
GRAY10 = "1420,1510,1620,1810,2000,2200,2280,2430,2550,2610"
REST86 = ",".join(s for s in A._ANNIV_SERVERS.split(",") if s not in GRAY10.split(","))
UTC = "(o.created_at - INTERVAL '8' HOUR)"
SRV = "TRY_CAST(o.server_id AS INTEGER)"
W1 = (f"(({UTC} >= TIMESTAMP '2026-09-11 00:00:00' AND {UTC} <= TIMESTAMP '2026-09-11 23:59:59' AND {SRV} IN ({GRAY10})) OR "
      f"({UTC} >= TIMESTAMP '2026-09-12 00:00:00' AND {UTC} <= TIMESTAMP '2026-09-12 23:59:59' AND {SRV} IN ({REST86})))")
W1P = "211126,211130,211131,211132,211133,211143,211151,211152,211153"
out = {}
out["w1_den"] = execute_sql(f"SELECT count(distinct o.user_id) payers, sum(o.pay_price) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {W1}", "TRINO_HF")[0]
out["w1_tot"] = execute_sql(f"SELECT count(distinct o.user_id) u, sum(o.pay_price) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {W1} AND o.iap_id IN ({','.join(repr(str(x)) for x in W1P.split(','))})", "TRINO_HF")[0]
out["w1_sku"] = execute_sql(f"SELECT o.iap_id, count(distinct o.user_id) u, sum(o.pay_price) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {W1} AND o.iap_id IN ({','.join(repr(str(x)) for x in W1P.split(','))}) GROUP BY 1", "TRINO_HF") or []
print("W1", out["w1_den"], out["w1_tot"], file=sys.stderr)
out["daily_user_iap"] = execute_sql(f"""SELECT o.user_id, o.iap_id, date_format({UTC},'%Y-%m-%d') d FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {UTC} >= TIMESTAMP '2026-10-20 00:00:00' AND {UTC} <= TIMESTAMP '2026-10-25 23:59:59'
    AND {SRV} IN ({H._HW_SERVERS_102}) GROUP BY 1,2,3""", "TRINO_HF", ) or []
print("daily_user_iap", len(out["daily_user_iap"]), file=sys.stderr)
key = {"周年W1抢购": ("211133", W1), "周年W3抢购": ("211141", f"{UTC} >= TIMESTAMP '2026-09-26 00:00:00' AND {UTC} <= TIMESTAMP '2026-09-27 23:59:59'"),
       "万圣A抢购": ("211158", f"{UTC} >= TIMESTAMP '2026-10-24 00:00:00' AND {UTC} <= TIMESTAMP '2026-10-25 23:59:59'")}
out["key_buyers"] = {k: [r["user_id"] for r in (execute_sql(f"SELECT distinct o.user_id FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.iap_id='{p}' AND {w}", "TRINO_HF") or [])] for k, (p, w) in key.items()}
print({k: len(v) for k, v in out["key_buyers"].items()}, file=sys.stderr)
json.dump(out, open(os.path.join(HERE, "extra2_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("ok")

# ④ 补：W3 / 万圣 A 各档去重买家（extra_query 的 sku 是按天分组，u 按天相加会重复计人）
W3 = f"{UTC} >= TIMESTAMP '2026-09-26 00:00:00' AND {UTC} <= TIMESTAMP '2026-09-27 23:59:59'"
HA = f"{UTC} >= TIMESTAMP '2026-10-24 00:00:00' AND {UTC} <= TIMESTAMP '2026-10-25 23:59:59'"
import re
S94 = re.search(r'S94 = "([0-9,]+)"', open("C:/Users/linkang/.claude/skills/igame-x3-activity-deploy/deploy_anniv_w3_20260918.py", encoding="utf-8").read()).group(1)
W3P = ["211134","211138","211139","211140","211141","211144","211148","211149","211150"]
HAP = ["211154","211155","211156","211157","211158","211159","211160","211161","211162"]
def sku(w, srv, packs):
    return execute_sql(f"SELECT o.iap_id, count(distinct o.user_id) u, sum(o.pay_price) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {w} AND {SRV} IN ({srv}) AND o.iap_id IN ({','.join(repr(p) for p in packs)}) GROUP BY 1", "TRINO_HF") or []
out["w3_sku"] = sku(W3, S94, W3P); out["ha_sku"] = sku(HA, H._HW_SERVERS_102, HAP)
json.dump(out, open(os.path.join(HERE, "extra2_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("sku ok", len(out["w3_sku"]), len(out["ha_sku"]))
