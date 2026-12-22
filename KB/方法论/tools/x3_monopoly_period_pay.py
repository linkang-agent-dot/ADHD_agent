# -*- coding: utf-8 -*-
r"""X3 大富翁（航海之路）逐期付费：每期成就礼包 / 大富翁通行证 / 常驻配套（抽奖券·罗盘连锁·存钱罐）的收入、买家、付费率、ARPU。

用法:
  python -X utf8 x3_monopoly_period_pay.py [--end-date YYYY-MM-DD]
口径:
  - 节日服段 / 收入表达式 / 查询函数复用 skills\x3-festival-monitor\x3_<节日>_daily.py（SERVER_FILTER / REV_EXPR / query）。
  - 期窗口 = 该期成就礼包家族在数仓里的首末成交日（北京 partition_date），窗口内总付费人数作分母（X3 日报口径）。
  - 通行证：万圣按包号逐期对应（130101-08 两两一期）；周年四对包号不分期，按期窗口归。
  - 抽奖券 13017-20/13039、罗盘连锁 2071xx、存钱罐 2800xx 是常驻复用包，按期窗口归（含常驻底噪，周年前实测约 $200/天/96 服）。
新节日：往 PERIODS 加 (节日脚本, 期名, 成就礼包 id 列表, 该期通行证 id 列表或 None)。
"""
import importlib, sys

MON = r"C:\ADHD_agent\skills\x3-festival-monitor"
sys.path.insert(0, MON)
SHARED = {"抽奖券": ["13017", "13018", "13019", "13020", "13039"],
          "罗盘连锁": ["207104", "207106", "207108", "207110", "207112", "207130"],
          "存钱罐": ["280002", "280004", "280005"]}
ANNIV_BP = ["130057", "130058", "130059", "130060", "130068", "130069", "130076", "130077"]
rng = lambda a, b: [str(i) for i in range(a, b + 1)]
PERIODS = [
    ("x3_anniversary_daily", "周年W1 凌霜", rng(2801030, 2801035), None),
    ("x3_anniversary_daily", "周年W2 赛米拉", rng(2801041, 2801046), None),
    ("x3_anniversary_daily", "周年W3 柳柳", rng(2801052, 2801057), None),
    ("x3_anniversary_daily", "周年W4 海盗", rng(2801063, 2801068), None),
    ("x3_halloween_daily", "万圣P1 夜玫瑰", rng(2801101, 2801106), ["130101", "130102"]),
    ("x3_halloween_daily", "万圣P2 哈妮", rng(2801107, 2801112), ["130103", "130104"]),
    ("x3_halloween_daily", "万圣P3 露娜", rng(2801113, 2801118), ["130105", "130106"]),
]
IN = lambda ids: "(" + ",".join(f"'{i}'" for i in ids) + ")"


def main():
    end_cap = sys.argv[sys.argv.index("--end-date") + 1] if "--end-date" in sys.argv else "2099-12-31"
    print("期 | 窗口(北京) | 天 | 窗口总付费人数 | 成就礼包 收入/买家/付费率 | 通行证 收入/买家 | 抽奖券 | 罗盘连锁 | 存钱罐 | 合计 | ARPU(÷总付费) | 合计买家 | 成就礼包档位人数(1.99→99.99)")
    for mod, name, ach, bp in PERIODS:
        m = importlib.import_module(mod)
        sf = m.SERVER_FILTER
        w = m.query(f"SELECT min(o.partition_date) s, max(o.partition_date) e FROM v1090.ods_user_order o "
                    f"WHERE o.pay_status=1 AND o.iap_id IN {IN(ach)} AND o.partition_date BETWEEN '2026-08-01' AND '{end_cap}' {sf}", limit=5)
        w = w[0] if w else {"s": None}
        if not w["s"]:
            print(f"{name} | 未开卖"); continue
        s, e = w["s"], min(w["e"], end_cap)
        bp_ids = bp or ANNIV_BP
        grp = {"ach": ach, "bp": bp_ids, **SHARED}
        case = "CASE " + " ".join(f"WHEN o.iap_id IN {IN(v)} THEN '{k}'" for k, v in grp.items()) + " END"
        allids = sum(grp.values(), [])
        base = f"o.pay_status=1 AND o.partition_date BETWEEN '{s}' AND '{e}' {sf}"
        tot = m.query(f"SELECT count(distinct o.user_id) n FROM v1090.ods_user_order o WHERE {base}", limit=5)[0]["n"]
        rows = m.query(f"SELECT {case} k, sum({m.REV_EXPR}) r, count(distinct o.user_id) b FROM v1090.ods_user_order o "
                       f"WHERE {base} AND o.iap_id IN {IN(allids)} GROUP BY 1", limit=20)
        allb = m.query(f"SELECT count(distinct o.user_id) b, sum({m.REV_EXPR}) r FROM v1090.ods_user_order o "
                       f"WHERE {base} AND o.iap_id IN {IN(allids)}", limit=5)[0]
        tiers = m.query(f"SELECT o.iap_id i, count(distinct o.user_id) b FROM v1090.ods_user_order o "
                        f"WHERE {base} AND o.iap_id IN {IN(ach)} GROUP BY 1", limit=20)
        d = {r["k"]: (float(r["r"] or 0), int(r["b"])) for r in rows}
        g = lambda k: d.get(k, (0, 0))
        tb = {r["i"]: int(r["b"]) for r in tiers}
        days = (int(e[8:10]) - int(s[8:10])) % 31 + 1 if e[:7] == s[:7] else None
        a = g("ach"); b_ = g("bp")
        print(f"{name} | {s}~{e} | {days or '-'} | {tot} | ${a[0]:,.0f}/{a[1]}/{a[1]/tot*100:.1f}% | ${b_[0]:,.0f}/{b_[1]} | "
              f"${g('抽奖券')[0]:,.0f} | ${g('罗盘连锁')[0]:,.0f} | ${g('存钱罐')[0]:,.0f} | ${float(allb['r']):,.0f} | "
              f"${float(allb['r'])/tot:.2f} | {allb['b']} | " + "→".join(str(tb.get(i, 0)) for i in ach))


if __name__ == "__main__":
    main()
