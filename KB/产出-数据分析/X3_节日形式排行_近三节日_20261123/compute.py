# -*- coding: utf-8 -*-
r"""X3 近三节日（周年 / 万圣 / 黑五）按「活动形式 × 活动窗口」算收入 / ARPC / 渗透 / 占盘 → gt.json。
口径照 P2 现行版（KB\方法论\P2_Gacha形式T级排行_20260813.md v2 + 11-18 ARPC 更正）：
  窗口   = 该形式相邻售卖日（北京日）间隔 ≤3 天连成一段 ≈ 一次活动期，限在节日窗内
  ARPC   = 窗口内形式收入 ÷ 窗口内全游戏去重付费人数（同服段）
  渗透   = 形式去重买家 ÷ 窗口内节日去重付费人数
  占盘   = 形式收入 ÷ 窗口内节日收入
  BP / 通行证不算（P2 同规则）；收入 = sum(pay_price)，pay_status=1 AND actual_charge>0
付费件→模块：周年/万圣 = FINAL 回归 gt.json 的 pack_module；黑五 = 日报 load_festival_packs()（df 当前）。模块→形式 = 下方 FORM。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute.py <本目录>
"""
import sys, os, json, importlib, collections
from datetime import date, datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]
KB = r"C:/ADHD_agent/KB/产出-数据分析/"
GAP = 3

FORM = {  # 模块 → (形式, 类别)；不在表里 = 不进榜（BP/通行证/其他节日礼包）
    "开箱豪礼连锁": ("英雄开箱(福箱)", "活动"), "钥匙锚点": ("英雄开箱(福箱)", "活动"),
    "万圣福箱·连锁": ("英雄开箱(福箱)", "活动"), "万圣福箱·钥匙锚点": ("英雄开箱(福箱)", "活动"),
    "黑五福箱·连锁": ("英雄开箱(福箱)", "活动"), "黑五福箱·钥匙锚点": ("英雄开箱(福箱)", "活动"),
    "弹珠直购连锁": ("弹珠", "活动"), "弹珠锚点": ("弹珠", "活动"),
    "阿迪娜弹弹乐·连锁": ("弹珠", "活动"), "阿迪娜弹弹乐·锚点": ("弹珠", "活动"),
    "星璃老虎机·连锁": ("老虎机", "活动"),
    "大富翁成就礼包": ("大富翁", "活动"), "大富翁罗盘连锁": ("大富翁", "活动"), "存钱罐": ("大富翁", "活动"), "航海抽奖券": ("大富翁", "活动"),
    "航海之路·成就礼包": ("大富翁", "活动"), "航海之路·罗盘连锁": ("大富翁", "活动"), "航海之路·存钱罐": ("大富翁", "活动"), "航海之路·抽奖券": ("大富翁", "活动"),
    "挖孔寻宝": ("挖孔", "活动"), "深渊探宝(挖孔)": ("挖孔", "活动"),
    "船长的酒窖(猜酒杯)": ("猜酒杯", "活动"), "船长的酒窖·朗姆酒券锚点": ("猜酒杯", "活动"),
    "扭蛋券礼包": ("扭蛋", "活动"), "万圣扭蛋机": ("扭蛋", "活动"),
    "寻宝豪礼阶梯": ("寻宝(抽主城皮)", "活动"), "寻宝门票特惠": ("寻宝(抽主城皮)", "活动"), "寻宝券锚点": ("寻宝(抽主城皮)", "活动"),
    "黑金鉴藏册": ("集卡册", "活动"),
    "抽奖券锚点": ("大富翁", "活动"), "门票锚点": ("寻宝(抽主城皮)", "活动"),  # 马戏：金海凭证/银元=航海抽奖券，马戏门票=寻宝门票
    "万圣预购": ("预购直购主城皮", "礼包"), "黑五预购": ("预购直购主城皮", "礼包"),
    "皮肤礼包": ("外显直售(典藏/至尊)", "礼包"), "万圣魔女典藏(哈妮)": ("外显直售(典藏/至尊)", "礼包"), "亡灵花祭典藏(露娜)": ("外显直售(典藏/至尊)", "礼包"),
    "万圣魔女·哈妮(CP644)": ("外显直售(典藏/至尊)", "礼包"), "万圣之约": ("外显直售(典藏/至尊)", "礼包"), "黑五之约": ("外显直售(典藏/至尊)", "礼包"),
    "黑天鹅典藏(克里斯塔尔)": ("外显直售(典藏/至尊)", "礼包"), "秋林宁芙典藏(爱莉希雅)": ("外显直售(典藏/至尊)", "礼包"), "黑金至尊直购": ("外显直售(典藏/至尊)", "礼包"),
    "每日礼包": ("节日每日礼包", "礼包"), "万圣每日礼包": ("节日每日礼包", "礼包"), "黑五每日礼包": ("节日每日礼包", "礼包"),
    "限时抢购": ("限时抢购", "礼包"), "许愿池": ("许愿池", "礼包"), "节日周卡": ("节日周卡", "礼包"),
    "黑五省省卡": ("省省卡(行军)", "礼包"), "3735黑五特惠": ("专属商店特惠", "礼包"), "双倍券礼包": ("双倍券礼包", "礼包"),
}
FEST = {
    "马戏": dict(mod="x3_circus_daily", gt=None, H0="2026-07-31 08:00:00", H1="2026-08-14 08:00:00"),  # 周年前一期，用户 11-23 要加
    "周年": dict(mod="x3_anniversary_daily", gt="X3_周年庆_整体回归_20261008", H0="2026-09-04 08:00:00", H1="2026-10-05 08:00:00"),
    "万圣": dict(mod="x3_halloween_daily", gt="X3_万圣_整体回归_20261109", H0="2026-10-16 08:00:00", H1="2026-11-07 08:00:00"),
    "黑五": dict(mod="x3_blackfriday_daily", gt=None, H0="2026-11-13 08:00:00", H1="2026-11-23 00:00:00"),  # 进行中，截到 11-22 全天
}
D = lambda s: s[:10]

