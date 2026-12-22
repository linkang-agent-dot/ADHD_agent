# -*- coding: utf-8 -*-
r"""X3 节日模块「自身售卖窗口」的付费率 vs 深度：每个模块取首末成交日为窗口，分母＝窗口内该服段总付费人数。
输出：窗口 / 付费率 / 买家 / 收入 / ARPPU / $99+ 收入占比 / 人均单 / 单人最多单 —— 用来判「付费率问题」还是「深度问题」。
用法: python -X utf8 x3_festival_module_window.py   （改下方 JOBS：(节日日报脚本, [日报模块名…])）
口径复用 skills\x3-festival-monitor\x3_<节日>_daily.py（白名单/PACK_OVERRIDE 模块名/SERVER_FILTER/REV_EXPR/FEST_TIME_GUARD）。
2026-10-29 首用：挖孔/大富翁＝深度问题（付费率 18-37%、人均 $20-30），弹珠/扭蛋＝付费率问题（2-10%）。
"""
import sys, importlib
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
JOBS = [("x3_anniversary_daily", ["挖孔寻宝", "弹珠直购连锁", "扭蛋券礼包", "开箱豪礼连锁", "钥匙锚点", "大富翁成就礼包", "皮肤礼包", "每日礼包"]),
        ("x3_halloween_daily", ["船长的酒窖(猜酒杯)", "船长的酒窖·朗姆酒券锚点", "猜酒杯通行证", "万圣福箱·连锁", "万圣福箱·钥匙锚点", "航海之路·成就礼包"]),
        ("x3_circus_daily", ["扭蛋券礼包", "开箱豪礼连锁", "门票锚点"])]
IN = lambda ids: "(" + ",".join(f"'{i}'" for i in ids) + ")"
print("节日 | 模块 | 窗口 | 天 | 窗口付费人数 | 买家 | 付费率 | 收入 | ARPPU | $99+占 | 人均单 | 买家最多单")
for mod, names in JOBS:
    m = importlib.import_module(mod)
    ids, pm = m.load_festival_packs()
    for n in names:
        pk = [k for k, v in pm.items() if v == n]
        if not pk: print(mod, n, "无包"); continue
        base = f"o.pay_status=1 AND o.partition_date BETWEEN '2026-07-01' AND '2026-10-28' AND o.iap_id IN {IN(pk)} AND {m.FEST_TIME_GUARD} AND o.created_at >= TIMESTAMP '{m.FESTIVAL_D0} 08:00:00' {m.SERVER_FILTER}"
        w = m.query(f"SELECT min(o.partition_date) s, max(o.partition_date) e FROM v1090.ods_user_order o WHERE {base}", limit=5)[0]
        if not w["s"]: print(mod, n, "无成交"); continue
        r = m.query(f"""WITH u AS (SELECT o.user_id, sum({m.REV_EXPR}) s, count(*) c, sum(CASE WHEN o.pay_price>=99 THEN {m.REV_EXPR} ELSE 0 END) t FROM v1090.ods_user_order o WHERE {base} GROUP BY 1)
            SELECT count(*) b, sum(s) r, sum(t) t, sum(c) c, max(c) mc FROM u""", limit=5)[0]
        p = m.query(f"SELECT count(distinct o.user_id) n FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '{w['s']}' AND '{w['e']}' {m.SERVER_FILTER}", limit=5)[0]["n"]
        b, rv = int(r["b"]), float(r["r"])
        d = (int(w["e"][5:7]) - int(w["s"][5:7])) * 30 + int(w["e"][8:10]) - int(w["s"][8:10]) + 1
        print(f"{m.FESTIVAL_NAME} | {n} | {w['s'][5:]}~{w['e'][5:]} | {d} | {p} | {b} | {b/p*100:.0f}% | ${rv:,.0f} | ${rv/b:.0f} | {float(r['t'])/rv*100:.0f}% | {int(r['c'])/b:.1f} | {r['mc']}")
