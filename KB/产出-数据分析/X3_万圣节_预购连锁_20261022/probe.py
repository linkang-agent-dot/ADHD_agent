# -*- coding: utf-8 -*-
"""万圣预购连锁 106910 · 部署/SKU/领取 探针（只读）。
口径：数仓北京时间；预购实例 activity_start_time = 10-19 08:00 北京（=iGame 10-19 00:00 UTC），首个参与 = 实际放行时刻。
输出：probe.json（服段覆盖 / 19400 订单开放式扫描 / 免费档领取 / 预购相关 iap 名扫描）。
用法：python probe.py
"""
import sys, re, json, importlib.util, datetime as dt, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)

D = os.path.dirname(os.path.abspath(__file__))
AO = "106910"
PACKS = ["19400", "19403", "19401", "19402"]          # PackList 顺序：D0 付费 / D3 / D7 / D12（h=0/72/168/288）
SRV102 = hw._HW_SERVERS_102.split(",")
SRV114 = hw._HW_SERVERS_114.split(",")
q = lambda xs: ",".join(f"'{x}'" for x in xs)

def run(name, sql):
    rows = execute_sql(sql, "TRINO_HF")
    print(f"[{name}] {len(rows)} rows")
    if len(rows) >= 50000: print("  !!! 可能截断")
    return rows

out = {"run_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
# 1) 参与口径：各服实例 + 首个参与时刻
out["inst"] = run("inst", f"""
SELECT server_id, activity_id, CAST(activity_start_time AS varchar) st, CAST(activity_end_time AS varchar) et,
       count(DISTINCT user_id) u, CAST(min(created_at) AS varchar) first_seen, CAST(max(created_at) AS varchar) last_seen
FROM v1090.ods_user_activity WHERE partition_date>='2026-10-18' AND activity_type='0'
  AND json_extract_scalar(attribute1,'$.activityCfgID')='{AO}' GROUP BY 1,2,3,4""")
# 2) 订单开放式扫描：19400 全服全时段（含窗口外、服段外）
out["orders_19400"] = run("orders", f"""
SELECT server_id, user_id, order_id, iap_id, pay_price, actual_charge, currency_type, pay_channel, CAST(created_at AS varchar) t
FROM v1090.ods_user_order WHERE partition_date>='2026-10-01' AND pay_status=1 AND iap_id IN ({q(PACKS)})""")
# 3) 资产口径：四档 buy_gift 领取（免费档也走 OnBuyGiftReq → buy_gift?，按 reason 实测）
out["asset_claims"] = run("asset", f"""
SELECT reason_id, reason_sub_id, asset_id, count(*) n, count(DISTINCT user_id) u, sum(change_count) amt,
       CAST(min(created_at) AS varchar) t0, CAST(max(created_at) AS varchar) t1
FROM v1090.ods_user_asset WHERE partition_date>='2026-10-18' AND change_type='1'
  AND reason_sub_id IN ({q(PACKS)}) GROUP BY 1,2,3""")
# 3b) 免费档逐人领取（reason_sub_id in 免费三档）
out["free_claim_users"] = run("free_users", f"""
SELECT user_id, server_id, reason_sub_id, CAST(min(created_at) AS varchar) t
FROM v1090.ods_user_asset WHERE partition_date>='2026-10-21' AND change_type='1'
  AND reason_sub_id IN ('19403','19401','19402') GROUP BY 1,2,3""")
# 4) 预购名 iap 扫描（防漏族：dim_iap 里名字含 预购 的全部 iap 在 10 月成交）
out["preorder_name_iaps"] = run("name_scan", """
SELECT o.iap_id, count(*) n, count(DISTINCT o.user_id) u, sum(o.pay_price) rev, CAST(min(o.created_at) AS varchar) t0
FROM v1090.ods_user_order o WHERE o.partition_date>='2026-10-01' AND o.pay_status=1
  AND o.iap_id IN (SELECT iap_id FROM v1090.dim_iap WHERE iap_id_name LIKE '%预购%' OR iap_id_name LIKE '%Pre-order%' OR iap_id_name LIKE '%Preorder%')
GROUP BY 1""")
# 4b) dim_iap 里 19400-19403 是否已登记（名字有损乱码，只看有没有行）
out["dim_iap_rows"] = run("dim_iap", f"SELECT iap_id, iap_type, iap_type2, iap_type3, iap_type4 FROM v1090.dim_iap WHERE iap_id IN ({q(PACKS)})")
# 5) 数据新鲜度
out["max_order"] = run("max_o", "SELECT CAST(max(created_at) AS varchar) m FROM v1090.ods_user_order WHERE partition_date>='2026-10-21'")[0]["m"]
out["max_asset"] = run("max_a", "SELECT CAST(max(created_at) AS varchar) m FROM v1090.ods_user_asset WHERE partition_date>='2026-10-22'")[0]["m"]

srv_inst = sorted({r["server_id"] for r in out["inst"]}, key=int)
out["coverage"] = dict(n_inst_servers=len(srv_inst),
                       inst_minus_102=sorted(set(srv_inst) - set(SRV102), key=int),
                       w102_minus_inst=sorted(set(SRV102) - set(srv_inst), key=int),
                       in_2640_2750=sorted(set(srv_inst) & (set(SRV114) - set(SRV102)), key=int),
                       starts=sorted({r["st"] for r in out["inst"]}),
                       first_seen_min=min(r["first_seen"] for r in out["inst"]) if out["inst"] else None,
                       first_seen_by_server=sorted(((r["server_id"], r["first_seen"]) for r in out["inst"]), key=lambda x: x[1])[-5:])
ord_srv = {r["server_id"] for r in out["orders_19400"]}
out["coverage"]["order_servers_outside_inst"] = sorted(ord_srv - set(srv_inst), key=int)
out["coverage"]["orders_before_first_seen"] = [r for r in out["orders_19400"] if out["inst"] and r["t"] < out["coverage"]["first_seen_min"]]
json.dump(out, open(os.path.join(D, "probe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["coverage"], ensure_ascii=False, indent=1))
print("asset:", json.dumps(out["asset_claims"], ensure_ascii=False))
print("name_scan:", out["preorder_name_iaps"]); print("dim_iap:", out["dim_iap_rows"]); print("max", out["max_order"], out["max_asset"])
print("19400 orders:", len(out["orders_19400"]), "rev", sum(float(r["pay_price"]) for r in out["orders_19400"]))
