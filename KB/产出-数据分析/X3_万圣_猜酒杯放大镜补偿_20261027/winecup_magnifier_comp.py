# -*- coding: utf-8 -*-
"""AI-43538 猜酒杯放大镜赠送补偿名单。

根因：服务端 ResetWineCupLevel 每进新关把 accumConsume / claimedThresholds 清零，
放大镜赠送阈值（ActvWineCup.MagnifierThresholds，整期累计口径）基本拿不到。
补偿 = 按整期累计倒酒数应得的阈值档数 × MagnifierRewardNum − 已通过阈值赠送拿到的放大镜（不足 0 记 0，不回收多发）。
  累计倒酒数 = Item_9201001 朗姆酒券 change_type=2 reason_id='wine_cup'（每倒一杯扣 1 张）
  已发       = Item_9201002 放大镜   change_type=1 reason_id='wine_cup_reward'（关卡奖励里没有放大镜，这个 reason 只有阈值赠送）
☠ 修复后累计值不归零：从热更那一刻当前关已倒次数接着累计，热更前已通关各关的消耗丢失 ⇒ 补偿截止时间(--until)取热更上线时刻。

用法: python winecup_magnifier_comp.py [--since "2026-10-26 00:00:00"] [--until "2026-10-27 15:00:00"]
产出: 同目录 补偿名单_<until>.csv（server_id,user_id,累计倒酒,应得,已发,补发）+ 控制台汇总
"""
import argparse, csv, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

THRESHOLDS = [10, 50, 100, 150, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1600, 1800, 2000]
REWARD_NUM = 1  # ActvWineCup.MagnifierRewardNum

ap = argparse.ArgumentParser()
ap.add_argument("--since", default="2026-10-26 00:00:00")
ap.add_argument("--until", default=None, help="截止时刻(含)，默认=数仓最新")
a = ap.parse_args()
until = "AND created_at <= TIMESTAMP '%s'" % a.until if a.until else ""
arr = "ARRAY[%s]" % ",".join(map(str, THRESHOLDS))
sql = f"""
WITH c AS (
  SELECT server_id, user_id,
         sum(CASE WHEN asset_id='Item_9201001' AND change_type='2' AND reason_id='wine_cup' THEN change_count ELSE 0 END) poured,
         sum(CASE WHEN asset_id='Item_9201002' AND change_type='1' AND reason_id='wine_cup_reward' THEN change_count ELSE 0 END) got
  FROM v1090.ods_user_asset
  WHERE asset_id IN ('Item_9201001','Item_9201002') AND partition_date >= '{a.since[:10]}'
    AND created_at >= TIMESTAMP '{a.since}' {until}
  GROUP BY 1, 2)
SELECT server_id, user_id, poured, got,
       cardinality(filter({arr}, x -> x <= poured)) * {REWARD_NUM} AS should
FROM c WHERE poured > 0
"""
rows = execute_sql(sql, "TRINO_HF")
if isinstance(rows, dict):
    sys.exit(json.dumps(rows, ensure_ascii=False)[:2000])
out = []
for r in rows:
    poured, got, should = int(r["poured"]), int(r["got"]), int(r["should"])
    out.append({"server_id": r["server_id"], "user_id": r["user_id"], "累计倒酒": poured, "应得": should,
                "已发": got, "补发": max(0, should - got)})
out.sort(key=lambda x: (-x["补发"], -x["累计倒酒"]))
tag = (a.until or "latest").replace(":", "").replace(" ", "_")
p = pathlib.Path(__file__).with_name("补偿名单_%s.csv" % tag)
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
need = [x for x in out if x["补发"] > 0]
over = [x for x in out if x["已发"] > x["应得"]]
print("玩过(倒过酒)人数 %d | 需补发 %d 人 共 %d 个放大镜 | 已发多于应得 %d 人(多 %d 个,不回收)" % (
    len(out), len(need), sum(x["补发"] for x in need), len(over), sum(x["已发"] - x["应得"] for x in over)))
from collections import Counter
print("补发个数分布:", sorted(Counter(x["补发"] for x in need).items()))
print("名单:", p)
for x in out:
    if str(x["user_id"]) == "1971603":
        print("工单玩家 1971603:", x)
