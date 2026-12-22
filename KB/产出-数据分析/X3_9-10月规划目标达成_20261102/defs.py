# -*- coding: utf-8 -*-
"""口径定义（只读复用监控脚本的白名单，不自造）。
- 服段：X3 成熟服 server_id 1000–1870（规划锁死口径）
- 收入：usd 取 actual_charge，否则 pay_price；pay_status=1
- 节日礼包（A 口径，主口径）= 各节日 白名单 × 时间窗（每单只归一个节日）：
    万圣 = x3_halloween_daily.load_festival_packs()（ActvOnline 100614 累充白名单@origin/dev_festival + ALWAYS_INCLUDE，138 包），窗 10-16 08:00~11-07 08:00
    周年 = 周年 FINAL compute.py 同法（x3_anniversary_daily.load_festival_packs() + FINAL 补的 13 包），窗 09-04 08:00~10-05 08:00
    马戏/深海/世界杯/夏日/尼罗 = x3_cumulative_monitor.FESTIVALS 原谓词
- 节日礼包（B 口径，复现 07-30 基线用的近似）= 当前 v1090.dim_iap 中 iap_type3='节日活动' OR iap_type4='节日礼包'（07-30 当时用的是 iap_type='混合-节日活动'，该分类 08-31 已被数据组重构，原值不存在）
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
HERE = os.path.dirname(os.path.abspath(__file__))
USD = "(CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END)"
SF = "TRY_CAST(o.server_id AS INTEGER) BETWEEN 1000 AND 1870"
HW0, HW1 = "2026-10-16 08:00:00", "2026-11-07 08:00:00"
AN0, AN1 = "2026-09-04 08:00:00", "2026-10-05 08:00:00"

def inl(a): return ",".join(f"'{x}'" for x in a)

def load():
    cache = os.path.join(HERE, "packs.json")
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    import x3_halloween_daily as h
    hw_ids, hw_mod = h.load_festival_packs()
    import x3_anniversary_daily as a
    an_ids, an_mod = a.load_festival_packs()
    an_mod = dict(an_mod)
    an_mod.update({"130079": "寻宝券锚点", "130080": "寻宝券锚点", "130081": "寻宝券锚点", "130082": "寻宝券锚点", "130083": "寻宝券锚点",
            "207130": "大富翁罗盘连锁", "81323": "寻宝门票特惠", "81324": "寻宝门票特惠", "81325": "寻宝门票特惠",
            "13045": "弹珠锚点", "13046": "弹珠锚点", "13047": "弹珠锚点", "13048": "弹珠锚点", "13049": "弹珠锚点",
            "13034": "扭蛋券礼包", "13035": "扭蛋券礼包", "13036": "扭蛋券礼包", "13037": "扭蛋券礼包", "13038": "扭蛋券礼包"})
    an_ids = list(an_ids)
    for p in ("13034","13035","13036","13037","13038","81323","81324","81325","13045","13046","13047","13048","13049"):
        if p not in an_ids: an_ids.append(p)
    import x3_cumulative_monitor as cm
    others = [(f["name"], f["pred"]) for f in cm.FESTIVALS if f["name"] != "周年庆"]
    d = {"hw_ids": hw_ids, "hw_mod": hw_mod, "an_ids": an_ids, "an_mod": {k: an_mod.get(k, "") for k in an_ids}, "others": others}
    json.dump(d, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return d

def fest_case():
    """CASE 链：返回节日名或 NULL"""
    d = load()
    parts = [("万圣节", f"(o.iap_id IN ({inl(d['hw_ids'])}) AND o.created_at >= TIMESTAMP '{HW0}' AND o.created_at < TIMESTAMP '{HW1}')"),
             ("周年庆", f"(o.iap_id IN ({inl(d['an_ids'])}) AND o.created_at >= TIMESTAMP '{AN0}' AND o.created_at < TIMESTAMP '{AN1}')")]
    parts += [(n, p) for n, p in d["others"]]
    return "CASE " + " ".join(f"WHEN {p} THEN '{n}'" for n, p in parts) + " END"

LINE = {"开箱豪礼连锁": "开箱线", "钥匙锚点": "开箱线", "福箱通行证": "开箱线",
        "巡游通行证": "大富翁线", "大富翁成就礼包": "大富翁线", "大富翁罗盘连锁": "大富翁线", "存钱罐": "大富翁线", "航海抽奖券": "大富翁线",
        "弹珠直购连锁": "弹珠线", "星光巡演BP": "弹珠线", "弹珠锚点": "弹珠线", "扭蛋券礼包": "扭蛋线", "挖孔寻宝": "挖孔线",
        "寻宝豪礼阶梯": "寻宝线(外圈内圈)", "寻宝门票特惠": "寻宝线(外圈内圈)", "寻宝券锚点": "寻宝线(外圈内圈)",
        "每日礼包": "货架", "限时抢购": "货架", "节日周卡": "货架", "拜访礼包": "货架", "装饰礼包": "货架", "许愿池": "货架", "皮肤礼包": "皮肤直售"}
