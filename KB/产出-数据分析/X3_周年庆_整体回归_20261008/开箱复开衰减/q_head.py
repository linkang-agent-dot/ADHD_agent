"""开箱复开衰减 · ②头部回购 vs 没回购对比（只读）。
人群 = 池1(09-04 08:00~09-14 08:00 北京) 开箱线花费 ≥$585 的玩家（96 服）。
分组 = 池2(09-21 08:00~09-28 08:00) 开箱线有无付费。
比：R级(09-03/09-20 快照)、各窗全游戏付费(节日内/开箱线/其他)、开箱次数(钥匙1226消耗)、是否已拥有柳柳/柳柳盛宴礼服/其他礼服类皮。
运行：cd C:\\ADHD_agent\\skills\\x3-festival-monitor && python <本文件>   → 同目录 head_compare.json
"""
import sys, os, json
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m

GT = json.load(open(os.path.join(HERE, "..", "gt.json"), encoding="utf-8"))
FEST = list(GT["pack_module"].keys())                       # 周年 170 包
BOX = [k for k, v in GT["pack_module"].items() if v in ("开箱豪礼连锁", "钥匙锚点", "福箱通行证")]
inl = lambda a: ",".join(f"'{x}'" for x in a)
SF = m.SERVER_FILTER
P1 = ("2026-09-04 08:00:00", "2026-09-14 08:00:00")
P2 = ("2026-09-21 08:00:00", "2026-09-28 08:00:00")
WIN = {  # 全游戏付费窗（北京时间）
    "pre14": ("2026-08-21 08:00:00", "2026-09-04 08:00:00"),
    "p1": P1,
    "gap": ("2026-09-14 08:00:00", "2026-09-21 08:00:00"),
    "p2": P2,
    "p4": ("2026-09-28 08:00:00", "2026-10-05 08:00:00"),
}
WIN_DAYS = {"pre14": 14, "p1": 10, "gap": 7, "p2": 7, "p4": 7}

# 1) 每人池1/池2 开箱线花费
rows = m.query(f"""
SELECT o.user_id uid, max(o.server_id) sid,
  sum(CASE WHEN o.created_at >= TIMESTAMP '{P1[0]}' AND o.created_at < TIMESTAMP '{P1[1]}' THEN o.pay_price ELSE 0 END) p1,
  sum(CASE WHEN o.created_at >= TIMESTAMP '{P2[0]}' AND o.created_at < TIMESTAMP '{P2[1]}' THEN o.pay_price ELSE 0 END) p2
FROM v1090.ods_user_order o
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-09-29'
  AND o.iap_id IN ({inl(BOX)}) {SF}
GROUP BY 1""", 100000)
head = {str(r["uid"]): {"sid": r["sid"], "box_p1": float(r["p1"]), "box_p2": float(r["p2"])} for r in rows if float(r["p1"]) >= 585}
uids = list(head.keys())
print("开箱线买家", len(rows), "头部", len(uids))
U = inl(uids)

# 2) 各窗全游戏付费 + 节日内/开箱线拆分
cases = []
for k, (a, b) in WIN.items():
    t = f"o.created_at >= TIMESTAMP '{a}' AND o.created_at < TIMESTAMP '{b}'"
    cases.append(f"sum(CASE WHEN {t} THEN o.pay_price ELSE 0 END) all_{k}")
    cases.append(f"sum(CASE WHEN {t} AND o.iap_id IN ({inl(FEST)}) THEN o.pay_price ELSE 0 END) fest_{k}")
    cases.append(f"sum(CASE WHEN {t} AND o.iap_id IN ({inl(BOX)}) THEN o.pay_price ELSE 0 END) box_{k}")
rows = m.query(f"""SELECT CAST(o.user_id AS varchar) uid, {', '.join(cases)}
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
 AND o.partition_date BETWEEN '2026-08-20' AND '2026-10-06' AND CAST(o.user_id AS varchar) IN ({U}) {SF}
GROUP BY 1""", 100000)
for r in rows:
    head[r["uid"]].update({k: float(v or 0) for k, v in r.items() if k != "uid"})

# 2b) 池2 窗口内非开箱线的钱去了哪个节日模块
rows = m.query(f"""SELECT CAST(o.user_id AS varchar) uid, o.iap_id, sum(o.pay_price) p
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
 AND o.partition_date BETWEEN '2026-09-20' AND '2026-09-29' AND o.created_at >= TIMESTAMP '{P2[0]}' AND o.created_at < TIMESTAMP '{P2[1]}'
 AND CAST(o.user_id AS varchar) IN ({U}) {SF} GROUP BY 1,2""", 100000)
p2_mod = defaultdict(lambda: defaultdict(float))
for r in rows:
    p2_mod[r["uid"]][GT["pack_module"].get(str(r["iap_id"]), "非节日")] += float(r["p"])

# 3) R 级快照
for snap in ("2026-09-03", "2026-09-20"):
    rows = m.query(f"""SELECT CAST(user_id AS varchar) uid, max(rlevel) rl FROM v1090.dl_user_rlevel_all_info
      WHERE game_cd=1090 AND partition_date='{snap}' AND CAST(user_id AS varchar) IN ({U}) GROUP BY 1""", 100000)
    for r in rows:
        head[r["uid"]]["r_" + snap] = r["rl"]

