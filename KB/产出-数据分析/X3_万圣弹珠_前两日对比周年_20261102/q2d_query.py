# -*- coding: utf-8 -*-
r"""万圣弹珠 vs 周年弹珠 vs 周年福箱池2 —— 各自开场后前两个完整 UTC 日取数 → q2d_raw.json（ground truth）。
口径：
- 收入 = sum(pay_price), pay_status=1；数仓 created_at 为北京时间，UTC = created_at - 8h
- 窗口 = 开场 UTC 日起 48h（三期都是 00:00 UTC 开）
- 服段：周年弹珠 96 服 / 周年池2 S94 / 万圣弹珠 = SRV_HW（见 PERIODS）
- 付费线：chain(连锁付费档) / anchor(锚点直购) / daily(该段每日礼包) / bp(星光集结 或 福箱通行证)
- 参与 = 窗口内消耗过玩法道具（弹珠 change_type=2 reason=actv_marble；钥匙 reason=activity_crafting）
- R 级 = 开场前一天 dl_user_rlevel_all_info 快照（rlevel，game_cd=1090），未命中 = 未分级（含非R）
用法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 python <本文件>
"""
import sys, io, json, re, os, datetime as dt
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A, x3_halloween_daily as H
HERE = os.path.dirname(os.path.abspath(__file__))
S94 = re.search(r'S94 = "([0-9,]+)"', open(r"C:\Users\linkang\.claude\skills\igame-x3-activity-deploy\deploy_anniv_w3_20260918.py", encoding="utf-8").read()).group(1)
SRV_HW = os.environ.get("SRV_HW") or H._HW_SERVERS_114

PERIODS = {
 "周年弹珠": dict(srv=A._ANNIV_SERVERS, a="2026-09-14", items=["Item_1214", "Item_1217"], reason="actv_marble",
     chain=[231602,231604,231606,231608,231610,231612], anchor=[13045,13046,13047,13048,13049],
     daily=[800025,800026,800027,800028,800029], bp=[820021,820022,820029]),
 "万圣弹珠": dict(srv=SRV_HW, a=os.environ.get("HW_A", "2026-10-31"), items=os.environ.get("HW_ITEMS", "Item_1214,Item_1217").split(","), reason="actv_marble",
     chain=[212102,212104,212106,212108,212110,212112], anchor=[130096,130097,130098,130099,130100],
     daily=[800045,800046,800047,800048,800049], bp=[820041,820042]),
 "周年福箱池2": dict(srv=S94, a="2026-09-21", items=["Item_1226"], reason="activity_crafting",
     chain=[211110,211112,211114,211116,211118,211120], anchor=[130063,130064,130065,130066,130067],
     daily=[800020,800021,800022,800023,800024], bp=[130061,130062]),  # 11-02 订正：周年每日礼包W3 含钥匙，原先漏了
}
def ids(l): return ",".join(f"'{x}'" for x in l) or "''"
def run(sql, tag):
    r = execute_sql(sql, "TRINO_HF")
    if r is None: raise SystemExit(f"query failed: {tag}")
    return r
out = {}
for name, p in PERIODS.items():
    a = dt.datetime.fromisoformat(p["a"]); b = a + dt.timedelta(days=2)
    A_, B_ = a.strftime("%Y-%m-%d %H:%M:%S"), b.strftime("%Y-%m-%d %H:%M:%S")
    snap = (a - dt.timedelta(days=1)).strftime("%Y-%m-%d")
    pd_a, pd_b = p["a"], (b + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    U = "(created_at - INTERVAL '8' HOUR)"
    win = f"{U} >= TIMESTAMP '{A_}' AND {U} < TIMESTAMP '{B_}' AND TRY_CAST(server_id AS INTEGER) IN ({p['srv']})"
    fam = (f"CASE WHEN iap_id IN ({ids(p['chain'])}) THEN 'chain' WHEN iap_id IN ({ids(p['anchor'])}) THEN 'anchor' "
           f"WHEN iap_id IN ({ids(p['daily'])}) THEN 'daily' WHEN iap_id IN ({ids(p['bp'])}) THEN 'bp' END")
    allp = p['chain'] + p['anchor'] + p['daily'] + p['bp']
    # 每个付费玩家一行：全游戏付费 + 各线付费
    users = run(f"""SELECT user_id, max(server_id) sid, sum(pay_price) total,
        sum(CASE WHEN {fam}='chain' THEN pay_price ELSE 0 END) chain,
        sum(CASE WHEN {fam}='anchor' THEN pay_price ELSE 0 END) anchor,
        sum(CASE WHEN {fam}='daily' THEN pay_price ELSE 0 END) daily,
        sum(CASE WHEN {fam}='bp' THEN pay_price ELSE 0 END) bp
        FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win} GROUP BY 1""", name+" users")
    # 每档 SKU
    sku = run(f"""SELECT iap_id, count(*) n, count(distinct user_id) u, sum(pay_price) rev FROM v1090.ods_user_order
        WHERE pay_status=1 AND partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win} AND iap_id IN ({ids(allp)}) GROUP BY 1 ORDER BY 1""", name+" sku")
    # 玩法消耗
    cons = run(f"""SELECT user_id, max(server_id) sid, asset_id, sum(change_count) c FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win} AND asset_id IN ({ids(p['items'])})
        AND change_type='2' AND reason_id='{p['reason']}' GROUP BY 1,3""", name+" cons")
    # 活跃
    act = run(f"""SELECT count(distinct user_id) n FROM v1090.ods_user_login WHERE partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win}""", name+" act")
    RL = f"(SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{snap}' GROUP BY 1)"
    # 活跃按 R 级（SQL 内聚合，避免 5 万行上限）
    act_rl = run(f"""SELECT coalesce(r.rlevel,'none') rl, count(*) n FROM
        (SELECT distinct user_id FROM v1090.ods_user_login WHERE partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win}) l
        LEFT JOIN {RL} r ON l.user_id=r.user_id GROUP BY 1""", name+" act_rl")
    # 只取付费者 ∪ 参与者的 R 级
    rl = run(f"""SELECT r.user_id, r.rlevel FROM {RL} r WHERE r.user_id IN (
        SELECT user_id FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win}
        UNION SELECT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{pd_a}' AND '{pd_b}' AND {win}
          AND asset_id IN ({ids(p['items'])}) AND change_type='2' AND reason_id='{p['reason']}')""", name+" rlevel")
    out[name] = dict(win=[A_, B_], snap=snap, n_srv=len(p["srv"].split(",")), srv=p["srv"], items=p["items"],
                     users=users, sku=sku, cons=cons, active=act, active_rl=act_rl,
                     rlevel={r["user_id"]: r["rlevel"] for r in rl})
    for tag, rows in (("users", users), ("cons", cons), ("rl", rl)):
        if len(rows) >= 50000: raise SystemExit(f"{name} {tag} 命中 5 万行上限，结果作废")
    print(name, "payers", len(users), "cons", len(cons), "active", act, "rl", len(rl), file=sys.stderr)
json.dump(out, open(os.path.join(HERE, "q2d_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("ok")
