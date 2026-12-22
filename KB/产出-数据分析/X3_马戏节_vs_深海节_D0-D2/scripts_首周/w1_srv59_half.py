# -*- coding: utf-8 -*-
"""马戏@SRV59 的 前/后半周 族级拆分 + 逐日，用于与深海同口径对打。"""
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
SUBS = {
    "开箱豪礼连锁": ["211036", "211038", "211040", "211042", "211044"],
    "门票锚点": ["13025", "13026", "13027", "13028"],
    "大富翁成就礼包": ["2801012", "2801013", "2801014", "2801015", "2801016", "2801017",
                       "2801018", "2801019", "2801020", "2801021", "2801022"],
    "许愿池": ["1002001"],
    "巡游通行证": ["130047", "130048"],
    "福箱通行证": ["130051", "130052"],
    "每日礼包": ["800010", "800011", "800012", "800013", "800014"],
    "存钱罐": ["280002", "280004", "280005"],
    "拜访礼包": ["211046"],
    "装饰礼包": ["211032", "211033", "211034"],
    "节日周卡": ["2026101", "2026102", "2026103", "2026104"],
}


def q(sql, limit=2000):
    rows = execute_sql(sql.strip().rstrip(";"), G.DATASOURCE)
    return rows[:limit] if rows else []


sf = G.SERVER_FILTER_VAL
ids = sorted({i for v in CIRCUS_FAM.values() for i in v})
fest_pred = "(o.iap_id IN (" + ",".join(f"'{i}'" for i in ids) + ") AND o.created_at < TIMESTAMP '2026-08-14 08:00:00')"
cs = "CASE o.iap_id " + " ".join(f"WHEN '{i}' THEN '{f}'" for f, v in CIRCUS_FAM.items() for i in v) + " ELSE '其他' END"
cs2 = "CASE o.iap_id " + " ".join(f"WHEN '{i}' THEN '{m}'" for m, v in SUBS.items() for i in v) + " ELSE '其他' END"

out = {}
for h, (a, b) in {"H1": ("2026-07-31", "2026-08-03"), "H2": ("2026-08-04", "2026-08-06")}.items():
    win = G.utc_range_where(a, b)
    tot = q(f"""SELECT count(distinct o.user_id) payers, round(sum({G.REV_EXPR}),2) total_rev
                FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} {sf}""")
    fam = q(f"""SELECT {cs} fam, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
                FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} AND {fest_pred} {sf}
                GROUP BY {cs}""", limit=200)
    out[h] = {"range": [a, b], "payers": int(tot[0]["payers"]), "total_rev": float(tot[0]["total_rev"]),
              "fam": {r["fam"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in fam}}

# 子模块（整周）
win = G.utc_range_where("2026-07-31", "2026-08-06")
rows = q(f"""SELECT {cs2} m, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
             FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} AND {fest_pred} {sf}
             GROUP BY {cs2}""", limit=200)
out["subs_week"] = {r["m"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in rows}

# 逐日
rows = q(f"""SELECT {G.UD} d, count(distinct o.user_id) payers,
             round(sum({G.REV_EXPR}),2) total_rev,
             round(sum(CASE WHEN {fest_pred} THEN {G.REV_EXPR} ELSE 0 END),2) fest_rev,
             count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
             FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} {sf}
             GROUP BY {G.UD} ORDER BY 1""", limit=64)
out["daily"] = [{k: (float(v) if k.endswith("rev") else v) for k, v in r.items()} for r in rows]

# DAU + 基线
rows = q(f"""SELECT count(distinct o.user_id) au FROM v1090.ods_user_login o WHERE {win} {sf}""")
out["dau_uniq"] = int(rows[0]["au"])
bwin = G.utc_range_where("2026-07-24", "2026-07-30")
rows = q(f"""SELECT count(distinct o.user_id) payers, round(sum({G.REV_EXPR}),2) total_rev
             FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {bwin} {sf}""")
out["baseline_agg"] = {"payers": int(rows[0]["payers"]), "total_rev": float(rows[0]["total_rev"])}

json.dump(out, open(B + "w1_srv59_half.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", out["H1"]["payers"], out["H2"]["payers"], out["dau_uniq"])
