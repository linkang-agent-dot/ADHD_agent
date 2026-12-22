# -*- coding: utf-8 -*-
"""X3 万圣节日总累充（万圣挚礼 1 期 AO100661，$800→夜玫瑰私密 5304204）超R/大R 转化取数。
口径沿用 KB/产出-数据分析/X3_万圣节_开场三天复盘_20261019/README.md：
  - 万圣 W1 102 服、开场 2026-10-16 15:46 北京；周年 96 服、09-04 08:00；按开场后 H 小时对齐
  - R 级 = 各自开场前一天 dl_user_rlevel_all_info 快照（chaoR=超R, daR=大R）
  - 节日 SKU / 服段 / 周年 SKU 全部 import 自 skills/x3-festival-monitor/x3_halloween_daily.py
新增：累充进度 = 积分 round(pay_price×10) 累计（实测 8000 分=$799.55~799.70 即可领，claim 与达成逐人对上）；AO100661 的 RechargePointPackWhitelist（origin/master 现读，Count 8000 = $800）；
      收入 = sum(pay_price) pay_status=1 AND actual_charge>0（剔测试单）。
用法：python compute.py [小时数，默认 144=6 个完整 24h] [--to-now]
产出：gt_<H>h.json（每人一行明细 + 汇总在 summarize.py 里算）
"""
import sys, re, json, csv, io, subprocess, importlib.util, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql

OUT = r"C:\ADHD_agent\KB\产出-数据分析\X3_万圣节_累充超R转化_20261022"
CFG_REF = "origin/master"      # 线上配置；白名单 120→127 的差异只是猜酒杯 920111-117（未上线），不影响
TOTAL_RECHARGE_AO = "100661"   # 1 期夜玫瑰；2 期 100660 阿迪娜 10-28 起

def wl_of(ao):
    raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", f"{CFG_REF}:gdconfig/tsv/ActvOnline__ActvOnline.tsv"],
                         capture_output=True).stdout.decode("utf-8")
    for r in csv.reader(io.StringIO(raw), delimiter="\t"):
        if r and r[0] == ao:
            return [p for p in r[49].split("|") if p]
    raise SystemExit(f"AO {ao} not found")

H = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else 144.0
mx = execute_sql("SELECT max(created_at) m FROM v1090.ods_user_order WHERE partition_date>='2026-10-21'", "TRINO_HF")[0]["m"][:19]
if "--to-now" in sys.argv:
    H = (dt.datetime.strptime(mx, "%Y-%m-%d %H:%M:%S") - dt.datetime(2026, 10, 16, 15, 46)).total_seconds() / 3600
SEC = int(H * 3600)

hp = sorted(set(hw.load_festival_packs()[0]))
wl = wl_of(TOTAL_RECHARGE_AO)
q = lambda ids: ",".join(f"'{p}'" for p in ids)
SRV_HW = re.findall(r"IN \(([0-9, ]+)\)", hw.SERVER_FILTER)[0]
SRV_AN = re.findall(r"IN \(([0-9, ]+)\)", hw.SERVER_FILTER_VAL)[0]
COMMON = sorted(set(SRV_HW.replace(" ", "").split(",")) & set(SRV_AN.replace(" ", "").split(",")), key=int)
SEDNA = "o.iap_id IN (SELECT iap_id FROM v1090.dim_iap WHERE iap_id_name LIKE '%塞德娜%')"

FS = [
    dict(name="万圣", L="2026-10-16 15:46:00", rl="2026-10-15", srv=SRV_HW,
         fest=f"o.iap_id IN ({q(hp)})", wl=f"o.iap_id IN ({q(wl)})",
         skin="('Item_5304204')", claim_ao=TOTAL_RECHARGE_AO),
    dict(name="周年", L="2026-09-04 08:00:00", rl="2026-09-03", srv=SRV_AN,
         fest=hw.BENCHMARK_FEST_PRED, wl=hw.BENCHMARK_FEST_PRED,   # 周年累充 100601 白名单 = 周年节日 SKU（同一份）
         skin="('Item_5304302')", claim_ao=None),
]

