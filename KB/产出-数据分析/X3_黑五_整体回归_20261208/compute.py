"""X3 黑五整体回归 · ground-truth 主取数（克隆万圣整体回归 compute.py 换期）。口径见同目录 口径统一.md。产出 gt.json（报告只读它）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute.py <本目录>
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
m.GDCONFIG_REF = "73b89b2822c"            # dev_festival 节日结束前最后一个提交（12-07 00:10 北京）
OUT = sys.argv[1]

REV = "o.pay_price"
VALID = "o.pay_status=1 AND o.actual_charge > 0"
SF = m.SERVER_FILTER                       # 黑五 W1 93 服清单
H0, H1 = "2026-11-13 08:00:00", "2026-12-07 08:00:00"
PD0, PD1 = "2026-11-12", "2026-12-08"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-11-23 08:00:00' THEN 'S1' "
      "WHEN o.created_at < TIMESTAMP '2026-11-30 08:00:00' THEN 'S2' ELSE 'S3' END")

ids, mod = m.load_festival_packs()
DROPPED = sorted(p for p, v in mod.items() if v == m.HW_UNMAPPED_MODULE)
for p in DROPPED: mod.pop(p)
ids = [p for p in ids if p in mod]
EXTRA = json.load(open(os.path.join(OUT, "extra_packs.json"), encoding="utf-8")) if os.path.exists(os.path.join(OUT, "extra_packs.json")) else {}
for p, md in EXTRA.items():
    mod[p] = md
    if p not in ids: ids.append(p)
LINE = {"黑五福箱·连锁": "福箱线", "黑五福箱·钥匙锚点": "福箱线", "福箱通行证": "福箱线",
        "深渊探宝(挖孔)": "挖孔线", "深渊探宝通行证": "挖孔线",
        "钓鱼大师": "钓鱼线",
        "星璃老虎机·连锁": "老虎机线", "星璃老虎机·锚点": "老虎机线", "星璃老虎机通行证": "老虎机线",
        "巡航通行证": "大富翁线", "航海之路·成就礼包": "大富翁线", "航海之路·抽奖券": "大富翁线", "航海之路·罗盘连锁": "大富翁线", "航海之路·存钱罐": "大富翁线",
        "黑天鹅典藏(克里斯塔尔)": "外显直售", "秋林宁芙典藏(爱莉希雅)": "外显直售", "黑五之约": "外显直售", "黑五预购": "外显直售", "黑金至尊直购": "外显直售",
        "黑五每日礼包": "常规货架", "限时抢购": "常规货架", "许愿池": "常规货架",  # 与万圣「货架」线同构（万圣另有扭蛋机）
        "3735黑五特惠": "特惠直购", "黑五省省卡": "特惠直购", "黑五团购": "特惠直购",  # 黑五新增，万圣无
        "双倍券礼包": "双倍券", "黑金鉴藏册": "集卡册",  # 黑五新增；12-08 用户指出原「货架」混了新增付费点，拆开
        "港湾之夜·宴席": "公会玩法"}
for v in set(mod.values()):
    LINE.setdefault(v, "未归线")

def case(mp): return "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mp.items()) + " END"
def inl(a): return ",".join(f"'{x}'" for x in a)
HB = (f"FROM v1090.ods_user_order o WHERE {VALID} AND o.partition_date BETWEEN '{PD0}' AND '{PD1}' "
      f"AND o.created_at >= TIMESTAMP '{H0}' AND o.created_at < TIMESTAMP '{H1}' {SF}")
gt = {"meta": {"window": [H0, H1], "cfg_ref": m.GDCONFIG_REF, "n_packs": len(ids), "n_servers_list": m.N_SERVERS,
               "segments": {"S1": ["2026-11-13 08:00", "2026-11-23 08:00", "福箱·艾琳娜"], "S2": ["2026-11-23 08:00", "2026-11-30 08:00", "钓鱼 + 挖孔·海妖"],
                            "S3": ["2026-11-30 08:00", "2026-12-07 08:00", "星璃老虎机"]}},
      "mod_line": LINE, "pack_module": mod, "dropped_nonfest_packs": DROPPED}

def run(key, sql, lim=20000):
    rows = m.query(sql, lim); gt[key] = rows
    print(key, len(rows)); assert len(rows) < lim, key + " 截断"

AM = case(mod)
run("phase", f"""SELECT ph, count(distinct uid) payers, round(sum(r),0) rev,
  count(distinct CASE WHEN md IS NOT NULL THEN uid END) fbuyers, round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev,
  count(distinct sv) nsv
  FROM (SELECT {PH} ph, o.user_id uid, o.server_id sv, {REV} r, {AM} md {HB}) t GROUP BY ROLLUP(ph)""")
run("pack_phase", f"""SELECT {PH} ph, o.iap_id pid, count(distinct o.user_id) u, count(*) n, round(sum({REV}),2) rev
  {HB} AND o.iap_id IN ({inl(ids)}) GROUP BY 1,2""")
run("mod_phase", f"""SELECT ph, md, count(distinct uid) u, count(*) n, round(sum(r),0) rev, round(max(us),0) maxu FROM (
  SELECT ph, md, uid, r, sum(r) OVER (PARTITION BY ph, md, uid) us FROM (SELECT {PH} ph, {AM} md, o.user_id uid, {REV} r {HB} AND o.iap_id IN ({inl(ids)})) a) t
  GROUP BY ROLLUP(ph, md)""")
run("mod_all", f"""SELECT md, count(distinct uid) u, count(*) n, round(sum(r),0) rev, round(max(us),0) maxu,
  count(distinct CASE WHEN k>1 THEN uid END) rep FROM (
  SELECT md, uid, r, sum(r) OVER (PARTITION BY md, uid) us, count(*) OVER (PARTITION BY md, uid) k FROM (SELECT {AM} md, o.user_id uid, {REV} r {HB} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY md""")
LC = "CASE " + " ".join(f"WHEN md='{k}' THEN '{v}'" for k, v in LINE.items()) + " END"
run("line_all", f"""SELECT ln, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {LC} ln, uid, r FROM (SELECT {AM} md, o.user_id uid, {REV} r {HB} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY ROLLUP(ln)""")
RJ = f"LEFT JOIN {m.rl_join('2026-11-12')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-11-12')} lt ON o.user_id=lt.user_id"
HB_R = HB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
RC = m.RCLASS
run("r_total", f"""SELECT rb, count(distinct uid) payers, round(sum(r),0) rev, count(distinct CASE WHEN md IS NOT NULL THEN uid END) fbuyers,
  round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev FROM (SELECT {RC} rb, o.user_id uid, {REV} r, {AM} md {HB_R}) t GROUP BY ROLLUP(rb)""")
run("r_line", f"""SELECT rb, ln, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT rb, {LC} ln, uid, r FROM (SELECT {RC} rb, {AM} md, o.user_id uid, {REV} r {HB_R} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY 1,2""")
run("r_mod", f"""SELECT rb, md, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {RC} rb, {AM} md, o.user_id uid, {REV} r {HB_R} AND o.iap_id IN ({inl(ids)})) a GROUP BY 1,2""")
for k, phx in (("conc_all", "'ALL'"), ("conc_phase", PH)):
    run(k, f"""SELECT ph, count(*) users, round(sum(s),0) rev,
      round(sum(CASE WHEN rk<=20 THEN s ELSE 0 END),0) top20, round(min(CASE WHEN rk<=20 THEN s END),0) top20_line,
      sum(CASE WHEN s>=1000 THEN 1 ELSE 0 END) n1000, round(sum(CASE WHEN s>=1000 THEN s ELSE 0 END),0) r1000,
      sum(CASE WHEN s<50 THEN 1 ELSE 0 END) n_lt50, round(sum(CASE WHEN s<50 THEN s ELSE 0 END),0) r_lt50,
      round(approx_percentile(s,0.5),1) med
      FROM (SELECT ph, uid, s, row_number() OVER (PARTITION BY ph ORDER BY s DESC) rk FROM
        (SELECT {phx} ph, o.user_id uid, sum({REV}) s {HB} AND o.iap_id IN ({inl(ids)}) GROUP BY 1,2) a) b GROUP BY ph""")
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("OK packs", len(ids), "dropped", len(DROPPED))
