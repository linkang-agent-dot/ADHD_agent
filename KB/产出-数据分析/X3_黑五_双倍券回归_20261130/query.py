# -*- coding: utf-8 -*-
"""双倍券(103740 领券 + 103741 专区) 回归取数 · 只读 Datain 1090 / TRINO_HF。
★ 窗口终点参数化：阶段版 END='2026-11-30 00:00:00'（截至 11-29 完整日，北京）；
  12-02 后补整期：python query.py --end "2026-12-02 08:00:00" --tag full
  （活动北京 11-21 08:00 → 12-02 07:59；对照窗自动取「开场前等长窗」，R 快照=开场前一天）
所有 SQL 落 sql/<tag>_<名>.sql，结果落 data/<tag>_<名>.json，compute.py 只读这些 JSON。
"""
import argparse, json, sys, time, csv
from datetime import datetime, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from query_trino import execute_sql  # noqa: E402

ROOT = Path(__file__).resolve().parent
COUPON = [str(3740001 + i) for i in range(19)]
CFG = json.loads((ROOT / "config_snapshot.json").read_text(encoding="utf-8"))["master@开场前"]
ORIG = [p["original"] for p in CFG["coupon_packs"]]
GM_LIST = Path(r"C:\ADHD_agent\KB\_自动流水\BUG排查\20261124_双倍券残留预占GM释放\coupon_release_list_1123.csv")
LIM = 1_000_000
# 净增量对照窗（北京，左闭右开）：C1 主对照=黑五 W1 福箱开场峰（11-13~16）之后、双倍券之前；
# C2 敏感性=万圣结束（11-07）后、黑五开场（11-13）前的无节日窗。窗长不等 → 一律按日均归一。
C1 = ("2026-11-17 08:00:00", "2026-11-21 08:00:00")
C2 = ("2026-11-08 08:00:00", "2026-11-13 08:00:00")


def q(ids):
    return ",".join("'" + x + "'" for x in ids)


