"""X3 公会远航赛（cfg 109401）灰度/上线监控速看。
用法: python regatta_canary_monitor.py [--since "2026-10-29 07:00:00"] [--servers 1930,2370,2290,2430,2880,2950]
口径（北京时间，数仓=北京时间；iGame 开始 10-28 23:00 UTC = 10-29 07:00 北京，开赛 08:00 北京，--since 默认取开赛）:
- 登录 = ods_user_login 同窗同服去重（分母）。☠ activity_type='0' 是 PlayerActivityStart（eventId activity_start），
  10-29 实测它的 665 人和做任务的 44 人零重叠，不能当「收到活动/参加」用
- 做任务 = activity_type='20'（BIUserActivity.GuildRegattaTask，只在完成任务时打；attribute1 带 unionId/groupId/league/taskType/finalScore）
  报名、点参加没有打点 ⇒ 参加人数只能用「做过任务的人」近似
- 礼包 = ods_user_order pay_status=1，iap_id 939101 远航通行证 $9.99 / 939102 船长通行证 $29.99 / 939103 船长升级 $19.99
- 分母 = 同窗同服付费人数（任何 iap）
"""
import argparse, datetime, json, os, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("--since", default="2026-10-29 08:00:00")
ap.add_argument("--servers", default="1930,2370,2290,2430,2880,2950")
ap.add_argument("--log", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshots.jsonl"),
                help="每次跑完把汇总追加一行（看逐小时趋势）；传空串不写")
