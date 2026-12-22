# -*- coding: utf-8 -*-
r"""复核两点（2026-11-02 用户要求再确认）：① $100–400 段万圣比周年有没有改善 ② $800 累充到底起了什么作用。
与 compute.py 的区别：**全部 R 级**（含中R/小R/未分级），并提供两节日**共同服段**口径。
窗口：两节日都取开场后 H 小时（默认 280h=1 期 12 天）；万圣 10-16 15:46，周年 09-04 08:00。
花费口径：累充白名单花费（万圣=AO100661 白名单；周年=周年节日 SKU，同 compute.py）。分母=窗口内有付费的玩家。
用法: python -X utf8 verify_ladder_allR.py [小时=280] [--common] [--phase2 二期 vs 一期 vs 周年D12 同时长]
"""
import sys, re, importlib.util
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec2 = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(hw)
import subprocess, csv, io

H = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else 280.0
SEC = int(H * 3600)


def wl_of(ao):
    raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/master:gdconfig/tsv/ActvOnline__ActvOnline.tsv"],
                         capture_output=True).stdout.decode("utf-8")
    for r in csv.reader(io.StringIO(raw), delimiter="\t"):
        if r and r[0] == ao:
            return [p for p in r[49].split("|") if p]


q = lambda ids: ",".join(f"'{p}'" for p in ids)
SRV_HW = re.findall(r"IN \(([0-9, ]+)\)", hw.SERVER_FILTER)[0].replace(" ", "")
SRV_AN = re.findall(r"IN \(([0-9, ]+)\)", hw.SERVER_FILTER_VAL)[0].replace(" ", "")
COMMON = ",".join(sorted(set(SRV_HW.split(",")) & set(SRV_AN.split(",")), key=int))
use_common = "--common" in sys.argv
FS = [dict(name="万圣", L="2026-10-16 15:46:00", rl="2026-10-15", srv=COMMON if use_common else SRV_HW, wl=f"o.iap_id IN ({q(wl_of('100661'))})"),
      dict(name="周年", L="2026-09-04 08:00:00", rl="2026-09-03", srv=COMMON if use_common else SRV_AN, wl=hw.BENCHMARK_FEST_PRED)]
if "--phase2" in sys.argv:  # 2026-11-02：2 期（阿迪娜私密，AO100660，10-28 08:00 北京起）vs 1 期同时长 vs 周年同节日日序（D12=09-16 08:00）
    FS = [dict(name="2期阿迪娜", L="2026-10-28 08:00:00", rl="2026-10-27", srv=COMMON if use_common else SRV_HW, wl=f"o.iap_id IN ({q(wl_of('100660'))})"),
          dict(name="1期夜玫瑰", L="2026-10-16 15:46:00", rl="2026-10-15", srv=COMMON if use_common else SRV_HW, wl=f"o.iap_id IN ({q(wl_of('100661'))})"),
          dict(name="周年D12起", L="2026-09-16 08:00:00", rl="2026-09-15", srv=COMMON if use_common else SRV_AN, wl=hw.BENCHMARK_FEST_PRED)]
TH = [50, 100, 200, 300, 400, 500, 600, 700, 800, 1000]
LV = [("all", "全部"), ("chaoR", "超R"), ("daR", "大R"), ("zhongR", "中R"), ("xiaoR", "小R")]
res = {}
for F in FS:
    L = F["L"]
    PD = f"partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar)"
    W = f"created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{SEC}' SECOND"
    ge = ", ".join(f"sum(CASE WHEN s>={t} THEN 1 ELSE 0 END) g{t}" for t in TH)
    sql = f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}'),
o AS (SELECT o.user_id u, sum(o.pay_price) tot, sum(CASE WHEN {F['wl']} THEN o.pay_price ELSE 0 END) s
  FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.{PD} AND o.{W}
  AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1)
SELECT COALESCE(rl.rlevel,'none') r, count(*) n, {ge},
  sum(CASE WHEN s>=700 AND s<800 THEN 1 ELSE 0 END) b78, sum(CASE WHEN s>=800 AND s<900 THEN 1 ELSE 0 END) b89
FROM o LEFT JOIN rl ON rl.user_id=o.u GROUP BY 1"""
    rows = execute_sql(sql, "TRINO_HF") or []
    agg = {}
    for k, _ in LV:
        rs = rows if k == "all" else [x for x in rows if x["r"] == k]
        agg[k] = {c: sum(int(x[c] or 0) for x in rs) for c in ["n", "b78", "b89"] + [f"g{t}" for t in TH]}
    res[F["name"]] = agg

print(f"窗口=开场后 {H:.0f}h · 服段={'两节日共同服' if use_common else '各自部署服'} · 花费=累充白名单花费 · 分母=有付费玩家")
for k, lab in LV:
    print(f"\n## {lab}\n门槛 | " + " | ".join(f"${t}" for t in TH))
    for f in [F["name"] for F in FS]:
        a = res[f][k]; n = a["n"]
        print(f"{f} 占付费% (n={n}) | " + " | ".join(f"{a[f'g{t}']/n*100:.1f}%" if n else "-" for t in TH))
        print(f"{f} 逐级 | - | " + " | ".join(f"{a[f'g{TH[i]}']/a[f'g{TH[i-1]}']*100:.0f}%" if a[f'g{TH[i-1]}'] else "-" for i in range(1, len(TH))))
    for f in [F["name"] for F in FS]:
        a = res[f][k]
        print(f"{f} $700-799 / $800-899 人数: {a['b78']} / {a['b89']}")
