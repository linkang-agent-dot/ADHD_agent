#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X3 前期服 · 钓鱼大师前期版（AO 10072113 / TimeCycle 374901）日更监控。

范围只有「前期服 + 钓鱼这一个活动」：
  - 开到的服 = ods_user_activity 里 cfg 10072113 出现过 activity_type='0' 实例的服（TimeCycle 按服龄自动开，
    不走 iGame 单），每服一个窗口 [activity_start_time, activity_end_time]。拼图同时记 10072111 / 10072115（前期版独立分号）。
  - 逐服、逐「本服第 N 天」（各服自己的开场对齐，每天=开场后 24h，等于北京 08:00 切天）统计：
    参与（耗饵人数 Item_9201070 / FishingGame / change_type 2）、付费人数、收入、各礼包成交。
  - SKU = 配置里 10072113 的 ActivityBoundPacks + ChainPack 的礼包（每轮从 origin/master 读，读不到回退黑五回归的 27 个）。
  - 收入 = pay_status=1；usd 单取 actual_charge，其余取 pay_price（与黑五钓鱼整期回归、节日日报同口径）。
  - 对比 = 黑五钓鱼整期回归 ground_truth.json（82 服 D1–D5，每服每天均摊），同口径：付费率=钓鱼买家/同窗同服全游戏付费人数。

数据源与查询函数同节日监控 x3_xmas_daily.py（DATASOURCE=TRINO_HF，Too many queued 退避重试）。只读数仓 + git show，
不发消息、不改配置。计划任务 ClaudeX3EarlyFishingMonitor 每天 09:20。
用法：python -X utf8 x3_early_fishing_daily.py            # 正常日更
      python -X utf8 x3_early_fishing_daily.py --check    # 只查「有没有上线」并打印实例，不出页
