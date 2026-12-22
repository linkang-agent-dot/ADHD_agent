"""X3 万圣整体回归 · ground-truth 主取数（克隆周年 compute.py 换期）。
口径见同目录 口径统一.md。产出 gt.json（报告只读它）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute.py <本目录>
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
m.GDCONFIG_REF = "2d03ca25132"            # dev_festival 节日结束前最后一个提交（11-07 00:18 北京）
OUT = sys.argv[1]

REV = "o.pay_price"
VALID = "o.pay_status=1 AND o.actual_charge > 0"
SF = m.SERVER_FILTER                       # 万圣 W1 102 服清单
H0, H1 = "2026-10-16 08:00:00", "2026-11-07 08:00:00"   # 节日全窗（含开场前每日礼包；实际放行 15:46）
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-10-26 08:00:00' THEN 'S1' "
      "WHEN o.created_at < TIMESTAMP '2026-10-31 08:00:00' THEN 'S2' ELSE 'S3' END")

ids, mod = m.load_festival_packs()
# 白名单 10-20 起陆续并入非节日包（海誓之约 130192-4、誓约 4920xxx、金海 19079-93 / 1125xxx），只为让它们计累充，不是节日内容 ⇒ 剔出节日口径
# 820029 = 周年喝彩礼包，复用进万圣星光集结（X3NEW-3985 补白名单）⇒ 归星光集结
mod["820029"] = "星光集结"
DROPPED = sorted(p for p, v in mod.items() if v == m.HW_UNMAPPED_MODULE)
for p in DROPPED: mod.pop(p)
ids = [p for p in ids if p in mod]
# 补圈：开放扫描（compute_scan.py）发现的漏圈包在这里并入，模块写明
EXTRA = json.load(open(os.path.join(OUT, "extra_packs.json"), encoding="utf-8")) if os.path.exists(os.path.join(OUT, "extra_packs.json")) else {}
for p, md in EXTRA.items():
    mod[p] = md
    if p not in ids: ids.append(p)
LINE = {"万圣福箱·连锁": "福箱线", "万圣福箱·钥匙锚点": "福箱线", "福箱通行证": "福箱线",
        "船长的酒窖(猜酒杯)": "猜酒杯线", "船长的酒窖·朗姆酒券锚点": "猜酒杯线", "猜酒杯通行证": "猜酒杯线",
        "阿迪娜弹弹乐·连锁": "弹珠线", "阿迪娜弹弹乐·锚点": "弹珠线", "星光集结": "弹珠线",
        "巡航通行证": "大富翁线", "航海之路·成就礼包": "大富翁线", "航海之路·抽奖券": "大富翁线", "航海之路·罗盘连锁": "大富翁线", "航海之路·存钱罐": "大富翁线",
        "万圣魔女典藏(哈妮)": "外显直售", "亡灵花祭典藏(露娜)": "外显直售", "万圣魔女·哈妮(CP644)": "外显直售", "万圣之约": "外显直售", "万圣预购": "外显直售",
        "万圣每日礼包": "货架", "限时抢购": "货架", "许愿池": "货架", "万圣扭蛋机": "货架"}
for v in set(mod.values()):
    LINE.setdefault(v, "未归线")

def case(mp): return "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mp.items()) + " END"
def inl(a): return ",".join(f"'{x}'" for x in a)
HB = (f"FROM v1090.ods_user_order o WHERE {VALID} AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08' "
      f"AND o.created_at >= TIMESTAMP '{H0}' AND o.created_at < TIMESTAMP '{H1}' {SF}")
gt = {"meta": {"window": [H0, H1], "launch": m.LAUNCH_TS, "cfg_ref": m.GDCONFIG_REF, "n_packs": len(ids), "n_servers_list": m.N_SERVERS,
               "segments": {"S1": ["2026-10-16 08:00", "2026-10-26 08:00", "福箱·夜玫瑰"], "S2": ["2026-10-26 08:00", "2026-10-31 08:00", "猜酒杯"],
                            "S3": ["2026-10-31 08:00", "2026-11-07 08:00", "弹珠·阿迪娜"]}},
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
run("mod_all", f"""SELECT md, count(distinct uid) u, count(*) n, round(sum(r),0) rev, round(max(us),0) maxu FROM (
  SELECT md, uid, r, sum(r) OVER (PARTITION BY md, uid) us FROM (SELECT {AM} md, o.user_id uid, {REV} r {HB} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY md""")
LC = "CASE " + " ".join(f"WHEN md='{k}' THEN '{v}'" for k, v in LINE.items()) + " END"
run("line_all", f"""SELECT ln, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {LC} ln, uid, r FROM (SELECT {AM} md, o.user_id uid, {REV} r {HB} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY ROLLUP(ln)""")
# R 级（10-15 快照，累充兜底）
RJ = f"LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id"
HB_R = HB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
RC = m.RCLASS
run("r_total", f"""SELECT rb, count(distinct uid) payers, round(sum(r),0) rev, count(distinct CASE WHEN md IS NOT NULL THEN uid END) fbuyers,
  round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev FROM (SELECT {RC} rb, o.user_id uid, {REV} r, {AM} md {HB_R}) t GROUP BY ROLLUP(rb)""")
run("r_line", f"""SELECT rb, ln, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT rb, {LC} ln, uid, r FROM (SELECT {RC} rb, {AM} md, o.user_id uid, {REV} r {HB_R} AND o.iap_id IN ({inl(ids)})) a) t GROUP BY 1,2""")
# 集中度
for k, phx in (("conc_all", "'ALL'"), ("conc_phase", PH)):
    run(k, f"""SELECT ph, count(*) users, round(sum(s),0) rev,
      round(sum(CASE WHEN rk<=20 THEN s ELSE 0 END),0) top20, round(min(CASE WHEN rk<=20 THEN s END),0) top20_line,
      sum(CASE WHEN s>=585 THEN 1 ELSE 0 END) n585, round(sum(CASE WHEN s>=585 THEN s ELSE 0 END),0) r585,
      sum(CASE WHEN s>=800 THEN 1 ELSE 0 END) n800,
      sum(CASE WHEN s<50 THEN 1 ELSE 0 END) n_lt50, round(sum(CASE WHEN s<50 THEN s ELSE 0 END),0) r_lt50,
      round(approx_percentile(s,0.5),1) med
      FROM (SELECT ph, uid, s, row_number() OVER (PARTITION BY ph ORDER BY s DESC) rk FROM
        (SELECT {phx} ph, o.user_id uid, sum({REV}) s {HB} AND o.iap_id IN ({inl(ids)}) GROUP BY 1,2) a) b GROUP BY ph""")
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("OK packs", len(ids))
