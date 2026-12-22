# -*- coding: utf-8 -*-
r"""X3 历史上投行军外显（船皮/航迹）的活动，拿到的玩家付了多少（2026-11-02，圣诞行军外显抽奖定价用）。
用法: python -X utf8 ship_skin_pay.py
渠道（配置实查 x3-project gdconfig/tsv）：
  ① 秘宝拍卖行·返场商店（ActvExchange ContentID 1335，代币 1131 竞拍徽记，$99.99=200 个 ≈ $0.5/个）：船皮 1500–2000 / 航迹 200
  ② 深海转盘（ActvLuckyWheel Group 321，深海猎手=核心大奖）
口径：拿到的人=ods_user_asset change_type='1' 且 reason_id 对应渠道；付费=该人在「拿到日前 14 天~当天」买该活动礼包
      （iap_id_name 含 返场商店/徽记 或 转盘）的金额 + 同窗口全部付费。不算魔海宝藏/远征商店（赛季代币，非付费）。
"""
import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

SKIN = {"15065": "深海猎手", "15075": "Duck You!", "15085": "冰淇淋大冒险号", "15111": "守护鲸灵", "15135": "炽焰龙舟"}
TRAIL = {"15069": "蒸猎航迹", "15079": "鸭力航迹", "15089": "缤纷航迹", "15093": "庆典航迹", "15113": "鲸灵航迹", "15136": "炎龙航迹"}
ALL = {**SKIN, **TRAIL}
inl = ",".join(f"'Item_{k}'" for k in ALL)
REV = "(CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END)"
sql = f"""WITH g AS (SELECT a.user_id u, a.asset_id aid, a.reason_id rs, min(date(a.created_at)) d
  FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-01-01' AND '2026-11-01' AND a.change_type='1'
  AND a.asset_id IN ({inl}) AND a.reason_id IN ('activity_exchange','lucky_wheel_reward') GROUP BY 1,2,3),
pay AS (SELECT g.u, g.aid, g.rs,
  sum(CASE WHEN (dm.iap_id_name LIKE '%返场商店%' OR dm.iap_id_name LIKE '%徽记%' OR dm.iap_id_name LIKE '%转盘%') THEN {REV} ELSE 0 END) act,
  sum({REV}) tot
  FROM g LEFT JOIN v1090.ods_user_order o ON o.user_id=g.u AND o.pay_status=1
    AND o.partition_date BETWEEN '2026-01-01' AND '2026-11-01'
    AND date(o.created_at) BETWEEN g.d - INTERVAL '14' DAY AND g.d
  LEFT JOIN v1090.dim_iap dm ON dm.iap_id=o.iap_id GROUP BY 1,2,3)
SELECT aid, rs, count(*) n, approx_percentile(act,0.5) a50, avg(act) aavg, max(act) amax,
  sum(CASE WHEN act>0 THEN 1 ELSE 0 END) payers, approx_percentile(tot,0.5) t50
FROM pay GROUP BY 1,2 ORDER BY 1,2"""
rows = execute_sql(sql, "TRINO_HF") or []
print("道具 | 渠道 | 拿到人数 | 其中在该活动付过费 | 活动付费 中位/均值/最高 | 同窗口14天总付费中位")
for r in rows:
    k = r["aid"].replace("Item_", "")
    kind = "船皮" if k in SKIN else "航迹"
    print(f"{kind}·{ALL.get(k, k)} | {r['rs']} | {r['n']} | {r['payers']} | ${float(r['a50'] or 0):.0f} / ${float(r['aavg'] or 0):.0f} / ${float(r['amax'] or 0):.0f} | ${float(r['t50'] or 0):.0f}")