def build(start, end):
    s = datetime.strptime(start, "%Y-%m-%d %H:%M:%S")
    e = datetime.strptime(end, "%Y-%m-%d %H:%M:%S")
    pre_s = s - (e - s)                      # 开场前等长对照窗
    pre28 = s - timedelta(days=28)           # 稳健性：开场前 28 天
    snap = (s - timedelta(days=1)).strftime("%Y-%m-%d")
    pd0 = (pre28 - timedelta(days=1)).strftime("%Y-%m-%d")
    pd1 = e.strftime("%Y-%m-%d")
    P = dict(S=start, E=end, PS=pre_s.strftime("%Y-%m-%d %H:%M:%S"), P28=pre28.strftime("%Y-%m-%d %H:%M:%S"),
             SNAP=snap, PD0=pd0, PD1=pd1, C=q(COUPON), O=q(ORIG))
    # 服段 = 参与口径：窗口内领过券(Item_3740000 activity_reward)的服
    SRV = """srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '{PD_S}' AND '{PD1}' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '{S}' AND created_at<TIMESTAMP '{E}')""".format(PD_S=start[:10], **P)
    ORD = """ord AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,upper(o.currency_type) cur
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '{PD0}' AND '{PD1}' AND o.pay_status=1 AND o.actual_charge>0
 AND o.created_at>=TIMESTAMP '{P28}' AND o.created_at<TIMESTAMP '{E}')""".format(**P)
    AST = """ast AS (SELECT a.user_id,a.server_id,a.created_at,a.change_type,a.reason_id,a.reason_sub_id,a.change_count
 FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '{PD_S}' AND '{PD1N}' AND a.asset_id='Item_3740000')""".format(
        PD_S=start[:10], PD1N=(e + timedelta(days=2)).strftime("%Y-%m-%d"), **P)
    J = {}
    J["servers"] = f"WITH {SRV} SELECT server_id FROM srv ORDER BY 1"
    # 券流水：按日×增减×reason×sub（含活动结束回收，故终点多看 2 天）
    J["coupon_assets"] = f"""WITH {SRV}, {AST}
SELECT cast(date(created_at) as varchar) day,change_type,reason_id,reason_sub_id,count(*) ev,count(DISTINCT user_id) users,sum(change_count) qty
FROM ast GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"""
    # 每人一行：领券/用券/回收、券包单、19 原包(窗内/等长对照/28天)、全游戏付费(同三窗)、R 快照
    J["user"] = f"""WITH {SRV}, {ORD}, {AST},
c AS (SELECT user_id,
 sum(CASE WHEN change_type='1' AND reason_id='activity_reward' AND created_at>=TIMESTAMP '{P['S']}' AND created_at<TIMESTAMP '{P['E']}' THEN change_count ELSE 0 END) got,
 sum(CASE WHEN change_type='2' AND reason_id='buy_gift' AND created_at>=TIMESTAMP '{P['S']}' AND created_at<TIMESTAMP '{P['E']}' THEN change_count ELSE 0 END) used,
 min(CASE WHEN change_type='1' AND reason_id='activity_reward' THEN created_at END) first_got
 FROM ast GROUP BY 1),
o AS (SELECT user_id, max(server_id) server_id,
 sum(CASE WHEN created_at>=TIMESTAMP '{P['S']}' THEN pay_price ELSE 0 END) pay_w,
 sum(CASE WHEN created_at>=TIMESTAMP '{P['PS']}' AND created_at<TIMESTAMP '{P['S']}' THEN pay_price ELSE 0 END) pay_p,
 sum(CASE WHEN created_at<TIMESTAMP '{P['S']}' THEN pay_price ELSE 0 END) pay_28,
 sum(CASE WHEN created_at>=TIMESTAMP '{P['S']}' AND iap_id IN ({P['C']}) THEN pay_price ELSE 0 END) cp_usd,
 count_if(created_at>=TIMESTAMP '{P['S']}' AND iap_id IN ({P['C']})) cp_n,
 count(DISTINCT CASE WHEN created_at>=TIMESTAMP '{P['S']}' AND iap_id IN ({P['C']}) THEN iap_id END) cp_sku,
 sum(CASE WHEN created_at>=TIMESTAMP '{P['S']}' AND iap_id IN ({P['O']}) THEN pay_price ELSE 0 END) or_w,
 sum(CASE WHEN created_at>=TIMESTAMP '{P['PS']}' AND created_at<TIMESTAMP '{P['S']}' AND iap_id IN ({P['O']}) THEN pay_price ELSE 0 END) or_p,
 sum(CASE WHEN created_at<TIMESTAMP '{P['S']}' AND iap_id IN ({P['O']}) THEN pay_price ELSE 0 END) or_28,
 min(CASE WHEN iap_id IN ({P['C']}) THEN created_at END) first_cp
 FROM ord GROUP BY 1),
u AS (SELECT user_id FROM c UNION SELECT user_id FROM o),
r AS (SELECT user_id,rlevel FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date='{P['SNAP']}')
SELECT u.user_id,o.server_id,coalesce(c.got,0) got,coalesce(c.used,0) used,cast(c.first_got as varchar) first_got,
 round(coalesce(o.pay_w,0),2) pay_w,round(coalesce(o.pay_p,0),2) pay_p,round(coalesce(o.pay_28,0),2) pay_28,
 round(coalesce(o.cp_usd,0),2) cp_usd,coalesce(o.cp_n,0) cp_n,coalesce(o.cp_sku,0) cp_sku,
 round(coalesce(o.or_w,0),2) or_w,round(coalesce(o.or_p,0),2) or_p,round(coalesce(o.or_28,0),2) or_28,
 cast(o.first_cp as varchar) first_cp, coalesce(r.rlevel,'none') rlevel
FROM u LEFT JOIN c ON u.user_id=c.user_id LEFT JOIN o ON u.user_id=o.user_id LEFT JOIN r ON u.user_id=r.user_id"""
    # SKU × 窗口：19 券包 + 19 原包（窗内 / 等长对照 / 28 天）
    J["sku"] = f"""WITH {SRV}, {ORD},
w AS (SELECT CASE WHEN created_at>=TIMESTAMP '{P['S']}' THEN 'win' WHEN created_at>=TIMESTAMP '{P['PS']}' THEN 'pre' ELSE 'pre28only' END win,* FROM ord
 WHERE iap_id IN ({P['C']}) OR iap_id IN ({P['O']}))
SELECT win,iap_id,cur,count(*) n,count(DISTINCT user_id) buyers,round(sum(pay_price),2) usd FROM w GROUP BY 1,2,3 ORDER BY 1,2,3"""
    # 逐日：券包/原包/全服段付费（各自聚合，最后按日关联，禁多表直接 JOIN）
    J["daily"] = f"""WITH {SRV}, {ORD}
SELECT cast(date(created_at) as varchar) day,
 count(DISTINCT user_id) payers, round(sum(pay_price),2) usd,
 count(DISTINCT CASE WHEN iap_id IN ({P['C']}) THEN user_id END) cp_buyers, count_if(iap_id IN ({P['C']})) cp_n,
 round(sum(CASE WHEN iap_id IN ({P['C']}) THEN pay_price ELSE 0 END),2) cp_usd,
 count(DISTINCT CASE WHEN iap_id IN ({P['O']}) THEN user_id END) or_buyers,
 round(sum(CASE WHEN iap_id IN ({P['O']}) THEN pay_price ELSE 0 END),2) or_usd,
 round(sum(CASE WHEN iap_id LIKE '3735%' THEN pay_price ELSE 0 END),2) bf3735_usd,
 count(DISTINCT CASE WHEN iap_id LIKE '3735%' THEN user_id END) bf3735_buyers
FROM ord WHERE NOT (created_at>=TIMESTAMP '{start[:10]} 00:00:00' AND created_at<TIMESTAMP '{P['S']}')
GROUP BY 1 ORDER BY 1"""
    # ── 净增量（与折扣券一期口径对齐）：按北京 08:00 日切（=UTC 日）分类聚合，窗口用精确时间戳 ──
    # 类别：fam=19 原包+19 券包；disc=折扣券挂券 SKU；bf=3735 黑五礼包；other=其余全部（节日自然抬升系数用）
    DISC = q(["207104", "207106", "207108", "207110", "207112", "208503", "208504", "208505", "208506", "208507",
              "280002", "280004", "280005", "3791101", "3791102", "3791103", "3791104", "3791105"])
    CLS = f"""CASE WHEN iap_id IN ({P['C']}) OR iap_id IN ({P['O']}) THEN 'fam' WHEN iap_id IN ({DISC}) THEN 'disc'
 WHEN iap_id LIKE '3735%' THEN 'bf' ELSE 'other' END"""
    WINS = [("win", P["S"], P["E"]), ("c1", C1[0], C1[1]), ("c2", C2[0], C2[1]),
            ("s1", P["S"], "2026-11-26 08:00:00"), ("s2", "2026-11-26 08:00:00", P["E"])]  # s1/s2=本窗分段（折扣券前/重叠后）
    def mk(ws):
        return "CASE " + " ".join(f"WHEN created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' THEN '{k}'" for k, a, b in ws) + " END"
    wcase = mk(WINS[:3]); scase = mk(WINS[3:])
    J["inc_windows"] = f"""WITH {SRV}, {ORD}, x AS (SELECT {wcase} w, {CLS} cls, user_id, pay_price FROM ord)
SELECT w, cls, count(*) n, count(DISTINCT user_id) buyers, round(sum(pay_price),2) usd FROM x WHERE w IS NOT NULL GROUP BY 1,2
UNION ALL SELECT w, 'ALL', count(*), count(DISTINCT user_id), round(sum(pay_price),2) FROM x WHERE w IS NOT NULL GROUP BY 1"""
    # 族外挤压 DID：每人 本窗 / C1 / C2 的全部付费与族外付费（族=19 原包+19 券包）+ 是否券包买家 / 是否领券 + R 快照
    J["did_user"] = f"""WITH {SRV}, {ORD},
x AS (SELECT {wcase} w, {CLS} cls, user_id, pay_price FROM ord),
u AS (SELECT user_id,
 sum(CASE WHEN w='win' THEN pay_price ELSE 0 END) all_w, sum(CASE WHEN w='win' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_w,
 sum(CASE WHEN w='c1' THEN pay_price ELSE 0 END) all_c1, sum(CASE WHEN w='c1' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_c1,
 sum(CASE WHEN w='c2' THEN pay_price ELSE 0 END) all_c2, sum(CASE WHEN w='c2' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_c2,
 count_if(w='win' AND cls='fam') fam_n_w FROM x WHERE w IS NOT NULL GROUP BY 1),
b AS (SELECT DISTINCT user_id FROM ord WHERE iap_id IN ({P['C']}) AND created_at>=TIMESTAMP '{P['S']}'),
c AS (SELECT DISTINCT a.user_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND a.asset_id='Item_3740000' AND a.change_type='1' AND a.reason_id='activity_reward'
 AND a.created_at<TIMESTAMP '{P['E']}'),
r AS (SELECT user_id,rlevel FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date='{P['SNAP']}')
SELECT u.user_id, round(all_w,2) all_w, round(nf_w,2) nf_w, round(all_c1,2) all_c1, round(nf_c1,2) nf_c1, round(all_c2,2) all_c2, round(nf_c2,2) nf_c2,
 (b.user_id IS NOT NULL) buyer, (c.user_id IS NOT NULL) claimed, coalesce(r.rlevel,'none') rlevel
FROM u LEFT JOIN b ON u.user_id=b.user_id LEFT JOIN c ON u.user_id=c.user_id LEFT JOIN r ON u.user_id=r.user_id
WHERE all_w>0 AND (all_c1>0 OR all_c2>0)"""
    J["inc_segments"] =J["inc_windows"].replace(wcase, scase)
    J["inc_daily_utc"] = f"""WITH {SRV}, {ORD}, x AS (SELECT cast(date(created_at - INTERVAL '8' HOUR) as varchar) d, {CLS} cls, user_id, pay_price FROM ord
 WHERE created_at<TIMESTAMP '{P['E']}')
SELECT d, count(DISTINCT user_id) payers, round(sum(pay_price),2) usd,
 round(sum(CASE WHEN cls='fam' THEN pay_price ELSE 0 END),2) fam, round(sum(CASE WHEN cls='other' THEN pay_price ELSE 0 END),2) other,
 round(sum(CASE WHEN cls='disc' THEN pay_price ELSE 0 END),2) disc, round(sum(CASE WHEN cls='bf' THEN pay_price ELSE 0 END),2) bf
FROM x GROUP BY 1 ORDER BY 1"""
    # 价位档去重买家（窗内券包；分母=窗口付费玩家）
    J["tier_buyers"] = f"""WITH {SRV}, {ORD}
SELECT CASE WHEN pay_price<=3 THEN '$0.99–2.99' WHEN pay_price<=5 THEN '$4.99' WHEN pay_price<=10 THEN '$9.99'
 WHEN pay_price<=20 THEN '$19.99' ELSE '$59.99–99.99' END tier, count(DISTINCT user_id) buyers
FROM ord WHERE created_at>=TIMESTAMP '{P['S']}' AND iap_id IN ({P['C']}) GROUP BY 1"""
    # 同窗折扣券(1278/1279)用券人数（11-26 起，看分流）
    J["discount_daily"] = f"""WITH {SRV}
SELECT cast(date(a.created_at) as varchar) day,a.asset_id,a.change_type,a.reason_id,count(DISTINCT a.user_id) users,sum(a.change_count) qty
FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
WHERE a.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND a.asset_id IN ('Item_1278','Item_1279')
 AND a.created_at<TIMESTAMP '{P['E']}' GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"""
    # 折扣券(11-26 起)用券人 × 双倍券买家：每人 11-26 前/后的券包单与是否用过折扣券（看分流）
    J["discount_overlap"] = f"""WITH {SRV},
d AS (SELECT DISTINCT a.user_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-26' AND '{P['PD1']}' AND a.asset_id IN ('Item_1278','Item_1279') AND a.change_type='2' AND a.reason_id='buy_gift'
 AND a.created_at<TIMESTAMP '{P['E']}'),
o AS (SELECT o.user_id, count_if(o.created_at<TIMESTAMP '2026-11-26 00:00:00') n_before, count_if(o.created_at>=TIMESTAMP '2026-11-26 00:00:00') n_after
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ({P['C']})
 AND o.created_at>=TIMESTAMP '{P['S']}' AND o.created_at<TIMESTAMP '{P['E']}' GROUP BY 1)
SELECT (d.user_id IS NOT NULL) used_discount, (o.n_before>0) cp_before, (o.n_after>0) cp_after, count(*) users
FROM o FULL JOIN d ON o.user_id=d.user_id GROUP BY 1,2,3 ORDER BY 1,2,3"""
    # DAU（服段内）
    J["dau"] = f"""WITH {SRV}
SELECT cast(date(l.created_at) as varchar) day,count(DISTINCT l.user_id) dau FROM iceberg.v1090.ods_user_login l JOIN srv ON l.server_id=srv.server_id
WHERE l.partition_date BETWEEN '{P['PD0']}' AND '{P['PD1']}' AND l.created_at>=TIMESTAMP '{P['P28']}' AND l.created_at<TIMESTAMP '{P['E']}' GROUP BY 1 ORDER BY 1"""
    # 券包单 vs 扣券 逐单对账（同服同人 ≤5 秒）
    J["recon"] = f"""WITH {SRV},
o AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,o.order_id FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ({P['C']})
 AND o.created_at>=TIMESTAMP '{P['S']}' AND o.created_at<TIMESTAMP '{P['E']}'),
d AS (SELECT a.user_id,a.server_id,a.created_at,a.reason_sub_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND a.asset_id='Item_3740000' AND a.change_type='2'
 AND a.created_at>=TIMESTAMP '{P['S']}' AND a.created_at<TIMESTAMP '{P['E']}')
SELECT (SELECT count(*) FROM o) orders,(SELECT count(*) FROM d) debits,
 (SELECT count(*) FROM o WHERE NOT EXISTS (SELECT 1 FROM d WHERE d.user_id=o.user_id AND abs(date_diff('second',d.created_at,o.created_at))<=5)) orders_without_debit,
 (SELECT count(*) FROM d WHERE NOT EXISTS (SELECT 1 FROM o WHERE d.user_id=o.user_id AND abs(date_diff('second',d.created_at,o.created_at))<=5)) debits_without_order,
 (SELECT count(*) FROM (SELECT user_id,iap_id FROM o GROUP BY 1,2 HAVING count(*)>1)) dup_user_sku"""
    # 锁券相关：GM 释放名单 60 人的领券/券包单（释放 11-24 20:57 前后）+ 2803199
    gm = [r["user_id"] for r in csv.DictReader(GM_LIST.open(encoding="utf-8"))] + ["2803199"]
    J["lock_users"] = f"""SELECT o.user_id,o.server_id,o.iap_id,cast(o.created_at as varchar) t,o.pay_price,upper(o.currency_type) cur,o.pay_channel
FROM iceberg.v1090.ods_user_order o WHERE o.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND o.pay_status=1
 AND o.iap_id IN ({P['C']}) AND o.user_id IN ({q(gm)}) AND o.created_at<TIMESTAMP '{P['E']}' ORDER BY 1,4"""
    J["lock_assets"] = f"""SELECT a.user_id,cast(a.created_at as varchar) t,a.change_type,a.reason_id,a.reason_sub_id,a.change_count,a.balance
FROM iceberg.v1090.ods_user_asset a WHERE a.partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND a.asset_id='Item_3740000'
 AND a.user_id IN ({q(gm)}) AND a.created_at<TIMESTAMP '{P['E']}' ORDER BY 1,2"""
    # 2803199 退款案：该人窗口内全部券包单 + 金砖/券流水里的扣回
    J["refund_2803199"] = f"""SELECT cast(created_at as varchar) t,asset_id,change_type,reason_id,reason_sub_id,change_count,balance
FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '{start[:10]}' AND '{P['PD1']}' AND user_id='2803199'
 AND (asset_id IN ('Item_3740000','Item_1700') OR reason_sub_id IN ({P['C']})) ORDER BY 1"""
    return P, J


