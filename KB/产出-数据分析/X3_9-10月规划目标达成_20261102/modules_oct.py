# -*- coding: utf-8 -*-
"""10 月 A：万圣各段主力模块占同窗大盘（成熟服 1000–1870）+ 挖孔包有没有卖（开放式核查）。
段（10-14 用户定，万圣排期变更通知顶部）：段1 福箱×夜玫瑰 10-16 15:46(实际放行)~10-26 08:00 / 段2 猜酒杯 10-26~10-31 08:00 / 段3 弹珠×阿迪娜 10-31 08:00~ 数据截止。
线映射 = 万圣日报 PACK_OVERRIDE 模块名归并。产出 modules_oct.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
d = load()
L = {"万圣福箱·连锁": "福箱线", "福箱通行证": "福箱线", "万圣福箱·钥匙锚点": "福箱线",
     "船长的酒窖(猜酒杯)": "猜酒杯线", "船长的酒窖·朗姆酒券锚点": "猜酒杯线", "猜酒杯通行证": "猜酒杯线",
     "阿迪娜弹弹乐·连锁": "弹珠线", "阿迪娜弹弹乐·锚点": "弹珠线", "星光集结": "弹珠线",
     "航海之路·成就礼包": "大富翁线", "航海之路·罗盘连锁": "大富翁线", "航海之路·存钱罐": "大富翁线", "航海之路·抽奖券": "大富翁线", "巡航通行证": "大富翁线",
     "万圣预购": "预购连锁", "万圣魔女·哈妮(CP644)": "哈妮连锁", "万圣魔女典藏(哈妮)": "英雄典藏/皮肤", "亡灵花祭典藏(露娜)": "英雄典藏/皮肤"}
lm = {p: L.get(m, "货架/其他") for p, m in d["hw_mod"].items()}
CASE = "COALESCE(CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in lm.items()) + " END,'非节日')"
L0 = "2026-10-16 15:46:00"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-10-26 08:00:00' THEN 'S1 福箱(10-16~25)' "
      "WHEN o.created_at < TIMESTAMP '2026-10-31 08:00:00' THEN 'S2 猜酒杯(10-26~30)' ELSE 'S3 弹珠(10-31~,未完)' END")
rows = q(f"""SELECT ph, ln, round(sum(r),0) rev, count(distinct uid) u FROM (
 SELECT {PH} ph, CASE WHEN o.iap_id IN ({inl(d['hw_ids'])}) AND o.created_at < TIMESTAMP '{HW1}' THEN {CASE} ELSE '非节日' END ln, {USD} r, o.user_id uid
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-10-16' AND '2026-11-02' AND {SF}
   AND o.created_at >= TIMESTAMP '{L0}') t GROUP BY GROUPING SETS ((ph, ln), (ph))""")
dig = q(f"""SELECT o.iap_id, count(distinct o.user_id) u, round(sum({USD}),0) rev FROM v1090.ods_user_order o
 WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-10-16' AND '2026-11-02'
 AND (o.iap_id IN ('13701','13702','13703','13704','13705','2108501','208561','208562') OR o.iap_id BETWEEN '208501' AND '208533') GROUP BY 1""")
out = {"seg": rows, "dig_scan_all_servers": dig}
json.dump(out, open(os.path.join(HERE, "modules_oct.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
tot = {r["ph"]: float(r["rev"]) for r in rows if r["ln"] is None}
for ph in sorted(tot):
    print(ph, f"大盘 ${tot[ph]:,.0f}")
    for r in sorted([r for r in rows if r["ph"] == ph and r["ln"]], key=lambda r: -float(r["rev"])):
        print(f"   {r['ln']:12s} ${float(r['rev']):>8,.0f}  {float(r['rev'])/tot[ph]*100:5.1f}%  买家{r['u']}")
print("挖孔包万圣期全服成交:", dig)
