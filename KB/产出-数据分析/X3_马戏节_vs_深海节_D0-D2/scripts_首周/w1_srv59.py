# -*- coding: utf-8 -*-
"""稳健性检验：把马戏侧也限到深海的 SRV59 共同服段，看族级结论是否翻转。"""
import os, sys, json
SKILL = r"C:\ADHD_agent\skills\x3-festival-monitor"
sys.path.insert(0, SKILL)
sys.path.insert(0, os.path.join(SKILL, "..", "ai-to-sql", "scripts"))
import x3_circus_daily as G
from _datain_api import execute_sql
B = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/"

CIRCUS_FAM = {
    "开箱线": ["211036", "211038", "211040", "211042", "211044", "13025", "13026", "13027", "13028"],
    "大富翁线": ["2801012", "2801013", "2801014", "2801015", "2801016", "2801017", "2801018",
                 "2801019", "2801020", "2801021", "2801022", "1002001"],
    "通行证线": ["130047", "130048", "130051", "130052"],
    "每日礼包": ["800010", "800011", "800012", "800013", "800014"],
    "存钱罐": ["280002", "280004", "280005"],
    "拜访礼包": ["211046"],
    "装饰礼包": ["211032", "211033", "211034"],
    "节日周卡": ["2026101", "2026102", "2026103", "2026104"],
}


def q(sql, limit=2000):
    rows = execute_sql(sql.strip().rstrip(";"), G.DATASOURCE)
    return rows[:limit] if rows else []


sf = G.SERVER_FILTER_VAL   # 深海 59 服白名单，套到马戏窗口
ids = sorted({i for v in CIRCUS_FAM.values() for i in v})
fest_pred = "(o.iap_id IN (" + ",".join(f"'{i}'" for i in ids) + ") AND o.created_at < TIMESTAMP '2026-08-14 08:00:00')"
cs = "CASE o.iap_id " + " ".join(f"WHEN '{i}' THEN '{fam}'" for fam, v in CIRCUS_FAM.items() for i in v) + " ELSE '其他' END"
win = G.utc_range_where("2026-07-31", "2026-08-06")

tot = q(f"""SELECT count(distinct o.user_id) payers, round(sum({G.REV_EXPR}),2) total_rev,
            round(sum(CASE WHEN {fest_pred} THEN {G.REV_EXPR} ELSE 0 END),2) fest_rev,
            count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
            FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} {sf}""")
fam = q(f"""SELECT {cs} fam, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
            FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} AND {fest_pred} {sf}
            GROUP BY {cs}""", limit=200)
out = {"scope": "马戏窗口 D0-D6 @ 深海 SRV59 共同服段", "payers": int(tot[0]["payers"]),
       "total_rev": float(tot[0]["total_rev"]), "fest_rev": float(tot[0]["fest_rev"]),
       "fest_payers": int(tot[0]["fest_payers"]),
       "fam": {r["fam"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in fam}}
json.dump(out, open(B + "w1_srv59.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

d = json.load(open(B + "w1_raw.json", encoding="utf-8"))["deepsea"]
dp = d["overall"]["payers"]
cp = out["payers"]
L = [f"马戏@SRV59: payers={cp} fest_rev={out['fest_rev']:.0f} fest_payers={out['fest_payers']}",
     f"节日付费玩家ARPU: 马戏@59服 {out['fest_rev']/cp:.2f} vs 深海 {d['overall']['fest_rev']/dp:.2f} "
     f"({(out['fest_rev']/cp)/(d['overall']['fest_rev']/dp)-1:+.1%})",
     f"节日渗透率: {out['fest_payers']/cp:.2%} vs {d['overall']['fest_payers']/dp:.2%}", "",
     f"{'族':<10}{'马@59 ARPU':>11}{'深 ARPU':>9}{'Δ%':>8}{'马@59率':>9}{'深率':>8}"]
for f_ in ["开箱线", "大富翁线", "通行证线", "每日礼包", "存钱罐", "拜访礼包", "装饰礼包", "节日周卡"]:
    c = out["fam"].get(f_, {"buyers": 0, "rev": 0.0})
    e = d["families"].get(f_, {"buyers": 0, "rev": 0.0})
    ca, da = c["rev"] / cp, e["rev"] / dp
    chg = f"{ca/da-1:+.0%}" if da else "NEW"
    L.append(f"{f_:<10}{ca:>11.2f}{da:>9.2f}{chg:>8}{c['buyers']/cp:>9.2%}{e['buyers']/dp:>8.2%}")
open(B + "srv59.txt", "w", encoding="utf-8").write("\n".join(L))
print("ok")
