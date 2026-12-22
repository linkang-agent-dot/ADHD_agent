# -*- coding: utf-8 -*-
"""前半周(D0-D3) / 后半周(D4-D6) 族级拆分，定位衰减失血点。"""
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
DEEPSEA_FAM = {
    "开箱线": ["211022", "211024", "211026", "211028", "211030", "13021", "13022", "13023", "13024"],
    "大富翁线": ["2801001", "2801002", "2801003", "2801004", "2801005", "2801006", "2801007",
                 "2801008", "2801009", "2801010", "2801011", "1002001",
                 "207104", "207106", "207108", "207110", "207112"],
    "通行证线": ["130035", "130046", "130036", "130037"],
    "每日礼包": ["800005", "800006", "800007", "800008", "800009"],
    "存钱罐": ["280001"],
    "拜访礼包": ["211020"],
    "装饰礼包": ["211016", "211017", "211018"],
    "节日周卡": ["2026101", "2026102", "2026103", "2026104"],
    "头像框礼包": ["211019"],
}
PERIODS = {
    "circus": {"fam": CIRCUS_FAM, "sf": G.SERVER_FILTER,
               "guard": "o.created_at < TIMESTAMP '2026-08-14 08:00:00'",
               "H1": ("2026-07-31", "2026-08-03"), "H2": ("2026-08-04", "2026-08-06")},
    "deepsea": {"fam": DEEPSEA_FAM, "sf": G.SERVER_FILTER_VAL,
                "guard": "o.created_at < TIMESTAMP '2026-07-17 08:00:00'",
                "H1": ("2026-07-03", "2026-07-06"), "H2": ("2026-07-07", "2026-07-09")},
}


def q(sql, limit=2000):
    rows = execute_sql(sql.strip().rstrip(";"), G.DATASOURCE)
    return rows[:limit] if rows else []


out = {}
for key, P in PERIODS.items():
    ids = sorted({i for v in P["fam"].values() for i in v})
    fest_pred = "(o.iap_id IN (" + ",".join(f"'{i}'" for i in ids) + f") AND {P['guard']})"
    cs = "CASE o.iap_id " + " ".join(f"WHEN '{i}' THEN '{fam}'" for fam, v in P["fam"].items() for i in v) + " ELSE '其他' END"
    out[key] = {}
    for h in ("H1", "H2"):
        a, b = P[h]
        win = G.utc_range_where(a, b)
        tot = q(f"""SELECT count(distinct o.user_id) payers, round(sum({G.REV_EXPR}),2) total_rev
                    FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {win} {P['sf']}""")
        fam = q(f"""SELECT {cs} fam, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
                    FROM v1090.ods_user_order o
                    WHERE o.pay_status=1 AND {win} AND {fest_pred} {P['sf']} GROUP BY {cs}""", limit=200)
        out[key][h] = {"range": [a, b], "payers": int(tot[0]["payers"]),
                       "total_rev": float(tot[0]["total_rev"]),
                       "fam": {r["fam"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in fam}}
        print(f"[ok] {key} {h} payers={out[key][h]['payers']}")

json.dump(out, open(B + "w1_half.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("written")
