"""英雄 ROI 摊平方案取数：①玩家层挪账检验 ②英雄养成道具获得渠道（周年前两周 vs 周年）。写 h_gt.json。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/h_compute.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8"))
fest = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
V = "o.pay_status=1 AND o.actual_charge > 0"
SF = m.SERVER_FILTER
PRE = ("2026-08-21 08:00:00", "2026-09-04 08:00:00"); DUR = ("2026-09-04 08:00:00", "2026-09-18 08:00:00"); ALL = ("2026-09-04 08:00:00", "2026-10-05 08:00:00")
HERO = "d.iap_type IN ('英雄系','英雄皮肤')"
h = {}
# ① 玩家层：周年前两周付过费的人，按「周年头两周有没有买节日」分组，比英雄线花费变化
h["user_shift"] = m.query(f"""
WITH o2 AS (SELECT o.user_id, o.iap_id, o.pay_price p, CASE WHEN o.created_at < TIMESTAMP '{PRE[1]}' THEN 'pre' ELSE 'dur' END w
  FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '2026-08-20' AND '2026-09-19'
  AND o.created_at >= TIMESTAMP '{PRE[0]}' AND o.created_at < TIMESTAMP '{DUR[1]}' {SF}),
u AS (SELECT o2.user_id,
  sum(CASE WHEN w='pre' THEN p ELSE 0 END) pre_all, sum(CASE WHEN w='dur' THEN p ELSE 0 END) dur_all,
  sum(CASE WHEN w='pre' AND {HERO} THEN p ELSE 0 END) pre_hero, sum(CASE WHEN w='dur' AND {HERO} THEN p ELSE 0 END) dur_hero,
  sum(CASE WHEN w='dur' AND o2.iap_id IN ({inl(fest)}) THEN p ELSE 0 END) dur_fest
  FROM o2 LEFT JOIN v1090.dim_iap d ON o2.iap_id=d.iap_id GROUP BY 1)
SELECT CASE WHEN pre_all=0 THEN '周年前未付费' WHEN dur_fest>0 THEN '买了节日' WHEN dur_all>0 THEN '只买非节日' ELSE '周年头两周没付费' END grp,
  CASE WHEN pre_all>=500 THEN 'a.≥$500' WHEN pre_all>=100 THEN 'b.$100-499' WHEN pre_all>0 THEN 'c.<$100' ELSE 'd.0' END seg,
  count(*) users, round(sum(pre_all),0) pre_all, round(sum(dur_all),0) dur_all, round(sum(pre_hero),0) pre_hero, round(sum(dur_hero),0) dur_hero, round(sum(dur_fest),0) dur_fest
FROM u GROUP BY 1,2 ORDER BY 1,2""", 200)
# ② 英雄养成道具获得（96 服），按渠道
ITEMS = "(a.asset_id IN ('Item_52001','Item_52002','Item_52003','Item_19001','Item_19002','Item_19003','Item_1008') OR a.asset_id LIKE 'Item_510%' OR a.asset_id LIKE 'Item_191%' OR a.asset_id LIKE 'Item_1660%')"
sfa = SF.replace("o.server_id", "a.server_id")
def acq(t):
    return m.query(f"""SELECT CASE WHEN a.asset_id LIKE 'Item_510%' THEN '指定信物' WHEN a.asset_id LIKE 'Item_191%' THEN '专属技能书' WHEN a.asset_id LIKE 'Item_1660%' THEN '英雄装备宝箱' ELSE a.asset_id END item,
      CASE WHEN a.reason_id='buy_gift' AND a.reason_sub_id IN ({inl(fest)}) THEN '节日礼包'
           WHEN a.reason_id='buy_gift' THEN concat('礼包·', COALESCE(d.iap_type,'未知')) ELSE a.reason_id END ch,
      count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) q
    FROM v1090.ods_user_asset a LEFT JOIN v1090.dim_iap d ON a.reason_id='buy_gift' AND a.reason_sub_id=d.iap_id
    WHERE a.change_type='1' AND a.partition_date BETWEEN '{t[0][:10]}' AND '{t[1][:10]}' AND a.created_at >= TIMESTAMP '{t[0]}' AND a.created_at < TIMESTAMP '{t[1]}'
      AND {ITEMS} {sfa} GROUP BY 1,2""", 3000)
h["acq_pre"] = acq(PRE); h["acq_dur"] = acq(DUR); h["acq_all"] = acq(ALL)
json.dump(h, open(os.path.join(OUT, "h_gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k in h: print(k, len(h[k]))