"""
import csv
import html
import io
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ai-to-sql", "scripts"))
from _datain_api import execute_sql  # noqa: E402

# ============ 配置（与节日监控同款数据源） ============
DATASOURCE = "TRINO_HF"
AO_MAIN = "10072113"
AO_PUZZLE = ("10072111", "10072115")
TC_ID = "374901"
SINCE = "2026-11-20"  # 前期版最早实例 11-28（3090 服）；分区下界
OUTPUT_DIR = r"C:\ADHD_agent\KB\产出-数据分析\节日日报_实时"
PAGE_NAME = "X3前期服钓鱼日报"
STATUS_PATH = os.path.join(OUTPUT_DIR, "_early_fishing_status.json")
BF_GT = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_钓鱼整期回归_20261130\ground_truth.json"
REPO = r"C:\x3-project"
FALLBACK_SKUS = ['4903063', '4903064', '4903065', '4903066', '4903067', '4903068', '4903069', '4903070', '4903077', '4903078',
                 '4903079', '4903080', '4903081', '4903082', '4903083', '4903084', '4903086', '4903087', '4903088', '4903089',
                 '4903120', '4903121', '4903122', '4903123', '4903124', '4903130', '4903131']
# 礼包族与名称：沿用黑五钓鱼整期回归 compute.py 的 FAM/SKU（同一批礼包）
FAM = {
    "rod": ("鱼竿链（特权）", ["4903086", "4903087", "4903088", "4903089"]),
    "bp": ("通行证", ["4903130", "4903131"]),
    "achv": ("等级成就礼包", ["4903063", "4903064", "4903065", "4903066", "4903067", "4903068", "4903069", "4903070", "4903123", "4903124"]),
    "piggy": ("存钱罐", ["4903120", "4903121", "4903122"]),
    "bait": ("鱼饵礼包", ["4903077", "4903078", "4903079", "4903080", "4903081", "4903082", "4903083", "4903084"]),
}
SKU_NAME = {"4903086": ("×5 竿", 4.99), "4903087": ("×10 竿", 19.99), "4903088": ("跳过动画竿（顶档）", 49.99), "4903089": ("一键全购", 49.99),
            "4903130": ("高级通行证", 9.99), "4903131": ("至尊通行证", 19.99),
            "4903063": ("成就 Lv1", 1.99), "4903064": ("成就 Lv2", 4.99), "4903065": ("成就 Lv3", 9.99), "4903066": ("成就 Lv4", 19.99),
            "4903067": ("成就 Lv5", 29.99), "4903068": ("成就 Lv6", 49.99), "4903069": ("成就 Lv7", 99.99), "4903070": ("成就 Lv8", 99.99),
            "4903123": ("成就 Lv8 刺豚", 99.99), "4903124": ("成就 Lv8 蝠鲼", 99.99),
            "4903120": ("存钱罐 低", 19.99), "4903121": ("存钱罐 中", 49.99), "4903122": ("存钱罐 高", 99.99),
            "4903077": ("鱼饵 $4.99", 4.99), "4903078": ("鱼饵 $9.99", 9.99), "4903079": ("鱼饵 $19.99", 19.99), "4903082": ("鱼饵 $19.99b", 19.99),
            "4903080": ("鱼饵 $49.99", 49.99), "4903083": ("鱼饵 $49.99b", 49.99), "4903081": ("鱼饵 $99.99(限10)", 99.99), "4903084": ("鱼饵 $99.99b", 99.99)}
FAM_OF = {i: f for f, (_, ids) in FAM.items() for i in ids}
EXPECT_7D_PER_SERVER = 470.0  # 黑五回归 README P0：前期版收入预期按下限 ≈ $470/服/7天


def query(sql, limit=20000):
    """同 x3_xmas_daily.query：共享账号偶发「Too many queued queries」→ 退避重试。"""
    for _try in range(6):
        try:
            rows = execute_sql(sql.strip().rstrip(";"), DATASOURCE)
            break
        except RuntimeError as e:
            if "Too many queued" not in str(e) or _try == 5:
                raise
            time.sleep(15 * (_try + 1))
    rows = rows or []
    if len(rows) >= limit:
        raise RuntimeError(f"query hit row cap {limit}; split before publishing")
    return rows


def _key():
    if not os.environ.get("DATAIN_API_KEY"):
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            os.environ["DATAIN_API_KEY"] = winreg.QueryValueEx(k, "DATAIN_API_KEY")[0]


def _tsv(name, ref="origin/master"):
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:gdconfig/tsv/{name}"], capture_output=True, timeout=120)
    if r.returncode or not r.stdout:
        return None
    rows = list(csv.reader(io.StringIO(r.stdout.decode("utf-8", "replace")), delimiter="\t"))
    hi = next(i for i, x in enumerate(rows) if x and x[0] == "ID")
    return [dict(zip(rows[hi], x)) for x in rows[hi + 1:] if x and x[0].strip()]


def config_facts():
    """master 上的前期版配置：TC、拼图绑定、SKU。读不到就标注并回退。"""
    # 只更新远端引用（不动工作区）；失败就用本地已有的 origin/master
    subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "master"], capture_output=True, timeout=300)
    facts = {"ref": "origin/master", "sha": subprocess.run(["git", "-C", REPO, "rev-parse", "origin/master"], capture_output=True, text=True).stdout.strip()}
    ao = _tsv("ActvOnline__ActvOnline.tsv") or []
    row = next((x for x in ao if x["ID"] == AO_MAIN), None)
    if not row:
        facts["error"] = f"origin/master 没有 AO {AO_MAIN}"
        facts["skus"] = FALLBACK_SKUS
        return facts
    facts["ao"] = {k: row.get(k, "") for k in ["IsOn", "TimeController", "ChainPackID", "ExchangeActvID", "CloseServerList", "RankID"]}
    tc = next((x for x in (_tsv("TimeCycle__TimeCycle.tsv") or []) if x["ID"] == row.get("TimeController")), {})
    facts["tc"] = {k: tc.get(k, "") for k in ["ID", "IsOn", "TriggerType", "StartTime", "Duration"]}
    gs = [x for x in (_tsv("ActvOnline__ActvGroupSchedule.tsv") or []) if x.get("MainActvID") == AO_MAIN]
    facts["group_schedule"] = [{"ID": x["ID"], "ActvID": x.get("ActvID")} for x in gs]
    skus = [s.strip() for s in row.get("ActivityBoundPacks", "").split("|") if s.strip()]
    chain = row.get("ChainPackID", "").strip()
    cp = next((x for x in (_tsv("Pack__ChainPack.tsv") or []) if x["ID"] == chain), None) if chain else None
    if cp:
        skus += [x.strip() for x in cp.get("PackList", "").split("|") if x.strip()]
        extra = cp.get("CustomParameters", "").split("|")  # 「5|4903089」= 一键全购
        skus += [x.strip() for x in extra[1:] if x.strip().isdigit()]
    if not skus:
        facts["error"] = "ActivityBoundPacks/ChainPack 读不到，回退黑五回归 27 个 SKU"
        skus = FALLBACK_SKUS
    facts["skus"] = sorted(set(skus))
    return facts


def instances(cutoff):
    rows = query(f"""
SELECT server_id, try(json_extract_scalar(attribute1,'$.activityCfgID')) cfg,
       CAST(activity_start_time AS varchar) st, CAST(activity_end_time AS varchar) et, count(*) n