def run(tag, name, sql):
    (ROOT / "sql").mkdir(exist_ok=True); (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "sql" / f"{tag}_{name}.sql").write_text(sql, encoding="utf-8")
    t = time.time()
    for k in range(3):
        try:
            res = execute_sql(sql, limit=LIM, datasource="TRINO_HF"); break
        except Exception as ex:  # noqa
            if k == 2: raise
            print("retry", name, ex, flush=True); time.sleep(10)
    assert res["row_count"] < LIM, f"{name} 截断"
    res.update(queried_at=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=round(time.time() - t, 1), datasource="TRINO_HF")
    (ROOT / "data" / f"{tag}_{name}.json").write_text(json.dumps(res, ensure_ascii=False, default=str), encoding="utf-8")
    print(name, res["row_count"], res["seconds"], flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-11-21 08:00:00")
    ap.add_argument("--end", default="2026-11-30 00:00:00")
    ap.add_argument("--tag", default="stage")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    P, J = build(a.start, a.end)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / f"{a.tag}_params.json").write_text(json.dumps({k: v for k, v in P.items() if k not in ("C", "O")}, ensure_ascii=False, indent=1), encoding="utf-8")
    names = [n for n in J if not a.only or n in a.only.split(",")]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: run(a.tag, n, J[n]), names))
