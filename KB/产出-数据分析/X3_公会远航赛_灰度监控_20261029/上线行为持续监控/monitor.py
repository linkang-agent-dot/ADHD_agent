"""Three read-only regatta monitors; period-aware since 2026-12-21.

Run: python -X utf8 monitor.py                 (current period, resolved by period.py)
     python -X utf8 monitor.py --period 20261215   (a specific period, by Beijing start date)
Re-render without querying: python -X utf8 monitor.py --render <snapshot-dir>
Period, servers, baseline, product ids, task names and score thresholds come from
read-only config (git show origin/master) + warehouse; nothing per-period is hard-coded.
Each period writes to periods/<YYYYMMDD>/; the newest page is also copied to
远航赛监控_latest.html. The first-period files at ROOT (总览.html, state.json) are left as archive.
Credentials are read from the current user's environment/registry, never saved.
"""
import argparse
import concurrent.futures
import datetime as dt
import json
import logging
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TZ = dt.timezone(dt.timedelta(hours=8))
CFG = {}  # filled by main() from period.resolve(); kept as a module dict so helpers see it
OUT = ROOT  # per-period output folder, set by main()
LATEST = ROOT / "远航赛监控_latest.html"
NAMES = json.loads((ROOT / "config/item_names.json").read_text(encoding="utf-8"))
TASKS = json.loads((ROOT / "config/task_names.json").read_text(encoding="utf-8"))
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

FAMILIES = {
    "英雄养成": ["hero_level_up", "hero_skill_up", "hero_star_up", "hero_break", "hero_equip_upgrade", "hero_equip_season_enchantment_upgrade", "hero_fusion"],
    "船只养成": ["ship_assembly_upgrade_level_up", "ship_assembly_upgrade_star_up", "ship_assembly_skill_upgrade", "ship_equip_upgrade", "ship_upgrade_cost"],
    "海妖养成": ["mecha_level_upgrade", "mecha_skill_upgrade", "mecha_driver_upgrade", "mecha_driver_up_skill_cost", "mecha_skill_awaken_upgrade", "mecha_skill_awaken_unlock"],
    "城建科研": ["UpgradeBuilding", "UnlockBuilding", "tech_research"],
    "士兵养成": ["start_recruit_soldier", "soldier_enhance", "UpgradeSoldierEquip"],
    "加速": ["speed_up", "tech_speed_up_research", "FinishUpgradeBuilding", "finish_recruit_soldier", "speed_up_cure_soldier"],
}
PRODUCTS = {"远航通行证": ["939101"], "船长通行证": ["939102"], "船长升级": ["939103"], "英雄手册": ["220001", "220003", "220004"], "船只手册": ["220005", "220006"], "海妖手册": ["220007", "220008"]}
ACTIVITY = {"远航通行证", "船长通行证", "船长升级"}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def query(name, sql, out):
    rows = execute_sql(sql, "TRINO_HF")
    save(out / (name + ".json"), {"query": sql, "queried_at": dt.datetime.now(TZ).isoformat(), "rows": rows})
    if len(rows) >= 50000:
        raise RuntimeError(name + " reached the API cap; split before publishing")
    logging.info("%s: %d rows", name, len(rows))
    return rows


def quote(values):
    return ",".join("'" + str(v).replace("'", "''") + "'" for v in values)


def where(table, begin, end):
    return (f"{table}.partition_date BETWEEN '{begin[:10]}' AND '{end[:10]}' "
            f"AND {table}.created_at>=TIMESTAMP '{begin}' AND {table}.created_at<TIMESTAMP '{end}' "
            f"AND {table}.server_id IN ({quote(CFG['servers'])}) "
            f"AND {table}.user_id NOT IN ({quote(CFG['excluded_uids'])})")