FROM v1090.ods_user_activity
WHERE partition_date >= '{SINCE}' AND activity_type='0'
  AND try(json_extract_scalar(attribute1,'$.activityCfgID')) IN ('{AO_MAIN}','{"','".join(AO_PUZZLE)}')
GROUP BY 1,2,3,4""")
    main, puzzle = {}, {}
    for r in rows:
        if r["cfg"] == AO_MAIN:
            main.setdefault(str(r["server_id"]), []).append(r)
        else:
            puzzle.setdefault(str(r["server_id"]), set()).add(r["cfg"])
    out = []
    for sv, rs in main.items():
        r = min(rs, key=lambda x: x["st"])
        st, et = r["st"][:19], r["et"][:19]
        out.append({"server": sv, "st": st, "et": et, "puzzle": sorted(puzzle.get(sv, [])), "instances": len(rs)})
    return sorted(out, key=lambda x: (x["st"], int(x["server"])))


def collect(insts, skus, cutoff):
    vals = ",".join(f"('{i['server']}', TIMESTAMP '{i['st']}', TIMESTAMP '{i['et']}')" for i in insts)
    pmin = (datetime.strptime(min(i["st"] for i in insts)[:10], "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    pmax = (min(datetime.strptime(max(i["et"] for i in insts)[:10], "%Y-%m-%d"), datetime.strptime(cutoff[:10], "%Y-%m-%d")) + timedelta(days=1)).strftime("%Y-%m-%d")
    sku_in = ",".join(f"'{s}'" for s in skus)
    s_cte = f"s(server_id, st, et) AS (VALUES {vals})"
    dexpr = lambda a: f"1+CAST(floor(date_diff('second', s.st, {a}.created_at)/86400.0) AS integer)"
    win = lambda a: (f"{a}.partition_date BETWEEN '{pmin}' AND '{pmax}' AND {a}.created_at >= s.st AND {a}.created_at <= s.et "
                     f"AND {a}.created_at < TIMESTAMP '{cutoff}'")
    o_cte = (f"o AS (SELECT o.server_id, o.user_id, o.iap_id, o.order_id, (CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END) amt, "
             f"{dexpr('o')} d, o.iap_id IN ({sku_in}) fish FROM v1090.ods_user_order o JOIN s ON o.server_id=s.server_id "
             f"WHERE {win('o')} AND o.pay_status=1)")
    agg = ("count(DISTINCT user_id) all_payers, sum(amt) all_rev, count(DISTINCT CASE WHEN fish THEN user_id END) buyers, "
           "count(CASE WHEN fish THEN 1 END) orders, count(DISTINCT CASE WHEN fish THEN order_id END) uniq_orders, sum(CASE WHEN fish THEN amt ELSE 0 END) rev")
    q = {
        "pay_day": f"WITH {s_cte}, {o_cte} SELECT server_id, d, {agg} FROM o GROUP BY 1,2",
        "pay_srv": f"WITH {s_cte}, {o_cte} SELECT server_id, {agg} FROM o GROUP BY 1",
        "sku": f"WITH {s_cte}, {o_cte} SELECT iap_id, server_id, count(*) orders, count(DISTINCT user_id) buyers, sum(amt) rev FROM o WHERE fish GROUP BY 1,2",
        "buyer_days": f"WITH {s_cte}, {o_cte} SELECT server_id, user_id, count(DISTINCT d) days, sum(amt) spend FROM o WHERE fish GROUP BY 1,2",
        "login_day": (f"WITH {s_cte} SELECT l.server_id, {dexpr('l')} d, count(DISTINCT l.user_id) dau FROM v1090.ods_user_login l "
                      f"JOIN s ON l.server_id=s.server_id WHERE {win('l')} GROUP BY 1,2"),
        "login_srv": (f"WITH {s_cte} SELECT l.server_id, count(DISTINCT l.user_id) active FROM v1090.ods_user_login l "
                      f"JOIN s ON l.server_id=s.server_id WHERE {win('l')} GROUP BY 1"),
        "fish_day": (f"WITH {s_cte} SELECT a.server_id, {dexpr('a')} d, count(DISTINCT a.user_id) fishers, sum(try_cast(a.change_count AS bigint)) bait "
                     f"FROM v1090.ods_user_asset a JOIN s ON a.server_id=s.server_id WHERE {win('a')} AND a.reason_id='FishingGame' "
                     f"AND a.asset_id='Item_9201070' AND a.change_type='2' GROUP BY 1,2"),
        "fish_srv": (f"WITH {s_cte} SELECT a.server_id, count(DISTINCT a.user_id) fishers FROM v1090.ods_user_asset a JOIN s ON a.server_id=s.server_id "
                     f"WHERE {win('a')} AND a.reason_id='FishingGame' AND a.asset_id='Item_9201070' AND a.change_type='2' GROUP BY 1"),
        "open_day": (f"SELECT server_id, min(partition_date) first_day FROM v1090.ods_user_login WHERE partition_date >= '2026-10-01' "
                     f"AND server_id IN ({','.join(repr(i['server']) for i in insts)}) GROUP BY 1"),
    }
    data = {}
    for k, sql in q.items():
        data[k] = query(sql)
    return data, q


def num(v, d=0):
    return "—" if v is None else f"{v:,.{d}f}"


def money(v):
    return "—" if v is None else f"${v:,.0f}" if abs(v) >= 1000 else f"${v:,.2f}"


def pct(n, d):
    return "—" if not d else f"{n / d * 100:.1f}%"


def build(insts, data, facts, cutoff, now):
    cut = datetime.strptime(cutoff, "%Y-%m-%d %H:%M:%S")
    bf = json.load(open(BF_GT, encoding="utf-8"))
    bf_n = bf["meta"]["servers"]
    by = lambda rows, *k: {tuple(str(r[x]) for x in k) if len(k) > 1 else str(r[k[0]]): r for r in rows}
    pay_day, pay_srv = by(data["pay_day"], "server_id", "d"), by(data["pay_srv"], "server_id")
    login_day, login_srv = by(data["login_day"], "server_id", "d"), by(data["login_srv"], "server_id")
    fish_day, fish_srv = by(data["fish_day"], "server_id", "d"), by(data["fish_srv"], "server_id")
    open_day = {str(r["server_id"]): r["first_day"] for r in data["open_day"]}
    # order sanity: no duplicate order rows among fishing orders
    dup = sum(int(r["orders"]) - int(r["uniq_orders"]) for r in data["pay_srv"])

    rows = []
    for i in insts:
        sv = i["server"]
        st, et = datetime.strptime(i["st"], "%Y-%m-%d %H:%M:%S"), datetime.strptime(i["et"], "%Y-%m-%d %H:%M:%S")
        done = et < cut
        days_full = min(7, max(0, int((min(cut, et + timedelta(seconds=1)) - st).total_seconds() // 86400)))
        cur_day = None if done or cut < st else int((cut - st).total_seconds() // 86400) + 1
        p, l, f = pay_srv.get(sv, {}), login_srv.get(sv, {}), fish_srv.get(sv, {})
        od = open_day.get(sv)
        age = (st.date() - datetime.strptime(od, "%Y-%m-%d").date()).days + 1 if od else None
        rows.append(dict(server=sv, st=i["st"], et=i["et"], done=done, days_full=days_full, cur_day=cur_day, age=age, open_day=od,
                         puzzle=i["puzzle"], active=l.get("active", 0), fishers=f.get("fishers", 0), buyers=p.get("buyers", 0),
                         all_payers=p.get("all_payers", 0), rev=p.get("rev") or 0.0, all_rev=p.get("all_rev") or 0.0, orders=p.get("orders", 0),
                         d15=sum((pay_day.get((sv, str(d)), {}).get("rev") or 0) for d in range(1, 6)) if days_full >= 5 else None))
    # aligned day table: only servers that have finished day d
    aligned = []
    for d in range(1, 8):
        svs = [r["server"] for r in rows if r["days_full"] >= d]
        if not svs:
            continue
        g = lambda tbl, k: sum((tbl.get((s, str(d)), {}).get(k) or 0) for s in svs)
        rev, buyers, payers, dau, fishers = g(pay_day, "rev"), g(pay_day, "buyers"), g(pay_day, "all_payers"), g(login_day, "dau"), g(fish_day, "fishers")
        b = next((x for x in bf["daily"] if x["d"] == d), None)
        aligned.append(dict(d=d, n=len(svs), rev=rev, rev_ps=rev / len(svs), buyers=buyers, payers=payers, dau=dau, fishers=fishers,
                            bf_rev_ps=b["rev"] / bf_n if b else None, bf_payrate=b["payrate"] if b else None,
                            bf_arppu=b["arppu"] if b else None, bf_fisher_rate=b["fisher_rate"] if b else None))
    d1 = aligned[0]["rev_ps"] if aligned else None
    for a in aligned:
        a["vs_d1"] = a["rev_ps"] / d1 if d1 else None
    # SKU
    sku = {}
    for r in data["sku"]:
        x = sku.setdefault(str(r["iap_id"]), {"orders": 0, "buyers": 0, "rev": 0.0, "servers": 0})
        x["orders"] += int(r["orders"]); x["buyers"] += int(r["buyers"]); x["rev"] += float(r["rev"] or 0); x["servers"] += 1
    bf_sku = {x["iap"]: x for x in bf["sku"]}
    tot = dict(servers=len(rows), done=sum(r["done"] for r in rows), live=sum(1 for r in rows if not r["done"] and r["cur_day"]),
               rev=sum(r["rev"] for r in rows), buyers=sum(r["buyers"] for r in rows), all_payers=sum(r["all_payers"] for r in rows),
               all_rev=sum(r["all_rev"] for r in rows), active=sum(r["active"] for r in rows), fishers=sum(r["fishers"] for r in rows),
               orders=sum(r["orders"] for r in rows))
    done_rows = [r for r in rows if r["done"]]
    d5_rows = [r for r in rows if r["d15"] is not None]
    multi = sum(1 for r in data["buyer_days"] if int(r["days"]) >= 2)
    cmp = dict(
        rev7_ps=sum(r["rev"] for r in done_rows) / len(done_rows) if done_rows else None,
        rev5_ps=sum(r["d15"] for r in d5_rows) / len(d5_rows) if d5_rows else None, n5=len(d5_rows),
        payrate_done=(sum(r["buyers"] for r in done_rows) / sum(r["all_payers"] for r in done_rows)) if done_rows and sum(r["all_payers"] for r in done_rows) else None,
        arppu_done=(sum(r["rev"] for r in done_rows) / sum(r["buyers"] for r in done_rows)) if done_rows and sum(r["buyers"] for r in done_rows) else None,
        share_done=(sum(r["rev"] for r in done_rows) / sum(r["all_rev"] for r in done_rows)) if done_rows and sum(r["all_rev"] for r in done_rows) else None,
        fisher_rate_done=(sum(r["fishers"] for r in done_rows) / sum(r["active"] for r in done_rows)) if done_rows and sum(r["active"] for r in done_rows) else None,
        multi_rate=multi / len(data["buyer_days"]) if data["buyer_days"] else None,
        bf_rev5_ps=bf["period"]["rev"] / bf_n, bf_rev7_ps=bf["extrapolation"]["proj7_per_server"], bf_payrate=bf["period"]["payrate"],
        bf_arppu=bf["period"]["arppu"], bf_share=bf["period"]["share"], bf_multi=bf["period"]["multi_day_rate"],
        bf_fisher_rate=sum(x["fishers"] for x in bf["daily"]) / sum(x["dau"] for x in bf["daily"]),
    )
    return dict(rows=rows, aligned=aligned, sku=sku, bf_sku=bf_sku, bf=bf, tot=tot, cmp=cmp, dup=dup, facts=facts, cutoff=cutoff, now=now)


CSS = """body{font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;margin:0;background:#f6f7f9;color:#1d2330}
main{max-width:1180px;margin:0 auto;padding:20px 24px 60px}h1{font-size:22px;margin:4px 0}h2{font-size:17px;margin:28px 0 8px;border-left:4px solid #2c6bed;padding-left:8px}
.meta{color:#5b6475;font-size:13px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:14px 0}
.card{background:#fff;border:1px solid #e3e6ec;border-radius:8px;padding:10px 12px}.card b{display:block;font-size:20px;margin:4px 0}.card span{color:#5b6475;font-size:12px}
table{border-collapse:collapse;width:100%;background:#fff;font-size:13px;margin:6px 0}th,td{border:1px solid #e3e6ec;padding:5px 7px;text-align:right}
th{background:#eef1f6;font-weight:600}td.l,th.l{text-align:left}tr.live td{background:#f2fbf4}.note{color:#5b6475;font-size:12.5px;line-height:1.6}
.up{color:#1a7f37}.down{color:#c62828}.warn{background:#fff6e5;border:1px solid #f0c36d;border-radius:6px;padding:8px 10px;font-size:13px}
details{margin-top:18px}summary{cursor:pointer;font-weight:600}"""


def fp(v, digits=1):
    return "—" if v is None else f"{v * 100:.{digits}f}%"


def ratio_cell(v, base):
    if v is None or not base:
        return "<td>—</td>"
    r = v / base - 1
    return f"<td class=\"{'up' if r >= 0 else 'down'}\">{r * 100:+.0f}%</td>"


def render(R):
    e = html.escape
    t, c, f = R["tot"], R["cmp"], R["facts"]
    out = [f"<!DOCTYPE html><html lang=zh-CN><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
           f"<title>X3 前期服钓鱼日报</title><style>{CSS}</style></head><body><main>"]
    out.append(f"<div class=meta>X3 / 前期服 · 钓鱼大师前期版 AO {AO_MAIN} · TimeCycle {f.get('tc', {}).get('ID', TC_ID)}（服龄 {e(f.get('tc', {}).get('StartTime', ''))} 起开 {e(f.get('tc', {}).get('Duration', ''))}）</div>")
    out.append(f"<h1>前期服钓鱼日报 · {R['now'][:10]}</h1><div class=meta>生成 {e(R['now'])}；数据截至 {e(R['cutoff'])}（北京，左闭右开）；每天 09:20 自动更新（计划任务 ClaudeX3EarlyFishingMonitor）。</div>")
    warn = []
    if R["dup"]:
        warn.append(f"钓鱼订单有 {R['dup']} 行 order_id 重复，收入可能偏高，待查。")
    if f.get("error"):
        warn.append("配置读取：" + f["error"])
    if f.get("ao", {}).get("CloseServerList"):
        warn.append("10072113 配了 CloseServerList：" + f["ao"]["CloseServerList"])
    if warn:
        out.append("<div class=warn>" + "<br>".join(e(w) for w in warn) + "</div>")
    cards = [("开到的服", f"{t['servers']}", f"已结束 {t['done']} · 进行中 {t['live']}"),
             ("钓鱼收入", money(t["rev"]), f"占同窗同服全游戏 {pct(t['rev'], t['all_rev'])}"),
             ("付费人数", num(t["buyers"]), f"付费率 {pct(t['buyers'], t['all_payers'])}（分母 {num(t['all_payers'])} 名全游戏付费）"),
             ("参与人数（耗饵）", num(t["fishers"]), f"占窗口活跃 {pct(t['fishers'], t['active'])}"),
             ("已结束服 7 天每服收入", money(c["rev7_ps"]), f"黑五外推 {money(c['bf_rev7_ps'])} · 预期下限 {money(EXPECT_7D_PER_SERVER)}"),
             ("D1–D5 每服收入", money(c["rev5_ps"]), f"{c['n5']} 服走满 5 天 · 黑五 {money(c['bf_rev5_ps'])}")]
    out.append("<div class=cards>" + "".join(f"<div class=card><span>{a}</span><b>{b}</b><span>{e(x)}</span></div>" for a, b, x in cards) + "</div>")

    out.append("<h2>与黑五钓鱼整期回归同口径对比</h2><table><tr><th class=l>指标</th><th>前期服（已结束的服）</th><th>黑五 82 服 D1–D5</th><th>差异</th><th class=l>说明</th></tr>")
    comp = [("每服收入 D1–D5", c["rev5_ps"], c["bf_rev5_ps"], money, "前期服按各服自己的 D1–D5；黑五 = 总收入 ÷ 82 服"),
            ("每服 7 天收入", c["rev7_ps"], c["bf_rev7_ps"], money, "黑五 7 天是外推值（D6/D7 按 D3→D5 衰减），未验证"),
            ("付费率（钓鱼买家 / 全游戏付费人数）", c["payrate_done"], c["bf_payrate"], lambda v: "—" if v is None else f"{v * 100:.1f}%", "前期为 7 天窗口，黑五为 5 天窗口"),
            ("ARPPU", c["arppu_done"], c["bf_arppu"], money, ""),
            ("占同窗全游戏收入", c["share_done"], c["bf_share"], lambda v: "—" if v is None else f"{v * 100:.1f}%", ""),
            ("耗饵人数 / 活跃（窗口去重）", c["fisher_rate_done"], c["bf_fisher_rate"], lambda v: "—" if v is None else f"{v * 100:.1f}%", "黑五为逐日均值（人日口径），前期为窗口去重，口径偏宽"),
            ("多日复购率（≥2 天有钓鱼付费 / 买家）", c["multi_rate"], c["bf_multi"], lambda v: "—" if v is None else f"{v * 100:.1f}%", "前期含进行中的服")]
    for name, v, b, fm, note in comp:
        out.append(f"<tr><td class=l>{name}</td><td>{fm(v)}</td><td>{fm(b)}</td>{ratio_cell(v, b)}<td class=l>{e(note)}</td></tr>")
    out.append("</table><div class=note>前期服都是开服 3–4 周的新服，DAU 和付费人数远小于黑五的成熟服；绝对值看「每服」，结构看比率。</div>")

    out.append("<h2>按本服第 N 天对齐（只算走满这一天的服）</h2><table><tr><th>天</th><th>服数</th><th>每服收入</th><th>黑五每服</th><th>差异</th><th>相对 D1</th>"
               "<th>付费率</th><th>黑五付费率</th><th>ARPPU</th><th>黑五 ARPPU</th><th>耗饵/DAU</th><th>黑五</th></tr>")
    for a in R["aligned"]:
        out.append(f"<tr><td>D{a['d']}</td><td>{a['n']}</td><td>{money(a['rev_ps'])}</td><td>{money(a['bf_rev_ps'])}</td>{ratio_cell(a['rev_ps'], a['bf_rev_ps'])}"
                   f"<td>{fp(a['vs_d1'], 0)}</td>"
                   f"<td>{pct(a['buyers'], a['payers'])}</td><td>{fp(a['bf_payrate'])}</td>"
                   f"<td>{money(a['rev'] / a['buyers']) if a['buyers'] else '—'}</td><td>{money(a['bf_arppu'])}</td>"
                   f"<td>{pct(a['fishers'], a['dau'])}</td><td>{fp(a['bf_fisher_rate'])}</td></tr>")
    out.append("</table><div class=note>每天 = 本服开场后 24 小时（开场在北京 08:00，等于 UTC 日）。黑五只有 D1–D5 实际值。付费率分母 = 当天同服全游戏付费人数（与黑五逐日口径一致）。</div>")

    out.append("<h2>开到的服</h2><table><tr><th class=l>服</th><th class=l>开场（北京）</th><th>开场时服龄</th><th class=l>状态</th><th class=l>拼图</th><th>窗口活跃</th><th>耗饵人数</th>"
               "<th>付费人数</th><th>全游戏付费</th><th>付费率</th><th>钓鱼收入</th><th>占全游戏</th></tr>")
    for r in sorted(R["rows"], key=lambda x: x["st"], reverse=True):
        state = "已结束" if r["done"] else (f"进行中 D{r['cur_day']}" if r["cur_day"] else "未开始")
        out.append(f"<tr class=\"{'' if r['done'] else 'live'}\"><td class=l>{r['server']}</td><td class=l>{r['st'][5:16]} → {r['et'][5:16]}</td>"
                   f"<td>{'D' + str(r['age']) if r['age'] else '—'}</td><td class=l>{state}</td><td class=l>{'/'.join(r['puzzle']) or '无'}</td>"
                   f"<td>{num(r['active'])}</td><td>{num(r['fishers'])}</td><td>{num(r['buyers'])}</td><td>{num(r['all_payers'])}</td>"
                   f"<td>{pct(r['buyers'], r['all_payers'])}</td><td>{money(r['rev'])}</td><td>{pct(r['rev'], r['all_rev'])}</td></tr>")
    out.append("</table><div class=note>服龄 = 开场日 − 该服数仓最早登录日 + 1（数仓 2026-10-01 起，近似开服日）。拼图 10072111 是节日版共用分号，10072115 是前期版独立分号（12-18 起出现）。</div>")

    out.append("<h2>各礼包成交</h2><table><tr><th class=l>族</th><th class=l>礼包</th><th>标价</th><th>订单</th><th>买家</th><th>收入</th><th>收入占比</th><th>黑五占比</th><th>有成交的服</th></tr>")
    tot_rev = sum(x["rev"] for x in R["sku"].values()) or 1
    bf_tot = R["bf"]["period"]["rev"]
    for fam, (fname, ids) in FAM.items():
        for i in ids:
            x = R["sku"].get(i, {"orders": 0, "buyers": 0, "rev": 0, "servers": 0})
            nm, price = SKU_NAME.get(i, (i, 0))
            b = R["bf_sku"].get(i)
            out.append(f"<tr><td class=l>{fname}</td><td class=l>{nm} ({i})</td><td>${price}</td><td>{x['orders']}</td><td>{x['buyers']}</td><td>{money(x['rev'])}</td>"
                       f"<td>{x['rev'] / tot_rev * 100:.1f}%</td><td>{fp(b['rev'] / bf_tot) if b else '—'}</td><td>{x['servers']}</td></tr>")
    others = {k: v for k, v in R["sku"].items() if k not in FAM_OF}
    for i, x in others.items():
        out.append(f"<tr><td class=l>其他</td><td class=l>{i}</td><td>—</td><td>{x['orders']}</td><td>{x['buyers']}</td><td>{money(x['rev'])}</td><td>{x['rev'] / tot_rev * 100:.1f}%</td><td>—</td><td>{x['servers']}</td></tr>")
    out.append("</table>")
    fam_rows = []
    for fam, (fname, ids) in FAM.items():
        rev = sum(R["sku"].get(i, {}).get("rev", 0) for i in ids)
        bfr = next((x["rev"] for x in R["bf"]["family"] if x["code"] == fam), 0)
        fam_rows.append(f"<tr><td class=l>{fname}</td><td>{money(rev)}</td><td>{rev / tot_rev * 100:.1f}%</td><td>{bfr / bf_tot * 100:.1f}%</td></tr>")
    out.append("<table style='max-width:560px'><tr><th class=l>礼包族</th><th>收入</th><th>占比</th><th>黑五占比</th></tr>" + "".join(fam_rows) + "</table>")

    ao, tc = f.get("ao", {}), f.get("tc", {})
    out.append("<details><summary>口径与来源</summary><div class=note><p>"
               f"配置：{e(f.get('ref', ''))}@{e(f.get('sha', '')[:11])}；AO {AO_MAIN} IsOn={e(ao.get('IsOn', ''))} TimeController={e(ao.get('TimeController', ''))} "
               f"ExchangeActvID={e(ao.get('ExchangeActvID', ''))} CloseServerList={e(ao.get('CloseServerList', '') or '空')}；TimeCycle {e(tc.get('ID', ''))} TriggerType={e(tc.get('TriggerType', ''))} "
               f"StartTime={e(tc.get('StartTime', ''))} Duration={e(tc.get('Duration', ''))}；拼图绑定 {e(json.dumps(f.get('group_schedule', []), ensure_ascii=False))}。</p>"
               f"<p>SKU {len(f.get('skus', []))} 个（ActivityBoundPacks + 鱼竿链 ChainPack 960 的 4903086–089）：{e(', '.join(f.get('skus', [])))}。</p>"
               "<p>开到的服：ods_user_activity activity_type='0' 且 activityCfgID=10072113 的实例；每服取最早一个实例的 activity_start_time / activity_end_time。"
               "收入：ods_user_order pay_status=1，usd 取 actual_charge，其余取 pay_price；只算该服窗口内。参与：FishingGame 消耗鱼饵 Item_9201070 的人。"
               "黑五对比：X3_黑五_钓鱼整期回归_20261130/ground_truth.json（82 服 D1–D5；7 天为外推）。预期下限 $470/服/7天 出自该回归 README 的 P0。</p>"
               "<p>未核：前期版与节日版鱼饵/鱼币是否完全同一套道具 ID（按 ContentID 同为 21219100 推定）；R 级拆分、ROI、日榜结算本页未做。</p></div></details>")
    out.append("</main></body></html>")
    return "\n".join(out)


def main():
    _key()
    now = datetime.now()
    # 数仓约 1 小时延迟：截到上一个整点
    cutoff = now.replace(minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M:%S")
    insts = instances(cutoff)
    if "--check" in sys.argv:
        print(json.dumps(insts, ensure_ascii=False, indent=1))
        return
    status = {"name": "前期服钓鱼监控", "checked_at": now.strftime("%Y-%m-%d %H:%M"), "servers": len(insts)}
    if not insts:
        # 骨架模式：没上线就只记录状态，不出页
        status.update(ok=True, live=False, message="数仓里还没有 10072113 实例，未出页")
        json.dump(status, open(STATUS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(status["message"])
        return
    facts = config_facts()
    data, sqls = collect(insts, facts["skus"], cutoff)
    R = build(insts, data, facts, cutoff, now.strftime("%Y-%m-%d %H:%M"))
    page = render(R)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    dated = os.path.join(OUTPUT_DIR, f"{PAGE_NAME}_{now:%Y-%m-%d}.html")
    latest = os.path.join(OUTPUT_DIR, f"{PAGE_NAME}_latest.html")
    for p in (dated, latest):
        tmp = p + ".pending"
        open(tmp, "w", encoding="utf-8").write(page)
        os.replace(tmp, p)
    snap_dir = os.path.join(OUTPUT_DIR, "_early_fishing_snapshots")
    os.makedirs(snap_dir, exist_ok=True)
    json.dump({"cutoff": cutoff, "instances": insts, "facts": facts, "sql": sqls, "data": data}, open(os.path.join(snap_dir, f"{now:%Y%m%d_%H%M}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, default=str)
    status.update(ok=True, live=True, page=latest, cutoff=cutoff, done=R["tot"]["done"], running=R["tot"]["live"],
                  rev=round(R["tot"]["rev"], 2), buyers=R["tot"]["buyers"], dup_orders=R["dup"])
    json.dump(status, open(STATUS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
