"""万圣分R投放偏好 → gt.json
Q1 各R在节日兑换店换什么：ods_user_asset change_type='2'，activity_exchange(101352-56) / shopitem_buy_item(1711/1721/1722)，按 兑换位×R。
Q2 中R外显直售买家画像：节前累充/近30天/节日花费/各线购买。
口径沿用 ..\X3_万圣_整体回归_20261109\口径统一.md（102服、10-16 08:00~11-07 08:00、R级10-15快照、pay_price剔测试单）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "X3_万圣_整体回归_20261109")
gt0 = json.load(open(os.path.join(BASE, "gt.json"), encoding="utf-8"))
line_r = json.load(open(os.path.join(BASE, "line_r.json"), encoding="utf-8"))
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
RA = m.RCLASS  # 用 rl / lt 别名
out = {}
# ---- Q1
out["ex"] = m.query(f"""SELECT split_part(a.reason_sub_id,'_',1) shop, a.reason_sub_id slot, a.asset_id cur, {RA} rb,
  count(distinct a.user_id) u, sum(a.change_count) amt, count(*) tx
FROM v1090.ods_user_asset a LEFT JOIN {m.rl_join('2026-10-15')} rl ON a.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND a.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND a.created_at < TIMESTAMP '2026-11-09 08:00:00'
AND a.change_type='2' AND ((a.reason_id='activity_exchange' AND split_part(a.reason_sub_id,'_',1) IN ('101352','101353','101354','101355','101356'))
  OR (a.reason_id='shopitem_buy_item' AND split_part(a.reason_sub_id,'_',1) IN ('1711','1721','1722'))) {sfa} GROUP BY 1,2,3,4""", 5000)
out["ex_shop"] = m.query(f"""SELECT split_part(a.reason_sub_id,'_',1) shop, {RA} rb, count(distinct a.user_id) u, sum(a.change_count) amt
FROM v1090.ods_user_asset a LEFT JOIN {m.rl_join('2026-10-15')} rl ON a.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND a.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND a.created_at < TIMESTAMP '2026-11-09 08:00:00'
AND a.change_type='2' AND ((a.reason_id='activity_exchange' AND split_part(a.reason_sub_id,'_',1) IN ('101352','101353','101354','101355','101356'))
  OR (a.reason_id='shopitem_buy_item' AND split_part(a.reason_sub_id,'_',1) IN ('1711','1721','1722'))) {sfa} GROUP BY 1,2""", 500)
# 活跃分母：窗口内登录过的各R人数
out["active_r"] = m.query(f"""SELECT {RA} rb, count(distinct a.user_id) u FROM v1090.ods_user_login a
LEFT JOIN {m.rl_join('2026-10-15')} rl ON a.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-10-16' AND '2026-11-07' {sfa} GROUP BY 1""", 50)
# ---- Q2 中R外显直售买家 vs 其他中R节日买家
P = line_r["packs"]; inl = lambda a: ",".join(f"'{x}'" for x in a)
lines = ["福箱线", "弹珠线", "猜酒杯线", "大富翁线", "外显直售", "货架"]
linesum = ", ".join(f"sum(CASE WHEN o.iap_id IN ({inl(P[l])}) THEN o.pay_price ELSE 0 END) s{i}" for i, l in enumerate(lines))
per = f"""SELECT o.user_id uid, max({RA}) rb, max(lt.ltv) ltv, sum(o.pay_price) allspend,
  sum(CASE WHEN o.iap_id IN ({inl(P['全部节日包'])}) THEN o.pay_price ELSE 0 END) fest, {linesum}
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08'
AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' {m.SERVER_FILTER} GROUP BY 1"""
out["ltv_join_sql"] = m.ltv_join('2026-10-15'); out["rclass"] = m.RCLASS
agg = ", ".join(f"round(sum(s{i}),0) rev{i}, count_if(s{i}>0) n{i}" for i in range(len(lines)))
out["q2_groups"] = m.query(f"""SELECT rb, (s4>0) cos_buyer, count(*) n, round(approx_percentile(ltv,0.25),0) ltv25, round(approx_percentile(ltv,0.5),0) ltv50, round(approx_percentile(ltv,0.75),0) ltv75,
  round(approx_percentile(fest,0.5),0) fest50, round(avg(fest),0) fest_avg, round(sum(fest),0) fest_sum, round(approx_percentile(allspend,0.5),0) all50, round(sum(allspend),0) all_sum, {agg}
FROM ({per}) t WHERE fest>0 GROUP BY 1,2""", 100)
out["q2_ltv_bucket"] = m.query(f"""SELECT rb, CASE WHEN ltv IS NULL THEN 'NA' WHEN ltv<200 THEN 'a<200' WHEN ltv<500 THEN 'b200-500' WHEN ltv<1000 THEN 'c500-1k' WHEN ltv<2000 THEN 'd1k-2k' ELSE 'e2k+' END lb,
  count(*) payers, count_if(fest>0) festbuyers, count_if(s4>0) cos, round(sum(s4),0) cosrev, round(sum(fest),0) festrev
FROM ({per}) t GROUP BY 1,2""", 200)
# 中R外显买家买的是哪几件
out["q2_packs"] = m.query(f"""SELECT {RA} rb, o.iap_id, count(distinct o.user_id) u, count(*) n, round(sum(o.pay_price),0) rev, max(o.pay_price) price
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08'
AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' {m.SERVER_FILTER} AND o.iap_id IN ({inl(P['外显直售'])}) GROUP BY 1,2""", 500)
out["lines"] = lines
json.dump(out, open(os.path.join(HERE, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k in ("ex_shop", "active_r", "q2_groups", "q2_ltv_bucket", "q2_packs"):
    print(k, len(out[k])); [print("  ", r) for r in out[k]]
print("ex", len(out["ex"]))
