# -*- coding: utf-8 -*-
"""马戏节 vs 深海节 首周(D0-D6) 模块族 ARPU/付费率 对比 —— 复用 x3_circus_daily 的口径与连接。"""
import os, sys, json

SKILL = r"C:\ADHD_agent\skills\x3-festival-monitor"
sys.path.insert(0, SKILL)
sys.path.insert(0, os.path.join(SKILL, "..", "ai-to-sql", "scripts"))

import x3_circus_daily as G
from _datain_api import execute_sql

OUT = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/w1_raw.json"

# ---------------- 模块族定义（用户 2026-08-07 指定）----------------
# 族 = 一个玩法闭环的全部付费件；族内去重买家在 SQL 层算，避免一人买两档重复计人。
CIRCUS_FAM = {
    "开箱线": {
        "开箱豪礼连锁": ["211036", "211038", "211040", "211042", "211044"],
        "门票锚点":     ["13025", "13026", "13027", "13028"],
    },
    "大富翁线": {
        "大富翁成就礼包": ["2801012", "2801013", "2801014", "2801015", "2801016", "2801017",
                           "2801018", "2801019", "2801020", "2801021", "2801022"],
        "许愿池":         ["1002001"],
    },
    "通行证线": {
        "巡游通行证": ["130047", "130048"],
        "福箱通行证": ["130051", "130052"],
    },
    "每日礼包": {"每日礼包": ["800010", "800011", "800012", "800013", "800014"]},
    "存钱罐":   {"存钱罐": ["280002", "280004", "280005"]},
    "拜访礼包": {"拜访礼包": ["211046"]},
    "装饰礼包": {"装饰礼包": ["211032", "211033", "211034"]},
    "节日周卡": {"节日周卡": ["2026101", "2026102", "2026103", "2026104"]},
}
DEEPSEA_FAM = {
    "开箱线": {
        "转盘连锁":   ["211022", "211024", "211026", "211028", "211030"],
        "藏宝图锚点": ["13021", "13022", "13023", "13024"],
    },
    "大富翁线": {
        "大富翁成就礼包": ["2801001", "2801002", "2801003", "2801004", "2801005", "2801006",
                           "2801007", "2801008", "2801009", "2801010", "2801011"],
        "许愿池":         ["1002001"],
        "大富翁罗盘连锁": ["207104", "207106", "207108", "207110", "207112"],
    },
    "通行证线": {
        "深海通行证": ["130035", "130046"],
        "航海通行证": ["130036", "130037"],
    },
    "每日礼包": {"每日礼包": ["800005", "800006", "800007", "800008", "800009"]},
    "存钱罐":   {"存钱罐": ["280001"]},
    "拜访礼包": {"拜访礼包": ["211020"]},
    "装饰礼包": {"装饰礼包": ["211016", "211017", "211018"]},
    "节日周卡": {"节日周卡": ["2026101", "2026102", "2026103", "2026104"]},
    "头像框礼包": {"头像框礼包": ["211019"]},
}

PERIODS = {
    "circus": {
        "name": "马戏节", "d0": "2026-07-31", "d6": "2026-08-06",
        "base_a": "2026-07-24", "base_b": "2026-07-30",
        "sf": G.SERVER_FILTER, "fam": CIRCUS_FAM, "nsrv": 87,
        # 时间上界：白名单含跨节日复用包（许愿池/周卡），必须卡窗口
        "guard": "o.created_at < TIMESTAMP '2026-08-14 08:00:00'",
    },
    "deepsea": {
        "name": "深海节", "d0": "2026-07-03", "d6": "2026-07-09",
        "base_a": "2026-06-26", "base_b": "2026-07-02",
        "sf": G.SERVER_FILTER_VAL, "fam": DEEPSEA_FAM, "nsrv": 59,
        "guard": "o.created_at < TIMESTAMP '2026-07-17 08:00:00'",
    },
}


def q(sql, limit=2000):
    rows = execute_sql(sql.strip().rstrip(";"), G.DATASOURCE)
    return rows[:limit] if rows else []


def case_sql(mapping):
    """mapping: {label: [iap_id,...]} -> SQL CASE"""
    whens = " ".join(f"WHEN '{i}' THEN '{lab}'" for lab, ids in mapping.items() for i in ids)
    return f"CASE o.iap_id {whens} ELSE '其他' END"


def all_ids(fam):
    out = []
    for subs in fam.values():
        for ids in subs.values():
            out.extend(ids)
    return sorted(set(out))


res = {}
for key, P in PERIODS.items():
    ids = all_ids(P["fam"])
    fest_pred = "(o.iap_id IN (" + ",".join(f"'{i}'" for i in ids) + f") AND {P['guard']})"
    win = G.utc_range_where(P["d0"], P["d6"])
    base = G.utc_range_where(P["base_a"], P["base_b"])
    sf = P["sf"]
    R = {"name": P["name"], "nsrv": P["nsrv"], "window": [P["d0"], P["d6"]],
         "baseline": [P["base_a"], P["base_b"]]}

    # 1) 窗口总览
    rows = q(f"""
    SELECT count(distinct o.user_id) payers,
           round(sum({G.REV_EXPR}),2) total_rev,
           round(sum(CASE WHEN {fest_pred} THEN {G.REV_EXPR} ELSE 0 END),2) fest_rev,
           count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {win} {sf}
    """)
    R["overall"] = rows[0] if rows else None

    # 2) 上线前 7 天基线（同服段、同长度）
    rows = q(f"""
    SELECT count(distinct o.user_id) payers, round(sum({G.REV_EXPR}),2) total_rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {base} {sf}
    """)
    R["baseline_agg"] = rows[0] if rows else None

    # 3) DAU（窗口内去重登录）
    lwin = win.replace("o.partition_date", "o.partition_date")
    rows = q(f"""
    SELECT count(distinct o.user_id) au
    FROM v1090.ods_user_login o
    WHERE {lwin} {sf}
    """)
    R["dau_uniq"] = int(rows[0]["au"]) if rows else None

    # 4) 族级：去重买家 + 流水（族内去重在库里做）
    fam_map = {fam: all_i for fam, subs in P["fam"].items()
               for all_i in [[i for ids in subs.values() for i in ids]]}
    cs = case_sql(fam_map)
    rows = q(f"""
    SELECT {cs} fam, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {win} AND {fest_pred} {sf}
    GROUP BY {cs}
    """, limit=200)
    R["families"] = {r["fam"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in rows}

    # 5) 子模块级
    sub_map = {sub: ids for subs in P["fam"].values() for sub, ids in subs.items()}
    cs2 = case_sql(sub_map)
    rows = q(f"""
    SELECT {cs2} m, count(distinct o.user_id) buyers, round(sum({G.REV_EXPR}),2) rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {win} AND {fest_pred} {sf}
    GROUP BY {cs2}
    """, limit=200)
    R["subs"] = {r["m"]: {"buyers": int(r["buyers"]), "rev": float(r["rev"] or 0)} for r in rows}

    # 6) 逐日节日流水 + 总流水 + 付费人数
    rows = q(f"""
    SELECT {G.UD} d, count(distinct o.user_id) payers,
           round(sum({G.REV_EXPR}),2) total_rev,
           round(sum(CASE WHEN {fest_pred} THEN {G.REV_EXPR} ELSE 0 END),2) fest_rev,
           count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {win} {sf}
    GROUP BY {G.UD} ORDER BY 1
    """, limit=64)
    R["daily"] = rows

    res[key] = R
    print(f"[ok] {P['name']}: fam={len(R['families'])} subs={len(R['subs'])} days={len(R['daily'])}")

json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("written", OUT)