def collect():
    now = dt.datetime.now(TZ)
    out = OUT / "snapshots" / now.strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True)
    # Include yesterday around midnight, before today's ETL partition arrives.
    today = (now-dt.timedelta(days=1)).strftime("%Y-%m-%d 00:00:00")
    until = now.strftime("%Y-%m-%d %H:%M:%S")
    wm_sql = " UNION ALL ".join(
        f"SELECT '{name}' source,CAST(max(o.created_at) AS varchar) latest FROM v1090.ods_user_{name} o WHERE "
        + where("o", today, until) for name in ["login", "order", "activity", "asset"])
    wm = query("watermarks", wm_sql, out)
    if len(wm) != 4 or any(not x["latest"] for x in wm):
        raise RuntimeError("Missing source watermark; retain the previous published reports")
    latest = [dt.datetime.fromisoformat(x["latest"]).replace(tzinfo=TZ) for x in wm]
    cutoff = min([now.replace(minute=0, second=0, microsecond=0)] +
                 [x.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1) for x in latest])
    # A finished period is frozen at its end; later runs only refresh late-arriving rows.
    cutoff = min(cutoff, dt.datetime.strptime(CFG["period_end"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=TZ))
    end = cutoff.strftime("%Y-%m-%d %H:%M:%S")
    state_path = OUT / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"daily": {}}
    # Backfill offline gaps as well as yesterday; otherwise a sleeping machine
    # could silently skip complete calendar days when it comes online again.
    yesterday = (cutoff.date()-dt.timedelta(days=1 if cutoff.hour else 2)).isoformat()
    start_date = min(yesterday,max(x['day'] for x in state['daily']['login_daily'])) if state['daily'] else CFG['baseline_start']
    begin = start_date + " 00:00:00"
    w = where("o", begin, end)
    product = "CASE " + " ".join(f"WHEN o.iap_id IN ({quote(ids)}) THEN '{name}'" for name, ids in PRODUCTS.items()) + " ELSE '其他商品' END"
    order_from = "FROM v1090.ods_user_order o WHERE " + w + " AND o.pay_status=1 AND o.actual_charge>0"
    period_from = "FROM v1090.ods_user_order o WHERE " + where("o", CFG["rollout_start"], end) + " AND o.pay_status=1 AND o.actual_charge>0"
    family = "CASE " + " ".join(f"WHEN o.reason_id IN ({quote(reasons)}) THEN '{name}'" for name, reasons in FAMILIES.items()) + " END"
    all_reasons = [x for values in FAMILIES.values() for x in values]
    act_ids = quote([i for n in ACTIVITY for i in PRODUCTS[n]])
    tasks_from = ("FROM v1090.ods_user_activity o WHERE " + w + " AND o.activity_type='20' "
                  "AND json_extract_scalar(o.attribute1,'$.activityCfgID')='109401'")
    period_task_from = ("FROM v1090.ods_user_activity o WHERE " + where("o", CFG["rollout_start"], end) +
                        " AND o.activity_type='20' AND json_extract_scalar(o.attribute1,'$.activityCfgID')='109401'")
    queries = {
        "login_daily": f"SELECT CAST(o.created_at AS date) day,count(DISTINCT o.user_id) active,count(*) logins FROM v1090.ods_user_login o WHERE {w} GROUP BY 1",
        "order_daily": f"WITH a AS (SELECT CAST(o.created_at AS date) day,{product} product,o.user_id,o.order_id,o.pay_price {order_from}) SELECT day,coalesce(product,'全游戏') product,count(DISTINCT user_id) buyers,count(*) rows,count(DISTINCT order_id) orders,sum(pay_price) usd FROM a GROUP BY GROUPING SETS ((day,product),(day))",
        "order_period": f"WITH a AS (SELECT {product} product,o.user_id,o.order_id,o.pay_price {period_from}) SELECT coalesce(product,'全游戏') product,count(DISTINCT user_id) buyers,count(*) rows,count(DISTINCT order_id) orders,sum(pay_price) usd FROM a GROUP BY GROUPING SETS ((product),())",
        "activity_buyers": f"SELECT count(DISTINCT o.user_id) buyers,count(DISTINCT o.order_id) orders,sum(o.pay_price) usd {period_from} AND o.iap_id IN ({act_ids})",
        "activity_daily": f"SELECT CAST(o.created_at AS date) day,count(DISTINCT o.user_id) buyers,count(DISTINCT o.order_id) orders,sum(o.pay_price) usd {order_from} AND o.iap_id IN ({act_ids}) GROUP BY 1",
        "period_login": "SELECT count(DISTINCT o.user_id) active FROM v1090.ods_user_login o WHERE " + where("o", CFG["rollout_start"], end),
        "task_daily": f"WITH a AS (SELECT CAST(o.created_at AS date) day,json_extract_scalar(o.attribute1,'$.taskCfgId') task_id,json_extract_scalar(o.attribute1,'$.taskType') task_type,json_extract_scalar(o.attribute1,'$.contentClass') content_class,o.user_id,json_extract_scalar(o.attribute1,'$.unionId') union_id,json_extract_scalar(o.attribute1,'$.groupId') group_id,TRY_CAST(json_extract_scalar(o.attribute1,'$.baseScore') AS bigint) base_score,TRY_CAST(json_extract_scalar(o.attribute1,'$.finalScore') AS bigint) score {tasks_from}) SELECT day,coalesce(task_id,'_ALL') task_id,task_type,content_class,count(*) completions,count(DISTINCT user_id) players,count(DISTINCT union_id) guilds,count(DISTINCT group_id) groups,sum(base_score) base_score,sum(score) score FROM a GROUP BY GROUPING SETS ((day,task_id,task_type,content_class),(day))",
        "task_period": f"SELECT count(*) completions,count(DISTINCT o.user_id) players,count(DISTINCT json_extract_scalar(o.attribute1,'$.unionId')) guilds,count(DISTINCT json_extract_scalar(o.attribute1,'$.groupId')) groups,sum(TRY_CAST(json_extract_scalar(o.attribute1,'$.finalScore') AS bigint)) score,count_if(coalesce(TRY_CAST(json_extract_scalar(o.attribute1,'$.groupId') AS bigint),0)<=0) invalid_groups {period_task_from}",
        "asset_daily": f"WITH a AS (SELECT CAST(o.created_at AS date) day,{family} family,o.asset_id,o.user_id,CAST(o.change_count AS bigint) amount FROM v1090.ods_user_asset o WHERE {w} AND o.change_type='2' AND o.reason_id IN ({quote(all_reasons)})) SELECT day,family,coalesce(asset_id,'_ALL') asset_id,count(DISTINCT user_id) users,count(*) asset_rows,CASE WHEN grouping(asset_id)=0 THEN sum(amount) ELSE CAST(NULL AS bigint) END amount FROM a GROUP BY GROUPING SETS ((day,family,asset_id),(day,family))",
    }
    data = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(query, n, sql, out): n for n, sql in queries.items()}
        for future in concurrent.futures.as_completed(futures):
            data[futures[future]] = future.result()
    # Daily return visits are actual UID joins, not sums of hourly unique counts.
    # The day-before-yesterday cohort needs a final refresh after D1 closes.
    ret_start = min(start_date, (cutoff.date()-dt.timedelta(days=2)).isoformat())
    login_from = where("o", (dt.date.fromisoformat(ret_start)-dt.timedelta(days=1)).isoformat()+" 00:00:00", end)
    ret_sql = f"WITH d AS (SELECT DISTINCT CAST(o.created_at AS date) day,o.user_id FROM v1090.ods_user_login o WHERE {login_from}) SELECT l.day,count(*) cohort_users,count_if(r.user_id IS NOT NULL) returned FROM d l LEFT JOIN d r ON r.user_id=l.user_id AND r.day=date_add('day',1,l.day) WHERE l.day>=DATE '{ret_start}' GROUP BY 1"
    data["return_daily"] = query("return_daily", ret_sql, out)
    for name in ["login_daily", "order_daily", "activity_daily", "task_daily", "asset_daily", "return_daily"]:
        previous = state["daily"].get(name, [])
        replace_from = ret_start if name == "return_daily" else start_date
        state["daily"][name] = [x for x in previous if x["day"] < replace_from] + data[name]
    assert data["activity_buyers"][0]["orders"] == sum(x["orders"] for x in data["order_period"] if x["product"] in ACTIVITY)
    if any(x["rows"] != x["orders"] for x in data["order_period"]):
        raise RuntimeError("Duplicate/empty order IDs: do not publish sums until investigated")
    if data["task_period"][0]["invalid_groups"]:
        raise RuntimeError("Task completion without valid group; investigate before publishing")
    state.update(collected_at=now.isoformat(), cutoff_exclusive=end, watermarks=wm,
                 period={k: data[k] for k in ["order_period", "activity_buyers", "period_login", "task_period"]},
                 config=CFG, snapshot=str(out), data_refresh_from=start_date)
    from advanced_data import collect as collect_advanced
    state['advanced']=collect_advanced(CFG,end,out,query,FAMILIES)
    assert state['advanced']['cohorts']['participants']==data['task_period'][0]['players']
    assert state['advanced']['cohorts']['active']==data['period_login'][0]['active']
    from bug_monitor import cached as cached_bugs
    state['bugs']=cached_bugs()
    save(out / "state.json", state)
    render(state)
    # New state only becomes the cache after all queries and reports succeed.
    atomic(OUT / "state.json", json.dumps(state, ensure_ascii=False, indent=2, default=str)+"\n")
    save(ROOT / "status.json", {"ok": True, "period": CFG["label"], "period_dir": str(OUT), "page": str(LATEST), "collected_at": now.isoformat(), "cutoff_exclusive": end, "snapshot": str(out), "checks": "PASS: sources available, no API truncation, unique orders, activity totals reconcile, valid task groups"})
    logging.info("Published three reports, cutoff=%s", end)
    return state


