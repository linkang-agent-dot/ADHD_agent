"""X3 周年庆整体回归 · ground-truth 取数。
口径见同目录 口径统一.md。产出 gt.json（报告只读它）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute.py <本目录>
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]

# ---------- 口径 ----------
REV = "o.pay_price"                       # 收入=标价；测试单(actual_charge=0)在 WHERE 里剔
VALID = "o.pay_status=1 AND o.actual_charge > 0"
ANNIV_SF = m.SERVER_FILTER                # 96 服
CIRCUS_SF = m.SERVER_FILTER_VAL           # 马戏 87 服
A0, A1 = "2026-09-04 08:00:00", "2026-10-05 08:00:00"
C0, C1 = "2026-07-31 08:00:00", "2026-08-14 08:00:00"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1' "
      "WHEN o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' "
      "WHEN o.created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END")

ids, mod = m.load_festival_packs()
# 兜底桶拆回原线
mod.update({"130079": "寻宝券锚点", "130080": "寻宝券锚点", "130081": "寻宝券锚点", "130082": "寻宝券锚点", "130083": "寻宝券锚点",
            "207130": "大富翁罗盘连锁", "81323": "寻宝门票特惠", "81324": "寻宝门票特惠", "81325": "寻宝门票特惠",
            "13045": "弹珠锚点", "13046": "弹珠锚点", "13047": "弹珠锚点", "13048": "弹珠锚点", "13049": "弹珠锚点",
            "13034": "扭蛋券礼包", "13035": "扭蛋券礼包", "13036": "扭蛋券礼包", "13037": "扭蛋券礼包", "13038": "扭蛋券礼包"})  # 10-08 补：常驻高级扭蛋券包只在扭蛋开放期成交  # 10-08 开放扫描补：庆典弹珠锚点不在累充白名单
for p in ("13034", "13035", "13036", "13037", "13038", "81323", "81324", "81325", "13045", "13046", "13047", "13048", "13049"):
    if p not in ids: ids.append(p)
LINE = {"开箱豪礼连锁": "开箱线", "钥匙锚点": "开箱线", "福箱通行证": "开箱线",
        "巡游通行证": "大富翁线", "大富翁成就礼包": "大富翁线", "大富翁罗盘连锁": "大富翁线", "存钱罐": "大富翁线", "航海抽奖券": "大富翁线",
        "弹珠直购连锁": "弹珠线", "星光巡演BP": "弹珠线", "弹珠锚点": "弹珠线", "扭蛋券礼包": "扭蛋线", "挖孔寻宝": "挖孔线",
        "寻宝豪礼阶梯": "寻宝线(外圈内圈)", "寻宝门票特惠": "寻宝线(外圈内圈)", "寻宝券锚点": "寻宝线(外圈内圈)",
        "每日礼包": "货架", "限时抢购": "货架", "节日周卡": "货架", "拜访礼包": "货架", "装饰礼包": "货架", "许愿池": "货架", "皮肤礼包": "皮肤直售"}
c_ids = [p.strip("'") for p in m._CIRCUS_PACKS.split(",")]
c_mod = {p: m.module_of(p, {}) for p in c_ids}

def case(mp):
    return "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mp.items()) + " END"
def inl(a): return ",".join(f"'{x}'" for x in a)

def base(t0, t1, sf, pdate):
    return (f"FROM v1090.ods_user_order o WHERE {VALID} AND o.partition_date BETWEEN '{pdate[0]}' AND '{pdate[1]}' "
            f"AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {sf}")
AB = base(A0, A1, ANNIV_SF, ("2026-09-03", "2026-10-06"))
CB = base(C0, C1, CIRCUS_SF, ("2026-07-30", "2026-08-15"))
RC = m.RCLASS  # 快照优先+累充兜底
gt = {"meta": {"anniv_window": [A0, A1], "circus_window": [C0, C1], "anniv_packs": len(ids), "circus_packs": len(c_ids)}, "mod_line": LINE}

def run(key, sql, lim=20000):
    rows = m.query(sql, lim); gt[key] = rows
    print(key, len(rows)); assert len(rows) < lim, key + " 截断"

AM, CM = case(mod), case(c_mod)
# Q1 分期总盘
run("phase", f"""SELECT ph, count(distinct uid) payers, round(sum(r),0) rev,
  count(distinct CASE WHEN md IS NOT NULL THEN uid END) fbuyers, round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev
  FROM (SELECT {PH} ph, o.user_id uid, {REV} r, {AM} md {AB}) t GROUP BY ROLLUP(ph)""")
# Q2 单包×分期
run("pack_phase", f"""SELECT {PH} ph, o.iap_id pid, count(distinct o.user_id) u, count(*) n, round(sum({REV}),2) rev
  {AB} AND o.iap_id IN ({inl(ids)}) GROUP BY 1,2""")
# Q3 模块×分期 去重买家 + 每人max
run("mod_phase", f"""SELECT ph, md, count(distinct uid) u, count(*) n, round(sum(r),0) rev, round(max(us),0) maxu FROM (
  SELECT ph, md, uid, r, sum(r) OVER (PARTITION BY ph, md, uid) us FROM (SELECT {PH} ph, {AM} md, o.user_id uid, {REV} r {AB} AND o.iap_id IN ({inl(ids)})) a) t
  GROUP BY ROLLUP(ph, md)""")
run("mod_all", f"""SELECT md, count(distinct uid) u, count(*) n, round(sum(r),0) rev FROM (SELECT {AM} md, o.user_id uid, {REV} r {AB} AND o.iap_id IN ({inl(ids)})) t GROUP BY md""")
# Q4 R级（09-03 快照）
RJ = f"LEFT JOIN {m.rl_join('2026-09-03')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON o.user_id=lt.user_id"
AB_R = AB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
run("r_total", f"""SELECT rb, count(distinct uid) payers, round(sum(r),0) rev, count(distinct CASE WHEN md IS NOT NULL THEN uid END) fbuyers,
  round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev FROM (SELECT {RC} rb, o.user_id uid, {REV} r, {AM} md {AB_R}) t GROUP BY rb""")
run("r_mod", f"""SELECT rb, md, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {RC} rb, {AM} md, o.user_id uid, {REV} r {AB_R} AND o.iap_id IN ({inl(ids)})) t GROUP BY 1,2""")
# Q5 集中度（每人节日花费分档，分期+全程）
for k, phx in (("conc_all", "'ALL'"), ("conc_phase", PH)):
    run(k, f"""SELECT ph, count(*) users, round(sum(s),0) rev,
      round(sum(CASE WHEN rk<=20 THEN s ELSE 0 END),0) top20, round(min(CASE WHEN rk<=20 THEN s END),0) top20_line,
      sum(CASE WHEN s>=585 THEN 1 ELSE 0 END) n585, round(sum(CASE WHEN s>=585 THEN s ELSE 0 END),0) r585,
      sum(CASE WHEN s<50 THEN 1 ELSE 0 END) n_lt50, round(sum(CASE WHEN s<50 THEN s ELSE 0 END),0) r_lt50,
      round(approx_percentile(s,0.5),1) med
      FROM (SELECT ph, uid, s, row_number() OVER (PARTITION BY ph ORDER BY s DESC) rk FROM
        (SELECT {phx} ph, o.user_id uid, sum({REV}) s {AB} AND o.iap_id IN ({inl(ids)}) GROUP BY 1,2) a) b GROUP BY ph""")
# Q6 马戏对照
run("c_total", f"""SELECT count(distinct o.user_id) payers, round(sum({REV}),0) rev,
  count(distinct CASE WHEN o.iap_id IN ({inl(c_ids)}) THEN o.user_id END) fbuyers,
  round(sum(CASE WHEN o.iap_id IN ({inl(c_ids)}) THEN {REV} ELSE 0 END),0) frev {CB}""")
run("c_mod", f"""SELECT md, count(distinct uid) u, count(*) n, round(sum(r),0) rev FROM (SELECT {CM} md, o.user_id uid, {REV} r {CB} AND o.iap_id IN ({inl(c_ids)})) t GROUP BY md""")
CB_R = CB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-07-30')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-07-30')} lt ON o.user_id=lt.user_id WHERE")
run("c_r_total", f"""SELECT rb, count(distinct uid) payers, round(sum(r),0) rev, count(distinct CASE WHEN f=1 THEN uid END) fbuyers,
  round(sum(CASE WHEN f=1 THEN r ELSE 0 END),0) frev FROM (SELECT {RC} rb, o.user_id uid, {REV} r, CASE WHEN o.iap_id IN ({inl(c_ids)}) THEN 1 ELSE 0 END f {CB_R}) t GROUP BY rb""")
run("c_conc", f"""SELECT count(*) users, round(sum(s),0) rev, round(sum(CASE WHEN rk<=20 THEN s ELSE 0 END),0) top20,
  sum(CASE WHEN s>=585 THEN 1 ELSE 0 END) n585, round(sum(CASE WHEN s>=585 THEN s ELSE 0 END),0) r585,
  sum(CASE WHEN s<50 THEN 1 ELSE 0 END) n_lt50, round(sum(CASE WHEN s<50 THEN s ELSE 0 END),0) r_lt50, round(approx_percentile(s,0.5),1) med
  FROM (SELECT uid, s, row_number() OVER (ORDER BY s DESC) rk FROM (SELECT o.user_id uid, sum({REV}) s {CB} AND o.iap_id IN ({inl(c_ids)}) GROUP BY 1) a) b""")
gt["pack_module"] = mod; gt["circus_pack_module"] = c_mod
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("OK")
