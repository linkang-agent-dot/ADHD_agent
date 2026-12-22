# -*- coding: utf-8 -*-
"""X3 万圣预购连锁（AO 106910 → ChainPack 860，付费档只有 19400 $99.99）逐人取数 → gt_<tag>.json。
口径沿用 KB/产出-数据分析/X3_万圣节_开场三天复盘_20261019 与 X3_万圣节_累充超R转化_20261022（未自创）：
  - R 级 = 开场前一天 dl_user_rlevel_all_info 快照（预购 10-19 开 ⇒ 10-18 快照），快照外的付费玩家单列「快照外」
  - 收入 = sum(pay_price)，pay_status=1 AND actual_charge>0（剔测试单）
  - 节日 SKU = import skills/x3-festival-monitor/x3_halloween_daily.py 的 load_festival_packs()（含 19400）
本案专属（见 README §一）：
  - 服段 = probe.json 里 106910 有实例的 82 服（W1 102 服里 20 服 10-19 12:14 已合服，早于预购放行）
  - 窗口 L = 预购首个参与时刻 2026-10-19 21:15:21（iGame 审批放行；实例 startTime 08:00 只决定免费档解锁）；
    E = 数仓订单最新时刻（或命令行传入 'YYYY-MM-DD HH:MM:SS'）
  - 对照窗口 PRE = 万圣开场 10-16 15:46 → L（预购未开时，同一批人的节日花费），用于「新增 vs 分流」方向判断
用法：python compute.py                       # E = 数据最新
      python compute.py "2026-10-26 08:00:00" # 指定截止（D7 解锁后复跑等）
"""
import sys, json, importlib.util, datetime as dt, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)

D = os.path.dirname(os.path.abspath(__file__))
FEST_L = "2026-10-16 15:46:00"     # 万圣开场（审批放行）
L = "2026-10-19 21:15:21"          # 预购放行（probe.json first_seen_min）
INST_START = "2026-10-19 08:00:00" # 预购实例 startTime（免费档解锁基准）
RL_DATE = "2026-10-18"
PAID = ["19400"]
FREE = {"19403": 72, "19401": 168, "19402": 288}            # PackList 下标 1..3 的 h 值（ChainPack 860 CustomParameters 9|0|72|168|288）
FUBOX_CHAIN = ["212002", "212004", "212006", "212008", "212010", "212012"]   # ChainPack 716 付费档
FUBOX_KEY = [str(i) for i in range(130086, 130091)]                          # 万圣夜钥匙锚点
FUBOX_BP = ["130084", "130085"]                                              # 福箱通行证
q = lambda xs: ",".join(f"'{x}'" for x in xs)