def atomic(path, text):
    pending = path.with_name(path.name + ".pending")
    pending.write_text(text, encoding="utf-8")
    pending.replace(path)


def pct(n, d):
    return f"{n/d*100:.2f}%" if d else "—"


def change(value, base):
    return f"{(value/base-1)*100:+.1f}%" if base else "—"


def number(value):
    return f"{value:,.0f}" if value is not None else "—"


def league_counts(s):
    seen = {}
    for g in (s.get("advanced") or {}).get("guilds", []):
        seen[g["id"]] = g.get("league")
    out = {}
    for v in seen.values():
        out[v] = out.get(v, 0) + 1
    return out


def render(s):
    daily = s["daily"]
    login = {x["day"]: x for x in daily["login_daily"]}
    orders = {(x["day"], x["product"]): x for x in daily["order_daily"]}
    daily_activity = {x["day"]: x for x in daily.get("activity_daily", [])}
    tasks = {x["day"]: x for x in daily["task_daily"] if x["task_id"] == "_ALL"}
    assets = daily["asset_daily"]
    dates = sorted(login)
    end = dt.datetime.fromisoformat(s["cutoff_exclusive"])
    partial = end.date().isoformat() if end.hour else None
    complete_dates = [d for d in dates if d != partial]
    last_full = max(complete_dates)
    shown = max(dates)
    baseline = [d for d in dates if CFG["baseline_start"] <= d <= CFG["baseline_end"]]
    if len(baseline) != 7:
        raise RuntimeError("Baseline must contain seven days of login data")
    base_active = sum(login[d]["active"] for d in baseline)
    activity = s["period"]["activity_buyers"][0]
    active = s["period"]["period_login"][0]["active"]
    all_pay = next(x for x in s["period"]["order_period"] if x["product"] == "全游戏")
    tp = s["period"]["task_period"][0]
    ended = s["cutoff_exclusive"] >= CFG["period_end"]
    header = [f"更新：{s['collected_at']}；数据截止：{s['cutoff_exclusive']}（不含）。", "",
              f"期次：**{CFG['label']}**（TimeCycle {CFG['timecycle']['ID']}，开赛 {CFG['rollout_start']} 含预告期，期末 {CFG['period_end']}；{'本期已结束，数据冻结在期末' if ended else '进行中'}；下期 {CFG.get('next_period_start') or '—'}）。",
              f"范围：{CFG['scope']}。基线{CFG['baseline_start'][5:]}至{CFG['baseline_end'][5:]}（开赛前7天）。今日未满全天只展示进度，不和全天基线计算涨跌。", ""]
    pay = ["# 付费监控", ""] + header + [
        f"本期累计（{CFG['rollout_start'][5:16]}起）：**{activity['buyers']}名买家 / {activity['orders']}单 / ${(activity['usd'] or 0):,.2f}**。",
        f"累计活跃购买率 {pct(activity['buyers'],active)}；累计任意付费玩家购买率 {pct(activity['buyers'],all_pay['buyers'])}。两者分母分别为{active}和{all_pay['buyers']}；不是活动曝光转化率。", "",
        "|商品|买家|订单|收入USD|", "|---|---:|---:|---:|"]
    for x in s["period"]["order_period"]:
        if x["product"] in PRODUCTS:
            pay.append(f"|{x['product']}|{x['buyers']}|{x['orders']}|{x['usd']:,.2f}|")
    base_arpu = sum(orders.get((d,"全游戏"),{}).get("usd",0) for d in baseline)/base_active
    full_arpu = orders.get((last_full,"全游戏"),{}).get("usd",0)/login[last_full]["active"]
    pay += ["", f"最新完整日{last_full}全游戏ARPU ${full_arpu:.3f}，基线 ${base_arpu:.3f}，变化 {change(full_arpu,base_arpu)}。", "", "## 每日趋势", "", "|日期|活跃|活动买家|活跃购买率|付费玩家购买率|活动收入|全游戏收入|全游戏ARPU|", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for d in dates:
        a = [orders.get((d, p), {}) for p in ACTIVITY]
        total = orders.get((d, "全游戏"), {})
        buyers = daily_activity.get(d,{}).get("buyers",0)
        label = d + ("（未完）" if d == partial else "")
        pay.append(f"|{label}|{login[d]['active']}|{buyers}|{pct(buyers,login[d]['active'])}|{pct(buyers,total.get('buyers',0))}|{sum(x.get('usd',0) for x in a):,.2f}|{total.get('usd',0):,.2f}|{total.get('usd',0)/login[d]['active']:.3f}|")
    pay += ["", "活动收入按"+"/".join(i for n in ACTIVITY for i in PRODUCTS[n])+"（读自 ActvGuildRegatta 配置）；有效订单pay_status=1且actual_charge>0，美元金额pay_price。订单按order_id核对；买家按UID去重，升级用户不重复算累计买家。"]
    task = ["# 任务监控", ""] + header + [
        f"本期累计：**{tp['players']}人完成 {tp['completions']} 次任务**，覆盖{tp['guilds']}个公会、{tp['groups']}个组，得分{number(tp['score'])}。",
        f"完成任务玩家占累计活跃 {pct(tp['players'],active)}。这是完成任务人数，不是登船人数。", "",
        "段位分布（任务完成时公会所在段位 attribute1.league，按公会去重）：" + ("、".join(f"{ {'1':'青铜','2':'白银','3':'黄金','4':'史诗','5':'传说'}.get(str(k),str(k))} {v} 个" for k, v in sorted(league_counts(s).items(), key=lambda kv: str(kv[0]))) or "—") + "。上期期末结算若落地，本期应出现大于青铜的段位。", "",
        "|日期|完成人数|任务数|人均完成|有分公会|有分组|积分|", "|---|---:|---:|---:|---:|---:|---:|"]
    for d in dates:
        x = tasks.get(d, {})
        n = x.get("players", 0)
        task.append(f"|{d + ('（未完）' if d==partial else '')}|{n}|{x.get('completions',0)}|{x.get('completions',0)/n if n else 0:.2f}|{x.get('guilds',0)}|{x.get('groups',0)}|{number(x.get('score',0))}|")
    task += ["", f"## {shown}任务完成明细", "", "|任务|个人/公会|内容类|完成次数|完成人数|积分|", "|---|---|---|---:|---:|---:|"]
    for x in sorted((x for x in daily["task_daily"] if x["day"]==shown and x["task_id"]!="_ALL"), key=lambda x:x["completions"], reverse=True):
        cfg = TASKS.get(x["task_id"], {})
        name = (cfg.get("备注") or x["task_id"]).replace("|", "/")
        task.append(f"|{name} ({x['task_id']})|{ {'1':'个人','2':'公会'}.get(x['task_type'],x['task_type'])}|{ {'1':'活跃','2':'导流','3':'消费'}.get(x['content_class'],x['content_class'])}|{x['completions']}|{x['players']}|{number(x['score'])}|")
    task += ["", "口径：cfg109401、activity_type20（本期窗口），按任务ID展示。不同任务的完成人数不可相加当总人数；公会/组数是有完成记录的覆盖数，不是所有报名数。"]
    behavior = ["# 玩家养成消耗与活跃度监控", ""] + header + [
        f"**最新完整日：{last_full}**；基线DAU日均 {base_active/7:,.0f}；当日DAU {login[last_full]['active']:,}，变化 {change(login[last_full]['active'],base_active/7)}。",
        "基线比率按7日人日加权；只比同一种道具的人均数量。当前是观察性变化，其他活动、日历和玩家结构也会影响，不直接判为远航带来的增量。", "",
        "|日期|活跃人数|登录流水|人均登录|次日回访人数/率|", "|---|---:|---:|---:|---|"]
    returns = {x["day"]: x for x in daily["return_daily"]}
    for d in dates:
        x = login[d]
        ret = returns.get(d)
        next_day = (dt.date.fromisoformat(d)+dt.timedelta(days=1)).isoformat()
        ret_text = f"{ret['returned']}/{pct(ret['returned'],ret['cohort_users'])}" if ret and next_day<end.date().isoformat() else "观察未满"
        behavior.append(f"|{d + ('（未完）' if d==partial else '')}|{x['active']}|{x['logins']}|{x['logins']/x['active']:.2f}|{ret_text}|")
    behavior += ["", f"## {last_full}养成行为覆盖（完整日对比）", "", "|行为|消耗人数|占活跃|基线占活跃|占比变化|", "|---|---:|---:|---:|---:|"]
    for family in FAMILIES:
        q = [x for x in assets if x["family"]==family and x["asset_id"]=="_ALL"]
        n = sum(x["users"] for x in q if x["day"]==last_full)
        bn = sum(x["users"] for x in q if x["day"] in baseline)
        current_rate = n/login[last_full]["active"]
        base_rate = bn/base_active
        behavior.append(f"|{family}|{n}|{current_rate*100:.2f}%|{base_rate*100:.2f}%|{change(current_rate,base_rate)}|")
    behavior += ["", "## 每日养成消耗人数", "", "|日期|英雄|船只|海妖|城建科研|士兵|加速|", "|---|---:|---:|---:|---:|---:|---:|"]
    family_daily = {(x['day'],x['family']):x['users'] for x in assets if x['asset_id']=='_ALL'}
    for d in dates:
        behavior.append('|'+d+('（未完）' if d==partial else '')+'|'+'|'.join(str(family_daily.get((d,f),0)) for f in FAMILIES)+'|')
    behavior += ["", f"## {last_full}道具人均消耗变化（完整日，前20项）", "", "|行为|道具|人均数量|基线人均|变化|", "|---|---|---:|---:|---:|"]
    for x in sorted((x for x in assets if x['day']==last_full and x['asset_id']!='_ALL'),key=lambda x:x['users'],reverse=True)[:20]:
        base_amount = sum(y['amount'] for y in assets if y['day'] in baseline and y['family']==x['family'] and y['asset_id']==x['asset_id'])
        current_value = x['amount']/login[last_full]['active']
        base_value = base_amount/base_active
        name = NAMES.get(x['asset_id'],x['asset_id']).removeprefix('TXT_').replace('|','/')
        behavior.append(f"|{x['family']}|{name}|{current_value:.3f}|{base_value:.3f}|{change(current_value,base_value)}|")
    behavior += ["", f"## {shown}道具消耗进度（人数最多的前30项）", "", "|行为|道具|消耗人数|消耗数量|每活跃玩家消耗|基线每活跃玩家|", "|---|---|---:|---:|---:|---:|"]
    for x in sorted((x for x in assets if x["day"]==shown and x["asset_id"]!="_ALL"), key=lambda x:x["users"], reverse=True)[:30]:
        amount = x["amount"]
        base_amount = sum(y["amount"] for y in assets if y["day"] in baseline and y["family"]==x["family"] and y["asset_id"]==x["asset_id"])
        name = NAMES.get(x["asset_id"],x["asset_id"]).removeprefix("TXT_").replace("|","/")
        behavior.append(f"|{x['family']}|{name} ({x['asset_id']})|{x['users']}|{number(amount)}|{amount/login[shown]['active']:.3f}|{base_amount/base_active:.3f}|")
    behavior += ["", "养成口径为已核验原因白名单：英雄、船只、海妖、城建科研、士兵、加速。排除回收、过期、分解、PVP损失及活动抽奖兑换。多资源扣费流水不冒充升级次数；不同单位不合计成总消耗。当天未完的道具进度与全天基线并列展示，暂不计算涨跌。完整白名单见config/reason_families.json。"]
    docs = {"01_付费监控.md": pay, "02_任务监控.md": task, "03_养成消耗与活跃监控.md": behavior}
    for name, lines in docs.items():
        text = "\n".join(lines)+"\n"
        atomic(OUT/name, text)
        (Path(s["snapshot"])/name).write_text(text,encoding="utf-8")
    overview = [f"# 公会远航赛监控 · {CFG['label']}", "", f"更新 {s['collected_at']}；数据截止 {s['cutoff_exclusive']}（不含）。", "", f"{CFG['scope']}；计划任务每6小时刷新；保留每轮原始SQL、结果、日报。", "", f"- [付费监控](01_付费监控.md)：累计 {activity['buyers']} 人，${(activity['usd'] or 0):,.2f}；付费玩家购买率 {pct(activity['buyers'],all_pay['buyers'])}。", f"- [任务监控](02_任务监控.md)：累计 {tp['players']} 人完成 {tp['completions']} 次任务。", f"- [养成消耗与活跃](03_养成消耗与活跃监控.md)：每日活跃、登录频次、次日回访，六类养成行为和逐道具人均消耗。", "", f"基线：{CFG['baseline_start']}—{CFG['baseline_end']}；开赛 {CFG['rollout_start']}，期末 {CFG['period_end']}。当天未完仅看进度，完整日才报相对基线涨跌。数据约延迟一小时，水位见status/state。", "", "期次与服列表每轮由 period.py 从配置+数仓解析；计划任务到 2027-01-05 自动停（_festival_autostop）。"]
    atomic(OUT/"总览.md", "\n".join(overview)+"\n")
    from dashboard import build_dashboard
    html = build_dashboard(s)
    atomic(OUT/"总览.html", html)
    atomic(LATEST, html)
    (Path(s["snapshot"])/"总览.html").write_text(html,encoding="utf-8")


def setup_period(forced=None):
    """Resolve period from config + warehouse and point all outputs at periods/<key>/."""
    global OUT
    from period import resolve
    cfg = resolve(query=lambda sql: execute_sql(sql, "TRINO_HF"), forced_start=forced)
    tasks = cfg.pop("task_names")
    merged = dict(TASKS); merged.update(tasks); TASKS.clear(); TASKS.update(merged)
    save(ROOT/"config/task_names.json", merged)
    save(ROOT/"config/score_depth.json", cfg["score_depth"])
    for name in ACTIVITY:
        PRODUCTS[name] = cfg["products"][name]
    CFG.clear(); CFG.update(cfg)
    OUT = ROOT/"periods"/cfg["period_key"]
    OUT.mkdir(parents=True, exist_ok=True)
    save(OUT/"period.json", cfg)
    logging.info("Period %s: %d servers, window %s ~ %s, baseline %s~%s", cfg["label"], len(cfg["servers"]), cfg["rollout_start"], cfg["period_end"], cfg["baseline_start"], cfg["baseline_end"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--render", type=Path)
    ap.add_argument("--period", help="Beijing start date YYYYMMDD of a period; default = latest started")
    args = ap.parse_args()
    handlers = [logging.FileHandler(ROOT/"monitor.log",encoding="utf-8")]
    if sys.stdout is not None:
        handlers.append(logging.StreamHandler(sys.stdout))
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",handlers=handlers)
    global OUT
    if args.render:
        st = json.loads((args.render/"state.json").read_text(encoding="utf-8"))
        CFG.update(st["config"]); OUT = args.render.parent.parent
        render(st)
        return
    # OS-held byte lock is released automatically even if the process is killed.
    import msvcrt
    lock = (ROOT/".run.lock").open("a+b")
    if lock.seek(0,2)==0:
        lock.write(b"0")
        lock.flush()
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        logging.warning("Another run owns the monitor lock; skip overlap")
        lock.close()
        return
    try:
        # BUG feedback refreshes independently before warehouse collection.
        # A failed BI refresh must not leave newly retrieved complaints hidden.
        from bug_monitor import refresh as refresh_bugs
        bug_state=refresh_bugs()
        if not os.environ.get("DATAIN_API_KEY"):
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment") as key:
                os.environ["DATAIN_API_KEY"] = winreg.QueryValueEx(key,"DATAIN_API_KEY")[0]
        save(ROOT/"config/reason_families.json",FAMILIES)
        setup_period(args.period)
        collect()
    except Exception:
        logging.error("Collection failed; previous reports retained\n%s",traceback.format_exc())
        save(ROOT/"status.json",{"ok":False,"failed_at":dt.datetime.now(TZ).isoformat(),"message":"Collection failed; previous reports retained. See monitor.log; do not interpret missing data as zero."})
        raise
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        lock.close()


TASK_NAME = "CodexX3RegattaBehaviorMonitor"
STOP_AT = dt.datetime(2027, 1, 5, 0, 0, tzinfo=TZ)  # 圣诞船窗口(至01-04 UTC)最后一期 01-03 08:00 收官，留 ~2 天吃延迟入仓


def autostop():
    """Same idea as skills/x3-festival-monitor/_festival_autostop.py, but with the task name
    spelled out: its basename lookup ('*monitor.py*') would also match other monitors."""
    if len(sys.argv) > 1 or dt.datetime.now(TZ) < STOP_AT:
        return
    import subprocess
    r = subprocess.run(["schtasks", "/Change", "/TN", TASK_NAME, "/DISABLE"], capture_output=True, text=True, encoding="gbk", errors="replace")
    msg = f"[autostop] {STOP_AT:%Y-%m-%d} reached; disable {TASK_NAME}: rc={r.returncode} {(r.stdout + r.stderr).strip()}"
    with open(ROOT/"monitor.log", "a", encoding="utf-8") as f:
        f.write(dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S") + " INFO " + msg + "\n")
    sys.exit(0)


if __name__ == "__main__":
    autostop()
    main()