# 4) 拥有 / 开箱次数
ASSETS = {
    "hero_liuliu": ["Item_50014", "Item_500141", "Item_500142"],
    "skin_liuliu_feast": ["Item_53014"],                       # 盛宴礼服·柳柳（2025 一周年皮，池2 基础大奖）
    "skin_liuliu_other": ["Item_530141", "Item_530142"],
    "skin_frost_gilded": ["Item_5304302"],                     # 鎏金纪年·凌霜（池1 基础大奖，5000 抽阶段奖）
    "frost_supreme_part": ["Item_5304311"],                    # 池1 至尊组件（榜 Top20）
    "liuliu_supreme_part": ["Item_5301411"],                   # 池2 至尊组件（榜 Top20）
    "dress_other": ["Item_5301702", "Item_5301703", "Item_5304401", "Item_530593", "Item_5304301", "Item_53036"],
}
allids = [a for v in ASSETS.values() for a in v]
rows = m.query(f"""SELECT CAST(user_id AS varchar) uid, asset_id, min(created_at) first_at
FROM v1090.ods_user_asset WHERE change_type='1' AND asset_id IN ({inl(allids)})
 AND CAST(user_id AS varchar) IN ({U}) AND partition_date <= '2026-10-06' GROUP BY 1,2""", 100000)
own = defaultdict(dict)
for r in rows:
    own[r["uid"]][r["asset_id"]] = str(r["first_at"])
rows = m.query(f"""SELECT CAST(user_id AS varchar) uid,
  sum(CASE WHEN created_at >= TIMESTAMP '{P1[0]}' AND created_at < TIMESTAMP '{P1[1]}' THEN TRY_CAST(change_count AS bigint) ELSE 0 END) open_p1,
  sum(CASE WHEN created_at >= TIMESTAMP '{P2[0]}' AND created_at < TIMESTAMP '{P2[1]}' THEN TRY_CAST(change_count AS bigint) ELSE 0 END) open_p2
FROM v1090.ods_user_asset WHERE asset_id='Item_1226' AND change_type='2'
 AND partition_date BETWEEN '2026-09-03' AND '2026-09-29' AND CAST(user_id AS varchar) IN ({U}) GROUP BY 1""", 100000)
for r in rows:
    head[r["uid"]].update(open_p1=int(r["open_p1"] or 0), open_p2=int(r["open_p2"] or 0))

CUT = "2026-09-21 08:00:00"
for u, h in head.items():
    o = own.get(u, {})
    for k, ids in ASSETS.items():
        firsts = [o[a] for a in ids if a in o]
        h["own_" + k + "_before_p2"] = any(f < CUT for f in firsts)
        h["own_" + k + "_ever"] = bool(firsts)
    h["p2_modules"] = dict(p2_mod.get(u, {}))
    h["back"] = h["box_p2"] > 0

# 5) 汇总
def agg(us):
    n = len(us)
    s = lambda k: round(sum(head[u].get(k, 0) or 0 for u in us), 0)
    out = {"n": n}
    for k in WIN:
        out[f"all_{k}"] = s(f"all_{k}"); out[f"all_{k}_per_user_day"] = round(s(f"all_{k}") / n / WIN_DAYS[k], 2) if n else 0
        out[f"fest_{k}"] = s(f"fest_{k}"); out[f"box_{k}"] = s(f"box_{k}")
    out["p2_nonbox_fest"] = round(out["fest_p2"] - out["box_p2"], 0)
    out["p2_nonfest"] = round(out["all_p2"] - out["fest_p2"], 0)
    out["p2_vs_p1_all_per_day"] = round((out["all_p2"] / 7) / (out["all_p1"] / 10), 3) if out["all_p1"] else None
    out["p2_vs_pre14_all_per_day"] = round((out["all_p2"] / 7) / (out["all_pre14"] / 14), 3) if out["all_pre14"] else None
    out["open_p1"] = s("open_p1"); out["open_p2"] = s("open_p2")
    out["opened_any_p2"] = sum(1 for u in us if (head[u].get("open_p2") or 0) > 0)
    for k in ASSETS:
        out["own_" + k + "_before_p2"] = sum(1 for u in us if head[u]["own_" + k + "_before_p2"])
    out["own_any_dress_before_p2"] = sum(1 for u in us if head[u]["own_dress_other_before_p2"] or head[u]["own_skin_liuliu_feast_before_p2"])
    rl = defaultdict(int)
    for u in us: rl[head[u].get("r_2026-09-03") or "未分级"] += 1
    out["rlevel_0903"] = dict(rl)
    mods = defaultdict(float)
    for u in us:
        for mk, v in head[u]["p2_modules"].items(): mods[mk] += v
    out["p2_window_by_module"] = {k: round(v, 0) for k, v in sorted(mods.items(), key=lambda x: -x[1])}
    return out

back = [u for u in head if head[u]["back"]]; gone = [u for u in head if not head[u]["back"]]
res = {
    "定义": "头部=池1开箱线(130061-67,211110-120偶)花费≥$585；回购=池2窗内开箱线有付费。收入 sum(pay_price) pay_status=1 actual_charge>0；96服；北京时间窗",
    "windows": WIN, "win_days": WIN_DAYS, "assets": ASSETS,
    "summary": {"回购": agg(back), "没回购": agg(gone), "全部头部": agg(list(head))},
    "per_user": head,
}
json.dump(res, open(os.path.join(HERE, "head_compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k, v in res["summary"].items():
    print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != "p2_window_by_module"}, ensure_ascii=False))
    print("   p2模块", v["p2_window_by_module"])