probe = json.load(open(os.path.join(D, "probe.json"), encoding="utf-8"))
SRV = sorted({r["server_id"] for r in probe["inst"]}, key=int)
mx = execute_sql("SELECT CAST(max(created_at) AS varchar) m FROM v1090.ods_user_order WHERE partition_date>='2026-10-21'", "TRINO_HF")[0]["m"][:19]
E = sys.argv[1] if len(sys.argv) > 1 else mx
tag = "now" if len(sys.argv) == 1 else E[:13].replace(" ", "_").replace(":", "")
hours = (dt.datetime.strptime(E, "%Y-%m-%d %H:%M:%S") - dt.datetime.strptime(L, "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
fest = sorted(set(hw.load_festival_packs()[0]) | set(PAID))
FU = FUBOX_CHAIN + FUBOX_KEY + FUBOX_BP

sql = f"""
WITH rl AS (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{RL_DATE}' GROUP BY 1),
o AS (
  SELECT user_id, server_id, iap_id, pay_price p, created_at t,
         CASE WHEN created_at >= TIMESTAMP '{L}' THEN 1 ELSE 0 END w,
         CASE WHEN iap_id IN ({q(fest)}) THEN 1 ELSE 0 END f,
         CASE WHEN iap_id IN ({q(PAID)}) THEN 1 ELSE 0 END pr,
         CASE WHEN iap_id IN ({q(FUBOX_CHAIN)}) THEN 1 ELSE 0 END fc,
         CASE WHEN iap_id IN ({q(FU)}) THEN 1 ELSE 0 END fu
  FROM v1090.ods_user_order
  WHERE partition_date >= '2026-10-16' AND pay_status=1 AND actual_charge>0
    AND created_at >= TIMESTAMP '{FEST_L}' AND created_at < TIMESTAMP '{E}'
    AND server_id IN ({q(SRV)})),
u AS (
  SELECT user_id, max(server_id) sid,
    sum(p*w) rev, sum(p*w*f) frev, sum(p*w*pr) prev_, sum(p*w*fc) fcrev, sum(p*w*fu) furev, sum(w*pr) n_pre,
    sum(p*(1-w)) rev0, sum(p*(1-w)*f) frev0, sum(p*(1-w)*fc) fcrev0, sum(p*(1-w)*fu) furev0,
    CAST(min(CASE WHEN pr=1 THEN t END) AS varchar) t_buy
  FROM o GROUP BY 1),
cl AS (
  SELECT user_id,
    CAST(min(CASE WHEN reason_sub_id='19403' THEN created_at END) AS varchar) t_d3,
    CAST(min(CASE WHEN reason_sub_id='19401' THEN created_at END) AS varchar) t_d7,
    CAST(min(CASE WHEN reason_sub_id='19402' THEN created_at END) AS varchar) t_d12,
    CAST(min(CASE WHEN reason_sub_id='19400' AND asset_id='Item_81001' THEN created_at END) AS varchar) t_skin
  FROM v1090.ods_user_asset
  WHERE partition_date >= '2026-10-19' AND change_type='1' AND reason_id='buy_gift'
    AND reason_sub_id IN ('19400','19403','19401','19402') AND created_at < TIMESTAMP '{E}' GROUP BY 1),
sk AS (SELECT user_id, array_join(array_agg(DISTINCT reason_id || ':' || COALESCE(reason_sub_id,'')), ',') skin_reasons
       FROM v1090.ods_user_asset WHERE partition_date >= '2026-10-16' AND change_type='1' AND asset_id='Item_81001' GROUP BY 1),
lg AS (SELECT user_id, CAST(max(created_at) AS varchar) last_login FROM v1090.ods_user_login
       WHERE partition_date >= '2026-10-21' AND created_at < TIMESTAMP '{E}' GROUP BY 1)
SELECT u.user_id, u.sid, COALESCE(rl.rlevel,'none') rlevel,
  u.rev, u.frev, u.prev_ pre_rev, u.fcrev, u.furev, u.n_pre, u.rev0, u.frev0, u.fcrev0, u.furev0, u.t_buy,
  cl.t_d3, cl.t_d7, cl.t_d12, cl.t_skin, sk.skin_reasons,
  CASE WHEN u.n_pre>0 THEN lg.last_login END last_login
FROM u LEFT JOIN rl ON u.user_id=rl.user_id LEFT JOIN cl ON u.user_id=cl.user_id
LEFT JOIN sk ON u.user_id=sk.user_id LEFT JOIN lg ON u.user_id=lg.user_id
"""
rows = execute_sql(sql, "TRINO_HF")
print(f"rows={len(rows)}  (= 82 服 {FEST_L}→{E} 期间付过费的人；窗口付费人 = rev>0)")
if len(rows) >= 50000: raise SystemExit("可能被 50000 行截断，按 user_id 分片重跑")
# 免费档 / 皮肤领取：全量（不限付费人表，防漏）
claims_all = execute_sql(f"""SELECT reason_sub_id, asset_id, count(DISTINCT user_id) u FROM v1090.ods_user_asset
  WHERE partition_date>='2026-10-16' AND change_type='1' AND created_at < TIMESTAMP '{E}'
    AND (reason_sub_id IN ('19400','19403','19401','19402') OR asset_id='Item_81001') GROUP BY 1,2""", "TRINO_HF")
meta = dict(L=L, E=E, hours=round(hours, 2), fest_L=FEST_L, inst_start=INST_START, rl_date=RL_DATE, n_servers=len(SRV),
            servers=SRV, free_unlock={k: (dt.datetime.strptime(INST_START, "%Y-%m-%d %H:%M:%S") + dt.timedelta(hours=h)).strftime("%Y-%m-%d %H:%M")
                                      for k, h in FREE.items()},
            n_fest_skus=len(fest), run_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), data_max_order=mx)
fn = os.path.join(D, f"gt_{tag}.json")
json.dump(dict(meta=meta, rows=rows, claims_all=claims_all), open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", fn, meta["hours"], "h")
