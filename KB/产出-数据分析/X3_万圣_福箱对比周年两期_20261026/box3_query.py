# -*- coding: utf-8 -*-
r"""万圣福箱(夜玫瑰) vs 周年福箱池1(凌霜)/池2(柳柳) 三期对比取数 → box3_raw.json（ground truth，一个数只算一次）。
口径：
- 收入 = sum(pay_price), pay_status=1；SKU = 连锁6档 + 钥匙锚点5档 + 福箱通行证2档（三期同构，均不含限时抢购/拜访/每日礼包）
- 窗口 = 各期 iGame 单 UTC 窗口；服段 = 各期 iGame 单 servers（三期都是单跨服组）
- 开箱次数 = 钥匙 change_type=2 reason=activity_crafting（= 榜积分 totalCount，见 ActivityMeta.Crafting.cs）
- 分母 = 该窗×该服段全游戏付费人数
用法：python box3_query.py   （在 C:\ADHD_agent\skills\x3-festival-monitor 下可 import 日报模块）
"""
import sys, io, json, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A, x3_halloween_daily as H
HERE = os.path.dirname(os.path.abspath(__file__))
S94 = re.search(r'S94 = "([0-9,]+)"', open(r"C:\Users\linkang\.claude\skills\igame-x3-activity-deploy\deploy_anniv_w3_20260918.py", encoding="utf-8").read()).group(1)

POOLS = {
 "周年池1·凌霜": dict(srv=A._ANNIV_SERVERS, a="2026-09-04 00:00:00", b="2026-09-13 23:59:59", key="Item_1226",
     chain=[211110,211112,211114,211116,211118,211120], anchor=[130063,130064,130065,130066,130067], bp=[130061,130062]),
 "周年池2·柳柳": dict(srv=S94, a="2026-09-21 00:00:00", b="2026-09-27 23:59:59", key="Item_1226",
     chain=[211110,211112,211114,211116,211118,211120], anchor=[130063,130064,130065,130066,130067], bp=[130061,130062]),
 "万圣·夜玫瑰": dict(srv=H._HW_SERVERS_102, a="2026-10-16 00:00:00", b="2026-10-25 23:59:59", key="Item_1234",
     chain=[212002,212004,212006,212008,212010,212012], anchor=[130086,130087,130088,130089,130090], bp=[130084,130085]),
}
def ids(l): return ",".join(f"'{x}'" for x in l)
def run(sql):
    r = execute_sql(sql, "TRINO_HF") or []
    return r
UTC = "(o.created_at - INTERVAL '8' HOUR)"
out = {}
for name, p in POOLS.items():
    win = f"{UTC} >= TIMESTAMP '{p['a']}' AND {UTC} <= TIMESTAMP '{p['b']}' AND TRY_CAST(o.server_id AS INTEGER) IN ({p['srv']})"
    fam = (f"CASE WHEN o.iap_id IN ({ids(p['chain'])}) THEN 'chain' WHEN o.iap_id IN ({ids(p['anchor'])}) THEN 'anchor' "
           f"WHEN o.iap_id IN ({ids(p['bp'])}) THEN 'bp' END")
    # 每人：福箱线付费（分家族）
    buy = run(f"""SELECT o.user_id, max(o.server_id) sid,
        sum(CASE WHEN {fam}='chain' THEN o.pay_price ELSE 0 END) chain,
        sum(CASE WHEN {fam}='anchor' THEN o.pay_price ELSE 0 END) anchor,
        sum(CASE WHEN {fam}='bp' THEN o.pay_price ELSE 0 END) bp,
        sum(o.pay_price) total, count(*) orders
        FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win}
        AND o.iap_id IN ({ids(p['chain']+p['anchor']+p['bp'])}) GROUP BY 1""")
    # 分母：该窗该段全游戏付费人数 / 全游戏收入
    den = run(f"""SELECT count(distinct o.user_id) payers, sum(o.pay_price) rev, count(distinct o.server_id) servers
        FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win}""")[0]
    # 每日福箱线收入（UTC 日）
    daily = run(f"""SELECT date_format({UTC}, '%Y-%m-%d') d, sum(o.pay_price) rev, count(distinct o.user_id) u
        FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win}
        AND o.iap_id IN ({ids(p['chain']+p['anchor']+p['bp'])}) GROUP BY 1 ORDER BY 1""")
    # 每日全游戏付费人数（每日付费率 / ARPU 的分母）
    daily_den = run(f"""SELECT date_format({UTC}, '%Y-%m-%d') d, count(distinct o.user_id) payers
        FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} GROUP BY 1 ORDER BY 1""")
    # 每人开箱次数（= 榜积分）+ 买到的钥匙
    pd_a, pd_b = p['a'][:10], p['b'][:10]
    # 数仓 partition_date 是北京日；UTC 窗口末日 23:59 = 北京次日 07:59，所以分区多取一天，再用时间戳精确卡
    import datetime as _dt
    pd_b2 = (_dt.date.fromisoformat(pd_b) + _dt.timedelta(days=1)).isoformat()
    ua = f"""partition_date BETWEEN '{pd_a}' AND '{pd_b2}' AND (created_at - INTERVAL '8' HOUR) >= TIMESTAMP '{p['a']}'
        AND (created_at - INTERVAL '8' HOUR) <= TIMESTAMP '{p['b']}' AND TRY_CAST(server_id AS INTEGER) IN ({p['srv']})"""
    opens = run(f"""SELECT user_id, max(server_id) sid,
        sum(CASE WHEN change_type='2' AND reason_id='activity_crafting' THEN change_count ELSE 0 END) opens,
        sum(CASE WHEN change_type='1' AND reason_id='buy_gift' THEN change_count ELSE 0 END) key_bought,
        sum(CASE WHEN change_type='1' THEN change_count ELSE 0 END) key_in
        FROM v1090.ods_user_asset WHERE asset_id='{p['key']}' AND {ua} GROUP BY 1 HAVING
        sum(CASE WHEN change_type='2' AND reason_id='activity_crafting' THEN change_count ELSE 0 END) > 0""")
    for r in buy:
        for k in ("chain", "anchor", "bp", "total"): r[k] = float(r[k] or 0)
    for r in opens:
        for k in ("opens", "key_bought", "key_in"): r[k] = int(float(r[k] or 0))
    out[name] = dict(win=[p['a'], p['b']], n_srv=len(p['srv'].split(",")), den=den, daily=daily, daily_den=daily_den, buy=buy, opens=opens)
    print(name, "buyers", len(buy), "openers", len(opens), "den", den, file=sys.stderr)
json.dump(out, open(os.path.join(HERE, "box3_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("ok")
