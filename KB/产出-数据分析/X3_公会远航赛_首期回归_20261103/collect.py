"""远航赛首期回归 · 数仓取数（只读）。每条 SQL 结果原样落 raw/<name>.json。
Run: python -X utf8 collect.py [name ...]
窗口：10-29 07:00 ~ 11-03 08:00 北京（首期 iGame 15386 及正式池，期末 11-02 23:59:59 UTC）
"""
import json, sys, datetime as dt, concurrent.futures
from pathlib import Path
ROOT = Path(__file__).resolve().parent
MON = Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控")
CFG = json.loads((MON / "config/monitor.json").read_text(encoding="utf-8"))
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

BEGIN, END, POST = "2026-10-29 07:00:00", "2026-11-03 08:00:00", "2026-11-03 16:00:00"
BASE_B, BASE_E = "2026-10-22 00:00:00", "2026-10-29 00:00:00"
q = lambda v: ",".join("'%s'" % x for x in v)
SV, EX = q(CFG["servers"]), q(CFG["excluded_uids"])
def W(t, b, e):
    return (f"{t}.partition_date BETWEEN '{b[:10]}' AND '{e[:10]}' AND {t}.created_at>=TIMESTAMP '{b}' "
            f"AND {t}.created_at<TIMESTAMP '{e}' AND {t}.server_id IN ({SV}) AND {t}.user_id NOT IN ({EX})")
GD = "CAST(CAST(date_add('hour',-8,{c}) AS date) AS varchar)"  # 比赛日：北京 08:00 切天（UTC 0 点重置）
TASK = f"o.activity_type='20' AND json_extract_scalar(o.attribute1,'$.activityCfgID')='109401'"
J = lambda k: f"json_extract_scalar(o.attribute1,'$.{k}')"