def run(F):
    L = F["L"]
    PD = f"partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar)"
    W = f"created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{SEC}' SECOND"
    claim = (f"""SELECT user_id, min(created_at) tcl FROM v1090.ods_user_activity_result WHERE {PD} AND {W}
               AND json_extract_scalar(attribute1,'$.activityCfgID')='{F['claim_ao']}' GROUP BY 1"""
             if F["claim_ao"] else "SELECT CAST(NULL AS varchar) user_id, CAST(NULL AS timestamp) tcl WHERE false")
    sql = f"""
WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}' AND rlevel IN ('chaoR','daR')),
act AS (SELECT user_id, max(server_id) sid FROM v1090.ods_user_login WHERE {PD} AND {W} AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1),
o AS (SELECT o.user_id, o.server_id, o.created_at, o.order_id, o.pay_price p,
        CASE WHEN {F['fest']} THEN 1 ELSE 0 END f, CASE WHEN {F['wl']} THEN 1 ELSE 0 END w, CASE WHEN {SEDNA} THEN 1 ELSE 0 END s
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.{PD} AND o.{W}
        AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) AND o.user_id IN (SELECT user_id FROM rl)),
cum AS (SELECT user_id, created_at, sum(round(p*10)) OVER (PARTITION BY user_id ORDER BY created_at, order_id ROWS UNBOUNDED PRECEDING) c FROM o WHERE w=1),
reach AS (SELECT user_id, min(CASE WHEN c>=200 THEN created_at END) t20, min(CASE WHEN c>=8000 THEN created_at END) t800,
          min(CASE WHEN c>=8000 THEN c END)/10.0 c800 FROM cum GROUP BY 1),
od AS (SELECT user_id, max(server_id) sid, sum(p) rev, sum(p*f) frev, sum(p*w) wrev, sum(round(p*10)*w)/10.0 wpts, sum(round(p*10)*f)/10.0 fpts, sum(p*s) srev, count(*) n FROM o GROUP BY 1),
sk AS (SELECT user_id, min(created_at) tsk, array_join(array_agg(DISTINCT reason_id), ',') rs FROM v1090.ods_user_asset
       WHERE {PD} AND {W} AND asset_id IN {F['skin']} AND change_type='1' GROUP BY 1),
cl AS ({claim}),
u AS (SELECT user_id FROM act UNION SELECT user_id FROM od)
SELECT u.user_id, rl.rlevel, COALESCE(od.sid, act.sid) sid, CASE WHEN act.user_id IS NOT NULL THEN 1 ELSE 0 END active,
  COALESCE(od.rev,0) rev, COALESCE(od.frev,0) frev, COALESCE(od.wrev,0) wrev, COALESCE(od.wpts,0) wpts, COALESCE(od.fpts,0) fpts, COALESCE(od.srev,0) srev,
  CAST(reach.t20 AS varchar) t20, CAST(reach.t800 AS varchar) t800, reach.c800,
  CAST(sk.tsk AS varchar) tsk, sk.rs, CAST(cl.tcl AS varchar) tcl
FROM u JOIN rl ON u.user_id=rl.user_id LEFT JOIN act ON u.user_id=act.user_id LEFT JOIN od ON u.user_id=od.user_id
LEFT JOIN reach ON u.user_id=reach.user_id LEFT JOIN sk ON u.user_id=sk.user_id LEFT JOIN cl ON u.user_id=cl.user_id
"""
    rows = execute_sql(sql, "TRINO_HF")
    print(f"{F['name']}: {len(rows)} rows (超R+大R 窗口活跃∪付费)")
    return rows

res = dict(meta=dict(hours=H, data_max=mx, cfg_ref=CFG_REF, ao=TOTAL_RECHARGE_AO, wl_n=len(wl), fest_hw_n=len(hp),
                     common_servers=COMMON, n_srv_hw=len(SRV_HW.split(",")), n_srv_an=len(SRV_AN.split(",")),
                     run_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                     wl_minus_fest=sorted(set(wl) - set(hp)), fest_minus_wl=sorted(set(hp) - set(wl))))
for F in FS:
    res[F["name"]] = run(F)
fn = OUT + "\\" + f"gt_{'tonow' if '--to-now' in sys.argv else int(H)}h.json"
json.dump(res, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", fn, "H=%.2f" % H, "data_max", mx)