a = ap.parse_args()
snap = {"run_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "since": a.since, "servers": a.servers}
P = a.since[:10]
SV = ",".join(f"'{s}'" for s in a.servers.split(","))
A = f"v1090.ods_user_activity WHERE partition_date>='{P}' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' AND server_id IN ({SV})"
J = lambda k: f"json_extract_scalar(attribute1,'$.{k}')"

print("== 按服：登录人数(since) / 做任务人数 / 有分公会 / 任务数 / 积分")
q = f"""WITH r AS (SELECT CAST(server_id AS varchar) s, count(DISTINCT user_id) recv FROM v1090.ods_user_login
  WHERE partition_date>='{P}' AND created_at>=TIMESTAMP '{a.since}' AND CAST(server_id AS varchar) IN ({SV}) GROUP BY 1),
t AS (SELECT server_id s, count(DISTINCT user_id) tu, count(DISTINCT {J('unionId')}) un, count(*) tasks,
  sum(CAST({J('finalScore')} AS bigint)) sc FROM {A} AND activity_type='20' GROUP BY 1)
SELECT r.s, r.recv, coalesce(t.tu,0) tu, coalesce(t.un,0) un, coalesce(t.tasks,0) tasks, coalesce(t.sc,0) sc FROM r LEFT JOIN t ON r.s=t.s ORDER BY 1"""
tot = [0] * 5
for x in execute_sql(q, "TRINO_HF"):
    v = [x["recv"], x["tu"], x["un"], x["tasks"], x["sc"]]
    tot = [p + q_ for p, q_ in zip(tot, v)]
    print("%s  登录 %4d  做任务 %4d (%.0f%%)  有分公会 %3d  任务 %5d  积分 %8d" % (x["s"], *v[:1], v[1], 100.0 * v[1] / max(v[0], 1), *v[2:]))
print("合计  登录 %4d  做任务 %4d (%.0f%%)  有分公会 %3d  任务 %5d  积分 %8d" % (tot[0], tot[1], 100.0 * tot[1] / max(tot[0], 1), *tot[2:]))
snap.update(logins=tot[0], taskers=tot[1], unions=tot[2], tasks=tot[3], score=tot[4])
last = execute_sql(f"SELECT max(created_at_str) t FROM {A} AND activity_type='20'", "TRINO_HF")
snap["last_task_at"] = (last[0]["t"] or "")[:16] if last else ""
print("最新一条任务打点：%s（数仓有 ETL 延迟，看它判断数据新鲜度）" % snap["last_task_at"])

print("\n== 分组：每组有分公会数 / 跨了几个服（只看有任务打点的组）")
q = f"""SELECT {J('groupId')} g, {J('league')} lg, count(DISTINCT {J('unionId')}) un, count(DISTINCT server_id) sv,
  count(DISTINCT user_id) u, sum(CAST({J('finalScore')} AS bigint)) sc FROM {A} AND activity_type='20' GROUP BY 1,2 ORDER BY sc DESC"""
rows = execute_sql(q, "TRINO_HF")
print("有分的组 %d 个；每组有分公会数分布：%s" % (len(rows), sorted([r["un"] for r in rows], reverse=True)))
print("跨服组（有分公会来自≥2服）：%d 个" % sum(1 for r in rows if r["sv"] >= 2))
print("段位：%s" % sorted({r["lg"] for r in rows}))
snap.update(groups=len(rows), cross_groups=sum(1 for r in rows if r["sv"] >= 2),
            groups_2plus=sum(1 for r in rows if r["un"] >= 2))

print("\n== 任务类型 / 加成（finalScore vs baseScore）")
q = f"""SELECT {J('taskType')} tt, {J('contentClass')} cc, count(*) n, sum(CAST({J('baseScore')} AS bigint)) b, sum(CAST({J('finalScore')} AS bigint)) f
FROM {A} AND activity_type='20' GROUP BY 1,2 ORDER BY 1,2"""
bonus = {}
for x in execute_sql(q, "TRINO_HF"):
    pct = 100.0 * (x["f"] - x["b"]) / max(x["b"], 1)
    bonus[f"t{x['tt']}c{x['cc']}"] = round(pct, 1)
    print("taskType %s(1个人/2公会) class %s(1活跃/2导流/3消费)  %5d 次  基础分 %8d  实得 %8d  加成 %+.1f%%" % (
        x["tt"], x["cc"], x["n"], x["b"], x["f"], pct))
snap["bonus_pct"] = bonus

print("\n== 礼包（since %s 北京，6 服）" % a.since)
q = f"""WITH o AS (SELECT CAST(server_id AS varchar) s, user_id, iap_id, pay_price FROM v1090.ods_user_order
  WHERE pay_status=1 AND partition_date>='{P}' AND created_at>=TIMESTAMP '{a.since}' AND CAST(server_id AS varchar) IN ({SV}))
SELECT 'ALL' k, count(DISTINCT user_id) u, round(sum(pay_price),2) rev, count(*) n FROM o
UNION ALL SELECT CAST(iap_id AS varchar), count(DISTINCT user_id), round(sum(pay_price),2), count(*) FROM o WHERE CAST(iap_id AS varchar) IN ('939101','939102','939103') GROUP BY 1"""
packs = {}
for x in execute_sql(q, "TRINO_HF"):
    packs[x["k"]] = {"buyers": x["u"], "rev": x["rev"] or 0, "orders": x["n"]}
    print("%-7s 买家 %4d  金额 $%9.2f  单数 %4d" % (x["k"], x["u"], x["rev"] or 0, x["n"]))
snap["packs"] = packs

# 触达漏斗：数仓只有「完成任务」打点，前几步取线上服请求日志（Loki，info 级，按玩家去重）
#   进界面 = GuildRegattaGroupInfoReq（主界面 OnShown 必发）→ 点参加 = GuildRegattaJoinReq → 接任务 = GuildRegattaTaskOpReq op=0 → 完成任务 = 数仓 activity_type=20
#   ☠ Loki 单次查询跨度上限约 25h ⇒ 按 24h 分段；返回条数 = limit 视为截断并报警
import re, subprocess
LOGCLI = r"C:\Users\linkang\bin\logcli\logcli"
SEL = '{env="prod",module="PlayService",serverid=~"%s"}' % "|".join(a.servers.split(","))
def log_players(pattern, extra=""):
    t0 = datetime.datetime.strptime(a.since, "%Y-%m-%d %H:%M:%S") - datetime.timedelta(hours=9)   # 北京→UTC，并往前多取 1h 盖住预告期
    t_end = datetime.datetime.utcnow()
    users, truncated = set(), False
    while t0 < t_end:
        t1 = min(t0 + datetime.timedelta(hours=24), t_end)
        q = SEL + ' |= "ActivityMeta->%s"%s' % (pattern, extra)
        out = subprocess.run([LOGCLI, "query", "--addr", "http://47.254.84.111:3100", "--org-id", "1090-x3-9a0d24f0",
                              "--from", t0.strftime("%Y-%m-%dT%H:%M:%SZ"), "--to", t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
                              "--limit", "20000", "--quiet", q], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        lines = [l for l in out.splitlines() if l.strip()]
        truncated |= len(lines) >= 20000
        users |= set(re.findall(r"ServerPlayer\[(\d+)\]", out))
        t0 = t1
    return users, truncated
funnel = {}
for k, pat, ex in (("enter", "GuildRegattaGroupInfoReq", ""), ("join", "GuildRegattaJoinReq", ""),
                   ("accept", "GuildRegattaTaskOpReq", ' |= "\\"op\\":0"')):
    u, tr = log_players(pat, ex)
    funnel[k] = len(u)
    if tr:
        print("🔴 %s 日志条数到上限被截断，人数偏小" % k)
funnel["done"] = snap.get("taskers", 0)
snap["funnel"] = funnel
print("\n== 触达漏斗（人，开赛前 1h 起累计；前三步=线上服请求日志，完成=数仓）")
print("登录 %d → 进界面 %d (%.0f%%) → 点参加 %d (%.0f%%) → 接任务 %d (%.0f%%) → 完成任务 %d (%.0f%%)" % (
    snap.get("logins", 0), funnel["enter"], 100.0 * funnel["enter"] / max(snap.get("logins", 0), 1),
    funnel["join"], 100.0 * funnel["join"] / max(funnel["enter"], 1),
    funnel["accept"], 100.0 * funnel["accept"] / max(funnel["join"], 1),
    funnel["done"], 100.0 * funnel["done"] / max(funnel["accept"], 1)))
print("（各步比例 = 占上一步；日志是实时的、数仓晚约 1 小时，所以「完成」会偏低）")

if a.log:
    prev = None
    if os.path.exists(a.log):
        with open(a.log, encoding="utf-8") as f:
            lines = [l for l in f if l.strip()]
        prev = json.loads(lines[-1]) if lines else None
    with open(a.log, "a", encoding="utf-8") as f:
        f.write(json.dumps(snap, ensure_ascii=False) + "\n")
    if prev and prev.get("since") == snap["since"] and prev.get("servers") == snap["servers"]:
        print("\n== 对比上次（%s）" % prev["run_at"])
        for k in ("logins", "taskers", "unions", "tasks", "score", "groups", "cross_groups", "groups_2plus"):
            print("%-13s %8s → %8s" % (k, prev.get(k), snap.get(k)))
        for k in ("enter", "join", "accept"):
            print("funnel.%-7s %8s → %8s" % (k, (prev.get("funnel") or {}).get(k), funnel.get(k)))