SQL = {
 # 每人：所在服、按比赛日的登录日集合（含期后到 16:00）
 "u_login": f"SELECT o.user_id,max(o.server_id) sid,array_join(array_sort(array_agg(DISTINCT {GD.format(c='o.created_at')})),',') gdays FROM v1090.ods_user_login o WHERE {W('o',BEGIN,POST)} GROUP BY 1",
 # R 级快照（上线前一天）
 "u_rlevel": f"SELECT CAST(r.user_id AS varchar) user_id,max(r.rlevel) rlevel FROM v1090.dl_user_rlevel_all_info r WHERE r.game_cd=1090 AND r.partition_date='2026-10-28' AND CAST(r.user_id AS varchar) IN (SELECT DISTINCT CAST(o.user_id AS varchar) FROM v1090.ods_user_login o WHERE {W('o',BEGIN,END)}) GROUP BY 1",
 # 上线前累充（R 级兜底估档用）
 "u_ltv": f"SELECT o.user_id,sum(o.pay_price) usd FROM v1090.ods_user_order o WHERE o.partition_date<'2026-10-29' AND o.server_id IN ({SV}) AND o.pay_status=1 AND o.actual_charge>0 AND o.user_id IN (SELECT DISTINCT l.user_id FROM v1090.ods_user_login l WHERE {W('l',BEGIN,END)}) GROUP BY 1",
 # 每人任务：完成次数（个人/公会）、比赛日集合、最高个人分、段位、公会
 "u_task": f"SELECT o.user_id,count(*) n,count_if({J('taskType')}='1') n_personal,count_if({J('taskType')}<>'1') n_guild,array_join(array_sort(array_agg(DISTINCT {GD.format(c='o.created_at')})),',') gdays,max(TRY_CAST({J('personalScore')} AS bigint)) pscore,sum(TRY_CAST({J('finalScore')} AS bigint)) score,min({J('league')}) lg_min,max({J('league')}) lg_max,count(DISTINCT {J('unionId')}) n_union,max({J('unionId')}) union_id,max({J('groupId')}) group_id,count(DISTINCT o.activity_id) n_inst,CAST(min(o.created_at) AS varchar) first_ts,CAST(max(o.created_at) AS varchar) last_ts FROM v1090.ods_user_activity o WHERE {W('o',BEGIN,END)} AND {TASK} GROUP BY 1",
 # 每人每比赛日完成数（留存/日趋势/次数用尽判定）
 "u_task_day": f"SELECT o.user_id,{GD.format(c='o.created_at')} gday,count(*) n,max(TRY_CAST({J('personalScore')} AS bigint)) pscore FROM v1090.ods_user_activity o WHERE {W('o',BEGIN,END)} AND {TASK} GROUP BY 1,2",
 # 公会×组：公会总分（结算排名用）
 "g_score": f"SELECT o.activity_id,{J('groupId')} group_id,{J('unionId')} union_id,max(o.server_id) sid,min({J('league')}) league,count(DISTINCT o.user_id) players,count(*) n,sum(TRY_CAST({J('finalScore')} AS bigint)) score FROM v1090.ods_user_activity o WHERE {W('o',BEGIN,END)} AND {TASK} GROUP BY 1,2,3",
 # 订单：每人窗口内各 SKU、总付费；基线 7 天付费
 "u_order": f"SELECT o.user_id,sum(o.pay_price) usd,count_if(o.iap_id='939101') voyage,count_if(o.iap_id='939102') captain,count_if(o.iap_id='939103') upgrade,sum(CASE WHEN o.iap_id IN ('939101','939102','939103') THEN o.pay_price ELSE 0 END) regatta_usd,count_if(o.iap_id IN ('220001','220003','220004')) hero_book,count(DISTINCT o.order_id) orders,count(*) rows_,CAST(min(CASE WHEN o.iap_id IN ('939101','939102','939103') THEN o.created_at END) AS varchar) first_pass_ts FROM v1090.ods_user_order o WHERE {W('o',BEGIN,END)} AND o.pay_status=1 AND o.actual_charge>0 GROUP BY 1",
 "u_order_base": f"SELECT o.user_id,sum(o.pay_price) usd FROM v1090.ods_user_order o WHERE {W('o',BASE_B,BASE_E)} AND o.pay_status=1 AND o.actual_charge>0 GROUP BY 1",
 # 买次数钻石 / 领奖流水
 "u_gem": f"SELECT o.user_id,o.asset_id,o.change_type,count(*) rows_,sum(CAST(o.change_count AS bigint)) amt FROM v1090.ods_user_asset o WHERE {W('o',BEGIN,POST)} AND o.reason_id='guild_regatta' GROUP BY 1,2,3",
 "u_reward": f"SELECT o.user_id,count(DISTINCT o.created_at) claims,count(*) rows_,CAST(max(o.created_at) AS varchar) last_ts FROM v1090.ods_user_asset o WHERE {W('o',BEGIN,POST)} AND o.reason_id='guild_regatta_reward' AND o.change_type='1' GROUP BY 1",
 # 每人每任务配置完成数（任务类型 × R 级）
 "u_taskcfg": f"SELECT o.user_id,{J('taskCfgId')} task_id,{J('taskType')} owner,count(*) n,sum(TRY_CAST({J('finalScore')} AS bigint)) score FROM v1090.ods_user_activity o WHERE {W('o',BEGIN,END)} AND {TASK} GROUP BY 1,2,3",
}

def run(name):
    rows = execute_sql(SQL[name], "TRINO_HF")
    (ROOT / "raw" / f"{name}.json").write_text(json.dumps({"query": SQL[name], "queried_at": dt.datetime.now().isoformat(), "rows": rows}, ensure_ascii=False, default=str), encoding="utf-8")
    flag = "  ☠可能截断" if len(rows) >= 50000 else ""
    print(f"{name}: {len(rows)} rows{flag}", flush=True)

if __name__ == "__main__":
    names = sys.argv[1:] or list(SQL)
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for f in concurrent.futures.as_completed([ex.submit(run, n) for n in names]):
            try: f.result()
            except Exception as e: print("ERR", e, flush=True)