gt = {"rule": "P2 v2 窗口口径；ARPC=形式收入÷窗口全游戏付费人数", "gap": GAP, "fest": {}, "windows": []}
for fname, f in FEST.items():
    m = importlib.import_module(f["mod"])
    pm = json.load(open(KB + f["gt"] + "/gt.json", encoding="utf-8"))["pack_module"] if f["gt"] else m.load_festival_packs()[1]
    fest_ids = list(pm)
    case = "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{FORM[v][0]}'" for k, v in pm.items() if v in FORM) + " END"
    infest = "o.iap_id IN (" + ",".join(f"'{k}'" for k in fest_ids) + ")"
    p0 = (datetime.strptime(D(f["H0"]), "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    p1 = (datetime.strptime(D(f["H1"]), "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    base = (f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{p0}' AND '{p1}' "
            f"AND o.created_at >= TIMESTAMP '{f['H0']}' AND o.created_at < TIMESTAMP '{f['H1']}' {m.SERVER_FILTER}")
    daily = m.query(f"SELECT fm, dt, sum(r) rev FROM (SELECT {case} fm, date(o.created_at) dt, o.pay_price r {base}) t "
                    f"WHERE fm IS NOT NULL GROUP BY 1,2 ORDER BY 1,2", 5000)
    byf = collections.defaultdict(list)
    for r in daily:
        byf[r["fm"]].append((date.fromisoformat(str(r["dt"])[:10]), float(r["rev"] or 0)))
    wins = []
    for fm, rows in byf.items():
        cur = None
        for dt_, rev in rows:
            if cur and (dt_ - cur[2]).days <= GAP:
                cur[2] = dt_; cur[3] += rev
            else:
                if cur: wins.append(cur)
                cur = [fm, dt_, dt_, rev]
        wins.append(cur)
    for fm, d1, d2, _ in wins:
        t0 = max(f["H0"], f"{d1} 00:00:00"); t1 = min(f["H1"], f"{d2 + timedelta(days=1)} 00:00:00")
        w = (f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{d1 - timedelta(days=1)}' AND '{d2 + timedelta(days=1)}' "
             f"AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {m.SERVER_FILTER}")
        r = m.query(f"""SELECT count(distinct o.user_id) game_payers,
              count(distinct CASE WHEN {infest} THEN o.user_id END) fest_payers,
              sum(CASE WHEN {infest} THEN o.pay_price ELSE 0 END) fest_rev,
              count(distinct CASE WHEN ({case})='{fm}' THEN o.user_id END) buyers,
              sum(CASE WHEN ({case})='{fm}' THEN o.pay_price ELSE 0 END) rev,
              count(CASE WHEN ({case})='{fm}' THEN 1 END) orders {w}""", 5)[0]
        r = {k: float(v or 0) for k, v in r.items()}
        days = (d2 - d1).days + 1
        row = dict(fest=fname, form=fm, kind=next(v[1] for v in FORM.values() if v[0] == fm), d1=str(d1), d2=str(d2), days=days, **r,
                   arpc=r["rev"] / r["game_payers"], pen=r["buyers"] / r["fest_payers"], share=r["rev"] / r["fest_rev"],
                   arppu=r["rev"] / max(r["buyers"], 1), daily=r["rev"] / days, ongoing=(fname == "黑五"))
        gt["windows"].append(row)
        print(f"{fname} {fm} {d1}~{d2} {days}d ${row['rev']:,.0f} ARPC ${row['arpc']:.2f} 渗透 {row['pen']:.1%} 占盘 {row['share']:.1%} 买家人均 ${row['arppu']:.0f}")
    gt["fest"][fname] = dict(window=[f["H0"], f["H1"]], n_packs=len(pm), unmapped=sorted({v for v in pm.values() if v not in FORM}))
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print({k: v["unmapped"] for k, v in gt["fest"].items()})
