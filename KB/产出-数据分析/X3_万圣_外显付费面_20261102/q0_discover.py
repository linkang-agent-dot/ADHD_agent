# -*- coding: utf-8 -*-
"""万圣外显发现：窗口内（10-16 15:46 ~ 11-02 08:00 北京，万圣 W1 102 服）新获得的所有外显类道具 × 渠道(reason_id/reason_sub_id) 去重人数。
外显类 = Item.tsv(origin/dev_festival) Type=21 英雄皮肤，或 Type=9 且子类 ∈ {4 头像框, 9 行军, 14 岛屿皮肤/航迹, 18 头衔, 19 装饰}。
同时取基线 10-01~10-15 同口径人数，用来判断是不是万圣新出现。产出 q0_discover.json。
运行：python -X utf8 q0_discover.py"""
import sys, json, csv, io, subprocess
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
T0, T1 = m.LAUNCH_TS, "2026-11-02 08:00:00"
raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/dev_festival:gdconfig/tsv/Item__Item.tsv"], capture_output=True).stdout.decode("utf-8", "replace")
rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
items = {r[0]: (r[1], r[2], r[4], r[7]) for r in rows if r and r[0].isdigit() and len(r) > 8
         and (r[4] == "21" or (r[4] == "9" and r[7] in ("4", "9", "14", "18", "19")))}
inl = ",".join(f"'Item_{i}'" for i in items)
SV = m._HW_SERVERS_102
def q(t0, t1):
    return m.query(f"""SELECT a.asset_id, a.reason_id, CASE WHEN a.reason_id='buy_gift' THEN a.reason_sub_id ELSE split_part(a.reason_sub_id,'_',1) END sub,
      count(distinct a.user_id) u, count(*) n
      FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}'
      AND a.created_at >= TIMESTAMP '{t0}' AND a.created_at < TIMESTAMP '{t1}' AND a.change_type='1'
      AND a.asset_id IN ({inl}) AND TRY_CAST(a.server_id AS INTEGER) IN ({SV}) GROUP BY 1,2,3""", 20000)
res = {"window": [T0, T1], "hw": q(T0, T1), "base": q("2026-10-01 08:00:00", "2026-10-16 08:00:00"), "items": items}
json.dump(res, open("q0_discover.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
base = {}
for x in res["base"]:
    base[x["asset_id"]] = base.get(x["asset_id"], 0) + int(x["u"])
for x in sorted(res["hw"], key=lambda x: (x["asset_id"], -int(x["u"]))):
    i = x["asset_id"].replace("Item_", "")
    nm = items.get(i, ("?",) * 4)
    print(i, nm[0], nm[1], f"T{nm[2]}/{nm[3]}", x["reason_id"], x["sub"], "u=", x["u"], "n=", x["n"], "base=", base.get(x["asset_id"], 0))
