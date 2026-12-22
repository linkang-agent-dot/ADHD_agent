# -*- coding: utf-8 -*-
"""万圣外显付费面图 · 取数（2026-11-02，照周年 q20_full.py + q21_moonveil3.py 的形式）。
口径＝日报 x3_halloween_daily：万圣 W1 102 服(SERVER_FILTER) / 节日礼包=load_festival_packs()(累充白名单120包+强制并入11包) /
  收入=REV_EXPR(usd取actual_charge,其余pay_price) / pay_status=1 / R级=10-15 快照优先+累充兜底(RCLASS)。
窗口：北京 2026-10-16 15:46（日报 LAUNCH_TS）~ 2026-11-02 08:00（=UTC 11-01 日末；节日 11-07 才结束，非终版）。
产出 q20_hw.json：
  user      每人节日花费 + R级
  user_mod  每人 × 日报模块 的节日花费（按模块图用）
  items     各外显 × 获得渠道(reason_id/sub) × 获得者 uid + R级（任意渠道，change_type=1）
  tiers     哈妮/露娜典藏三档阶梯礼包 每人买到第几档
  price     相关礼包 dim_iap 价格
运行：python -X utf8 q20_hw.py
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = os.path.dirname(os.path.abspath(__file__))
T0, T1 = m.LAUNCH_TS, "2026-11-02 08:00:00"
SNAP = "2026-10-15"
ids, mod = m.load_festival_packs()
inl = lambda a: ",".join(f"'{x}'" for x in a)
RJ = (f"LEFT JOIN {m.rl_join(SNAP)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(SNAP)} lt ON o.user_id=lt.user_id")
FB = (f"FROM v1090.ods_user_order o {RJ} WHERE o.pay_status=1 AND {m.ts_where(T0, T1)} {m.SERVER_FILTER} "
      f"AND o.iap_id IN ({inl(ids)})")
res = {"meta": {"window_bj": [T0, T1], "snap": SNAP, "servers": m.N_SERVERS, "packs": len(ids)}}
def run(k, sql, lim=60000):
    rows = m.query(sql, lim); res[k] = rows
    print(k, len(rows)); assert len(rows) < lim, k + " 截断"
run("user", f"SELECT o.user_id uid, max({m.RCLASS}) rb, round(sum({m.REV_EXPR}),2) rev {FB} GROUP BY 1")
run("user_mod", f"SELECT o.user_id uid, {m.build_module_case(mod)} md, round(sum({m.REV_EXPR}),2) rev {FB} GROUP BY 1,2")
GROUPS = {
    "哈妮典藏·万圣魔女": ["5303601"], "露娜典藏·亡灵花祭": ["5304503"],
    "预购·南瓜灯岬主城": ["81001"], "万圣之约·南瓜糖果屋": ["152033", "152034", "152035"],
    "夜玫瑰私密·玫瑰私语": ["5304204"], "阿迪娜私密·午夜猎痕": ["5302205"],
    "传说·血月伪装夜玫瑰": ["5304202"], "至尊·血月伪装高级": ["5304211"],
    "传说·月蚀猎装阿迪娜": ["5302203"], "至尊·月蚀猎装高级": ["5302211"],
    "头像框·血月": ["5304212"], "头像框·月蚀": ["5302212"],
    "猜酒杯50关·窖藏侍酒师赛米拉": ["5301705"],
}
case = "CASE " + " ".join(f"WHEN a.asset_id IN ({inl('Item_' + i for i in v)}) THEN '{k}'" for k, v in GROUPS.items()) + " END"
allids = inl("Item_" + i for v in GROUPS.values() for i in v)
RCa = m.RCLASS
run("items", f"""SELECT {case} g, a.user_id uid, max({RCa}) rb, a.reason_id rid,
  CASE WHEN a.reason_id='buy_gift' THEN a.reason_sub_id ELSE split_part(a.reason_sub_id,'_',1) END sub, min(a.created_at) t
  FROM v1090.ods_user_asset a
  LEFT JOIN {m.rl_join(SNAP)} rl ON a.user_id=rl.user_id LEFT JOIN {m.ltv_join(SNAP)} lt ON a.user_id=lt.user_id
  WHERE a.partition_date BETWEEN '{T0[:10]}' AND '{T1[:10]}' AND a.created_at >= TIMESTAMP '{T0}' AND a.created_at < TIMESTAMP '{T1}'
    AND a.change_type='1' AND a.asset_id IN ({allids}) AND TRY_CAST(a.server_id AS INTEGER) IN ({m._HW_SERVERS_102})
  GROUP BY 1,2,4,5""")
TIERS = {"哈妮": ["19374", "19375", "19376"], "露娜": ["19377", "19378", "19379"]}
tc = "CASE " + " ".join(f"WHEN o.iap_id IN ({inl(v)}) THEN '{k}'" for k, v in TIERS.items()) + " END"
run("tiers", f"""SELECT h, rb, k, count(*) u FROM (SELECT {tc} h, o.user_id uid, max({m.RCLASS}) rb, count(distinct o.iap_id) k
  {FB} AND o.iap_id IN ({inl(TIERS['哈妮'] + TIERS['露娜'])}) GROUP BY 1,2) t GROUP BY 1,2,3""")
PK = ["19374", "19375", "19376", "19377", "19378", "19379", "19400", "211172", "820041", "820042",
      "2020011", "2020012", "2020013", "2020014", "2020015", "2020017"]
run("price", f"""SELECT d.iap_id, max(d.iap_price) p, (SELECT count(distinct o.user_id) FROM v1090.ods_user_order o
  WHERE o.pay_status=1 AND {m.ts_where(T0, T1)} {m.SERVER_FILTER} AND o.iap_id=d.iap_id) buyers
  FROM v1090.dim_iap d WHERE d.iap_id IN ({inl(PK)}) GROUP BY 1""", 100)
res["groups"] = GROUPS
json.dump(res, open(os.path.join(OUT, "q20_hw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
