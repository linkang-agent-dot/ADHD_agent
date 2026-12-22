#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X3 万圣节收入日监控 — 全天页签 HTML 日报（2026-10-16 克隆 x3_anniversary_daily.py，改配置块 + 对比侧换成周年庆，沿用 UTC 日切模型）

口径差异（vs X2）：
  - 数仓：TRINO_HF / v1090.ods_user_order + v1090.dim_iap（X2 是 v1089.dl_user_order）
  - 收入：USD 口径 = pay_status=1；仅 currency_type='usd' 取 actual_charge，其余(含 TOKEN)取 pay_price(USD归一价)
    （TOKEN 的 actual_charge 自 2026-06-02 起改记代币单位=USD×100，再取 actual_charge 会放大 100 倍）
  - 节日判定：X3 的 dim_iap.iap_type 不是干净的节日标记，改用 Pack ID 前缀圈定（见 FESTIVAL_IAP_PREFIXES）
  - 服段：默认全服（X3 节日按服龄分服上线，无统一日历服段）；如需限服改 SERVER_FILTER
  - 模块：先按 iap_id_name 关键词命中 MODULE_RULES，未命中则回退 dim_iap.iap_type2 末段

换节日时只改下方 ====== 配置 ====== 区块。
"""

import json
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ai-to-sql", "scripts"))
from _datain_api import execute_sql
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _halloween_bug_digest as bugdigest  # 🐞 BUG汇总大页签（Jira 三源，万圣词表；10-21 由周年版克隆）

# ============ 配置 ============
DATASOURCE = "TRINO_HF"
FESTIVAL_NAME = "万圣节"
# 万圣节 = 22 天三段：段1 10-16~10-25（福箱夜玫瑰/万圣酒馆/大富翁P1…）· 段2 10-26~10-30（猜酒杯）· 段3 10-31~11-06（阿迪娜弹弹乐/扭蛋机/星光集结）。
#   D0 口径：2026-10-16 00:00 UTC = 10-16 08:00 北京 → UTC 日切后 D0=10-16、开场 UTC hour=0（同周年）。
#   2026-10-16 克隆 x3_anniversary_daily.py，只改配置块 + 少量写死周年/马戏的对比侧字样。
FESTIVAL_D0 = "2026-10-16"
FESTIVAL_END_TS = "2026-11-07 08:00:00"  # 窗口 10-16 08:00 -> 11-07 08:00 北京（D0-D21，段3 收在 11-06 UTC 24:00）
FEST_TIME_GUARD = f"o.created_at < TIMESTAMP '{FESTIVAL_END_TS}'"
# 基线 10 日 = 万圣开场前 10 天（UTC 10-06~10-15）。周年实际 10-05 08:00 北京(=10-05 00:00 UTC)才收，基线不跨进周年。
BASELINE_START = "2026-10-06"
BASELINE_END = "2026-10-15"
# 服段：
# - 主报告(万圣) W1 = 102 服 = 下面 114 服去掉 2640~2750 这 12 个（它们 W1 在跑周年庆第二轮，W2 起才补上万圣）。
#   ⚠️ W2 起（12 服补上万圣后）是否改成 _HW_SERVERS_114：改了会让 D0 起的历史日也按 114 服重算（12 服 W1 的周年包不在万圣白名单里，
#      不会串进节日流水，但会稀释付费率/抬高总流水分母）——由主会话决定，改 SERVER_FILTER 一行即可。
# - 对比侧(周年庆) = 周年 96 服（源脚本 _ANNIV_SERVERS），按开场时刻对齐（LAUNCH_TS / BENCHMARK_LAUNCH_TS，见下）。102 vs 96 服，绝对值不可比、只比比率。
_HW_SERVERS_114 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
                   "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
                   "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
                   "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
                   "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630,2640,2650,2660,2670,2680,2690,"
                   "2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,2820,2830")
_HW_W1_EXCLUDE = {str(s) for s in range(2640, 2751, 10)}   # 2640~2750 共 12 服（W1 跑周年第二轮）
_HW_SERVERS_102 = ",".join(s for s in _HW_SERVERS_114.split(",") if s not in _HW_W1_EXCLUDE)
_ANNIV_SERVERS = ("1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1560,1570,1590,1610,1620,"
                  "1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,"
                  "2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,"
                  "2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,"
                  "2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,"
                  "2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630")
SERVER_FILTER = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_HW_SERVERS_102})"       # 万圣 W1 102 服
SERVER_FILTER_VAL = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_ANNIV_SERVERS})"   # 对比侧周年 96 服
N_SERVERS = len(_HW_SERVERS_102.split(","))
SERVER_LABEL = (f"【UTC 日切】万圣节 W1 {N_SERVERS} 服(114 服去掉 2640~2750 共 12 服——W1 在跑周年第二轮，W2 起补上万圣，"
                "本页仍按 102 服统计)；对比侧周年庆 96 服(1170-2630)，服数不同->绝对值不可比、仅比率可比")
BASELINE_HOURLY_DAYS = 3
OUTPUT_DIR = r"C:\ADHD_agent\KB\产出-数据分析\节日日报_实时"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === 节日礼包口径：从配置表读（真源 = x3-project origin/dev_festival:gdconfig/tsv/，⛔不读老仓 C:\x3\gdconfig）===
GDCONFIG_TSV = r"C:\x3-project\gdconfig\tsv"
GDCONFIG_GIT = r"C:\x3-project\.git"
GDCONFIG_REF = "origin/dev_festival"   # 万圣内容在 df；脚本只 git show 不 fetch（计划任务里另行 fetch）
# 万圣累充 9 行白名单（2026-10-16 origin/dev_festival 6efeb2a0e67 实测）：100614 万圣累充 / 100650 弹珠段累充 / 100651 猜酒杯段累充 /
#   100660·100661 节日总累充(万圣挚礼) / 100646-100649 罗盘累充 P1-P4 —— 9 份 RechargePointPackWhitelist 完全相同 = 120 包，并集=120，读 100614 一份即可。
RECHARGE_ACTV_ID = "100614"
# ⚠️ 白名单漏配：130096-130100「26万圣节-阿迪娜弹弹乐礼包 4.99~99.99」(PackType30 锚点，段3 卖) 9 份累充白名单都没有 →
#   玩家买了不涨累充（配置问题，另报）；本报表强制并入节日流水。配置补上后此处重复无害（去重）。
# 另：ChainPack 644「万圣魔女·哈妮」付费档 2020011-2020015 + BUY ALL 2020017 也不在 9 份白名单里（df 6efeb2a0e67 实测），一并强制并入。
ALWAYS_INCLUDE_PACKS = ["130096", "130097", "130098", "130099", "130100",
                        "2020011", "2020012", "2020013", "2020014", "2020015", "2020017"]

# PackType → 模块名（往期对比侧兜底用；万圣本期全部走 HW_OVERRIDE，漏映射的进「其他节日礼包」不丢）
PACKTYPE_MODULE = {
    "11": "付费连锁", "15": "抽奖券锚点", "16": "礼包",
    "18": "通行证", "26": "成就礼包", "29": "BP基金", "3": "常规礼包", "7": "每日特惠", "1": "皮肤礼包",
}
HW_UNMAPPED_MODULE = "其他节日礼包"
# 万圣 125 包逐一归模块（模块名用 ActvOnline 玩家可见名 = Text 表中文名；「·」后为形式）
HW_OVERRIDE = {
    # 万圣福箱（101041 夜玫瑰）：活动豪礼连锁 ChainPack716 付费 1-5+5+ / 万圣夜钥匙锚点 5 档
    **{p: "万圣福箱·连锁" for p in ["212002", "212004", "212006", "212008", "212010", "212012"]},
    **{str(i): "万圣福箱·钥匙锚点" for i in range(130086, 130091)},
    # 福箱通行证（102262 夜玫瑰 高级/至尊）
    "130084": "福箱通行证", "130085": "福箱通行证",
    # 大富翁「航海之路」四期 P1 夜玫瑰/P2 哈妮/P3 露娜/P4 阿迪娜
    **{str(i): "巡航通行证" for i in range(130101, 130109)},                    # 102263-66 大富翁通行证
    **{str(i): "航海之路·成就礼包" for i in range(2801101, 2801125)},            # 4 期 x 6 档
    **{p: "航海之路·抽奖券" for p in ["13017", "13018", "13019", "13020", "13039"]},
    **{p: "航海之路·罗盘连锁" for p in ["207104", "207106", "207108", "207110", "207112", "207130"]},  # 常驻复用包
    **{p: "航海之路·存钱罐" for p in ["280002", "280004", "280005"]},             # 与马戏/周年同 ID，靠时间窗分账
    # 阿迪娜弹弹乐（101042，段3）：连锁 212102-112 / 锚点 130096-100（白名单漏配，强制并入）
    **{p: "阿迪娜弹弹乐·连锁" for p in ["212102", "212104", "212106", "212108", "212110", "212112"]},
    **{str(i): "阿迪娜弹弹乐·锚点" for i in range(130096, 130101)},
    # 万圣扭蛋机（101043，段3）：扭蛋高级券-道具获取 3 档（跨节日复用包）
    "13042": "万圣扭蛋机", "13043": "万圣扭蛋机", "13044": "万圣扭蛋机",
    # 星光集结（108204，段3）：贵宾票/至尊包厢票
    "820041": "星光集结", "820042": "星光集结",
    # 船长的酒窖=猜酒杯（109301，段2）：成就礼包 10 档
    **{str(i): "船长的酒窖(猜酒杯)" for i in range(920101, 920111)},
    # 猜酒杯朗姆酒券直售锚点 5 档(10-20 a84a32df83a 新增，克隆挖孔 13701-05) + 猜酒杯通行证 高级/至尊轨
    #   ——10-26 补：漏映射时掉进「其他节日礼包」（累计 $505 全是这 7 包）
    **{str(i): "船长的酒窖·朗姆酒券锚点" for i in range(920111, 920116)},
    "920116": "猜酒杯通行证", "920117": "猜酒杯通行证",
    # 万圣每日礼包：段1/段3共用 800035-39（103012）· 段2 占位 800040-44（103013）· 段3 弹珠段 800045-49（103014）
    **{str(i): "万圣每日礼包" for i in range(800035, 800050)},
    # 限时抢购 A(10-24~25) 211155-162 / B(10-31~11-01) 211164-171
    **{str(i): "限时抢购" for i in list(range(211155, 211163)) + list(range(211164, 211172))},
    # 万圣之约（105608 拜访门头 南瓜糖果屋 $99.99）
    "211172": "万圣之约",
    # 万圣预购（106910 预购连锁 ChainPack860；只有 D0 $99.99 一档付费）
    "19400": "万圣预购",
    # 皮肤阶梯礼包：万圣魔女典藏(哈妮 ChainPack717 / AO106109) · 亡灵花祭典藏(露娜 ChainPack718)
    "19374": "万圣魔女典藏(哈妮)", "19375": "万圣魔女典藏(哈妮)", "19376": "万圣魔女典藏(哈妮)",
    "19377": "亡灵花祭典藏(露娜)", "19378": "亡灵花祭典藏(露娜)", "19379": "亡灵花祭典藏(露娜)",
    # 许愿池（105016，跨节日复用包，靠时间窗分账）
    "1002001": "许愿池",
    # 万圣魔女·哈妮（ChainPack 644，白名单漏配，强制并入）
    **{p: "万圣魔女·哈妮(CP644)" for p in ["2020011", "2020012", "2020013", "2020014", "2020015", "2020017"]},
}
# 万圣累充/万圣挚礼/万圣珍宝集市/万圣酒馆/万圣签到/每日豪礼 本身无付费包（累充/钻石/免费），不成模块。

# ===== 往期（周年/马戏/深海）逐包模块归类：原样搬自 x3_anniversary_daily.py 的 PACK_OVERRIDE，供对比侧用 =====
LEGACY_OVERRIDE = {
    # ===== 周年庆（本期，104 包 = 累充 100601 白名单）=====
    # 周年每日礼包 W1 第1-5日(800015-19) + W3 第1-5日(800020-24)，$4.99x5 档（ActvType29 进度礼包 102995/102997）
    "800015": "每日礼包", "800016": "每日礼包", "800017": "每日礼包", "800018": "每日礼包", "800019": "每日礼包", "800020": "每日礼包",
    "800021": "每日礼包", "800022": "每日礼包", "800023": "每日礼包", "800024": "每日礼包",
    # W2(800025-29 挂 102997) / W3(800030-34)——2026-09-17 补：漏了会掉进 PackType16 兜底桶「礼包」，
    # 曲线上表现为「每日礼包」09-16 起断成 0、旁边凭空多一条「礼包」。
    "800025": "每日礼包", "800026": "每日礼包", "800027": "每日礼包", "800028": "每日礼包", "800029": "每日礼包",
    "800030": "每日礼包", "800031": "每日礼包", "800032": "每日礼包", "800033": "每日礼包", "800034": "每日礼包",

    # 开箱豪礼连锁（26周年活-连锁礼包1-5，$4.99-$99.99 五档；对位马戏 211036-044 同名模块）
    "211110": "开箱豪礼连锁", "211112": "开箱豪礼连锁", "211114": "开箱豪礼连锁", "211116": "开箱豪礼连锁", "211118": "开箱豪礼连锁",

    # 周年庆典钥匙快捷锚点 5 档（发 1226 周年庆典券；对位马戏「门票锚点」，走 VERDICT_PAIRS）
    "130063": "钥匙锚点", "130064": "钥匙锚点", "130065": "钥匙锚点", "130066": "钥匙锚点", "130067": "钥匙锚点",

    # 扭蛋高级券-道具获取 3 档（$19.99/$49.99/$99.99）
    "13042": "扭蛋券礼包", "13043": "扭蛋券礼包", "13044": "扭蛋券礼包",

    # 航海之路抽奖券-道具获取 5 档（$4.99-$99.99）—— 常驻航海之路复用，马戏无同位
    "13017": "航海抽奖券", "13018": "航海抽奖券", "13019": "航海抽奖券", "13020": "航海抽奖券", "13039": "航海抽奖券",

    # 航海之路-连锁礼包2-6 —— 常驻复用包，非周年期也在卖，看模块曲线时可单独剔除
    "207104": "大富翁罗盘连锁", "207106": "大富翁罗盘连锁", "207108": "大富翁罗盘连锁", "207110": "大富翁罗盘连锁", "207112": "大富翁罗盘连锁",

    # 寻宝豪礼 档2-6（$4.99-$99.99，发 1228 周年寻宝券）
    "81341": "寻宝豪礼阶梯", "81343": "寻宝豪礼阶梯", "81345": "寻宝豪礼阶梯", "81347": "寻宝豪礼阶梯", "81349": "寻宝豪礼阶梯",

    # 寻宝门票特惠 1-3（$19.99x3）
    "81323": "寻宝门票特惠", "81324": "寻宝门票特惠", "81325": "寻宝门票特惠",

    # 巡游大富翁成就礼包 四期(W1/W2/W3/W4) x 6 档(10-60圈)，PackType26；合并为一个模块跟马戏 11 档对打
    "2801030": "大富翁成就礼包", "2801031": "大富翁成就礼包", "2801032": "大富翁成就礼包", "2801033": "大富翁成就礼包", "2801034": "大富翁成就礼包",
    "2801035": "大富翁成就礼包", "2801041": "大富翁成就礼包", "2801042": "大富翁成就礼包", "2801043": "大富翁成就礼包", "2801044": "大富翁成就礼包",
    "2801045": "大富翁成就礼包", "2801046": "大富翁成就礼包", "2801052": "大富翁成就礼包", "2801053": "大富翁成就礼包", "2801054": "大富翁成就礼包",
    "2801055": "大富翁成就礼包", "2801056": "大富翁成就礼包", "2801057": "大富翁成就礼包", "2801063": "大富翁成就礼包", "2801064": "大富翁成就礼包",
    "2801065": "大富翁成就礼包", "2801066": "大富翁成就礼包", "2801067": "大富翁成就礼包", "2801068": "大富翁成就礼包",

    # 巡游BP：四期各一对（高级/至尊），挂大富翁 102806-09 线。
    # ⚠️ 2026-09-17 补 130068/69(W2 实卖) + 130076/77：四对名字撞脸（都叫「周年巡游…通行证」，
    #    W1-W2 写凌霜、W3-W4 写柳柳只是皮肤主题），漏两对会让「巡游通行证」曲线 09-14 起归 0，
    #    W2 的钱被 PackType18 兜底桶收成另一条「通行证」——看着像模块没上，其实只是改了名。
    "130057": "巡游通行证", "130058": "巡游通行证", "130059": "巡游通行证", "130060": "巡游通行证",
    "130068": "巡游通行证", "130069": "巡游通行证", "130076": "巡游通行证", "130077": "巡游通行证",

    # 福箱BP：W1-W2 凌霜 高级/至尊（挂福箱开箱 101031 线）
    "130061": "福箱通行证", "130062": "福箱通行证",

    # 星光集结 W2(820021/22/29) + W4(820031/32/39)：通行票 / 贵宾席位票 / 庆典热潮解锁
    "820021": "星光巡演BP", "820022": "星光巡演BP", "820029": "星光巡演BP", "820031": "星光巡演BP", "820032": "星光巡演BP",
    "820039": "星光巡演BP",

    # 限时抢购 W1 直购1-5(211130-133+211143) + W3 直购1-5(211138-141+211144) —— 周年新增形式，马戏无同位
    "211130": "限时抢购", "211131": "限时抢购", "211132": "限时抢购", "211133": "限时抢购", "211143": "限时抢购", "211138": "限时抢购",
    "211139": "限时抢购", "211140": "限时抢购", "211141": "限时抢购", "211144": "限时抢购",
    # 直购包二/四 补档（Pack.Name=「限时抢购直购包二/四」，dim_iap 显示名是道具名如「永生玫瑰礼包」）——2026-09-17 补
    "211148": "限时抢购", "211149": "限时抢购", "211150": "限时抢购", "211151": "限时抢购",
    "211152": "限时抢购", "211153": "限时抢购",
    # $99.99 加档（Pack.Name「礼包付费5+（新增$99.99特殊投放档）」）——2026-09-23 补：漏了会掉进 PackType11 兜底桶「付费连锁」
    "211120": "开箱豪礼连锁", "231612": "弹珠直购连锁",

    # 弹弹乐/弹珠-连锁礼包1-5（W2 上线）—— 周年新增形式，马戏无同位
    "231602": "弹珠直购连锁", "231604": "弹珠直购连锁", "231606": "弹珠直购连锁", "231608": "弹珠直购连锁", "231610": "弹珠直购连锁",

    # 周年装饰特惠 1-3（$19.99x3，ChainPack 714）
    "211145": "装饰礼包", "211146": "装饰礼包", "211147": "装饰礼包",

    # 中秋英雄皮肤阶梯礼包（ChainPack 715，月影华裳三档）
    "19244": "皮肤礼包", "19245": "皮肤礼包", "19246": "皮肤礼包",

    # 周年拜访门头礼包 $99.99
    "211142": "拜访礼包",

    # 巡游大富翁存钱罐 三档（与马戏同 ID，靠 FEST_TIME_GUARD 时间窗分账）
    "280002": "存钱罐", "280004": "存钱罐", "280005": "存钱罐",

    # 许愿池（跨节日复用包，靠时间窗分账）
    "1002001": "许愿池",

    # 周年节日周卡 4 档（新建 61002 tier 表）
    "2026114": "节日周卡", "2026115": "节日周卡", "2026116": "节日周卡", "2026117": "节日周卡",

    # 挖孔(海底探秘) W4 —— 2026-10-08 补：之前没 override，37 包按 PackType 散进「付费连锁/成就礼包/通行证/礼包/抽奖券锚点」
    #   兜底桶，日报看不到挖孔单独模块。锚点 13701-05 / 宝箱 2108501 / 直售连锁 208501-07 / 成就 208511-25 / 储蓄罐 208531-33 / BP 208561-62
    "13701": "挖孔寻宝", "13702": "挖孔寻宝", "13703": "挖孔寻宝", "13704": "挖孔寻宝", "13705": "挖孔寻宝", "2108501": "挖孔寻宝",
    **{str(i): "挖孔寻宝" for i in range(208501, 208508)},
    **{str(i): "挖孔寻宝" for i in range(208511, 208526)},
    "208531": "挖孔寻宝", "208532": "挖孔寻宝", "208533": "挖孔寻宝", "208561": "挖孔寻宝", "208562": "挖孔寻宝",
    # ===== 马戏节（对比侧专用；同名模块自动对位，异名走 VERDICT_PAIRS） =====
    # 每日礼包（马戏每日礼包 第1-5日，ActvType29 进度礼包 102994，$4.99×5 档）
    "800010": "每日礼包", "800011": "每日礼包", "800012": "每日礼包", "800013": "每日礼包", "800014": "每日礼包",
    # 开箱豪礼连锁（ChainPack703「活动豪礼」，26马戏节活动-礼包付费1-5，$4.99–$99.99 五档）
    "211036": "开箱豪礼连锁", "211038": "开箱豪礼连锁", "211040": "开箱豪礼连锁",
    "211042": "开箱豪礼连锁", "211044": "开箱豪礼连锁",
    # 马戏门票锚点（ItemObtain 100511 快捷购买 4 档，发 1209 门票）
    "13025": "门票锚点", "13026": "门票锚点", "13027": "门票锚点", "13028": "门票锚点",
    # 扭蛋券礼包（扭蛋高级券：13029-33 道具获取 5 档 + 13034-38 锚点快捷购买 5 档，发 1212）
    "13029": "扭蛋券礼包", "13030": "扭蛋券礼包", "13031": "扭蛋券礼包", "13032": "扭蛋券礼包", "13033": "扭蛋券礼包",
    "13034": "扭蛋券礼包", "13035": "扭蛋券礼包", "13036": "扭蛋券礼包", "13037": "扭蛋券礼包", "13038": "扭蛋券礼包",
    # 寻宝豪礼（拓荒者之城 103101 的门票阶梯 AO103102，付费 5 档，发 1207 寻宝券）
    "81302": "寻宝豪礼阶梯", "81303": "寻宝豪礼阶梯", "81304": "寻宝豪礼阶梯", "81305": "寻宝豪礼阶梯", "81306": "寻宝豪礼阶梯",
    # 寻宝门票特惠（ChainPack708，$19.99×3 档，发 1207）
    "81320": "寻宝门票特惠", "81321": "寻宝门票特惠", "81322": "寻宝门票特惠",
    # 大富翁成就礼包（马戏大富翁成就礼包 第1-11档 10圈→200圈，PackType26）
    "2801012": "大富翁成就礼包", "2801013": "大富翁成就礼包", "2801014": "大富翁成就礼包",
    "2801015": "大富翁成就礼包", "2801016": "大富翁成就礼包", "2801017": "大富翁成就礼包",
    "2801018": "大富翁成就礼包", "2801019": "大富翁成就礼包", "2801020": "大富翁成就礼包",
    "2801021": "大富翁成就礼包", "2801022": "大富翁成就礼包",
    # 通行证 ⚠️马戏是双 BP，必须拆成两个模块（2026-08-06 用户定）：
    #   合并算的"付费率"= 买过任一 BP 的人 / 总付费人数，两条 BP 各自可买 → 合并率(19%)既不是任一条的
    #   渗透率、也没法跟只有单条同位的往期对打。拆开后每条 = 该 BP 自己的渗透率，才可比。
    #   巡游BP  = ActvOnline 102251 / BattlePassScore 2251（挂 巡游大富翁 102803 线）
    #   福箱BP  = ActvOnline 102250 / BattlePassScore 2250（挂 马戏福箱开箱 101026 线）
    "130047": "巡游通行证", "130048": "巡游通行证",   # 高级 $9.99 / 至尊 $19.99
    "130051": "福箱通行证", "130052": "福箱通行证",   # 高级 $9.99 / 至尊 $19.99
    # 星光巡演 BP 集结通行证（BpFund 82xxxx，$9.99/$19.99；820099=全服礼包解锁挡位 PackType16，
    # 不归模块会掉进 PackType 兜底"礼包"，W2(8/7) 开卖前先钉死）
    "820011": "星光巡演BP", "820012": "星光巡演BP", "820099": "星光巡演BP",
    # 其余单点模块
    "211032": "装饰礼包", "211033": "装饰礼包", "211034": "装饰礼包",   # 马戏装饰特惠 1-3
    "211046": "拜访礼包",       # 马戏庆典-拜访门头礼包 $99.99
    # ===== 跨节日复用包（马戏/深海两边同名模块） =====
    "2026101": "节日周卡", "2026102": "节日周卡", "2026103": "节日周卡", "2026104": "节日周卡",  # 周卡 109101 原位改自深海
    # ===== 深海节（对比侧专用，本期白名单不含这些 ID） =====
    "800005": "每日礼包", "800006": "每日礼包", "800007": "每日礼包", "800008": "每日礼包", "800009": "每日礼包",
    "211022": "转盘连锁", "211024": "转盘连锁", "211026": "转盘连锁", "211028": "转盘连锁", "211030": "转盘连锁",
    "13021": "藏宝图锚点", "13022": "藏宝图锚点", "13023": "藏宝图锚点", "13024": "藏宝图锚点",
    "207104": "大富翁罗盘连锁", "207106": "大富翁罗盘连锁", "207108": "大富翁罗盘连锁",
    "207110": "大富翁罗盘连锁", "207112": "大富翁罗盘连锁",
    "2801001": "大富翁成就礼包", "2801002": "大富翁成就礼包", "2801003": "大富翁成就礼包",
    "2801004": "大富翁成就礼包", "2801005": "大富翁成就礼包", "2801006": "大富翁成就礼包",
    "2801007": "大富翁成就礼包", "2801008": "大富翁成就礼包", "2801009": "大富翁成就礼包",
    "2801010": "大富翁成就礼包", "2801011": "大富翁成就礼包",
    # 深海也是双 BP，同步拆开才能跟马戏逐条对打（BattlePassScore 2244=深海节BP / 2246=航海通行证BP）
    "130035": "深海通行证", "130046": "深海通行证",   # 深海节-至尊/高级护航令（节日主线 BP）
    "130036": "航海通行证", "130037": "航海通行证",   # 航海通行证-高级/至尊护航令（大富翁/航海之路线 BP）
    "211016": "装饰礼包", "211017": "装饰礼包", "211018": "装饰礼包",
    "211019": "头像框礼包",
    "211020": "拜访礼包",
    "280001": "存钱罐",
}
# 合并表：万圣优先（共用 ID 如 1002001/280002/13017/207104/13042 在本期显示万圣名）；往期侧走 LEGACY_OVERRIDE 保持原名
PACK_OVERRIDE = {**LEGACY_OVERRIDE, **HW_OVERRIDE}
# 配置读不到时的兜底快照（= 2026-10-16 origin/dev_festival ActvOnline 100614 白名单 120 包）
FALLBACK_PACK_IDS = [
    "13017", "13018", "13019", "13020", "13039", "13042", "13043", "13044", "19374", "19375", "19376", "19377",
    "19378", "19379", "19400", "130084", "130085", "130086", "130087", "130088", "130089", "130090", "130101", "130102",
    "130103", "130104", "130105", "130106", "130107", "130108", "207104", "207106", "207108", "207110", "207112", "207130",
    "211155", "211156", "211157", "211158", "211159", "211160", "211161", "211162", "211164", "211165", "211166", "211167",
    "211168", "211169", "211170", "211171", "211172", "212002", "212004", "212006", "212008", "212010", "212012", "212102",
    "212104", "212106", "212108", "212110", "212112", "280002", "280004", "280005", "800035", "800036", "800037", "800038",
    "800039", "800040", "800041", "800042", "800043", "800044", "800045", "800046", "800047", "800048", "800049", "820041",
    "820042", "920101", "920102", "920103", "920104", "920105", "920106", "920107", "920108", "920109", "920110", "1002001",
    "2801101", "2801102", "2801103", "2801104", "2801105", "2801106", "2801107", "2801108", "2801109", "2801110", "2801111", "2801112",
    "2801113", "2801114", "2801115", "2801116", "2801117", "2801118", "2801119", "2801120", "2801121", "2801122", "2801123", "2801124",
]

# 周年庆（对比侧 BENCHMARK）礼包全集 = origin/master ActvOnline 100601 白名单 161 包 + 源脚本 ALWAYS_INCLUDE 6 包（挖孔）= 167 包；
#   周年窗口 09-04 08:00 ~ 10-05 08:00 北京，与万圣窗口不重叠，共用包（许愿池/存钱罐/航海之路…）靠时间窗分账。
_ANNIV_PACK_IDS = [
    "13017", "13018", "13019", "13020", "13039", "13042", "13043", "13044", "13701", "13702", "13703", "13704",
    "13705", "19242", "19243", "19244", "19245", "19246", "81341", "81343", "81345", "81347", "81349", "130057",
    "130058", "130059", "130060", "130061", "130062", "130063", "130064", "130065", "130066", "130067", "130068", "130069",
    "130076", "130077", "130079", "130080", "130081", "130082", "130083", "207104", "207106", "207108", "207110", "207112",
    "207130", "208501", "208502", "208503", "208504", "208505", "208506", "208507", "208511", "208512", "208513", "208514",
    "208515", "208516", "208517", "208518", "208519", "208520", "208521", "208522", "208523", "208524", "208525", "208531",
    "208532", "208533", "208561", "208562", "211110", "211112", "211114", "211116", "211118", "211120", "211130", "211131",
    "211132", "211133", "211138", "211139", "211140", "211141", "211142", "211143", "211144", "211145", "211146", "211147",
    "211148", "211149", "211150", "211151", "211152", "211153", "231602", "231604", "231606", "231608", "231610", "231612",
    "280002", "280004", "280005", "800015", "800016", "800017", "800018", "800019", "800020", "800021", "800022", "800023",
    "800024", "800025", "800026", "800027", "800028", "800029", "800030", "800031", "800032", "800033", "800034", "820021",
    "820022", "820029", "820031", "820032", "820039", "1002001", "2026114", "2026115", "2026116", "2026117", "2108501", "2801030",
    "2801031", "2801032", "2801033", "2801034", "2801035", "2801041", "2801042", "2801043", "2801044", "2801045", "2801046", "2801052",
    "2801053", "2801054", "2801055", "2801056", "2801057", "2801063", "2801064", "2801065", "2801066", "2801067", "2801068",]
_ANNIV_END_TS = "2026-10-05 08:00:00"

# USD 收入表达式（X3 口径，与源脚本 x3_anniversary_daily.py 完全一致，不改）
# ⚠️ TOKEN 货币的 actual_charge 自 2026-06-02 起改记代币单位(=USD×100)，不能再取 actual_charge。
# pay_price 始终是 USD 归一价（usd/TOKEN/本地币皆然）；usd 的 actual==pay，故只有 usd 取 actual_charge。
REV_EXPR = "(CASE WHEN o.currency_type = 'usd' THEN o.actual_charge ELSE o.pay_price END)"

# ===== UTC 日切（2026-06-26 用户要求）=====
# 数仓 created_at/partition_date 都是北京时间(=UTC+8)。深海节是 UTC 定义的活动(iGame UTC、UTC 0点开)，
# 所以本报表按 UTC 日切：UTC 时间戳 = 北京 created_at − 8h；UTC 日 = date(UTC时间戳)；UTC 小时 = hour(UTC时间戳)。
# - UD：UTC 日(字符串 'YYYY-MM-DD')，SELECT/GROUP/精确过滤都用它，并 AS partition_date 让 Python 侧逻辑不变。
# - HRU：UTC 小时(0–23)，分时图 x 轴；深海&夏日均 UTC 0 点开场 → LAUNCH_HOUR=0。
# - 剪枝：一个 UTC 日跨两个北京分区(UTC d = 北京 [d 08:00, d+1 08:00))，故 WHERE 仍带北京 partition_date 超集([a, b+1])做分区剪枝，再叠精确 UD 过滤。
UD = "date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"   # UTC 日(字符串)
HRU = "hour(o.created_at - INTERVAL '8' HOUR)"                       # UTC 小时

# R级分层：v1090.dl_user_rlevel_all_info 按日快照 user_id→rlevel(chaoR/daR/zhongR/xiaoR)。
# ⚠️ 该分级表不全：会漏掉一部分真实付费用户（任何日期/game_cd 都查不到）。
# 分类口径：① 快照命中 → 用快照档；② 快照漏掉但有累充 → 按累充金额(USD)估算档；③ 零充 → 非R。
# 累充阈值由分级表已分级用户的累充分布反推（各档中位 小R$4.7/中R$344/大R$825/超R$2064，取中点近似）。
RLEVEL_ORDER = ["超R", "大R", "中R", "小R", "非R"]
RLEVEL_THRESH = "1500/500/50"  # 超R≥1500 / 大R≥500 / 中R≥50 / 小R>0（USD 累充估算，仅用于快照漏掉者）
# 累充兜底落档（USD，截至窗口末）
_LTV_CASE = ("CASE WHEN lt.ltv >= 1500 THEN '超R' WHEN lt.ltv >= 500 THEN '大R' "
             "WHEN lt.ltv >= 50 THEN '中R' WHEN lt.ltv > 0 THEN '小R' ELSE '非R' END")
# 最终 R级 = 快照优先，漏掉则累充兜底
RCLASS = f"COALESCE(rl.rb, {_LTV_CASE})"

# 基础配色（未列出的模块从调色板自动分配）
BASE_COLORS = {
    "开箱豪礼连锁": "#6c63ff", "钥匙锚点": "#ffd166", "门票锚点": "#ffd166", "扭蛋券礼包": "#f59e0b",
    "限时抢购": "#ef4444", "弹珠直购连锁": "#a78bfa", "航海抽奖券": "#7dd3fc",
    "寻宝豪礼阶梯": "#34d399", "寻宝门票特惠": "#a3e635",
    "大富翁成就礼包": "#22c55e", "巡游通行证": "#fb923c", "福箱通行证": "#f97316",
    "通行证": "#fb923c", "星光巡演BP": "#fdba74", "许愿池": "#38bdf8",
    "每日礼包": "#f472b6", "节日周卡": "#c084fc", "存钱罐": "#2dd4bf",
    "装饰礼包": "#fbbf24", "拜访礼包": "#fb7185",
    # 对比侧（深海）模块
    "转盘连锁": "#60a5fa", "藏宝图锚点": "#facc15", "大富翁罗盘连锁": "#4ade80", "头像框礼包": "#f43f5e",
    "深海通行证": "#f97316", "航海通行证": "#fb923c",   # 与对位的马戏 福箱/巡游 同色（实线本期·虚线往期）
    "付费连锁": "#93c5fd", "抽奖券锚点": "#fde047", "皮肤礼包": "#ec4899",
    "挖孔寻宝": "#0ea5e9",
    # 万圣本期模块
    "万圣福箱·连锁": "#6c63ff", "万圣福箱·钥匙锚点": "#ffd166", "巡航通行证": "#fb923c", "航海之路·成就礼包": "#22c55e",
    "航海之路·抽奖券": "#7dd3fc", "航海之路·罗盘连锁": "#4ade80", "航海之路·存钱罐": "#2dd4bf", "阿迪娜弹弹乐·连锁": "#a78bfa",
    "阿迪娜弹弹乐·锚点": "#c4b5fd", "万圣扭蛋机": "#f59e0b", "星光集结": "#fdba74", "船长的酒窖(猜酒杯)": "#e11d48",
    "万圣每日礼包": "#f472b6", "万圣之约": "#fb7185", "万圣预购": "#facc15", "万圣魔女典藏(哈妮)": "#ec4899",
    "亡灵花祭典藏(露娜)": "#d946ef", "万圣魔女·哈妮(CP644)": "#be185d", "船长的酒窖·朗姆酒券锚点": "#fb923c", "猜酒杯通行证": "#facc15", "其他节日礼包": "#8892a4",
    "常规礼包": "#00d4aa", "每日特惠": "#818cf8", "其他": "#8892a4",
}
PALETTE = ["#00d4aa", "#ff6b6b", "#f59e0b", "#ec4899", "#22c55e", "#60a5fa",
           "#c084fc", "#fbbf24", "#fb7185", "#2dd4bf", "#818cf8", "#facc15"]

# 上期节日对比基准 = 周年庆（96 服，09-04 08:00 北京按时开场；分时/同比/快评按「开场后小时数」对齐，见 BENCHMARK_LAUNCH_TS）
BENCHMARK_NAME = "周年庆"
BENCHMARK_D0 = "2026-09-04"
BENCHMARK_DAYS = 31   # 周年 D0-D30
BENCHMARK_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _ANNIV_PACK_IDS) + ")"
                       f" AND o.created_at < TIMESTAMP '{_ANNIV_END_TS}')")
# 同比快评：本期模块 → 周年同位模块（同名自动对，异名走这里）
VERDICT_PAIRS = {
    "万圣福箱·连锁": "开箱豪礼连锁", "万圣福箱·钥匙锚点": "钥匙锚点", "巡航通行证": "巡游通行证",
    "航海之路·成就礼包": "大富翁成就礼包", "航海之路·抽奖券": "航海抽奖券", "航海之路·罗盘连锁": "大富翁罗盘连锁",
    "航海之路·存钱罐": "存钱罐", "阿迪娜弹弹乐·连锁": "弹珠直购连锁", "万圣扭蛋机": "扭蛋券礼包",
    "星光集结": "星光巡演BP", "万圣每日礼包": "每日礼包", "万圣之约": "拜访礼包",
    "万圣魔女典藏(哈妮)": "皮肤礼包", "亡灵花祭典藏(露娜)": "皮肤礼包", "万圣魔女·哈妮(CP644)": "皮肤礼包",
}
# 往期马戏节（PREV_FESTS 同比用，数据已缓存；原样搬自源脚本）
_CIRCUS_SERVERS = ("1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1540,1550,1560,1570,1580,"
                   "1590,1600,1610,1620,1630,1640,1650,1660,1670,1680,1690,1700,1710,1720,1730,1740,"
                   "1750,1760,1770,1780,1790,1800,1810,1820,1830,1840,1850,1860,1870,1880,1890,1900,"
                   "1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,"
                   "2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,"
                   "2230,2240,2250,2260,2270,2280,2290")
_CIRCUS_PACKS = ("'13025','13026','13027','13028','13029','13030','13031','13032','13033','13034','13035',"
                 "'13036','13037','13038','81302','81303','81304','81305','81306','81320','81321','81322',"
                 "'130047','130048','130051','130052','211032','211033','211034','211036','211038','211040',"
                 "'211042','211044','211046','280002','280004','280005','800010','800011','800012','800013',"
                 "'800014','820011','820012','1002001','2026101','2026102','2026103','2026104','2801012',"
                 "'2801013','2801014','2801015','2801016','2801017','2801018','2801019','2801020','2801021',"
                 "'2801022'")
LAUNCH_HOUR = 0  # 仅日维度表格（UTC 日切的日流水/模块表）还用；分时/同比/快评/ARPC 已改按 LAUNCH_TS 对齐
# ===== 开场时刻对齐（2026-10-16 改造）=====
# 分时图 / 同比 / 快评 / ARPC 注入一律按「活动实际开场那一刻」对齐，不再假设北京 08:00 = UTC 0 点开场。
# 万圣：iGame W1 单 15193~15205 startTime 都写 10-16 08:00 北京，但审批人 10-16 15:45:59~15:46:39 北京(07:46 UTC)才放行（updatedAt）；
#       数仓首笔节日包 10-16 15:49:10 北京（130084@2560）。⇒ 实际开场 = 10-16 15:46 北京。
# 周年：W1 96 服单 14734~14745 前一天 09-03 20:44 北京已建单、startTime 09-04 08:00 北京，14741 在 09-04 08:01:26 由「同步项目状态」转进行中；
#       数仓周年节日包（BENCHMARK_FEST_PRED·96 服）08-30 后无成交，09-04 08:01:37 北京首笔（211110@1590）。⇒ 周年按时开场 = 09-04 08:00 北京。
# 往期（马戏/深海/世界杯/夏日）未逐一核实，仍按北京 08:00 开场 = UTC 日切（缓存的分日数据即"开场后第 k 个 24h"）。
LAUNCH_TS = "2026-10-16 15:46:00"            # 北京时间（数仓 created_at 同为北京时间）
BENCHMARK_LAUNCH_TS = "2026-09-04 08:00:00"  # 北京时间
# 开场后的事件（分时图竖线标注）：(北京时间, 文案)
LAUNCH_EVENTS = [
    ("2026-10-16 19:29:13", "每日礼包103012下线"),
    ("2026-10-19 08:00:00", "每日礼包重上(15233)·大富翁P1开"),   # 大富翁 102811/102263 单 10-16 15:46 已审批，按时开
]
# 已知事件（报告「关注点」上方标注）
KNOWN_EVENTS = [
    ("2026-10-16", "万圣每日礼包段1（AO 103012）10-16 提前上线，北京 19:29 下线，10-19 重上；已购玩家补发万圣夜钥匙——D0 每日礼包流水含提前上线部分，D1-D2 该模块应为 0。"),
]


def query(sql, limit=2000):
    import time
    for _try in range(6):   # 数仓共享账号偶发「Too many queued queries」→ 退避重试
        try:
            rows = execute_sql(sql.strip().rstrip(";"), DATASOURCE)
            break
        except RuntimeError as e:
            if "Too many queued" not in str(e) or _try == 5:
                raise
            time.sleep(15 * (_try + 1))
    return rows[:limit] if rows else []


def calc_day_number(date_str):
    d0 = datetime.strptime(FESTIVAL_D0, "%Y-%m-%d")
    return (datetime.strptime(date_str, "%Y-%m-%d") - d0).days


def fmt_money(v):
    return f"${v:,.0f}" if v >= 1000 else f"${v:.0f}"


def _plus1(dstr):
    """'YYYY-MM-DD' → 次日字符串（用于北京分区超集上界）。"""
    return (datetime.strptime(dstr, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")


def utc_range_where(a, b):
    """UTC 日范围 [a, b] 的 WHERE 片段：北京 partition_date 超集([a, b+1]) 剪枝 + 精确 UTC 日过滤。
    a/b 为 'YYYY-MM-DD'。供 `WHERE o.pay_status=1 AND {utc_range_where(...)}` 用。"""
    return (f"o.partition_date BETWEEN '{a}' AND '{_plus1(b)}' "
            f"AND {UD} BETWEEN '{a}' AND '{b}'")


def _ts(s):
    return datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")


def _tss(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def ts_where(a_ts, b_ts):
    """北京时间 [a_ts, b_ts) 的 WHERE 片段：partition_date 前后各放 1 天做剪枝超集 + 精确 created_at 过滤。"""
    a, b = _ts(a_ts), _ts(b_ts)
    return (f"o.partition_date BETWEEN '{(a - timedelta(days=1)):%Y-%m-%d}' AND '{(b + timedelta(days=1)):%Y-%m-%d}' "
            f"AND o.created_at >= TIMESTAMP '{_tss(a)}' AND o.created_at < TIMESTAMP '{_tss(b)}'")


def hsl_expr(launch_ts, unit_sec=3600):
    """开场后第 N 个单位（小时=3600 / 天=86400），H0 = 开场那一刻起的第一个 60 分钟。仅对 created_at >= launch 的行有意义。"""
    return f"CAST(date_diff('second', TIMESTAMP '{launch_ts}', o.created_at) / {unit_sec} AS INTEGER)"


def utc_day_where(d):
    """单 UTC 日 d 的 WHERE 片段：北京分区 {d, d+1} + 精确 UD=d。"""
    return f"o.partition_date IN ('{d}','{_plus1(d)}') AND {UD} = '{d}'"


def _gd_tsv_rows(relname):
    """读 gdconfig 的 tsv：优先 git show origin/dev（主仓工作树可能在别的分支/带脏改动，直接读会拿陈旧数据），
    git 读不到再回退工作树文件。relname 如 'Pack__Pack.tsv'。"""
    import csv, io, subprocess
    try:
        out = subprocess.run(["git", "--git-dir", GDCONFIG_GIT, "show", f"{GDCONFIG_REF}:gdconfig/tsv/{relname}"],
                             capture_output=True, timeout=60)
        if out.returncode == 0 and out.stdout:
            return list(csv.reader(io.StringIO(out.stdout.decode("utf-8", "replace")), delimiter="\t"))
    except Exception:
        pass
    return list(csv.reader(open(os.path.join(GDCONFIG_TSV, relname), encoding="utf-8"), delimiter="\t"))


def load_festival_packs():
    """从配置表读节日礼包：ActvOnline 累充白名单 → Pack 清单；Pack.PackType → 模块。
    读不到（配置仓缺失/列变动）时回退 FALLBACK_PACK_IDS 快照。
    返回 (pack_ids:list, pack_module:dict{id->模块名})。"""
    pack_type = {}
    pack_ids = []
    try:
        # Pack__Pack.tsv → {pack_id: PackType}
        prows = _gd_tsv_rows("Pack__Pack.tsv")
        hdr = next(r for r in prows[:40] if "PackType" in r)
        ci_type = hdr.index("PackType")
        for r in prows:
            if r and r[0].isdigit() and len(r) > ci_type:
                pack_type[r[0]] = r[ci_type]
        # ActvOnline__ActvOnline.tsv → RECHARGE_ACTV_ID 行的累充白名单列
        arows = _gd_tsv_rows("ActvOnline__ActvOnline.tsv")
        whcol = None
        for r in arows[:12]:
            for ci, c in enumerate(r):
                if "RechargePointPackWhitelist" in c:
                    whcol = ci
        for r in arows:
            if r and r[0] == RECHARGE_ACTV_ID and whcol is not None and len(r) > whcol:
                pack_ids = [p for p in r[whcol].split("|") if p.strip()]
                break
    except Exception as e:
        print(f"WARN 读配置表失败({e})，回退兜底快照")
    if not pack_ids:
        pack_ids = list(FALLBACK_PACK_IDS)
    # 强制并入节日礼包（不受累充白名单抖动影响）
    for p in ALWAYS_INCLUDE_PACKS:
        if p not in pack_ids:
            pack_ids.append(p)
    pack_module = {}
    for pid in pack_ids:
        if pid in PACK_OVERRIDE:
            pack_module[pid] = PACK_OVERRIDE[pid]
        else:
            pack_module[pid] = HW_UNMAPPED_MODULE   # 万圣本期：没映射上的不丢，统一进「其他节日礼包」
    return pack_ids, pack_module


def load_pack_type_map():
    """读 Pack__Pack.tsv → {pack_id: PackType}，给对比用（含夏日包）。读不到返回空。"""
    try:
        prows = _gd_tsv_rows("Pack__Pack.tsv")
        hdr = next(r for r in prows[:40] if "PackType" in r)
        ci = hdr.index("PackType")
        return {r[0]: r[ci] for r in prows if r and r[0].isdigit() and len(r) > ci}
    except Exception:
        return {}


def module_of(pid, pack_type_map):
    if pid in PACK_OVERRIDE:
        return PACK_OVERRIDE[pid]
    return PACKTYPE_MODULE.get(pack_type_map.get(pid, ""), "其他")


def query_window(d0_date, fest_pred, h_start, h_end, pack_type_map, sf=SERVER_FILTER):
    """取某节日 D0 在 [h_start, h_end] 小时窗内的 总/节日/付费/节日付费 + 模块构成。sf=服段过滤。"""
    sql = f"""
    SELECT count(distinct o.user_id) total_payers,
      round(sum({REV_EXPR}),0) total_rev,
      round(sum(CASE WHEN {fest_pred} THEN {REV_EXPR} ELSE 0 END),0) fest_rev,
      count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {utc_day_where(d0_date)}
      AND {HRU} BETWEEN {h_start} AND {h_end}
    {sf}
    """
    agg = query(sql)
    if not agg:
        return None
    a = agg[0]
    sql_mod = f"""
    SELECT o.iap_id, round(sum({REV_EXPR}),0) rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {utc_day_where(d0_date)}
      AND {HRU} BETWEEN {h_start} AND {h_end}
      AND {fest_pred}
    {sf}
    GROUP BY o.iap_id
    """
    mods = {}
    for r in query(sql_mod):
        m = module_of(str(r["iap_id"]), pack_type_map)
        mods[m] = mods.get(m, 0) + round(float(r["rev"] or 0))
    return {
        "total": round(float(a["total_rev"] or 0)),
        "festival": round(float(a["fest_rev"] or 0)),
        "payers": int(a["total_payers"] or 0),
        "fest_payers": int(a["fest_payers"] or 0),
        "modules": mods,
    }


def cum_date_pred(start_date, last_date, prev_last_date, last_max_hr, partial):
    """累计窗口的 partition_date 谓词：完成日整日 + 进行中当天首 last_max_hr 小时。"""
    if partial:
        return (f"(({utc_range_where(start_date, prev_last_date)}) "
                f"OR (o.partition_date IN ('{last_date}','{_plus1(last_date)}') "
                f"AND {UD}='{last_date}' AND {HRU} <= {last_max_hr}))")
    return utc_range_where(start_date, last_date)


def query_cum(date_pred, fest_pred, pack_type_map, sf=SERVER_FILTER):
    """按累计日期窗口取 总/节日/去重付费/去重节日付费 + 模块构成（人数为整窗去重，非按天相加）。sf=服段过滤。"""
    sql = f"""
    SELECT count(distinct o.user_id) total_payers,
      round(sum({REV_EXPR}),0) total_rev,
      round(sum(CASE WHEN {fest_pred} THEN {REV_EXPR} ELSE 0 END),0) fest_rev,
      count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {date_pred}
    {sf}
    """
    agg = query(sql)
    if not agg:
        return None
    a = agg[0]
    sql_mod = f"""
    SELECT o.iap_id, round(sum({REV_EXPR}),0) rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {date_pred} AND {fest_pred}
    {sf}
    GROUP BY o.iap_id
    """
    mods = {}
    for r in query(sql_mod):
        m = module_of(str(r["iap_id"]), pack_type_map)
        mods[m] = mods.get(m, 0) + round(float(r["rev"] or 0))
    return {
        "total": round(float(a["total_rev"] or 0)),
        "festival": round(float(a["fest_rev"] or 0)),
        "payers": int(a["total_payers"] or 0),
        "fest_payers": int(a["fest_payers"] or 0),
        "modules": mods,
    }


def rl_join(asof_date):
    """R级 join 子查询：用 <= asof_date 的最近一份快照分类（各期用各期当期档位，才公平对打）。"""
    return ("(SELECT user_id, CASE rlevel WHEN 'chaoR' THEN '超R' WHEN 'daR' THEN '大R' "
            "WHEN 'zhongR' THEN '中R' WHEN 'xiaoR' THEN '小R' ELSE '非R' END AS rb "
            "FROM v1090.dl_user_rlevel_all_info "
            f"WHERE partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info "
            f"WHERE partition_date<='{asof_date}') AND game_cd=1090)")


def ltv_join(asof_date):
    """累充兜底子查询：每个 user 截至 asof_date 的历史累充(USD)，用于分级表漏掉者的估算落档。"""
    return ("(SELECT user_id, sum(CASE WHEN currency_type = 'usd' "
            "THEN actual_charge ELSE pay_price END) AS ltv "
            "FROM v1090.ods_user_order "
            f"WHERE pay_status=1 AND partition_date <= '{asof_date}' GROUP BY user_id)")


def query_by_r(date_where, fest_pred, asof_date, sf=SERVER_FILTER):
    """按 R级 拆某窗口的 节日流水/总付费/节日付费（人数整窗去重）。返回 {rb: {...}}，补齐全 5 档。
    分类 = 快照优先 + 累充兜底（分级表漏掉的付费用户按累充估档，不再误归非R）。sf=服段过滤。"""
    sql = f"""
    SELECT {RCLASS} rb,
      round(sum(CASE WHEN {fest_pred} THEN {REV_EXPR} ELSE 0 END),0) fest_rev,
      count(distinct o.user_id) total_payers,
      count(distinct CASE WHEN {fest_pred} THEN o.user_id END) fest_payers
    FROM v1090.ods_user_order o
    LEFT JOIN {rl_join(asof_date)} rl ON o.user_id = rl.user_id
    LEFT JOIN {ltv_join(asof_date)} lt ON o.user_id = lt.user_id
    WHERE o.pay_status=1 AND {date_where}
    {sf}
    GROUP BY {RCLASS}
    """
    out = {}
    for r in query(sql):
        out[r["rb"]] = {
            "festival": round(float(r["fest_rev"] or 0)),
            "payers": int(r["total_payers"] or 0),
            "fest_payers": int(r["fest_payers"] or 0),
        }
    return {rb: out.get(rb, {"festival": 0, "payers": 0, "fest_payers": 0}) for rb in RLEVEL_ORDER}


def query_active_by_r(date_where, asof_date):
    """按 R级 取窗口内去重活跃人数（登录口径），用于付费率/ARPU 的分母。date_where 用 o.* 前缀。"""
    sql = f"""
    SELECT {RCLASS} rb, count(distinct o.user_id) au
    FROM v1090.ods_user_login o
    LEFT JOIN {rl_join(asof_date)} rl ON o.user_id = rl.user_id
    LEFT JOIN {ltv_join(asof_date)} lt ON o.user_id = lt.user_id
    WHERE {date_where}
    {SERVER_FILTER}
    GROUP BY {RCLASS}
    """
    out = {}
    for r in query(sql, limit=64):
        out[r["rb"]] = int(r["au"] or 0)
    return {rb: out.get(rb, 0) for rb in RLEVEL_ORDER}


def build_module_case(id2mod):
    """把 iap_id→模块 的映射拼成 SQL CASE（用于在库里直接按模块去重买家，不在 Python 端汇总避免重复计人）。"""
    if not id2mod:
        return "'其他'"
    whens = " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in id2mod.items())
    return f"CASE o.iap_id {whens} ELSE '其他' END"


def query_module_r(date_pred, fest_pred, asof_date, case_sql, sf=SERVER_FILTER):
    """按 R级 × 模块 取 节日流水 + 去重买家。返回 {rb: {module: {buyers, rev}}}。sf=服段过滤。"""
    sql = f"""
    SELECT {RCLASS} rb, {case_sql} module,
      count(distinct o.user_id) buyers, round(sum({REV_EXPR}),0) rev
    FROM v1090.ods_user_order o
    LEFT JOIN {rl_join(asof_date)} rl ON o.user_id = rl.user_id
    LEFT JOIN {ltv_join(asof_date)} lt ON o.user_id = lt.user_id
    WHERE o.pay_status=1 AND {date_pred} AND {fest_pred}
    {sf}
    GROUP BY {RCLASS}, {case_sql}
    """
    out = {}
    for r in query(sql, limit=400):
        out.setdefault(r["rb"], {})[r["module"]] = {
            "buyers": int(r["buyers"] or 0), "rev": round(float(r["rev"] or 0))}
    return out


def main():
    # 报告日：默认今天（每小时刷新看当天实时累积）；支持回算 —— 命令行传日期 或 环境变量 X3_REPORT_DATE
    report_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")  # UTC 日切：报告日 = UTC 今天（北京 08:00 后才进入新 UTC 日）
    if len(sys.argv) > 1:
        report_date = sys.argv[1]
    elif os.environ.get("X3_REPORT_DATE"):
        report_date = os.environ["X3_REPORT_DATE"]
    day_num = calc_day_number(report_date)
    pack_ids, pack_module = load_festival_packs()
    fest_cond = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + FEST_TIME_GUARD + ")"
    print(f"节日礼包口径：ActvOnline {RECHARGE_ACTV_ID} 累充白名单 {len(pack_ids)} 个 Pack")

    # ---- 0. 数据截止时刻 & 开场后已跑时长（分时 / 同比 / 快评 / ARPC 均按开场时刻对齐）----
    # 截止 = min(数仓最新一笔成交+1s, 报告 UTC 日末=次日 08:00 北京, 节日结束)。X = 截止 − LAUNCH_TS。
    _rep_start = _tss(datetime.strptime(report_date, "%Y-%m-%d") + timedelta(hours=8))
    _rep_end = _tss(datetime.strptime(report_date, "%Y-%m-%d") + timedelta(days=1, hours=8))
    _wm = query(f"SELECT max(o.created_at) m FROM v1090.ods_user_order o WHERE o.pay_status=1 "
                f"AND {ts_where(_rep_start, _rep_end)} {SERVER_FILTER}")
    _cut = _ts(_rep_end)
    if _wm and _wm[0].get("m"):
        _cut = min(_cut, _ts(str(_wm[0]["m"])) + timedelta(seconds=1))
    _cut = min(_cut, _ts(FESTIVAL_END_TS))
    cutoff_ts = _tss(_cut)
    elapsed_sec = max(0, int((_cut - _ts(LAUNCH_TS)).total_seconds()))
    elapsed_h = elapsed_sec / 3600.0
    bench_cut_ts = _tss(_ts(BENCHMARK_LAUNCH_TS) + timedelta(seconds=elapsed_sec))
    print(f"开场对齐：万圣开场 {LAUNCH_TS} 北京 · 数据截止 {cutoff_ts} 北京 · 开场后 {elapsed_h:.2f}h"
          f" vs 周年 {BENCHMARK_LAUNCH_TS} ~ {bench_cut_ts}")

    # ---- 1. 每日汇总（基线期 + 节日期） ----
    sql_daily = f"""
    SELECT {UD} AS partition_date,
      sum(CASE WHEN {fest_cond} THEN {REV_EXPR} ELSE 0 END) as festival_rev,
      sum({REV_EXPR}) - sum(CASE WHEN {fest_cond} THEN {REV_EXPR} ELSE 0 END) as non_festival_rev,
      sum({REV_EXPR}) as total_rev,
      count(distinct o.user_id) as payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status = 1
      AND {utc_range_where(BASELINE_START, report_date)}
    {SERVER_FILTER}
    GROUP BY {UD}
    ORDER BY {UD}
    """
    rows_daily = query(sql_daily)
    if not rows_daily:
        print("ERROR: 未查到数据"); sys.exit(1)

    # ---- 2. 每天的模块明细（仅节日期，按 Pack ID 聚合后按 PackType 归模块） ----
    sql_modules = f"""
    SELECT {UD} AS partition_date, o.iap_id, sum({REV_EXPR}) as revenue
    FROM v1090.ods_user_order o
    WHERE o.pay_status = 1
      AND {utc_range_where(FESTIVAL_D0, report_date)}
      AND {fest_cond}
    {SERVER_FILTER}
    GROUP BY {UD}, o.iap_id
    """
    rows_modules = query(sql_modules)

    # 聚合模块数据: {date: {module: revenue}}（模块来自配置 Pack.PackType）
    mod_by_date = {}
    all_mod_names = set()
    for r in rows_modules:
        d = r["partition_date"]
        mod = pack_module.get(str(r["iap_id"]), "其他")
        rev = float(r["revenue"] or 0)
        mod_by_date.setdefault(d, {})
        mod_by_date[d][mod] = mod_by_date[d].get(mod, 0) + rev
        all_mod_names.add(mod)

    # ---- 3. 基线 ----
    baseline_rows = [r for r in rows_daily if BASELINE_START <= r["partition_date"] <= BASELINE_END]
    n_bl = max(len(baseline_rows), 1)
    bl_total = sum(float(r["total_rev"] or 0) for r in baseline_rows) / n_bl
    bl_nonfest = sum(float(r["non_festival_rev"] or 0) for r in baseline_rows) / n_bl
    bl_payers = sum(int(r["payers"] or 0) for r in baseline_rows) / n_bl

    baseline = {
        "total": round(bl_total, 2),
        "non_festival": round(bl_nonfest, 2),
        "payers": round(bl_payers, 1),
        "arpu_total": round(bl_total / max(bl_payers, 1), 2),
        "arpu_nonfest": round(bl_nonfest / max(bl_payers, 1), 2),
    }

    # ---- 4. 配色（动态分配未知模块） ----
    module_colors = dict(BASE_COLORS)
    pi = 0
    for m in sorted(all_mod_names):
        if m not in module_colors:
            module_colors[m] = PALETTE[pi % len(PALETTE)]
            pi += 1

    # ---- 5. 构建 allDays ----
    festival_rows = [r for r in rows_daily if r["partition_date"] >= FESTIVAL_D0]
    all_days = []
    for r in festival_rows:
        d = r["partition_date"]
        dn = calc_day_number(d)
        modules = {}
        for m in sorted(all_mod_names):
            modules[m] = round(mod_by_date.get(d, {}).get(m, 0))
        all_days.append({
            "date": d,
            "day_label": f"D{dn}",
            "day_num": dn,
            "total": round(float(r["total_rev"] or 0)),
            "festival": round(float(r["festival_rev"] or 0)),
            "non_festival": round(float(r["non_festival_rev"] or 0)),
            "payers": int(r["payers"] or 0),
            "modules": modules,
        })

    if not all_days:
        # 上线前（UTC 今天 < D0）：节日尚未开场，写个占位 latest.html 并正常退出（不报错，避免每小时任务红灯）
        msg = f"{FESTIVAL_NAME}尚未开始：UTC D0={FESTIVAL_D0}，当前 UTC 报告日={report_date}（北京 08:00=UTC 00:00 才进入新 UTC 日）。"
        print("INFO:", msg)
        ph = (f"<!doctype html><meta charset='utf-8'><title>X3{FESTIVAL_NAME}日报</title>"
              f"<body style='background:#0f1420;color:#e2e8f0;font:16px/1.8 -apple-system,sans-serif;padding:48px'>"
              f"<h1>X3 {FESTIVAL_NAME} 日报</h1><p>{msg}</p>"
              f"<p style='color:#8892a4'>口径：UTC 日切 · 万圣 W1 {N_SERVERS} 服 · 累充 {RECHARGE_ACTV_ID}。"
              f"过 UTC {FESTIVAL_D0} 00:00（北京当日 08:00）后本页自动出 D0 数据。</p>"
              f"<p style='color:#8892a4'>生成于 {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC</p></body>")
        with open(os.path.join(OUTPUT_DIR, f"X3{FESTIVAL_NAME}日报_latest.html"), "w", encoding="utf-8") as f:
            f.write(ph)
        sys.exit(0)

    # ---- 5c. 模块分日对比（大/小模块 × 付费总额/付费率/ARPPU/付费玩家ARPU × 分日/累计） ----
    # 口径：付费率=模块付费人数/当日总付费人数(付费玩家付费率)；付费玩家ARPU=模块收入/当日总付费人数；
    #       ARPPU=模块收入/模块付费人数。累计模式的人数=跨日去重(distinct)——用「每人每模块首购日」
    #       的新增数 running-sum 得到，不能按日人数求和（会重复计人）。
    mcase = build_module_case(pack_module)
    # 开场日对齐（2026-10-16）：本区 + 整体节日同比 + 往期同比的 Dk = 开场后第 k 个 24h = [LAUNCH_TS+24k h, +24h)；
    # 往期按北京 08:00 开场，其缓存的 UTC 日 Dk 即同位。日流水表 / 模块构成表仍按 UTC 日切（allDays）。
    LD = hsl_expr(LAUNCH_TS, 86400)
    LW = ts_where(LAUNCH_TS, cutoff_ts) if elapsed_sec > 0 else "1=0"
    nD = max(1, -(-elapsed_sec // 86400))
    didx = {i: i for i in range(nD)}
    mc = {}

    def _mc_slot(mod):
        if mod not in mc:
            mc[mod] = {"rev": [0] * nD, "payers": [0] * nD, "newp": [0] * nD}
        return mc[mod]

    sql_mc_daily = f"""
    SELECT {LD} AS d, {mcase} AS mod,
      round(sum({REV_EXPR}),2) AS rev, count(distinct o.user_id) AS payers
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {LW} AND {fest_cond}
    {SERVER_FILTER}
    GROUP BY {LD}, {mcase}
    """
    for r in query(sql_mc_daily, limit=4000):
        i = didx.get(int(r["d"]))
        if i is None:
            continue
        s = _mc_slot(r["mod"])
        s["rev"][i] = round(float(r["rev"] or 0))
        s["payers"][i] = int(r["payers"] or 0)

    sql_mc_first = f"""
    SELECT mod, fd, count(*) AS n FROM (
      SELECT {mcase} AS mod, o.user_id, min({LD}) AS fd
      FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND {LW} AND {fest_cond}
      {SERVER_FILTER}
      GROUP BY {mcase}, o.user_id
    ) GROUP BY mod, fd
    """
    for r in query(sql_mc_first, limit=4000):
        i = didx.get(int(r["fd"]))
        if i is not None:
            _mc_slot(r["mod"])["newp"][i] = int(r["n"] or 0)

    sql_tot_first = f"""
    SELECT fd, count(*) AS n FROM (
      SELECT o.user_id, min({LD}) AS fd
      FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND {LW}
      {SERVER_FILTER}
      GROUP BY o.user_id
    ) GROUP BY fd
    """
    mc_tot_new = [0] * nD
    for r in query(sql_tot_first, limit=400):
        i = didx.get(int(r["fd"]))
        if i is not None:
            mc_tot_new[i] = int(r["n"] or 0)

    # 本期节日级整体指标（供「整体节日同比」区块）：节日付费人数(逐日distinct) + 节日首购新增(累计去重用)
    sql_fest_payers = f"""
    SELECT {LD} AS d, count(distinct o.user_id) AS p FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND {LW} AND {fest_cond}
    {SERVER_FILTER} GROUP BY {LD}
    """
    fc_payers = [0] * nD
    for r in query(sql_fest_payers, limit=400):
        i = didx.get(int(r["d"]))
        if i is not None:
            fc_payers[i] = int(r["p"] or 0)
    sql_fest_first = f"""
    SELECT fd, count(*) AS n FROM (
      SELECT o.user_id, min({LD}) AS fd FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND {LW} AND {fest_cond}
      {SERVER_FILTER} GROUP BY o.user_id
    ) GROUP BY fd
    """
    fc_newp = [0] * nD
    for r in query(sql_fest_first, limit=400):
        i = didx.get(int(r["fd"]))
        if i is not None:
            fc_newp[i] = int(r["n"] or 0)

    # 开场日对齐的整体指标（总流水 / 节日流水 / 去重总付费），供「模块分日对比」「整体节日同比」本期侧
    ld_total, ld_fest, ld_payers = [0] * nD, [0] * nD, [0] * nD
    for r in query(f"""SELECT {LD} AS d, round(sum({REV_EXPR}),0) AS total_rev,
      round(sum(CASE WHEN {fest_cond} THEN {REV_EXPR} ELSE 0 END),0) AS fest_rev, count(distinct o.user_id) AS payers
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {LW} {SERVER_FILTER} GROUP BY {LD}""", limit=400):
        i = didx.get(int(r["d"]))
        if i is not None:
            ld_total[i] = round(float(r["total_rev"] or 0)); ld_fest[i] = round(float(r["fest_rev"] or 0))
            ld_payers[i] = int(r["payers"] or 0)

    # 大/小模块分组：按节日累计收入占比 ≥5% 划大模块（动态，随数据每小时重算；扭蛋机 W2 上线后会自动升组）
    _cumrev = {m: sum(v["rev"]) for m, v in mc.items()}
    _fest_cum = sum(_cumrev.values()) or 1
    _sorted_mods = sorted(_cumrev, key=lambda m: _cumrev[m], reverse=True)
    mc_big = [m for m in _sorted_mods if _cumrev[m] / _fest_cum >= 0.05]
    mc_small = [m for m in _sorted_mods if m not in mc_big]
    if not mc_big:
        mc_big, mc_small = mc_small, []
    # ---- 5d. 往期节日同比数据（模块分日对比可多选叠加，D0 对齐同比） ----
    # 往期已收官、数据不变 → 首次查询后缓存到脚本目录 _prev_modcmp_cache.json，之后每小时任务零额外查询。
    # 改了 pred/模块归类想强制重查：删缓存文件即可。
    _circus_ids = [x.strip("'") for x in _CIRCUS_PACKS.replace('"', "").split(",")]
    PREV_FESTS = [
        {"key": "anniv", "name": "周年庆", "short": "周年", "d0": BENCHMARK_D0, "days": BENCHMARK_DAYS,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": {**{k: LEGACY_OVERRIDE[k] for k in _ANNIV_PACK_IDS if k in LEGACY_OVERRIDE}, "207130": "大富翁罗盘连锁"},  # 207130 不在 LEGACY 表，免得串成万圣名
         "like": {}, "enum_prefixes": []},
        {"key": "circus", "name": "马戏节", "short": "马戏", "d0": "2026-07-31", "days": 14,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": {k: LEGACY_OVERRIDE[k] for k in _circus_ids if k in LEGACY_OVERRIDE},
         "like": {}, "enum_prefixes": []},
        {"key": "deepsea", "name": "深海节", "short": "深海", "d0": "2026-07-03", "days": 14,
         "pred": ("(o.iap_id IN ('800005','800006','800007','800008','800009','211019','130046','130035',"
                  "'211016','211017','211018','211020','211022','211024','211026','211028','211030',"
                  "'1002001','2026101','2026102','2026103','2026104','130036','130037','207104','207106',"
                  "'207108','207110','207112','2801001','2801002','2801003','2801004','2801005','2801006',"
                  "'2801007','2801008','2801009','2801010','2801011','280001','13021','13022','13023','13024'))"),
         "sf": ("AND TRY_CAST(o.server_id AS INTEGER) IN (1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,"
                "1530,1540,1550,1560,1570,1580,1590,1600,1610,1620,1630,1640,1650,1660,1670,1680,1690,1700,"
                "1710,1720,1730,1740,1750,1760,1770,1780,1790,1800,1810,1820,1830,1840,1850,1860,1870,1880,"
                "1890,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010)"),
         "over": {}, "like": {}, "enum_prefixes": []},
        {"key": "worldcup", "name": "世界杯", "short": "世杯", "d0": "2026-06-26", "days": 14,
         "pred": ("(o.iap_id LIKE '894%' OR o.iap_id IN ('211002','211004','211006','211008','211010',"
                  "'211012','211013','211014','211015','130020','130021','1002001'))"),
         "sf": "AND TRY_CAST(o.server_id AS INTEGER) BETWEEN 1000 AND 1970",
         "over": {"211002": "开箱连锁", "211004": "开箱连锁", "211006": "开箱连锁", "211008": "开箱连锁",
                  "211010": "开箱连锁", "211012": "抽奖券锚点", "211013": "抽奖券锚点", "211014": "抽奖券锚点",
                  "211015": "抽奖券锚点", "130020": "通行证", "130021": "通行证", "1002001": "许愿池"},
         "like": {"894": "竞猜礼包"}, "enum_prefixes": []},
        {"key": "summer", "name": "夏日恋语", "short": "夏日", "d0": "2026-05-29", "days": 10,
         "pred": "(o.iap_id LIKE '2109%' OR o.iap_id LIKE '2107%' OR o.iap_id IN ('130020','130021','1002001'))",
         "sf": "AND TRY_CAST(o.server_id AS INTEGER) BETWEEN 1000 AND 1870",
         "over": {"210917": "装饰礼包", "210918": "装饰礼包", "210919": "装饰礼包", "210921": "拜访礼包",
                  "210717": "家具礼包", "130020": "通行证", "130021": "通行证", "1002001": "许愿池"},
         "like": {}, "enum_prefixes": ["2107", "2109"]},
    ]
    ptm_all = load_pack_type_map()

    def _prev_case(spec):
        """往期节日 iap_id→模块 的 SQL CASE：LIKE 前缀桶 + 显式 id 枚举（over 优先，其余按 PackType 兜底）。
        模块粒度的去重人数必须在 SQL 侧算，所以 LIKE 前缀涉及多模块时要把 Pack 表命中 id 全枚举进 CASE。"""
        import re as _re
        id2mod = dict(spec["over"])
        for pid in _re.findall(r"'(\d+)'", spec["pred"]):
            id2mod.setdefault(pid, LEGACY_OVERRIDE.get(pid) or module_of(pid, ptm_all))
        for pre in spec["enum_prefixes"]:
            for pid in ptm_all:
                if pid.startswith(pre):
                    id2mod.setdefault(pid, LEGACY_OVERRIDE.get(pid) or module_of(pid, ptm_all))
        likes = " ".join(f"WHEN o.iap_id LIKE '{p}%' THEN '{m}'" for p, m in spec["like"].items())
        whens = " ".join(f"WHEN o.iap_id = '{k}' THEN '{v}'" for k, v in id2mod.items())
        return f"CASE {likes} {whens} ELSE '其他' END"

    def _query_prev(spec):
        case_sql = _prev_case(spec)
        d0, days, sf = spec["d0"], spec["days"], spec["sf"]
        dlast = (datetime.strptime(d0, "%Y-%m-%d") + timedelta(days=days - 1)).strftime("%Y-%m-%d")
        dix = {(datetime.strptime(d0, "%Y-%m-%d") + timedelta(days=i)).strftime("%Y-%m-%d"): i for i in range(days)}
        mods = {}

        def slot(m):
            if m not in mods:
                mods[m] = {"rev": [0] * days, "payers": [0] * days, "newp": [0] * days}
            return mods[m]

        base_where = f"o.pay_status=1 AND {utc_range_where(d0, dlast)}"
        q1 = f"""SELECT {UD} AS d, {case_sql} AS mod, round(sum({REV_EXPR}),2) AS rev,
          count(distinct o.user_id) AS payers
        FROM v1090.ods_user_order o WHERE {base_where} AND {spec['pred']} {sf} GROUP BY {UD}, {case_sql}"""
        for r in query(q1, limit=4000):
            i = dix.get(r["d"])
            if i is None:
                continue
            s = slot(r["mod"])
            s["rev"][i] = round(float(r["rev"] or 0))
            s["payers"][i] = int(r["payers"] or 0)
        q2 = f"""SELECT mod, fd, count(*) AS n FROM (
          SELECT {case_sql} AS mod, o.user_id, min({UD}) AS fd FROM v1090.ods_user_order o
          WHERE {base_where} AND {spec['pred']} {sf} GROUP BY {case_sql}, o.user_id) GROUP BY mod, fd"""
        for r in query(q2, limit=4000):
            i = dix.get(r["fd"])
            if i is not None:
                slot(r["mod"])["newp"][i] = int(r["n"] or 0)
        q3 = f"""SELECT fd, count(*) AS n FROM (
          SELECT o.user_id, min({UD}) AS fd FROM v1090.ods_user_order o
          WHERE {base_where} {sf} GROUP BY o.user_id) GROUP BY fd"""
        tot_new = [0] * days
        for r in query(q3, limit=400):
            i = dix.get(r["fd"])
            if i is not None:
                tot_new[i] = int(r["n"] or 0)
        q4 = f"""SELECT {UD} AS d, count(distinct o.user_id) AS p FROM v1090.ods_user_order o
        WHERE {base_where} {sf} GROUP BY {UD}"""
        daily_payers = [0] * days
        for r in query(q4, limit=400):
            i = dix.get(r["d"])
            if i is not None:
                daily_payers[i] = int(r["p"] or 0)
        # 节日级整体指标（v2 追加）：节日付费人数(逐日distinct)/节日首购新增(跨日去重用)/服段总流水
        q5 = f"""SELECT {UD} AS d, count(distinct o.user_id) AS p FROM v1090.ods_user_order o
        WHERE {base_where} AND {spec['pred']} {sf} GROUP BY {UD}"""
        fest_payers = [0] * days
        for r in query(q5, limit=400):
            i = dix.get(r["d"])
            if i is not None:
                fest_payers[i] = int(r["p"] or 0)
        q6 = f"""SELECT fd, count(*) AS n FROM (
          SELECT o.user_id, min({UD}) AS fd FROM v1090.ods_user_order o
          WHERE {base_where} AND {spec['pred']} {sf} GROUP BY o.user_id) GROUP BY fd"""
        fest_newp = [0] * days
        for r in query(q6, limit=400):
            i = dix.get(r["fd"])
            if i is not None:
                fest_newp[i] = int(r["n"] or 0)
        q7 = f"""SELECT {UD} AS d, round(sum({REV_EXPR}),2) AS rev FROM v1090.ods_user_order o
        WHERE {base_where} {sf} GROUP BY {UD}"""
        total_rev = [0] * days
        for r in query(q7, limit=400):
            i = dix.get(r["d"])
            if i is not None:
                total_rev[i] = round(float(r["rev"] or 0))
        cr = {m: sum(v["rev"]) for m, v in mods.items()}
        tot = sum(cr.values()) or 1
        srt = sorted(cr, key=lambda m: cr[m], reverse=True)
        big = [m for m in srt if cr[m] / tot >= 0.05]
        return {"v": 2, "name": spec["name"], "short": spec["short"], "days": days,
                "mods": mods, "totNew": tot_new, "dailyPayers": daily_payers,
                "festPayers": fest_payers, "festNewp": fest_newp, "totalRev": total_rev,
                "big": big, "small": [m for m in srt if m not in big]}

    _prev_cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_prev_modcmp_cache_halloween.json")
    try:
        with open(_prev_cache_path, encoding="utf-8") as f:
            prev_cache = json.load(f)
    except Exception:
        prev_cache = {}
    prev_dirty = False
    for spec in PREV_FESTS:
        if spec["key"] not in prev_cache or prev_cache[spec["key"]].get("v") != 2:  # 缓存结构升级自动重查
            print(f"往期同比：查询 {spec['name']}（仅首次/缓存版本升级，之后走缓存 {os.path.basename(_prev_cache_path)}）")
            prev_cache[spec["key"]] = _query_prev(spec)
            prev_dirty = True
    if prev_dirty:
        with open(_prev_cache_path, "w", encoding="utf-8") as f:
            json.dump(prev_cache, f, ensure_ascii=False)
    # 往期模块名也进配色表：同名模块自动同色（本期实线 vs 往期虚线），新模块名走调色板
    for pdata in prev_cache.values():
        for m in pdata["mods"]:
            if m not in module_colors:
                module_colors[m] = PALETTE[pi % len(PALETTE)]
                pi += 1

    mod_compare_json = json.dumps(
        {"mods": mc, "totNew": mc_tot_new, "big": mc_big, "small": mc_small,
         "fest": {"payers": fc_payers, "newp": fc_newp},
         "cur": {"totalRev": ld_total, "festRev": ld_fest, "dailyPayers": ld_payers, "elapsedH": round(elapsed_h, 2)},
         "prev": prev_cache, "prevOrder": [s["key"] for s in PREV_FESTS]}, ensure_ascii=False)

    # ---- 5e. 每日同比快评（放报告最顶部）：截至最后完整日，对深海节同 Dn 累计的规则化判读 ----
    # 判据 = 付费玩家ARPU（模块累计收入/服段累计去重总付费人数，跨期服数不同唯一可比口径）：
    #   ±15% 内 🟡持平 / ≥+15% 🟢跑赢 / ≤-15% 🔴跑输；归因看付费率差与 ARPPU 差谁主导。
    # 当天(UTC)进行中会低估同比 → 快评只算到最后一个完整日。
    # 异名对位（同位玩法）；同名模块自动对
    # 双 BP 逐条对位（2026-08-06 拆通行证后）：按"BP 挂在哪条玩法线"配对，不按价格档
    #   福箱通行证(挂开箱 101026) ↔ 深海通行证(深海节主线 BP)
    #   巡游通行证(挂大富翁 102803) ↔ 航海通行证(深海大富翁/航海之路线 BP)
    _ds = prev_cache.get("anniv")

    def _cum(arr, i):
        return sum(arr[:i + 1])

    # ---- 5f. 每日观察记录（用户人工结论）----
    # 用户在对话里说的每日感受/结论，由 agent 追加进 _halloween_user_notes.json（[{date, dn, note}]），
    # 本区每小时随报告重渲、持久保留全程；文件不存在或为空则整节隐藏。
    notes_html = ""
    _notes_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_halloween_user_notes.json")
    try:
        with open(_notes_path, encoding="utf-8") as f:
            _notes = json.load(f)
    except Exception:
        _notes = []
    if _notes:
        _rows_n = []
        for it in sorted(_notes, key=lambda x: x.get("date", ""), reverse=True):
            _rows_n.append(f"<div class='vrow'><span style='color:var(--accent);font-weight:700'>D{it.get('dn', '?')}"
                           f"<span class='vpair'>（{it.get('date', '')}）</span></span> {it.get('note', '')}</div>")
        notes_html = f"""  <div class="section">
    <div class="section-title">每日观察记录 · 人工结论（新在上）</div>
    <div class="verdict-box">
      {"".join(_rows_n)}
      <div class="vnote">在对话窗口说出当天感受/结论即可入档（agent 写入 _halloween_user_notes.json 后重渲日报）；与上方机器快评互为对照，节日收官后随报告一并归档。</div>
    </div>
  </div>
"""

    # 已知事件（配置块 KNOWN_EVENTS），只列 <= 报告日的
    _ev = [(d, t) for d, t in KNOWN_EVENTS if d <= report_date]
    events_html = ""
    if _ev:
        events_html = ('  <div class="section">\n    <div class="section-title">已知事件 · 解读数据时注意</div>\n    <div class="verdict-box">'
                       + "".join(f"<div class='vrow'>📌 <b>D{calc_day_number(d)}</b><span class='vpair'>（{d}）</span> {t}</div>" for d, t in _ev)
                       + "</div>\n  </div>\n")
    verdict_html = ""  # 每日同比快评改在 5c 之后按「开场后 X 小时」计算（见 5e2）

    # ---- 5a. 分时收入立方（开场后第 N 小时 × R级 → 总/节日流水），万圣 vs 周年各按各自开场时刻对齐 ----
    # H0 = 开场那一刻起的第一个 60 分钟；开场前的时段不画（不进立方）。周年侧多取到当前 24h 窗口末，便于看同窗口后续形态。
    n_cur_h = int(-(-elapsed_sec // 3600))            # 万圣已跑小时格数（末格可能不满 60 分钟）
    last_min = round((elapsed_sec - (n_cur_h - 1) * 3600) / 60) if n_cur_h else 0
    n_bench_h = min(max(24, -(-n_cur_h // 24) * 24), BENCHMARK_DAYS * 24)
    bench_win_end = _tss(_ts(BENCHMARK_LAUNCH_TS) + timedelta(hours=n_bench_h))

    def _hour_cube(launch_ts, end_ts, nh, fpred, sf, asof):
        if nh <= 0:
            return {rb: {"total": [], "festival": []} for rb in ["全部"] + RLEVEL_ORDER}
        HS = hsl_expr(launch_ts, 3600)
        sql = f"""
        SELECT {HS} AS hr, {RCLASS} AS rb,
          round(sum({REV_EXPR}),0) AS total_rev,
          round(sum(CASE WHEN {fpred} THEN {REV_EXPR} ELSE 0 END),0) AS fest_rev
        FROM v1090.ods_user_order o
        LEFT JOIN {rl_join(asof)} rl ON o.user_id = rl.user_id
        LEFT JOIN {ltv_join(asof)} lt ON o.user_id = lt.user_id
        WHERE o.pay_status = 1 AND {ts_where(launch_ts, end_ts)}
        {sf}
        GROUP BY {HS}, {RCLASS}
        """
        out = {rb: {"total": [0] * nh, "festival": [0] * nh} for rb in ["全部"] + RLEVEL_ORDER}
        for r in query(sql, limit=nh * 6 + 50):
            h = int(r["hr"]); rb = r["rb"]
            if not (0 <= h < nh) or rb not in out:
                continue
            t, f = round(float(r["total_rev"] or 0)), round(float(r["fest_rev"] or 0))
            out[rb]["total"][h] += t; out[rb]["festival"][h] += f
            out["全部"]["total"][h] += t; out["全部"]["festival"][h] += f
        return out

    cur_cube = _hour_cube(LAUNCH_TS, cutoff_ts, n_cur_h, fest_cond, SERVER_FILTER, report_date)
    bench_cube = _hour_cube(BENCHMARK_LAUNCH_TS, bench_win_end, n_bench_h, BENCHMARK_FEST_PRED, SERVER_FILTER_VAL,
                            bench_win_end[:10])
    _L = _ts(LAUNCH_TS)
    hr_events = []
    for ets, lab in LAUNCH_EVENTS:
        eh = (_ts(ets) - _L).total_seconds() / 3600
        if eh >= 0:
            hr_events.append({"h": round(eh, 3), "label": lab, "ts": ets[5:16], "past": ets <= cutoff_ts})
    hourly_data = {
        "cur": cur_cube, "bench": bench_cube, "nCur": n_cur_h, "nBench": n_bench_h, "lastMin": last_min,
        "launch": LAUNCH_TS[5:16], "benchLaunch": BENCHMARK_LAUNCH_TS[5:16], "cutoff": cutoff_ts[5:16],
        "elapsedH": round(elapsed_h, 2), "curName": FESTIVAL_NAME, "benchName": BENCHMARK_NAME, "events": hr_events,
    }

    # ---- 5a1. 上线前 N 天分时流水基线（同服段；按开场时刻对齐：第 k 天 = [LAUNCH_TS − k×24h, +24h)，只取总流水） ----
    baseline_hourly = []
    if BASELINE_HOURLY_DAYS > 0:
        _bl0 = _tss(_L - timedelta(days=BASELINE_HOURLY_DAYS))
        HSB = hsl_expr(_bl0, 3600)
        sql_bl = f"""
        SELECT {HSB} AS hr, round(sum({REV_EXPR}),0) AS total_rev
        FROM v1090.ods_user_order o
        WHERE o.pay_status = 1 AND {ts_where(_bl0, LAUNCH_TS)}
        {SERVER_FILTER}
        GROUP BY {HSB}
        """
        bl_abs = {}
        for r in query(sql_bl, limit=24 * BASELINE_HOURLY_DAYS + 10):
            bl_abs[int(r["hr"])] = round(float(r["total_rev"] or 0))
        for k in range(1, BASELINE_HOURLY_DAYS + 1):
            off = (BASELINE_HOURLY_DAYS - k) * 24
            st = _L - timedelta(days=k)
            baseline_hourly.append({
                "date": st.strftime("%m-%d %H:%M"), "label": f"上线前{k}天",
                "total": [bl_abs.get(off + h, 0) for h in range(24)],
            })

    # ---- 5a2. R级分层累计（D0~当前，节日流水/付费人数/层ARPU；人数整窗去重） ----
    sql_rlevel = f"""
    SELECT {RCLASS} AS rb,
      round(sum({REV_EXPR}),0) AS total_rev,
      round(sum(CASE WHEN {fest_cond} THEN {REV_EXPR} ELSE 0 END),0) AS fest_rev,
      count(distinct o.user_id) AS total_payers,
      count(distinct CASE WHEN {fest_cond} THEN o.user_id END) AS fest_payers
    FROM v1090.ods_user_order o
    LEFT JOIN {rl_join(report_date)} rl ON o.user_id = rl.user_id
    LEFT JOIN {ltv_join(report_date)} lt ON o.user_id = lt.user_id
    WHERE o.pay_status = 1
      AND {utc_range_where(FESTIVAL_D0, report_date)}
    {SERVER_FILTER}
    GROUP BY {RCLASS}
    """
    rl_raw = {r["rb"]: r for r in query(sql_rlevel)}
    rlevels_data = []
    for rb in RLEVEL_ORDER:
        r = rl_raw.get(rb)
        rlevels_data.append({
            "rlevel": rb,
            "total": round(float(r["total_rev"] or 0)) if r else 0,
            "festival": round(float(r["fest_rev"] or 0)) if r else 0,
            "payers": int(r["total_payers"] or 0) if r else 0,
            "fest_payers": int(r["fest_payers"] or 0) if r else 0,
        })

    # ---- 5b. 同比（开场后小时数对齐，2026-10-16 改造）----
    # 第 k 个「开场日」= 万圣 [LAUNCH_TS+24k h, min(+24h, 截止)) ↔ 周年 [BENCHMARK_LAUNCH_TS+24k h, 同等时长)；
    # 累计 = 万圣 [LAUNCH_TS, 截止) ↔ 周年 [BENCHMARK_LAUNCH_TS, +X)，X = 截止 − LAUNCH_TS。R级各期用各期窗口末日快照。
    ptm = load_pack_type_map()
    summer_pred = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + FEST_TIME_GUARD + ")"
    _BL = _ts(BENCHMARK_LAUNCH_TS)

    def _hfmt(x):
        return f"{x:.0f}" if abs(x - round(x)) < 0.05 else f"{x:.1f}"

    cmp_days = []
    n_win = int(-(-elapsed_sec // 86400))
    for k in range(n_win):
        sa = _L + timedelta(days=k)
        sb = min(sa + timedelta(days=1), _cut)
        dur = sb - sa
        va, vb = _BL + timedelta(days=k), _BL + timedelta(days=k) + dur
        s_where, v_where = ts_where(_tss(sa), _tss(sb)), ts_where(_tss(va), _tss(vb))
        s_ = query_cum(s_where, summer_pred, ptm)
        v_ = query_cum(v_where, BENCHMARK_FEST_PRED, ptm, sf=SERVER_FILTER_VAL)
        if s_ and v_:
            h0, h1 = 24 * k, 24 * k + dur.total_seconds() / 3600
            cmp_days.append({
                "day_label": f"开场D{k}", "win": f"H{_hfmt(h0)}~{_hfmt(h1)}" + ("·进行中" if dur < timedelta(days=1) else ""),
                "summer_date": f"{sa:%m-%d %H:%M}~{sb:%m-%d %H:%M}", "val_date": f"{va:%m-%d %H:%M}~{vb:%m-%d %H:%M}",
                "summer": s_, "valentine": v_,
                "summer_r": query_by_r(s_where, summer_pred, f"{sb:%Y-%m-%d}"),
                "valentine_r": query_by_r(v_where, BENCHMARK_FEST_PRED, f"{vb:%Y-%m-%d}", sf=SERVER_FILTER_VAL),
            })
            for src in (s_, v_):
                for m in src["modules"]:
                    if m not in module_colors:
                        module_colors[m] = PALETTE[pi % len(PALETTE)]; pi += 1
    compare = None
    cumulative = None
    s_pred = v_pred = None
    s_last, v_last = cutoff_ts[:10], bench_cut_ts[:10]
    if cmp_days:
        s_pred, v_pred = ts_where(LAUNCH_TS, cutoff_ts), ts_where(BENCHMARK_LAUNCH_TS, bench_cut_ts)
        cum_summer = query_cum(s_pred, summer_pred, ptm)
        cum_val = query_cum(v_pred, BENCHMARK_FEST_PRED, ptm, sf=SERVER_FILTER_VAL)
        if cum_summer and cum_val:
            win = f"开场后 {elapsed_h:.1f}h"
            cum_summer_r = query_by_r(s_pred, summer_pred, s_last)
            cum_val_r = query_by_r(v_pred, BENCHMARK_FEST_PRED, v_last, sf=SERVER_FILTER_VAL)
            cumulative = {
                "day_label": "累计", "win": win,
                "summer_date": f"{LAUNCH_TS[5:16]}~{cutoff_ts[5:16]}", "val_date": f"{BENCHMARK_LAUNCH_TS[5:16]}~{bench_cut_ts[5:16]}",
                "summer": cum_summer, "valentine": cum_val,
                "summer_r": cum_summer_r, "valentine_r": cum_val_r,
            }
            for src in (cum_summer, cum_val):
                for m in src["modules"]:
                    if m not in module_colors:
                        module_colors[m] = PALETTE[pi % len(PALETTE)]; pi += 1
        compare = {
            "summer_name": FESTIVAL_NAME, "val_name": BENCHMARK_NAME, "val_d0": BENCHMARK_LAUNCH_TS[5:16],
            "cur_d0": LAUNCH_TS[5:16], "elapsed_h": round(elapsed_h, 2), "cutoff": cutoff_ts[5:16],
            "days": cmp_days, "cumulative": cumulative,
        }

    # ---- 5c. 模块 × R级 对比（累计同期 = 开场后同小时数，付费率/ARPU/ARPPU，R级可筛选） ----
    module_rlevel = None
    _anniv_over = PREV_FESTS[0]["over"]   # 周年侧模块名与往期同比缓存一致（207130 等不串成万圣名）
    if compare and compare.get("cumulative"):
        val_iaps = [str(r["iap_id"]) for r in query(
            f"SELECT distinct o.iap_id FROM v1090.ods_user_order o "
            f"WHERE o.pay_status=1 AND {v_pred} AND {BENCHMARK_FEST_PRED} {SERVER_FILTER_VAL}")]
        val_id2mod = {i: _anniv_over.get(i) or LEGACY_OVERRIDE.get(i) or module_of(i, ptm) for i in val_iaps}
        s_modr = query_module_r(s_pred, summer_pred, s_last, build_module_case(pack_module))
        v_modr = query_module_r(v_pred, BENCHMARK_FEST_PRED, v_last, build_module_case(val_id2mod), sf=SERVER_FILTER_VAL)
        mods_union = set()
        for byR in (s_modr, v_modr):
            for rb in byR:
                mods_union.update(byR[rb].keys())

        def mod_total(mname):
            t = 0
            for byR in (s_modr, v_modr):
                for rb in byR:
                    if mname in byR[rb]:
                        t += byR[rb][mname]["rev"]
            return t
        mods_sorted = sorted(mods_union, key=lambda mm: -mod_total(mm))
        module_rlevel = {
            "summer_name": FESTIVAL_NAME, "val_name": BENCHMARK_NAME, "win": cumulative["win"],
            "modules": mods_sorted,
            "summer": {"byR": s_modr, "payers": {rb: cum_summer_r[rb]["payers"] for rb in RLEVEL_ORDER}},
            "valentine": {"byR": v_modr, "payers": {rb: cum_val_r[rb]["payers"] for rb in RLEVEL_ORDER}},
        }

    # ---- 5e2. 每日同比快评（放报告最顶部）：开场后 X 小时 vs 周年开场后 X 小时 ----
    # 判据 = 付费玩家ARPU（模块累计收入 / 服段累计去重总付费人数）：±15% 内 🟡 / ≥+15% 🟢 / ≤-15% 🔴；归因看付费率差与 ARPPU 差谁主导。
    if module_rlevel:
        def _mod_agg(byR):
            out = {}
            for rb, mm in byR.items():
                for m, v in mm.items():
                    o = out.setdefault(m, {"rev": 0, "buyers": 0})
                    o["rev"] += v["rev"]; o["buyers"] += v["buyers"]   # 每人只落一个 R 档 → 跨档相加即去重
            return out
        cm, pmods = _mod_agg(s_modr), _mod_agg(v_modr)
        c_tot = cum_summer["payers"] or 1
        p_tot = cum_val["payers"] or 1
        c_fest, p_fest = cum_summer["festival"], cum_val["festival"]
        c_arpu, p_arpu = c_fest / c_tot, p_fest / p_tot
        d_all = (c_arpu / p_arpu - 1) * 100 if p_arpu else 0
        rows_v, n_g, n_y, n_r = [], 0, 0, 0
        for m in sorted(cm, key=lambda x: cm[x]["rev"], reverse=True):
            if m == "其他":
                continue
            crev, cpay = cm[m]["rev"], cm[m]["buyers"]
            if crev <= 0:
                continue
            arpu_c, rate_c = crev / c_tot, cpay / c_tot * 100
            arppu_c = crev / cpay if cpay else 0
            pm = m if m in pmods else VERDICT_PAIRS.get(m)
            if pm and pm in pmods and pmods[pm]["rev"] > 0:
                prev_rev, ppay = pmods[pm]["rev"], pmods[pm]["buyers"]
                arpu_p, rate_p = prev_rev / p_tot, ppay / p_tot * 100
                arppu_p = prev_rev / ppay if ppay else 0
                dpc = (arpu_c / arpu_p - 1) * 100 if arpu_p else 0
                if dpc >= 15:
                    icon = "🟢"; n_g += 1
                elif dpc <= -15:
                    icon = "🔴"; n_r += 1
                else:
                    icon = "🟡"; n_y += 1
                rr = (rate_c / rate_p) if rate_p else 1
                ra = (arppu_c / arppu_p) if arppu_p else 1
                if abs(rr - 1) > abs(ra - 1) * 1.3:
                    attr = f"主因付费率（{rate_c:.1f}% vs {rate_p:.1f}%）"
                elif abs(ra - 1) > abs(rr - 1) * 1.3:
                    attr = f"主因ARPPU（${arppu_c:,.0f} vs ${arppu_p:,.0f}）"
                else:
                    attr = f"付费率 {rate_c:.1f}%vs{rate_p:.1f}% · ARPPU ${arppu_c:,.0f}vs${arppu_p:,.0f}"
                pair_note = f"<span class='vpair'>（对位周年·{pm}）</span>" if pm != m else ""
                rows_v.append(f"<div class='vrow'>{icon} <b>{m}</b>{pair_note}：付费玩家ARPU ${arpu_c:.2f} vs ${arpu_p:.2f}"
                              f"（<b>{dpc:+.0f}%</b>），{attr}</div>")
            elif pm:
                n_g += 1
                rows_v.append(f"<div class='vrow'>🟢 <b>{m}</b><span class='vpair'>（对位周年·{pm}）</span>：周年同位开场后同时长 $0，"
                              f"本期 ${crev:,.0f} = 从零激活（付费率 {rate_c:.1f}% · ARPPU ${arppu_c:,.0f}）</div>")
            else:
                rows_v.append(f"<div class='vrow'>🆕 <b>{m}</b>：新形式无周年基准——累计 ${crev:,.0f}（占节日 {crev / max(c_fest, 1) * 100:.0f}%），"
                              f"付费率 {rate_c:.1f}% · ARPPU ${arppu_c:,.0f}</div>")
        tone = "🟢 整体跑赢周年同期" if d_all >= 15 else ("🔴 整体跑输周年同期" if d_all <= -15 else "🟡 整体与周年同期大体持平")
        verdict_html = f"""  <div class="section">
    <div class="section-title">同比快评 · 开场后 {elapsed_h:.1f}h vs 周年开场后 {elapsed_h:.1f}h（数据截止 {cutoff_ts[5:16]} 北京）</div>
    <div class="verdict-box">
      <div class="vhead">{tone}：节日流水 <b>${c_fest:,.0f}</b> vs 周年 <b>${p_fest:,.0f}</b>；节日付费 <b>{cum_summer['fest_payers']:,}</b> 人 vs <b>{cum_val['fest_payers']:,}</b> 人；
        节日付费玩家ARPU <b>${c_arpu:.2f}</b> vs 周年 <b>${p_arpu:.2f}</b>（<b>{d_all:+.0f}%</b>）；模块 🟢{n_g} / 🟡{n_y} / 🔴{n_r}</div>
      {"".join(rows_v)}
      <div class="vnote">窗口：万圣 {LAUNCH_TS[5:16]}~{cutoff_ts[5:16]} ↔ 周年 {BENCHMARK_LAUNCH_TS[5:16]}~{bench_cut_ts[5:16]}（北京，均自实际开场起算同等时长）。判定：付费玩家ARPU（分母=各期服段窗口内去重总付费）±15% 为持平带；服数不同（{N_SERVERS} vs 96）绝对金额不可比，本区只比比率。🆕=万圣新增形式，无同位基准。开场头几个小时样本小、波动大，机器规则判读仅作初步信号，深钻以回归报告为准。</div>
    </div>
  </div>
"""
    # 控制台摘要（回报用，数字只取脚本输出）
    if compare and compare.get("cumulative"):
        _S, _V = compare["cumulative"]["summer"], compare["cumulative"]["valentine"]
        _arpc = lambda x: (x["festival"] / x["fest_payers"]) if x["fest_payers"] else 0
        print(f"[开场后 {elapsed_h:.2f}h 对齐] 万圣 节日流水 ${_S['festival']:,} / 节日付费 {_S['fest_payers']} 人 / 总付费 {_S['payers']} 人"
              f" / 节日ARPPU(节日流水/节日付费人) ${_arpc(_S):.2f} / 节日付费玩家ARPU(节日流水/总付费人) ${_S['festival'] / max(_S['payers'], 1):.2f}")
        print(f"[开场后 {elapsed_h:.2f}h 对齐] 周年 节日流水 ${_V['festival']:,} / 节日付费 {_V['fest_payers']} 人 / 总付费 {_V['payers']} 人"
              f" / 节日ARPPU(节日流水/节日付费人) ${_arpc(_V):.2f} / 节日付费玩家ARPU(节日流水/总付费人) ${_V['festival'] / max(_V['payers'], 1):.2f}")

    # ---- 6. 生成 HTML ----
    all_days_json = json.dumps(all_days, ensure_ascii=False)
    hourly_json = json.dumps(hourly_data, ensure_ascii=False)
    baseline_hourly_json = json.dumps(baseline_hourly, ensure_ascii=False)
    rlevels_json = json.dumps(rlevels_data, ensure_ascii=False)
    modr_json = json.dumps(module_rlevel, ensure_ascii=False)
    baseline_json = json.dumps(baseline, ensure_ascii=False)
    module_colors_json = json.dumps(module_colors, ensure_ascii=False)
    benchmark_json = json.dumps(compare, ensure_ascii=False)
    bl_total_int = int(baseline["total"])
    bl_total_str = fmt_money(baseline["total"])
    pack_count = len(pack_ids)

    # 🐞 BUG汇总大页签：Jira 三源捞万圣相关单。整段 fail-open——Jira 挂了只让这个页签空着，不拖垮日报。
    BUG_CSS = bugdigest.BUG_CSS
    try:
        bug_html = bugdigest.render_html()
    except Exception as _e:
        print("WARN BUG汇总渲染失败(%s)，页签留空" % _e)
        bug_html = '<div id="viewBugs" style="display:none"></div>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>X3{FESTIVAL_NAME}日报 D{day_num}</title>
<style>
  :root {{
    --bg: #0f1117; --surface: #1a1d27; --surface2: #222536; --border: #2e3248;
    --accent: #6c63ff; --accent2: #00d4aa; --accent3: #ff6b6b; --accent4: #ffd166;
    --text: #e2e8f0; --text-muted: #8892a4; --green: #22c55e; --orange: #f97316; --red: #ef4444;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; font-size: 14px; }}
  .header {{ background: linear-gradient(135deg, #1a1d27 0%, #0f1117 100%); border-bottom: 1px solid var(--border); padding: 28px 40px 20px; }}
  .header h1 {{ font-size: 24px; font-weight: 700; }}
  .header h1 .hl {{ color: var(--accent); }}
  .meta-row {{ margin-top: 6px; display: flex; gap: 20px; font-size: 12px; color: var(--text-muted); }}
  .meta-row b {{ color: var(--text); }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 28px 40px 60px; }}
  .section {{ margin-bottom: 36px; }}
  .section-title {{ font-size: 14px; font-weight: 700; color: var(--accent); border-left: 3px solid var(--accent); padding-left: 10px; margin-bottom: 16px; text-transform: uppercase; letter-spacing: 1px; }}
{BUG_CSS}
  .day-tabs {{ display: flex; gap: 0; margin-bottom: 24px; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; flex-wrap: wrap; }}
  .verdict-box {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }}
  .vhead {{ font-size: 15px; font-weight: 700; margin-bottom: 10px; padding-bottom: 10px; border-bottom: 1px solid var(--border); }}
  .vrow {{ font-size: 12.5px; line-height: 1.9; color: #e2e8f0; }}
  .vrow b {{ color: #fff; }}
  .vpair {{ color: var(--text-muted); font-size: 11px; }}
  .vnote {{ font-size: 11px; color: var(--text-muted); margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--border); }}
  .day-tab {{ flex: 1; min-width: 70px; padding: 12px 0; text-align: center; cursor: pointer; font-size: 13px; font-weight: 600; color: var(--text-muted); border-right: 1px solid var(--border); transition: all .15s; }}
  .day-tab:last-child {{ border-right: none; }}
  .day-tab:hover {{ background: var(--surface2); color: var(--text); }}
  .day-tab.active {{ background: var(--accent); color: #fff; }}
  .day-tab .day-date {{ font-size: 10px; font-weight: 400; opacity: .7; display: block; margin-top: 2px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; }}
  .kpi-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 18px; border-top: 3px solid var(--accent); }}
  .kpi-label {{ font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: .8px; }}
  .kpi-value {{ font-size: 24px; font-weight: 800; margin: 4px 0 2px; font-variant-numeric: tabular-nums; }}
  .kpi-change {{ font-size: 12px; }}
  .up {{ color: var(--green); }} .down {{ color: var(--red); }} .muted {{ color: var(--text-muted); }}
  .row-2col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
  .table-wrap {{ border-radius: 10px; border: 1px solid var(--border); overflow: hidden; }}
  table {{ width: 100%; border-collapse: collapse; }}
  thead th {{ background: var(--surface2); padding: 10px 14px; font-size: 11px; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: .6px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }}
  tbody td {{ padding: 10px 14px; border-bottom: 1px solid var(--border); }}
  tbody tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover {{ background: rgba(108,99,255,.05); }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .conclusion {{ margin-top: 10px; padding: 10px 14px; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; font-size: 13px; }}
  .mod-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }}
  .mod-name {{ width: 96px; font-size: 12px; color: var(--text-muted); text-align: right; flex-shrink: 0; }}
  .mod-bar-wrap {{ flex: 1; background: var(--surface2); border-radius: 4px; height: 24px; }}
  .mod-bar {{ height: 100%; border-radius: 4px; min-width: 2px; transition: width .25s; }}
  .mod-val {{ width: 64px; font-size: 13px; font-variant-numeric: tabular-nums; text-align: right; flex-shrink: 0; font-weight: 600; }}
  .mod-pct {{ width: 36px; font-size: 11px; color: var(--text-muted); text-align: right; flex-shrink: 0; }}
  .mod-chg {{ width: 56px; font-size: 11px; text-align: right; flex-shrink: 0; }}
  .mod-hdr {{ display: flex; gap: 10px; font-size: 10px; color: var(--text-muted); margin-bottom: 10px; padding-left: 106px; }}
  .mod-hdr span {{ text-align: right; }}
  .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .chart-box {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }}
  .chart-label {{ font-size: 12px; color: var(--text-muted); margin-bottom: 8px; }}
  canvas {{ width: 100%; display: block; }}
  .canvas-200 {{ height: 200px; }} .canvas-220 {{ height: 220px; }} .canvas-280 {{ height: 280px; }}
  .mod-tabs {{ display: flex; gap: 4px; margin-bottom: 14px; flex-wrap: wrap; }}
  .mod-tab {{ padding: 6px 16px; border-radius: 6px; border: 1px solid var(--border); background: var(--surface); color: var(--text-muted); font-size: 12px; font-weight: 600; cursor: pointer; transition: all .15s; }}
  .mod-tab:hover {{ background: var(--surface2); color: var(--text); }}
  .mod-tab.active {{ color: #fff; border-color: transparent; }}
  .alert {{ padding: 10px 14px; border-radius: 8px; margin-bottom: 8px; font-size: 13px; display: flex; align-items: flex-start; gap: 8px; }}
  .alert-icon {{ flex-shrink: 0; }}
  .alert-warn {{ background: rgba(249,115,22,.08); border: 1px solid rgba(249,115,22,.2); }}
  .alert-info {{ background: rgba(108,99,255,.06); border: 1px solid rgba(108,99,255,.15); }}
  .footer {{ text-align: center; color: var(--text-muted); font-size: 11px; padding: 20px 0; }}
</style>
</head>
<body>
<div class="header">
  <h1>X3 <span class="hl">{FESTIVAL_NAME}</span> 日报</h1>
  <div class="meta-row">
    <span>{SERVER_LABEL}</span>
    <span>基线 {BASELINE_START} ~ {BASELINE_END} (14日均值)</span>
    <span>生成于 {datetime.now(timezone.utc).strftime("%H:%M")} UTC</span>
  </div>
  <div style="margin-top:10px;padding:8px 12px;border:1px solid rgba(245,158,11,.35);background:rgba(245,158,11,.08);border-radius:8px;font-size:12.5px;color:#fde68a">
    ⏱ <b>{FESTIVAL_NAME}实际开场 {LAUNCH_TS[5:16]} 北京</b>（iGame 审批放行；单子 startTime 写的 08:00），开场前无节日流水；
    分时图 / 同比 / 快评 / ARPC 周块一律<b>按开场后小时数对齐</b>（{BENCHMARK_NAME}按时开场 {BENCHMARK_LAUNCH_TS[5:16]} 北京）。
    当前数据截止 <b>{cutoff_ts[5:16]} 北京 = 开场后 {elapsed_h:.1f}h</b>。日流水 / 模块构成等日维度表仍按 UTC 日切（D0 = 10-16 08:00 北京起，其中 08:00–15:46 无节日流水）。
  </div>
</div>
<div class="container">
  <div class="view-tabs" id="viewTabs">
    <div class="view-tab active" data-view="report">📊 收入日报</div>
    <div class="view-tab" data-view="bugs">🐞 BUG汇总<span class="vt-badge" id="bugBadge"></span></div>
  </div>
{bug_html}
  <div class="day-tabs" id="dayTabs"></div>
{verdict_html}{events_html}{notes_html}  <div class="section"><div class="kpi-grid" id="kpiGrid"></div></div>
  <div class="section row-2col">
    <div>
      <div class="section-title">ARPU 增量分析</div>
      <div class="table-wrap"><table>
        <thead><tr><th>指标</th><th class="num">当日</th><th class="num">基线</th><th class="num">净增</th></tr></thead>
        <tbody id="arpuBody"></tbody>
      </table></div>
      <div class="conclusion" id="arpuConclusion"></div>
    </div>
    <div>
      <div class="section-title">节日模块构成</div>
      <div class="mod-hdr"><span>模块</span><span style="flex:1"></span><span style="width:64px">当日</span><span style="width:36px">占比</span><span style="width:56px">环比</span></div>
      <div id="modBars"></div>
    </div>
  </div>
  <div class="section">
    <div class="section-title">节日模块构成 · 全程累计总量</div>
    <div class="mod-hdr"><span>模块</span><span style="flex:1"></span><span style="width:64px">累计</span><span style="width:36px">占比</span><span style="width:56px">日均</span></div>
    <div id="modTotalBars"></div>
    <div class="conclusion" id="modTotalNote" style="margin-top:12px"></div>
  </div>
  <div class="section">
    <div class="section-title">每日流水趋势</div>
    <div class="chart-row">
      <div class="chart-box"><div class="chart-label">总流水</div><canvas id="totalChart" class="canvas-200"></canvas></div>
      <div class="chart-box"><div class="chart-label">节日流水（独立坐标轴）· 点下标注当日占比(节日/总流水)</div><canvas id="festChart" class="canvas-200"></canvas></div>
    </div>
  </div>
  <div class="section">
    <div class="section-title">模块变化趋势</div>
    <div class="chart-box"><div class="mod-tabs" id="modTabs"></div><canvas id="modTrendChart" class="canvas-220"></canvas></div>
  </div>
  <div class="section">
    <div class="section-title">整体节日同比 · 大盘四指标（开场日对齐：Dk = 开场后第 k 个 24h · 万圣 vs 周年/马戏/深海/世界杯）</div>
    <div class="chart-box">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px">
        <div class="mod-tabs" id="fcMetricTabs" style="margin-bottom:0"></div>
        <div class="mod-tabs" id="fcModeToggle" style="margin-bottom:0"></div>
      </div>
      <div style="font-size:11px;color:var(--text-muted);margin-bottom:10px">口径：节日ARPU = 节日收入 / 总付费人数；付费率 = 节日付费人数 / 总付费人数；ARPPU = 节日收入 / 节日付费人数；节日占比 = 节日收入 / 服段总流水。累计模式人数跨日去重。各期分母 = 各自服段（万圣{N_SERVERS} / 周年96 / 马戏87 / 深海59 / 世界杯98 服），比率跨期可比。点图例聚焦单个节日，再点恢复。</div>
      <div id="fcLegend" style="display:flex;gap:14px;flex-wrap:wrap;font-size:11px;margin:6px 0"></div>
      <canvas id="fcChart" class="canvas-280"></canvas>
    </div>
  </div>
  <div class="section">
    <div class="section-title">模块分日对比 · 礼包改动效果追踪</div>
    <div class="chart-box">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px">
        <div class="mod-tabs" id="mcMetricTabs" style="margin-bottom:0"></div>
        <div class="mod-tabs" id="mcModeToggle" style="margin-bottom:0"></div>
      </div>
      <div class="mod-tabs" id="mcFestChips" style="margin-bottom:8px"></div>
      <div style="font-size:11px;color:var(--text-muted);margin-bottom:10px">口径：付费率 = 模块付费人数 / 当日总付费人数（付费玩家付费率）；付费玩家ARPU = 模块收入 / 当日总付费人数；ARPPU = 模块收入 / 模块付费人数。累计模式人数为跨日去重。同比 = 各期开场日对齐（Dk = 开场后第 k 个 24h；万圣开场 {LAUNCH_TS[5:16]}，往期按北京 08:00 开场；万圣最后一个开场日进行中（已跑 {elapsed_h % 24 if elapsed_h % 24 else 24:.1f}h）而往期是整 24h，看分日时注意；虚线为往期，同名模块与本期同色）；跨期服段不同（万圣{N_SERVERS} / 周年96 / 马戏87 / 深海59 / 世界杯98 服），<b>付费总额绝对值不可比，同比看付费率 / ARPPU / 付费玩家ARPU 比率指标</b>。点击图例任一模块＝<b>聚焦</b>该模块（本期实线＋已选往期的同名虚线一起留下，其余隐藏），再点一次恢复全部。</div>
      <div class="chart-label">大模块（节日累计收入占比 ≥5%，动态分组）</div>
      <div id="mcLegendBig" style="display:flex;gap:14px;flex-wrap:wrap;font-size:11px;margin:6px 0"></div>
      <canvas id="mcBigChart" class="canvas-280"></canvas>
      <div class="chart-label" style="margin-top:18px">小模块（其余）</div>
      <div id="mcLegendSmall" style="display:flex;gap:14px;flex-wrap:wrap;font-size:11px;margin:6px 0"></div>
      <canvas id="mcSmallChart" class="canvas-280"></canvas>
    </div>
  </div>
  <div class="section">
    <div class="section-title">分时收入趋势 · 按开场后第 N 小时对齐（{FESTIVAL_NAME} vs {BENCHMARK_NAME}）</div>
    <div class="chart-box">
      <div style="font-size:11px;color:var(--text-muted);margin-bottom:10px">x 轴 = 开场后第 N 小时：H0 = 开场那一刻起的第一个 60 分钟。{FESTIVAL_NAME} H0 = {LAUNCH_TS[5:16]} 北京（iGame 审批放行），{BENCHMARK_NAME} H0 = {BENCHMARK_LAUNCH_TS[5:16]} 北京；开场前不画。数据截止 {cutoff_ts[5:16]} 北京（开场后 {elapsed_h:.1f}h），截止后灰显。红色竖线 = 已发生事件，灰色 = 预定事件。上线前基线 = 开场前第 k 天同一时刻起 24h。服数不同（{N_SERVERS} vs 96），绝对值看形态、不直接比大小。</div>
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap">
        <span style="font-size:11px;color:var(--text-muted);flex-shrink:0">R级筛选</span>
        <div class="mod-tabs" id="hrRFilter" style="margin-bottom:0"></div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">
        <div class="mod-tabs" id="hrDayChips" style="margin-bottom:0"></div>
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
          <div class="mod-tabs" id="hrBaselineToggle" style="margin-bottom:0"></div>
          <div class="mod-tabs" id="hrModeToggle" style="margin-bottom:0"></div>
        </div>
      </div>
      <div id="hrLegend" style="display:flex;gap:18px;flex-wrap:wrap;font-size:11px;color:var(--text-muted);margin-bottom:6px"></div>
      <canvas id="hourlyChart" class="canvas-280"></canvas>
      <div style="margin-top:18px;border-top:1px solid var(--border);padding-top:14px">
        <div class="chart-label" style="margin-bottom:8px">开场后全程分时（H0 起到数据截止；累计 = 自开场累计；总流水实线 / 节日虚线，随上方「每时 · 累计」「R级筛选」「叠加周年」切换）</div>
        <canvas id="hourlyAllChart" class="canvas-280"></canvas>
      </div>
    </div>
  </div>
  <div class="section">
    <div class="section-title">节日收入 · R级分层（累计到当前）</div>
    <div class="mod-hdr"><span>R级</span><span style="flex:1"></span><span style="width:64px">节日累计</span><span style="width:36px">占比</span><span style="width:56px">付费人数</span><span style="width:64px">层节日ARPU</span></div>
    <div id="rlevelBars"></div>
    <div class="conclusion" id="rlevelNote" style="margin-top:12px"></div>
  </div>
  <div class="section" id="rdistSection" style="display:none">
    <div class="section-title">付费玩家 R级分布 · 人数结构（本期 vs 上期<span id="rdistName"></span>·开场后同小时数）</div>
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:14px;flex-wrap:wrap">
      <span style="font-size:11px;color:var(--text-muted);flex-shrink:0">口径</span>
      <div class="mod-tabs" id="rdistMode" style="margin-bottom:0"></div>
    </div>
    <div id="rdistBars"></div>
    <div class="conclusion" id="rdistNote" style="margin:14px 0"></div>
    <div class="table-wrap"><table>
      <thead><tr>
        <th>R级</th>
        <th class="num">人数<br>上→本</th>
        <th class="num">人数占比<br>上→本</th>
        <th class="num">节日渗透率<br>上→本</th>
        <th class="num">层节日ARPU<br>上→本</th>
        <th class="num">收入占比<br>上→本</th>
      </tr></thead>
      <tbody id="rdistBody"></tbody>
    </table></div>
    <div class="chart-label" style="margin-top:8px;font-size:11px">口径「全部付费玩家」= 服段内当期有过任意付费的人；「节日付费玩家」= 买过节日礼包的人。人数占比分母 = 该期该口径总人数（各期各自分母，跨期服数不同只可比结构不可比绝对值）。节日渗透率 = 该层节日付费人数 / 该层总付费人数。层节日ARPU = 该层节日流水 / 该层总付费人数。<br>R级口径：分级表快照优先；分级表漏收的付费用户按累充(USD)估档（≥$1500超R/≥$500大R/≥$50中R/&gt;0小R）。非R 为零充免费玩家，付费口径下天然为 0，已隐藏。</div>
  </div>
  <div class="section" id="rgainSection" style="display:none">
    <div class="section-title">R级付费玩家付费率 & ARPU · 本期 vs 上期<span id="rgainName"></span>（累计同期·排除免费玩家）</div>
    <div class="conclusion" id="rgainNote" style="margin-bottom:14px"></div>
    <div class="table-wrap"><table>
      <thead><tr>
        <th>R级</th>
        <th class="num">总付费人数<br>上→本</th>
        <th class="num">付费玩家付费率<br>上→本</th>
        <th class="num">付费ARPU<br>上→本</th>
        <th class="num">ARPPU<br>上→本</th>
        <th class="num">节日流水<br>上→本</th>
      </tr></thead>
      <tbody id="rgainBody"></tbody>
    </table></div>
    <div class="chart-label" style="margin-top:8px;font-size:11px">付费玩家付费率 = 节日付费人数 / 当期总付费人数（分母仅付费玩家，排除非R免费玩家占比干扰）；付费ARPU = 节日流水 / 总付费人数；ARPPU = 节日流水 / 节日付费人数。同期窗口 = 自各自开场起累计同等时长（开场后 X 小时 vs 开场后 X 小时）。↑绿=本期更高。<br>R级口径：分级表快照优先；分级表漏收的付费用户按累充(USD)估档（≥$1500超R/≥$500大R/≥$50中R/&gt;0小R）。非R 为零充免费玩家、无付费，本表已剔除。</div>
  </div>
  <div class="section" id="modrSection" style="display:none">
    <div class="section-title">节日模块 · R级对比 · 本期 vs 上期<span id="modrName"></span>（付费率 / ARPU / ARPPU）</div>
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap">
      <span style="font-size:11px;color:var(--text-muted);flex-shrink:0">R级筛选</span>
      <div class="mod-tabs" id="modrFilter" style="margin-bottom:0"></div>
    </div>
    <div class="conclusion" id="modrNote" style="margin-bottom:14px"></div>
    <div class="table-wrap"><table>
      <thead><tr>
        <th>模块</th>
        <th class="num">付费率 上→本</th>
        <th class="num">ARPU 上→本</th>
        <th class="num">ARPPU 上→本</th>
        <th class="num">节日流水 上→本</th>
      </tr></thead>
      <tbody id="modrBody"></tbody>
    </table></div>
    <div class="chart-label" style="margin-top:8px;font-size:11px">选定 R级下：付费率 = 买该模块人数 / 该R级总付费人数；ARPU = 模块节日流水 / 该R级总付费人数；ARPPU = 模块节日流水 / 买该模块人数。「全部」= 付费档合计。同期窗口 = 自各自开场起累计同等时长（开场后 X 小时 vs 开场后 X 小时）。↑绿=本期更高。</div>
  </div>
  <div class="section" id="compareSection" style="display:none">
    <div class="section-title">同期对比 · 本期 vs 上期<span id="cmpName"></span>（开场后小时数对齐：开场Dk = 开场后第 k 个 24h）</div>
    <div class="day-tabs" id="cmpDayTabs" style="margin-bottom:18px"></div>
    <div class="conclusion" id="cmpNote" style="margin-bottom:14px"></div>
    <div class="table-wrap" style="margin-bottom:18px"><table>
      <thead><tr><th id="cmpHdr">指标</th><th class="num" id="cmpColA"></th><th class="num" id="cmpColB"></th><th class="num">差异</th></tr></thead>
      <tbody id="cmpBody"></tbody>
    </table></div>
    <div class="row-2col">
      <div><div class="chart-label" id="cmpModBLabel" style="font-weight:600"></div><div class="mod-hdr"><span>模块</span><span style="flex:1"></span><span style="width:64px">收入</span><span style="width:36px">占比</span></div><div id="cmpModB"></div></div>
      <div><div class="chart-label" id="cmpModALabel" style="font-weight:600"></div><div class="mod-hdr"><span>模块</span><span style="flex:1"></span><span style="width:64px">收入</span><span style="width:36px">占比</span></div><div id="cmpModA"></div></div>
    </div>
    <div id="cmpRSection" style="margin-top:20px;display:none">
      <div class="chart-label" style="font-weight:600;margin-bottom:8px">R级对打 · 节日流水 / 层ARPU（上期{BENCHMARK_NAME} → 本期{FESTIVAL_NAME}，各期按当期 R级档位）</div>
      <div class="table-wrap"><table>
        <thead><tr><th>R级</th><th class="num" id="cmpRColV"></th><th class="num" id="cmpRColS"></th><th class="num">节日Δ</th><th class="num" id="cmpRArpuV"></th><th class="num" id="cmpRArpuS"></th></tr></thead>
        <tbody id="cmpRBody"></tbody>
      </table></div>
    </div>
  </div>
  <div class="section">
    <div class="section-title">关注点</div>
    <div id="alertsBox"></div>
  </div>
</div>
<div class="footer">X3 {FESTIVAL_NAME} | 数据口径：{SERVER_LABEL}，节日收入 = ActvOnline {RECHARGE_ACTV_ID} 累充白名单 ∪ 强制并入（白名单漏配的弹弹乐锚点/哈妮 CP644）共 {pack_count} 个 Pack（USD口径，pay_status=1）；模块按配置块 HW_OVERRIDE 逐包归类，未映射进「其他节日礼包」</div>
<script>
const allDays = {all_days_json};
const modCompare = {mod_compare_json};
const hourly = {hourly_json};
const baselineHourly = {baseline_hourly_json};
const rlevels = {rlevels_json};
const moduleR = {modr_json};
const baseline = {baseline_json};
const modColors = {module_colors_json};
const compare = {benchmark_json};
const dpr = window.devicePixelRatio || 1;
let currentDayIdx = allDays.length - 1;
let currentMod = null;
const dayPalette = ['#6c63ff', '#00d4aa', '#ff6b6b', '#ffd166', '#a78bfa', '#38bdf8', '#fb923c', '#22c55e'];
let hrWin = Math.max(0, Math.ceil((hourly.nCur || 0) / 24) - 1);  // 分时图当前 24h 窗口（开场D k，默认最新）
let hrShowBench = true;  // 分时图是否叠加周年（按其开场时刻对齐）
let hrMode = 'hourly';  // 'hourly' 每时 | 'cum' 累计
let currentR = '全部';  // 分时图 R级筛选：全部/超R/大R/中R/小R/非R
let hrShowBaseline = false;  // 分时图是否叠加「上线前 N 天」基线
const baselinePalette = ['#94a3b8', '#64748b', '#475569'];  // 基线灰阶（前1/2/3天）
let currentModR = '全部';  // 模块×R级对比的 R级筛选
const rLevelColors = {{ '全部': '#6c63ff', '超R': '#f43f5e', '大R': '#fb923c', '中R': '#ffd166', '小R': '#38bdf8', '非R': '#8892a4' }};
let cmpDayIdx = 0;  // 按日对比当前选中的节日日序

function $(id) {{ return document.getElementById(id); }}
function fmtMoney(v) {{ return v >= 1000 ? '$' + v.toLocaleString('en-US', {{maximumFractionDigits:0}}) : '$' + Math.round(v); }}
function fmtPct(v) {{ if (v == null || v === 0) return '—'; return (v > 0 ? '+' : '') + v.toFixed(1) + '%'; }}
function fmtDelta(v) {{ return (v >= 0 ? '+$' : '-$') + Math.abs(v).toFixed(2); }}
function pctChg(a, b) {{ return b ? (a - b) / b * 100 : null; }}

function switchView(v) {{
  const c = document.querySelector('.container');
  [...c.children].forEach(el => {{
    if (el.id === 'viewTabs') return;
    if (el.id === 'viewBugs') {{ el.style.display = (v === 'bugs') ? '' : 'none'; return; }}
    el.style.display = (v === 'bugs') ? 'none' : '';
  }});
  document.querySelectorAll('.view-tab').forEach(t =>
    t.classList.toggle('active', t.dataset.view === v));
  try {{ localStorage.setItem('hwView', v); }} catch (e) {{}}
}}

function buildViewTabs() {{
  document.querySelectorAll('.view-tab').forEach(t =>
    t.onclick = () => switchView(t.dataset.view));
  const vb = document.getElementById('viewBugs');
  const n = vb ? vb.querySelectorAll('tbody tr').length : 0;
  const bb = document.getElementById('bugBadge');
  // 空态那行占位 tr 不算数
  const real = vb ? [...vb.querySelectorAll('tbody tr')].filter(r => !r.querySelector('td[colspan]')).length : 0;
  if (bb) bb.textContent = real;
  let v = 'report';
  try {{ v = localStorage.getItem('hwView') || 'report'; }} catch (e) {{}}
  switchView(v);
}}

function buildDayTabs() {{
  const el = $('dayTabs'); el.innerHTML = '';
  allDays.forEach((d, i) => {{
    const div = document.createElement('div');
    div.className = 'day-tab' + (i === currentDayIdx ? ' active' : '');
    div.innerHTML = d.day_label + '<span class="day-date">' + d.date + '</span>';
    div.onclick = () => {{ currentDayIdx = i; renderAll(); }};
    el.appendChild(div);
  }});
}}

function renderKPI() {{
  const d = allDays[currentDayIdx];
  const prev = currentDayIdx > 0 ? allDays[currentDayIdx - 1] : null;
  const cum_total = allDays.slice(0, currentDayIdx + 1).reduce((s, x) => s + x.total, 0);
  const cum_fest = allDays.slice(0, currentDayIdx + 1).reduce((s, x) => s + x.festival, 0);
  const festRatio = cum_total > 0 ? (cum_fest / cum_total * 100) : 0;
  const items = [
    {{ label: '总流水', value: fmtMoney(d.total), chg: prev ? pctChg(d.total, prev.total) : null, color: 'var(--accent)' }},
    {{ label: '付费人数', value: d.payers, chg: prev ? pctChg(d.payers, prev.payers) : null, color: 'var(--accent2)' }},
    {{ label: '节日流水', value: fmtMoney(d.festival), chg: prev ? pctChg(d.festival, prev.festival) : null, color: 'var(--accent4)' }},
    {{ label: '非节日流水', value: fmtMoney(d.non_festival), chg: prev ? pctChg(d.non_festival, prev.non_festival) : null, color: 'var(--green)' }},
    {{ label: '节日累计流水', value: fmtMoney(cum_fest), chg: null, sub: 'D0~' + d.day_label, color: 'var(--accent3)' }},
    {{ label: '节日累计占比', value: festRatio.toFixed(1) + '%', chg: null, sub: fmtMoney(cum_fest) + ' / ' + fmtMoney(cum_total), color: 'var(--orange)' }},
  ];
  $('kpiGrid').innerHTML = items.map(it => {{
    const chgCls = it.chg == null ? 'muted' : it.chg > 0 ? 'up' : it.chg < 0 ? 'down' : 'muted';
    const chgStr = it.chg != null ? fmtPct(it.chg) + ' vs 昨日' : (it.sub || 'D0~' + d.day_label);
    return '<div class="kpi-card" style="border-top-color:' + it.color + '"><div class="kpi-label">' + it.label + '</div><div class="kpi-value">' + it.value + '</div><div class="kpi-change ' + chgCls + '">' + chgStr + '</div></div>';
  }}).join('');
}}

function renderARPU() {{
  const d = allDays[currentDayIdx];
  const fa = d.festival / Math.max(d.payers, 1), nfa = d.non_festival / Math.max(d.payers, 1), ta = d.total / Math.max(d.payers, 1);
  const rows = [['节日 ARPU', fa, 0, fa], ['非节日 ARPU', nfa, baseline.arpu_nonfest, nfa - baseline.arpu_nonfest], ['综合 ARPU', ta, baseline.arpu_total, ta - baseline.arpu_total]];
  $('arpuBody').innerHTML = rows.map(r => {{
    const cls = r[3] > 0.5 ? 'up' : r[3] < -0.5 ? 'down' : 'muted';
    return '<tr><td>' + r[0] + '</td><td class="num">$' + r[1].toFixed(2) + '</td><td class="num muted">$' + r[2].toFixed(2) + '</td><td class="num ' + cls + '">' + fmtDelta(r[3]) + '</td></tr>';
  }}).join('');
  const nfD = nfa - baseline.arpu_nonfest; let c, cl;
  if (nfD > 1) {{ c = '节日纯增量 +$' + fa.toFixed(2) + '/人，非节日被带动 +$' + nfD.toFixed(2) + '/人'; cl = 'up'; }}
  else if (nfD < -1) {{ c = '节日纯增量 +$' + fa.toFixed(2) + '/人，非节日被挤占 ' + fmtDelta(nfD) + '/人'; cl = 'down'; }}
  else {{ c = '节日纯增量 +$' + fa.toFixed(2) + '/人，非节日基本持平'; cl = 'muted'; }}
  $('arpuConclusion').className = 'conclusion ' + cl; $('arpuConclusion').textContent = c;
}}

function renderModBars() {{
  const d = allDays[currentDayIdx], prev = currentDayIdx > 0 ? allDays[currentDayIdx - 1] : null;
  const mods = d.modules, modNames = Object.keys(mods).sort((a, b) => mods[b] - mods[a]);
  const maxRev = Math.max(...Object.values(mods), 1), modTotal = Object.values(mods).reduce((s, v) => s + v, 0);
  $('modBars').innerHTML = modNames.map(m => {{
    const rev = mods[m], pct = modTotal > 0 ? rev / modTotal * 100 : 0, barW = rev / maxRev * 100;
    const color = modColors[m] || '#8892a4', prevRev = prev ? (prev.modules[m] || 0) : 0;
    const chg = pctChg(rev, prevRev), chgCls = chg != null ? (chg > 0 ? 'up' : 'down') : 'muted';
    return '<div class="mod-row"><div class="mod-name">' + m + '</div><div class="mod-bar-wrap"><div class="mod-bar" style="width:' + barW.toFixed(1) + '%;background:' + color + '"></div></div><div class="mod-val">' + fmtMoney(rev) + '</div><div class="mod-pct">' + pct.toFixed(0) + '%</div><div class="mod-chg"><span class="' + chgCls + '">' + (chg != null ? fmtPct(chg) : '—') + '</span></div></div>';
  }}).join('');
}}

function drawTrend(canvasId, key, color, areaColor, blVal, blLabel, showPct) {{
  const canvas = $(canvasId), W0 = canvas.offsetWidth, H = 200;
  canvas.width = W0 * dpr; canvas.height = H * dpr;
  const ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr);
  const pad = {{ top: 20, right: 16, bottom: 32, left: 52 }};
  const cW = W0 - pad.left - pad.right, cH = H - pad.top - pad.bottom;
  const series = allDays.map(d => d[key]), n = series.length, maxVal = Math.max(...series, 1) * 1.3;
  function xp(i) {{ return pad.left + (n > 1 ? i / (n - 1) * cW : cW / 2); }}
  function yp(v) {{ return pad.top + cH - (v / maxVal * cH); }}
  ctx.strokeStyle = '#2e3248'; ctx.lineWidth = 0.5;
  for (let i = 0; i <= 4; i++) {{ const yy = pad.top + cH * i / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke(); ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right'; ctx.fillText('$' + Math.round(maxVal * (4 - i) / 4).toLocaleString(), pad.left - 6, yy + 3); }}
  if (blVal > 0) {{ const blY = yp(blVal); ctx.setLineDash([4,4]); ctx.strokeStyle = '#f97316'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(pad.left, blY); ctx.lineTo(W0 - pad.right, blY); ctx.stroke(); ctx.setLineDash([]); ctx.fillStyle = '#f97316'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right'; ctx.fillText(blLabel, W0 - pad.right, blY - 5); }}
  ctx.beginPath(); ctx.moveTo(xp(0), yp(series[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(series[i])); ctx.lineTo(xp(n-1), yp(0)); ctx.lineTo(xp(0), yp(0)); ctx.closePath(); ctx.fillStyle = areaColor; ctx.fill();
  ctx.beginPath(); ctx.moveTo(xp(0), yp(series[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(series[i])); ctx.strokeStyle = color; ctx.lineWidth = 2.5; ctx.stroke();
  for (let i = 0; i < n; i++) {{ const sel = (i === currentDayIdx), r = sel ? 6 : 4; ctx.beginPath(); ctx.arc(xp(i), yp(series[i]), r, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); ctx.strokeStyle = sel ? '#fff' : '#1a1d27'; ctx.lineWidth = sel ? 2.5 : 2; ctx.stroke(); ctx.fillStyle = sel ? '#fff' : '#e2e8f0'; ctx.font = (sel ? 'bold 12px' : '11px') + ' -apple-system,sans-serif'; ctx.textAlign = 'center'; ctx.fillText('$' + series[i].toLocaleString(), xp(i), yp(series[i]) - (sel ? 16 : 12)); ctx.fillStyle = sel ? '#fff' : '#8892a4'; ctx.font = (sel ? 'bold ' : '') + '10px -apple-system,sans-serif'; ctx.fillText(allDays[i].day_label, xp(i), H - pad.bottom + 14); if (showPct) {{ const tot = allDays[i].total || 0, pct = tot ? (allDays[i].festival / tot * 100) : 0; ctx.fillStyle = sel ? '#ffd166' : '#caa84a'; ctx.font = (sel ? 'bold ' : '') + '10px -apple-system,sans-serif'; ctx.textAlign = 'center'; ctx.fillText('占比 ' + pct.toFixed(0) + '%', xp(i), yp(series[i]) + 16); }} }}
}}

function buildModTabs() {{
  const mods = Object.keys(allDays[0].modules);
  let best = mods[0], bestSum = 0;
  mods.forEach(m => {{ const s = allDays.reduce((a, d) => a + (d.modules[m] || 0), 0); if (s > bestSum) {{ bestSum = s; best = m; }} }});
  currentMod = currentMod || best;
  const el = $('modTabs'); el.innerHTML = '';
  mods.sort((a, b) => {{ const sa = allDays.reduce((a2, d) => a2 + (d.modules[a] || 0), 0), sb = allDays.reduce((a2, d) => a2 + (d.modules[b] || 0), 0); return sb - sa; }});
  mods.forEach(m => {{ const btn = document.createElement('div'); btn.className = 'mod-tab' + (m === currentMod ? ' active' : ''); btn.style.background = m === currentMod ? (modColors[m] || '#8892a4') : ''; btn.style.borderColor = m === currentMod ? 'transparent' : ''; btn.textContent = m; btn.onclick = () => {{ currentMod = m; buildModTabs(); drawModTrend(); }}; el.appendChild(btn); }});
}}

function drawModTrend() {{
  const mod = currentMod, series = allDays.map(d => d.modules[mod] || 0), color = modColors[mod] || '#8892a4';
  const canvas = $('modTrendChart'), W0 = canvas.offsetWidth, H = 220;
  canvas.width = W0 * dpr; canvas.height = H * dpr;
  const ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr);
  const pad = {{ top: 28, right: 20, bottom: 32, left: 52 }}, cW = W0 - pad.left - pad.right, cH = H - pad.top - pad.bottom;
  const n = series.length, maxVal = Math.max(...series, 1) * 1.35;
  function xp(i) {{ return pad.left + (n > 1 ? i / (n - 1) * cW : cW / 2); }}
  function yp(v) {{ return pad.top + cH - (v / maxVal * cH); }}
  ctx.strokeStyle = '#2e3248'; ctx.lineWidth = 0.5;
  for (let i = 0; i <= 4; i++) {{ const yy = pad.top + cH * i / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke(); ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right'; ctx.fillText('$' + Math.round(maxVal * (4 - i) / 4).toLocaleString(), pad.left - 6, yy + 3); }}
  ctx.beginPath(); ctx.moveTo(xp(0), yp(series[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(series[i])); ctx.lineTo(xp(n-1), yp(0)); ctx.lineTo(xp(0), yp(0)); ctx.closePath();
  const grad = ctx.createLinearGradient(0, pad.top, 0, H - pad.bottom); grad.addColorStop(0, color + '30'); grad.addColorStop(1, color + '05'); ctx.fillStyle = grad; ctx.fill();
  ctx.beginPath(); ctx.moveTo(xp(0), yp(series[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(series[i])); ctx.strokeStyle = color; ctx.lineWidth = 2.5; ctx.stroke();
  for (let i = 0; i < n; i++) {{ const sel = (i === currentDayIdx), r = sel ? 6 : 4; ctx.beginPath(); ctx.arc(xp(i), yp(series[i]), r, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); ctx.strokeStyle = sel ? '#fff' : '#1a1d27'; ctx.lineWidth = sel ? 2.5 : 2; ctx.stroke(); ctx.fillStyle = sel ? '#fff' : '#e2e8f0'; ctx.font = (sel ? 'bold 12px' : 'bold 11px') + ' -apple-system,sans-serif'; ctx.textAlign = 'center'; ctx.fillText('$' + series[i].toLocaleString(), xp(i), yp(series[i]) - 18); if (i > 0 && series[i-1] > 0) {{ const chg = (series[i] - series[i-1]) / series[i-1] * 100; ctx.fillStyle = chg >= 0 ? '#22c55e' : '#ef4444'; ctx.font = '10px -apple-system,sans-serif'; ctx.fillText((chg >= 0 ? '+' : '') + chg.toFixed(0) + '%', xp(i), yp(series[i]) - 30); }} ctx.fillStyle = sel ? '#fff' : '#8892a4'; ctx.font = (sel ? 'bold ' : '') + '11px -apple-system,sans-serif'; ctx.fillText(allDays[i].day_label, xp(i), H - pad.bottom + 16); }}
  const cum = series.reduce((a, b) => a + b, 0); ctx.fillStyle = color; ctx.font = 'bold 13px -apple-system,sans-serif'; ctx.textAlign = 'left'; ctx.fillText(mod, pad.left, 18); ctx.fillStyle = '#8892a4'; ctx.font = '12px -apple-system,sans-serif'; ctx.fillText('累计 $' + cum.toLocaleString(), pad.left + ctx.measureText(mod + '  ').width + 8, 18);
}}

// ===== 分时图（开场后第 N 小时对齐：H0 = 开场那一刻起的第一个 60 分钟；万圣 vs 周年各按各自开场时刻） =====
const HR_CUR = '#6c63ff', HR_BENCH = '#f59e0b';
function hrArr(side, key) {{
  const c = hourly[side], slot = c && (c[currentR] || c['全部']);
  return (slot && slot[key]) ? slot[key] : [];
}}
function hrSlice(side, key, a, b) {{
  const src = hrArr(side, key), lim = Math.min(b, src.length), out = []; let s = 0;
  for (let h = a; h < lim; h++) {{ const v = src[h] || 0; if (hrMode === 'cum') {{ s += v; out.push(s); }} else out.push(v); }}
  return out;
}}
function hrNWin() {{ return Math.max(1, Math.ceil((hourly.nCur || 0) / 24)); }}

function buildHrChips() {{
  const el = $('hrDayChips'); el.innerHTML = '';
  for (let k = 0; k < hrNWin(); k++) {{
    const on = hrWin === k, btn = document.createElement('div');
    btn.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ btn.style.background = 'var(--accent)'; btn.style.borderColor = 'transparent'; }}
    btn.textContent = '开场D' + k + ' · H' + (24 * k) + '–H' + (24 * k + 23);
    btn.onclick = () => {{ hrWin = k; buildHrChips(); drawHourly(); }};
    el.appendChild(btn);
  }}
}}

function buildHrModeToggle() {{
  const el = $('hrModeToggle'); el.innerHTML = '';
  [['hourly', '每时'], ['cum', '累计']].forEach(([k, label]) => {{
    const on = hrMode === k, btn = document.createElement('div');
    btn.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ btn.style.background = 'var(--accent)'; btn.style.borderColor = 'transparent'; }}
    btn.textContent = label;
    btn.onclick = () => {{ hrMode = k; buildHrModeToggle(); drawHourly(); drawHourlyAll(); }};
    el.appendChild(btn);
  }});
}}

function buildHrBaselineToggle() {{
  const el = $('hrBaselineToggle'); el.innerHTML = '';
  const mk = (on, color, text, title, fn) => {{
    const b = document.createElement('div'); b.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ b.style.background = color; b.style.borderColor = 'transparent'; }}
    b.textContent = (on ? '✓ ' : '') + text; b.title = title; b.onclick = fn; el.appendChild(b);
  }};
  mk(hrShowBench, HR_BENCH, '叠加' + hourly.benchName, hourly.benchName + '自其开场 ' + hourly.benchLaunch + ' 北京起按同小时数对齐（96 服，绝对值不可比，看形态）',
     () => {{ hrShowBench = !hrShowBench; buildHrBaselineToggle(); drawHourly(); drawHourlyAll(); }});
  if (baselineHourly && baselineHourly.length)
    mk(hrShowBaseline, '#64748b', '上线前基线', '叠加上线前 ' + baselineHourly.length + ' 天「同一时刻起 24h」的每小时总流水（同服段，不分R）',
       () => {{ hrShowBaseline = !hrShowBaseline; buildHrBaselineToggle(); drawHourly(); }});
}}

function blSeries(idx) {{
  const arr = (baselineHourly[idx] && baselineHourly[idx].total) ? baselineHourly[idx].total.slice() : [];
  if (hrMode === 'cum') {{ let s = 0; for (let i = 0; i < arr.length; i++) {{ s += arr[i]; arr[i] = s; }} }}
  return arr;
}}

function hrSwatch(color, style) {{
  return '<span style="display:inline-block;width:18px;height:0;border-top:' + (style === 'dashed' ? '2px dashed ' : style === 'dotted' ? '2px dotted ' : '2.5px solid ') + color + ';vertical-align:middle;margin-right:5px"></span>';
}}

// 公共画布：x 轴域 [a, b] 小时（点画在小时格中点 h+0.5），返回绘图工具
function hrCanvas(id, a, b, series) {{
  const canvas = $(id), W0 = canvas.offsetWidth, H = 280;
  canvas.width = W0 * dpr; canvas.height = H * dpr;
  const ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr);
  const pad = {{ top: 22, right: 64, bottom: 30, left: 56 }};
  const cW = W0 - pad.left - pad.right, cH = H - pad.top - pad.bottom;
  let maxVal = 1; series.forEach(s => s.forEach(v => {{ if (v > maxVal) maxVal = v; }})); maxVal *= 1.15;
  const xp = h => pad.left + (h - a) / Math.max(b - a, 1) * cW;
  const yp = v => pad.top + cH - (v / maxVal * cH);
  ctx.strokeStyle = '#2e3248'; ctx.lineWidth = 0.5;
  for (let g = 0; g <= 4; g++) {{ const yy = pad.top + cH * g / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke(); ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right'; ctx.fillText('$' + Math.round(maxVal * (4 - g) / 4).toLocaleString(), pad.left - 6, yy + 3); }}
  function line(arr, startH, color, style, label) {{
    if (!arr.length) return;
    ctx.beginPath();
    for (let i = 0; i < arr.length; i++) {{ const x = xp(startH + i + 0.5), y = yp(arr[i]); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }}
    ctx.strokeStyle = color; ctx.lineWidth = style === 'dotted' ? 1.5 : (style === 'dashed' ? 2 : 2.5);
    ctx.setLineDash(style === 'dotted' ? [2, 3] : (style === 'dashed' ? [5, 4] : [])); ctx.stroke(); ctx.setLineDash([]);
    if (arr.length === 1) {{ ctx.beginPath(); ctx.arc(xp(startH + 0.5), yp(arr[0]), 3, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); }}
    if (label) {{ const last = arr.length - 1; ctx.fillStyle = color; ctx.font = 'bold 10px -apple-system,sans-serif'; ctx.textAlign = 'left'; ctx.fillText('$' + arr[last].toLocaleString(), Math.min(xp(startH + last + 0.5) + 5, W0 - pad.right + 4), yp(arr[last]) - 3); }}
  }}
  function events(lo, hi) {{
    (hourly.events || []).forEach(ev => {{
      if (ev.h < lo || ev.h > hi) return;
      const x = xp(ev.h);
      ctx.strokeStyle = ev.past ? '#ef4444' : '#64748b'; ctx.lineWidth = 1; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(x, pad.top); ctx.lineTo(x, H - pad.bottom); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = ev.past ? '#fca5a5' : '#94a3b8'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = x > W0 * 0.7 ? 'right' : 'left';
      ctx.fillText('▼ ' + ev.label + '（' + ev.ts + (ev.past ? '' : '·预定') + '）', x + (x > W0 * 0.7 ? -3 : 3), pad.top - 6);
    }});
  }}
  function future(lo, hi) {{   // 截止时刻之后（尚未到达）灰显
    const e = hourly.elapsedH || 0; if (e >= hi) return;
    const x0 = xp(Math.max(lo, e)), x1 = xp(hi);
    ctx.fillStyle = 'rgba(136,146,164,0.07)'; ctx.fillRect(x0, pad.top, x1 - x0, cH);
    ctx.fillStyle = '#64748b'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'center';
    if (x1 - x0 > 90) ctx.fillText('尚未到达（数据截止 ' + hourly.cutoff + ' 北京）', (x0 + x1) / 2, pad.top + cH / 2);
  }}
  return {{ ctx, pad, W0, H, cW, cH, xp, yp, line, events, future }};
}}

function drawHourly() {{
  const a = hrWin * 24, b = a + 24, nCur = hourly.nCur || 0;
  const cT = hrSlice('cur', 'total', a, Math.min(b, nCur)), cF = hrSlice('cur', 'festival', a, Math.min(b, nCur));
  const bT = hrShowBench ? hrSlice('bench', 'total', a, b) : [], bF = hrShowBench ? hrSlice('bench', 'festival', a, b) : [];
  const cn = hourly.curName, bn = hourly.benchName;
  $('hrLegend').innerHTML = '<span>' + hrSwatch(HR_CUR) + cn + ' 总流水</span><span>' + hrSwatch(HR_CUR, 'dashed') + cn + ' 节日</span>'
    + (hrShowBench ? '<span>' + hrSwatch(HR_BENCH) + bn + ' 总流水</span><span>' + hrSwatch(HR_BENCH, 'dashed') + bn + ' 节日</span>' : '')
    + (hrShowBaseline ? baselineHourly.map((x, k) => '<span>' + hrSwatch(baselinePalette[k % baselinePalette.length], 'dotted') + x.label + ' 总流水(' + x.date + '起)</span>').join('') : '')
    + '<span style="margin-left:auto">' + (currentR === '全部' ? '' : 'R级：' + currentR + ' · ') + (hrMode === 'cum' ? '窗口内累计（按小时）' : '每小时流水') + '</span>';
  const bls = hrShowBaseline ? baselineHourly.map((x, k) => blSeries(k)) : [];
  const C = hrCanvas('hourlyChart', a, b, [cT, cF, bT, bF, ...bls]);
  const ctx = C.ctx;
  ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'center';
  for (let h = a; h <= b; h += 3) ctx.fillText('H' + h, C.xp(h), C.H - C.pad.bottom + 16);
  if (!nCur) {{
    ctx.fillStyle = '#8892a4'; ctx.font = '13px -apple-system,sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('未开场（' + cn + '开场 ' + hourly.launch + ' 北京）', C.pad.left + C.cW / 2, C.pad.top + C.cH / 2);
    return;
  }}
  C.future(a, b);
  bls.forEach((s, k) => C.line(s, a, baselinePalette[k % baselinePalette.length], 'dotted', false));
  if (hrShowBench) {{ C.line(bF, a, HR_BENCH, 'dashed', true); C.line(bT, a, HR_BENCH, 'solid', true); }}
  C.line(cF, a, HR_CUR, 'dashed', true); C.line(cT, a, HR_CUR, 'solid', true);
  // 末格进行中：空心圈标注
  if (nCur > a && nCur <= b && hourly.lastMin < 60 && cT.length) {{
    const i = cT.length - 1, x = C.xp(a + i + 0.5), y = C.yp(cT[i]);
    ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.fillStyle = '#e2e8f0'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('H' + (a + i) + ' 进行中(' + hourly.lastMin + '分)', x, Math.min(y + 18, C.H - C.pad.bottom - 4));
  }}
  C.events(a, b);
}}

function drawHourlyAll() {{
  const nCur = hourly.nCur || 0, N = Math.max(nCur, 1);
  const cT = hrSlice('cur', 'total', 0, nCur), cF = hrSlice('cur', 'festival', 0, nCur);
  const bT = hrShowBench ? hrSlice('bench', 'total', 0, nCur) : [], bF = hrShowBench ? hrSlice('bench', 'festival', 0, nCur) : [];
  const C = hrCanvas('hourlyAllChart', 0, N, [cT, cF, bT, bF]);
  const ctx = C.ctx;
  // 开场日分隔线（每 24h）+ 标签
  for (let k = 0; k * 24 < N; k++) {{
    const s = k * 24, e = Math.min(N, s + 24);
    if (k > 0) {{ const x = C.xp(s); ctx.strokeStyle = '#3a3f5a'; ctx.lineWidth = 1; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.moveTo(x, C.pad.top); ctx.lineTo(x, C.H - C.pad.bottom); ctx.stroke(); ctx.setLineDash([]); }}
    ctx.fillStyle = '#8892a4'; ctx.font = 'bold 11px -apple-system,sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('开场D' + k, C.xp((s + e) / 2), C.H - C.pad.bottom + 16);
  }}
  if (N <= 24) {{ ctx.font = '10px -apple-system,sans-serif'; ctx.fillStyle = '#64748b'; for (let h = 0; h <= N; h += (N > 12 ? 3 : 1)) {{ ctx.textAlign = 'center'; ctx.fillText('H' + h, C.xp(h), C.H - C.pad.bottom + 27); }} }}
  if (!nCur) return;
  if (hrShowBench) {{ C.line(bF, 0, HR_BENCH, 'dashed', true); C.line(bT, 0, HR_BENCH, 'solid', true); }}
  C.line(cF, 0, HR_CUR, 'dashed', true); C.line(cT, 0, HR_CUR, 'solid', true);
  C.events(0, N);
  ctx.font = '11px -apple-system,sans-serif'; ctx.textAlign = 'left';
  ctx.fillStyle = HR_CUR; ctx.fillText('— ' + hourly.curName + '总  -- ' + hourly.curName + '节日', C.pad.left + 4, C.pad.top + 10);
  if (hrShowBench) {{ ctx.fillStyle = HR_BENCH; ctx.fillText('— ' + hourly.benchName + '总  -- ' + hourly.benchName + '节日', C.pad.left + 170, C.pad.top + 10); }}
}}

function buildRFilter() {{
  const el = $('hrRFilter'); el.innerHTML = '';
  ['全部', '超R', '大R', '中R', '小R', '非R'].forEach(rl => {{
    const on = currentR === rl, btn = document.createElement('div');
    btn.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ btn.style.background = rLevelColors[rl] || 'var(--accent)'; btn.style.borderColor = 'transparent'; }}
    btn.textContent = rl;
    btn.onclick = () => {{ currentR = rl; buildRFilter(); drawHourly(); drawHourlyAll(); }};
    el.appendChild(btn);
  }});
}}

function renderRLevels() {{
  const data = rlevels.slice();
  const sumFest = data.reduce((s, r) => s + r.festival, 0);
  const maxFest = Math.max(...data.map(r => r.festival), 1);
  $('rlevelBars').innerHTML = data.map(r => {{
    const w = r.festival / maxFest * 100, pct = sumFest ? r.festival / sumFest * 100 : 0;
    const arpu = r.payers ? r.festival / r.payers : 0, c = rLevelColors[r.rlevel] || '#8892a4';
    return '<div class="mod-row"><div class="mod-name">' + r.rlevel + '</div>'
      + '<div class="mod-bar-wrap"><div class="mod-bar" style="width:' + w.toFixed(1) + '%;background:' + c + '"></div></div>'
      + '<div class="mod-val">' + fmtMoney(r.festival) + '</div>'
      + '<div class="mod-pct">' + pct.toFixed(0) + '%</div>'
      + '<div class="mod-chg muted" style="width:56px">' + r.payers + '人</div>'
      + '<div class="mod-chg" style="width:64px">$' + arpu.toFixed(2) + '</div></div>';
  }}).join('');
  const paying = data.filter(r => r.rlevel !== '非R');
  const payFest = paying.reduce((s, r) => s + r.festival, 0);
  const top = data.slice().sort((a, b) => b.festival - a.festival)[0];
  let note = '全程累计节日收入 ' + fmtMoney(sumFest) + '：付费 R 级（超/大/中/小 R）贡献 ' + fmtMoney(payFest)
    + '（' + (sumFest ? (payFest / sumFest * 100).toFixed(0) : 0) + '%）';
  if (top && top.festival > 0) note += '，其中 ' + top.rlevel + ' 单层 ' + fmtMoney(top.festival) + '（' + (top.festival / sumFest * 100).toFixed(0) + '%）领跑';
  note += '。层节日ARPU = 该层节日流水 / 该层总付费人数。';
  $('rlevelNote').textContent = note;
}}

// ===== 付费玩家 R级分布（人数结构，本期 vs 上期同期）=====
// 数据全部复用 compare.cumulative.summer_r / valentine_r（query_by_r 的窗口对齐结果），不额外查库。
let rdistMode = 'all';   // 'all'=全部付费玩家 / 'fest'=节日付费玩家
const SERVER_LABEL_CUR = '87服 D35+', SERVER_LABEL_VAL = '59服 D35+';
const RD_ORDER = ['超R', '大R', '中R', '小R'];   // 非R 在付费口径下恒为 0，隐藏

function rdCnt(o) {{ return rdistMode === 'fest' ? (o ? o.fest_payers : 0) : (o ? o.payers : 0); }}

function buildRDistMode() {{
  const el = $('rdistMode'); el.innerHTML = '';
  [['all', '全部付费玩家'], ['fest', '节日付费玩家']].forEach(([k, label]) => {{
    const on = rdistMode === k, btn = document.createElement('div');
    btn.className = 'mod-tab' + (on ? ' active' : '');
    btn.textContent = label;
    btn.onclick = () => {{ rdistMode = k; buildRDistMode(); renderRDist(); }};
    el.appendChild(btn);
  }});
}}

function renderRDist() {{
  if (!compare || !compare.cumulative || !compare.cumulative.summer_r || !compare.cumulative.valentine_r) return;
  const cu = compare.cumulative, S = cu.summer_r, V = cu.valentine_r;
  $('rdistSection').style.display = '';
  $('rdistName').textContent = compare.val_name;
  const sumOf = src => RD_ORDER.reduce((s, rb) => s + rdCnt(src[rb]), 0);
  const sTot = sumOf(S), vTot = sumOf(V);
  // --- 两条 100% 堆叠条：上期(周年) / 本期(万圣) ---
  function bar(title, src, tot, sub) {{
    const segs = RD_ORDER.map(rb => {{
      const n = rdCnt(src[rb]), p = tot ? n / tot * 100 : 0;
      if (!n) return '';
      const label = p >= 9 ? (rb + ' ' + p.toFixed(1) + '%') : (p >= 4.5 ? p.toFixed(1) + '%' : '');
      return '<div title="' + rb + ' ' + n + '人 (' + p.toFixed(1) + '%)" style="width:' + p + '%;background:'
        + (rLevelColors[rb] || '#8892a4') + ';display:flex;align-items:center;justify-content:center;'
        + 'font-size:10px;font-weight:700;color:#10131a;white-space:nowrap;overflow:hidden">' + label + '</div>';
    }}).join('');
    return '<div style="margin-bottom:14px">'
      + '<div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:5px">'
      + '<span style="color:var(--text)">' + title + '</span>'
      + '<span class="muted">' + tot.toLocaleString() + ' 人 · ' + sub + '</span></div>'
      + '<div style="display:flex;height:26px;border-radius:4px;overflow:hidden;background:#1a1e27">' + segs + '</div></div>';
  }}
  $('rdistBars').innerHTML =
    bar('上期 ' + compare.val_name + '（' + cu.val_date + '）', V, vTot, SERVER_LABEL_VAL)
    + bar('本期 ' + compare.summer_name + '（' + cu.summer_date + '）', S, sTot, SERVER_LABEL_CUR);
  // --- 明细表 ---
  const pct = (n, t) => (t ? n / t * 100 : 0);
  // 上→本 单元格（本节全部指标都是越高越好：↑绿 ↓红），与 renderRGain 的 cell() 同款
  function cell2(vOld, vNew, fmt) {{
    const cls = vNew > vOld ? 'up' : (vNew < vOld ? 'down' : 'muted');
    return '<td class="num"><span class="muted">' + fmt(vOld) + '</span> → <span class="' + cls + '">' + fmt(vNew) + '</span></td>';
  }}
  const n0 = v => Math.round(v).toLocaleString(), p1 = v => v.toFixed(1) + '%', m2 = v => '$' + v.toFixed(2);
  const sFestRev = RD_ORDER.reduce((s, rb) => s + (S[rb] ? S[rb].festival : 0), 0);
  const vFestRev = RD_ORDER.reduce((s, rb) => s + (V[rb] ? V[rb].festival : 0), 0);
  $('rdistBody').innerHTML = RD_ORDER.map(rb => {{
    const s = S[rb] || {{payers: 0, fest_payers: 0, festival: 0}}, v = V[rb] || {{payers: 0, fest_payers: 0, festival: 0}};
    return '<tr><td style="color:' + (rLevelColors[rb] || '#8892a4') + ';font-weight:600">' + rb + '</td>'
      + cell2(rdCnt(v), rdCnt(s), n0)
      + cell2(pct(rdCnt(v), vTot), pct(rdCnt(s), sTot), p1)
      + cell2(pct(v.fest_payers, v.payers), pct(s.fest_payers, s.payers), p1)
      + cell2(v.payers ? v.festival / v.payers : 0, s.payers ? s.festival / s.payers : 0, m2)
      + cell2(pct(v.festival, vFestRev), pct(s.festival, sFestRev), p1)
      + '</tr>';
  }}).join('');
  // --- 结论 ---
  const modeName = rdistMode === 'fest' ? '节日付费玩家' : '全部付费玩家';
  const shiftUp = RD_ORDER.slice(0, 2).reduce((a, rb) => a + pct(rdCnt(S[rb]), sTot) - pct(rdCnt(V[rb]), vTot), 0);
  const topRev = RD_ORDER.slice().sort((a, b) => (S[b] ? S[b].festival : 0) - (S[a] ? S[a].festival : 0))[0];
  let note = modeName + '：本期 ' + sTot.toLocaleString() + ' 人 vs 上期' + compare.val_name + ' ' + vTot.toLocaleString()
    + ' 人（服数不同，看结构不看绝对值）。头部（超R+大R）人数占比 '
    + p1(RD_ORDER.slice(0, 2).reduce((a, rb) => a + pct(rdCnt(V[rb]), vTot), 0)) + ' → '
    + p1(RD_ORDER.slice(0, 2).reduce((a, rb) => a + pct(rdCnt(S[rb]), sTot), 0))
    + '（' + (shiftUp >= 0 ? '+' : '') + shiftUp.toFixed(1) + 'pp）';
  note += '；节日收入最靠 ' + topRev + '（占本期节日流水 ' + p1(pct(S[topRev] ? S[topRev].festival : 0, sFestRev)) + '）。';
  note += ' 结构没变而收入变了 → 问题在投放/形式；结构变了（头部占比缩水）→ 问题在人来没来。';
  $('rdistNote').textContent = note;
}}

function renderRGain() {{
  if (!compare || !compare.cumulative || !compare.cumulative.summer_r || !compare.cumulative.valentine_r) return;
  const cu = compare.cumulative, sr = cu.summer_r, vr = cu.valentine_r, order = ['超R', '大R', '中R', '小R'];  // 非R无付费玩家,剔除
  $('rgainSection').style.display = '';
  $('rgainName').textContent = compare.val_name;
  const payRate = o => (o.payers ? o.fest_payers / o.payers * 100 : 0);  // 付费玩家付费率% = 节日付费/总付费
  const arpu = o => (o.payers ? o.festival / o.payers : 0);             // 付费ARPU = 节日流水/总付费人数
  const arppu = o => (o.fest_payers ? o.festival / o.fest_payers : 0);  // ARPPU = 节日流水/节日付费人数
  // 上→本 单元格：值变化 + 涨跌色
  function cell(vOld, vNew, fmt) {{
    const up = vNew > vOld, dn = vNew < vOld, cls = (up ? 'up' : dn ? 'down' : 'muted');
    return '<td class="num"><span class="muted">' + fmt(vOld) + '</span> → <span class="' + cls + '">' + fmt(vNew) + '</span></td>';
  }}
  const money = v => fmtMoney(v), pct = v => v.toFixed(1) + '%', usd = v => '$' + v.toFixed(2), usd0 = v => '$' + v.toFixed(0), int0 = v => Math.round(v).toLocaleString();
  const rows = order.map(rb => {{
    const S = sr[rb] || {{}}, V = vr[rb] || {{}};
    return '<tr><td style="color:' + (rLevelColors[rb] || '#8892a4') + ';font-weight:600">' + rb + '</td>'
      + cell(V.payers || 0, S.payers || 0, int0)
      + cell(payRate(V), payRate(S), pct)
      + cell(arpu(V), arpu(S), usd)
      + cell(arppu(V), arppu(S), usd0)
      + cell(V.festival || 0, S.festival || 0, money) + '</tr>';
  }}).join('');
  // 合计行（付费四档；档位互斥，人数/流水可直接相加）
  const agg = src => order.reduce((a, rb) => {{ const o = src[rb] || {{}}; a.payers += o.payers || 0; a.fest_payers += o.fest_payers || 0; a.festival += o.festival || 0; return a; }}, {{payers: 0, fest_payers: 0, festival: 0}});
  const oS = agg(sr), oV = agg(vr);
  const totalRow = '<tr style="font-weight:700"><td>合计</td>'
    + cell(oV.payers, oS.payers, int0) + cell(payRate(oV), payRate(oS), pct)
    + cell(arpu(oV), arpu(oS), usd) + cell(arppu(oV), arppu(oS), usd0) + cell(oV.festival, oS.festival, money) + '</tr>';
  $('rgainBody').innerHTML = rows + totalRow;
  // 结论：聚焦付费玩家付费率（已排除免费玩家）
  const rImp = order.filter(rb => payRate(sr[rb] || {{}}) > payRate(vr[rb] || {{}}));
  const dPP = payRate(oS) - payRate(oV);
  let note = '累计同期（' + cu.win + '）整体付费玩家付费率 <b>' + payRate(oV).toFixed(1) + '% → '
    + '<span class="' + (dPP >= 0 ? 'up' : 'down') + '">' + payRate(oS).toFixed(1) + '%</span></b>（' + (dPP >= 0 ? '+' : '') + dPP.toFixed(1) + 'pp，已排除免费玩家），'
    + '付费ARPU <b>$' + arpu(oV).toFixed(2) + ' → <span class="' + (arpu(oS) >= arpu(oV) ? 'up' : 'down') + '">$' + arpu(oS).toFixed(2) + '</span></b>。';
  note += '提升集中在中低档：' + (rImp.length ? rImp.map(rb => rb + '（' + payRate(vr[rb]).toFixed(0) + '%→' + payRate(sr[rb]).toFixed(0) + '%）').join('、') : '无') + '。高档本就接近饱和。';
  $('rgainNote').className = 'conclusion ' + (dPP >= 0 ? 'up' : 'down');
  $('rgainNote').innerHTML = note;
}}

function buildModrFilter() {{
  const el = $('modrFilter'); el.innerHTML = '';
  ['全部', '超R', '大R', '中R', '小R'].forEach(rl => {{
    const on = currentModR === rl, btn = document.createElement('div');
    btn.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ btn.style.background = rLevelColors[rl] || 'var(--accent)'; btn.style.borderColor = 'transparent'; }}
    btn.textContent = rl;
    btn.onclick = () => {{ currentModR = rl; buildModrFilter(); renderModR(); }};
    el.appendChild(btn);
  }});
}}

function renderModR() {{
  if (!moduleR) return;
  $('modrSection').style.display = '';
  $('modrName').textContent = moduleR.val_name;
  const tiers = ['超R', '大R', '中R', '小R', '非R'];
  // 取某侧在当前R级筛选下：denom(总付费人数) + 各模块 buyers/rev
  function side(srcKey) {{
    const src = moduleR[srcKey], byR = src.byR, pay = src.payers;
    const sel = (currentModR === '全部') ? tiers : [currentModR];
    let denom = 0; const mod = {{}};
    sel.forEach(rb => {{
      denom += pay[rb] || 0;
      const mb = byR[rb] || {{}};
      for (const mm in mb) {{ mod[mm] = mod[mm] || {{buyers: 0, rev: 0}}; mod[mm].buyers += mb[mm].buyers; mod[mm].rev += mb[mm].rev; }}
    }});
    return {{denom, mod}};
  }}
  const S = side('summer'), V = side('valentine');
  const payRate = (m, d) => (d && m ? m.buyers / d * 100 : 0);
  const arpu = (m, d) => (d && m ? m.rev / d : 0);
  const arppu = m => (m && m.buyers ? m.rev / m.buyers : 0);
  function cell(vOld, vNew, fmt) {{
    const cls = vNew > vOld ? 'up' : vNew < vOld ? 'down' : 'muted';
    return '<td class="num"><span class="muted">' + fmt(vOld) + '</span> → <span class="' + cls + '">' + fmt(vNew) + '</span></td>';
  }}
  const pct = v => v.toFixed(1) + '%', usd = v => '$' + v.toFixed(2), usd0 = v => '$' + v.toFixed(0), money = v => fmtMoney(v);
  const rows = moduleR.modules.map(mm => {{
    const sm = S.mod[mm], vm = V.mod[mm];
    if (!sm && !vm) return '';
    const c = modColors[mm] || '#8892a4';
    return '<tr><td style="color:' + c + ';font-weight:600">' + mm + '</td>'
      + cell(payRate(vm, V.denom), payRate(sm, S.denom), pct)
      + cell(arpu(vm, V.denom), arpu(sm, S.denom), usd)
      + cell(arppu(vm), arppu(sm), usd0)
      + cell(vm ? vm.rev : 0, sm ? sm.rev : 0, money) + '</tr>';
  }}).join('');
  $('modrBody').innerHTML = rows || '<tr><td colspan="5" class="muted">无数据</td></tr>';
  $('modrNote').className = 'conclusion';
  $('modrNote').innerHTML = 'R级筛选【<b style="color:' + (rLevelColors[currentModR] || '#fff') + '">' + currentModR + '</b>】下，各节日模块在该人群的付费率/ARPU/ARPPU（上期' + moduleR.val_name + ' → 本期' + moduleR.summer_name + '）。分母总付费人数：上期 ' + V.denom + ' 人 → 本期 ' + S.denom + ' 人。';
}}

function renderModTotals() {{
  const tot = {{}};
  allDays.forEach(d => {{ for (const [m, v] of Object.entries(d.modules)) tot[m] = (tot[m] || 0) + v; }});
  const names = Object.keys(tot).sort((a, b) => tot[b] - tot[a]);
  const maxR = Math.max(...Object.values(tot), 1), sum = Object.values(tot).reduce((s, v) => s + v, 0);
  const nDays = allDays.length;
  if (!names.length) {{ $('modTotalBars').innerHTML = '<div class="muted" style="padding:8px 0">无数据</div>'; return; }}
  $('modTotalBars').innerHTML = names.map(m => {{
    const rev = tot[m], w = rev / maxR * 100, pct = sum ? rev / sum * 100 : 0, avg = rev / nDays, c = modColors[m] || '#8892a4';
    return '<div class="mod-row"><div class="mod-name">' + m + '</div><div class="mod-bar-wrap"><div class="mod-bar" style="width:' + w.toFixed(1) + '%;background:' + c + '"></div></div><div class="mod-val">' + fmtMoney(rev) + '</div><div class="mod-pct">' + pct.toFixed(0) + '%</div><div class="mod-chg muted">' + fmtMoney(avg) + '/d</div></div>';
  }}).join('');
  const top = names[0], top2 = names[1];
  let note = '全程（' + allDays[0].day_label + '~' + allDays[nDays - 1].day_label + '）累计节日收入 ' + fmtMoney(sum) + '，' + top + ' 以 ' + fmtMoney(tot[top]) + '（' + (tot[top] / sum * 100).toFixed(0) + '%）领跑';
  if (top2) note += '，其次 ' + top2 + ' ' + fmtMoney(tot[top2]) + '（' + (tot[top2] / sum * 100).toFixed(0) + '%）';
  note += '。';
  $('modTotalNote').textContent = note;
}}

function renderAlerts() {{
  const d = allDays[currentDayIdx], prev = currentDayIdx > 0 ? allDays[currentDayIdx - 1] : null;
  const nfArpu = d.non_festival / Math.max(d.payers, 1), nfDelta = nfArpu - baseline.arpu_nonfest;
  const modTotal = Object.values(d.modules).reduce((s, v) => s + v, 0);
  const alerts = [];
  if (prev) {{ for (const [m, rev] of Object.entries(d.modules)) {{ const p = prev.modules[m] || 0; if (p > 100 && rev < p * 0.5) alerts.push(['warn', m + '从' + prev.day_label + '的' + fmtMoney(p) + '降至' + d.day_label + '的' + fmtMoney(rev) + '，降幅' + Math.abs(pctChg(rev, p)).toFixed(0) + '%']); if (p < 50 && rev > 500) alerts.push(['info', m + '今日新开即贡献' + fmtMoney(rev) + '，占节日收入' + (rev / modTotal * 100).toFixed(0) + '%']); }} }}
  if (nfDelta < -2) alerts.push(['warn', '非节日ARPU下降' + fmtDelta(nfDelta) + '/人，存在挤占风险']);
  else if (nfDelta > 2) alerts.push(['info', '非节日ARPU上升' + fmtDelta(nfDelta) + '/人，节日带动日常消费']);
  else alerts.push(['info', '非节日消费持平，节日为纯增量模型']);
  $('alertsBox').innerHTML = alerts.map(([t, msg]) => '<div class="alert ' + (t === 'warn' ? 'alert-warn' : 'alert-info') + '"><span class="alert-icon">' + (t === 'warn' ? '&#9888;&#65039;' : '&#128204;') + '</span>' + msg + '</div>').join('');
}}

function modBarsHTML(mods) {{
  const names = Object.keys(mods).sort((a, b) => mods[b] - mods[a]);
  const maxR = Math.max(...Object.values(mods), 1), tot = Object.values(mods).reduce((s, v) => s + v, 0);
  if (!names.length) return '<div class="muted" style="padding:8px 0">无数据</div>';
  return names.map(m => {{
    const rev = mods[m], w = rev / maxR * 100, pct = tot ? rev / tot * 100 : 0, c = modColors[m] || '#8892a4';
    return '<div class="mod-row"><div class="mod-name">' + m + '</div><div class="mod-bar-wrap"><div class="mod-bar" style="width:' + w.toFixed(1) + '%;background:' + c + '"></div></div><div class="mod-val">' + fmtMoney(rev) + '</div><div class="mod-pct">' + pct.toFixed(0) + '%</div></div>';
  }}).join('');
}}

function renderCompare() {{
  if (!compare || !compare.days || !compare.days.length) return;
  $('compareSection').style.display = '';
  $('cmpName').textContent = compare.val_name + '（开场 ' + compare.val_d0 + ' ↔ 本期开场 ' + compare.cur_d0 + '，北京）';
  $('cmpColA').textContent = '上期 ' + compare.val_name;
  $('cmpColB').textContent = '本期 ' + compare.summer_name;
  $('cmpRColV').textContent = compare.val_name + ' 节日';
  $('cmpRColS').textContent = compare.summer_name + ' 节日';
  $('cmpRArpuV').textContent = compare.val_name + ' 层ARPU';
  $('cmpRArpuS').textContent = compare.summer_name + ' 层ARPU';
  const tabs = compare.days.slice();
  if (compare.cumulative) tabs.push(compare.cumulative);  // 末尾追加「累计」tab
  if (cmpDayIdx > tabs.length - 1) cmpDayIdx = tabs.length - 1;
  const tabsEl = $('cmpDayTabs'); tabsEl.innerHTML = '';
  tabs.forEach((cd, i) => {{
    const div = document.createElement('div');
    div.className = 'day-tab' + (i === cmpDayIdx ? ' active' : '');
    div.innerHTML = cd.day_label + '<span class="day-date">' + cd.win + '</span>';
    div.onclick = () => {{ cmpDayIdx = i; renderCompareDay(); }};
    tabsEl.appendChild(div);
  }});
  renderCompareDay();
}}

function cmpTabs() {{ const t = compare.days.slice(); if (compare.cumulative) t.push(compare.cumulative); return t; }}

function renderCompareDay() {{
  const tabs = cmpTabs();
  const cd = tabs[cmpDayIdx], S = cd.summer, V = cd.valentine, isCum = (cd.day_label === '累计');
  [...$('cmpDayTabs').children].forEach((c, i) => {{ c.className = 'day-tab' + (i === cmpDayIdx ? ' active' : ''); }});
  $('cmpHdr').textContent = cd.day_label + '（' + cd.win + '）';
  const vArpu = V.payers ? V.festival / V.payers : 0, sArpu = S.payers ? S.festival / S.payers : 0;  // 分母=当日总付费人数
  const vRatio = V.total ? V.festival / V.total * 100 : 0, sRatio = S.total ? S.festival / S.total * 100 : 0;
  const vPayRate = V.payers ? V.fest_payers / V.payers * 100 : 0, sPayRate = S.payers ? S.fest_payers / S.payers * 100 : 0;  // 付费玩家付费率 = 节日付费/总付费
  const vArppu = V.fest_payers ? V.festival / V.fest_payers : 0, sArppu = S.fest_payers ? S.festival / S.fest_payers : 0;  // ARPPU = 节日流水/节日付费人数
  function dCell(pct) {{ if (pct == null) return '<td class="num muted">—</td>'; const cls = pct > 0 ? 'up' : pct < 0 ? 'down' : 'muted'; return '<td class="num ' + cls + '">' + (pct > 0 ? '+' : '') + pct.toFixed(1) + '%</td>'; }}
  const ppCls = (sRatio - vRatio) > 0 ? 'up' : (sRatio - vRatio) < 0 ? 'down' : 'muted';
  const prCls = (sPayRate - vPayRate) > 0 ? 'up' : (sPayRate - vPayRate) < 0 ? 'down' : 'muted';
  const rows = [
    ['总流水', fmtMoney(V.total), fmtMoney(S.total), dCell(pctChg(S.total, V.total))],
    ['总付费人数', V.payers, S.payers, dCell(pctChg(S.payers, V.payers))],
    ['节日流水', fmtMoney(V.festival), fmtMoney(S.festival), dCell(pctChg(S.festival, V.festival))],
    ['节日占比', vRatio.toFixed(1) + '%', sRatio.toFixed(1) + '%', '<td class="num ' + ppCls + '">' + ((sRatio - vRatio) >= 0 ? '+' : '') + (sRatio - vRatio).toFixed(1) + 'pp</td>'],
    ['节日付费人数', V.fest_payers, S.fest_payers, dCell(pctChg(S.fest_payers, V.fest_payers))],
    ['付费率(节日付费人数/总付费人数)', vPayRate.toFixed(1) + '%', sPayRate.toFixed(1) + '%', '<td class="num ' + prCls + '">' + ((sPayRate - vPayRate) >= 0 ? '+' : '') + (sPayRate - vPayRate).toFixed(1) + 'pp</td>'],
    ['节日ARPU(节日流水/总付费人数)', '$' + vArpu.toFixed(2), '$' + sArpu.toFixed(2), dCell(pctChg(sArpu, vArpu))],
    ['ARPPU(节日流水/节日付费人数)', '$' + vArppu.toFixed(2), '$' + sArppu.toFixed(2), dCell(pctChg(sArppu, vArppu))],
  ];
  $('cmpBody').innerHTML = rows.map(r => '<tr><td>' + r[0] + '</td><td class="num">' + r[1] + '</td><td class="num">' + r[2] + '</td>' + r[3] + '</tr>').join('');
  $('cmpModBLabel').textContent = '上期 ' + compare.val_name + ' ' + cd.day_label + ' 模块（' + cd.val_date + '）';
  $('cmpModB').innerHTML = modBarsHTML(V.modules);
  $('cmpModALabel').textContent = '本期 ' + compare.summer_name + ' ' + cd.day_label + ' 模块（' + cd.summer_date + '）';
  $('cmpModA').innerHTML = modBarsHTML(S.modules);
  const dPR = sPayRate - vPayRate, dArppu = (vArppu ? (sArppu - vArppu) / vArppu * 100 : 0);
  const note = cd.day_label + '（' + cd.win + '）：本期' + compare.summer_name + '节日 ' + fmtMoney(S.festival) + '（占比 ' + sRatio.toFixed(0) + '%、' + S.fest_payers + ' 人付费）vs 上期' + compare.val_name + ' ' + fmtMoney(V.festival) + '（占比 ' + vRatio.toFixed(0) + '%、' + V.fest_payers + ' 人）。'
    + (sRatio >= vRatio ? '本期节日吸金占比更高' : '本期节日吸金占比偏低') + '（' + ((sRatio - vRatio) >= 0 ? '+' : '') + (sRatio - vRatio).toFixed(1) + 'pp），'
    + (S.fest_payers >= V.fest_payers ? '节日付费人数更多' : '节日付费人数更少') + '，节日ARPU(节日流水/总付费人数) $' + sArpu.toFixed(2) + ' vs $' + vArpu.toFixed(2) + '。'
    + '付费率 ' + vPayRate.toFixed(1) + '%→' + sPayRate.toFixed(1) + '%（' + (dPR >= 0 ? '+' : '') + dPR.toFixed(1) + 'pp）、ARPPU $' + vArppu.toFixed(2) + '→$' + sArppu.toFixed(2) + '（' + (dArppu >= 0 ? '+' : '') + dArppu.toFixed(1) + '%）：'
    + (dPR > 0 && dArppu < 0 ? '增长靠扩大付费人群（铺广度），人均深度略降——属"宽口浅底"，下一步应补深度款把 ARPPU 拉起来。'
     : dPR > 0 && dArppu >= 0 ? '付费面与人均深度双升，结构最健康。'
     : dPR <= 0 && dArppu > 0 ? '靠加深人均拉动，付费面未扩——需补低门槛款拉新付费。'
     : '付费面与人均深度双降，节日吸引力走弱。');
  $('cmpNote').className = 'conclusion ' + (sRatio >= vRatio ? 'up' : 'down');
  $('cmpNote').textContent = note;

  // R级对打表
  const sr = cd.summer_r, vr = cd.valentine_r;
  if (sr && vr) {{
    $('cmpRSection').style.display = '';
    const order = ['超R', '大R', '中R', '小R', '非R'];
    let sFestSum = 0, vFestSum = 0, sPaySum = 0, vPaySum = 0;
    const body = order.map(rb => {{
      const Sx = sr[rb] || {{festival: 0, payers: 0}}, Vx = vr[rb] || {{festival: 0, payers: 0}};
      sFestSum += Sx.festival; vFestSum += Vx.festival; sPaySum += Sx.payers; vPaySum += Vx.payers;
      const sA = Sx.payers ? Sx.festival / Sx.payers : 0, vA = Vx.payers ? Vx.festival / Vx.payers : 0;
      const d = pctChg(Sx.festival, Vx.festival);
      const dcell = d == null ? '<td class="num muted">—</td>' : '<td class="num ' + (d > 0 ? 'up' : d < 0 ? 'down' : 'muted') + '">' + (d > 0 ? '+' : '') + d.toFixed(0) + '%</td>';
      return '<tr><td>' + rb + '</td><td class="num">' + fmtMoney(Vx.festival) + '</td><td class="num">' + fmtMoney(Sx.festival) + '</td>' + dcell
        + '<td class="num muted">$' + vA.toFixed(2) + '</td><td class="num">$' + sA.toFixed(2) + '</td></tr>';
    }}).join('');
    const dSum = pctChg(sFestSum, vFestSum);
    const dSumCell = dSum == null ? '<td class="num muted">—</td>' : '<td class="num ' + (dSum > 0 ? 'up' : dSum < 0 ? 'down' : 'muted') + '">' + (dSum > 0 ? '+' : '') + dSum.toFixed(0) + '%</td>';
    const sArpuAll = sPaySum ? sFestSum / sPaySum : 0, vArpuAll = vPaySum ? vFestSum / vPaySum : 0;
    const totalRow = '<tr style="font-weight:700"><td>合计</td><td class="num">' + fmtMoney(vFestSum) + '</td><td class="num">' + fmtMoney(sFestSum) + '</td>' + dSumCell
      + '<td class="num muted">$' + vArpuAll.toFixed(2) + '</td><td class="num">$' + sArpuAll.toFixed(2) + '</td></tr>';
    $('cmpRBody').innerHTML = body + totalRow;
  }} else {{
    $('cmpRSection').style.display = 'none';
  }}
}}

// ===== 模块分日对比（大/小模块 × 四指标 × 分日/累计） =====
let mcMetric = 'rev', mcMode = 'daily';
let mcFocus = null;  // 聚焦模块名：点图例聚焦该模块(本期+往期同名一起)，再点恢复全部
const MC_METRICS = [['rev','付费总额'],['payrate','付费率'],['arppu','ARPPU'],['arpu','付费玩家ARPU']];
const MC_MODES = [['daily','分日'],['cum','累计']];
let mcFestSel = new Set();
function mcRun(arr) {{ const o = []; let s = 0; for (const v of arr) {{ s += v; o.push(s); }} return o; }}
function mcCurD() {{ return {{ mods: modCompare.mods, totNew: modCompare.totNew, dailyPayers: modCompare.cur.dailyPayers }}; }}  // 本期侧按开场日（开场后第 k 个 24h）
function mcCalc(D, mod) {{
  const d = D.mods[mod]; if (!d) return [];
  const totD = D.dailyPayers, totC = mcRun(D.totNew);
  const crev = mcRun(d.rev), cpay = mcRun(d.newp), out = [];
  for (let i = 0; i < d.rev.length; i++) {{
    let v = 0;
    if (mcMode === 'daily') {{
      if (mcMetric === 'rev') v = d.rev[i];
      else if (mcMetric === 'payrate') v = totD[i] > 0 ? d.payers[i] / totD[i] * 100 : 0;
      else if (mcMetric === 'arppu') v = d.payers[i] > 0 ? d.rev[i] / d.payers[i] : 0;
      else v = totD[i] > 0 ? d.rev[i] / totD[i] : 0;
    }} else {{
      if (mcMetric === 'rev') v = crev[i];
      else if (mcMetric === 'payrate') v = totC[i] > 0 ? cpay[i] / totC[i] * 100 : 0;
      else if (mcMetric === 'arppu') v = cpay[i] > 0 ? crev[i] / cpay[i] : 0;
      else v = totC[i] > 0 ? crev[i] / totC[i] : 0;
    }}
    out.push(v);
  }}
  return out;
}}
function mcEntries(group, withAll) {{
  // 返回该图（大/小模块组）所有系列：本期实线 + 选中往期虚线。
  // 聚焦模式：mcFocus 命中本组时只留同名模块(本期+往期一起)；本组没有该模块则不受影响。
  const out = [];
  modCompare[group].forEach(m => out.push({{ label: m, mod: m, color: modColors[m] || '#8892a4', dash: null, D: mcCurD() }}));
  (modCompare.prevOrder || []).forEach(k => {{
    if (!mcFestSel.has(k)) return;
    const p = modCompare.prev[k];
    (p[group] || []).forEach(m => out.push({{ label: p.short + '·' + m, mod: m, color: modColors[m] || '#8892a4', dash: [5, 4], D: p }}));
  }});
  if (withAll) return out;
  if (mcFocus && out.some(e => e.mod === mcFocus)) return out.filter(e => e.mod === mcFocus);
  return out;
}}
function mcFmt(v) {{
  if (mcMetric === 'payrate') return v.toFixed(1) + '%';
  if (v >= 1000) return '$' + Math.round(v).toLocaleString();
  return '$' + (v >= 100 ? v.toFixed(0) : v.toFixed(2));
}}
function buildMCControls() {{
  const mt = $('mcMetricTabs'); mt.innerHTML = '';
  MC_METRICS.forEach(([k, label]) => {{
    const b = document.createElement('div'); b.className = 'mod-tab' + (mcMetric === k ? ' active' : '');
    if (mcMetric === k) {{ b.style.background = '#6c63ff'; b.style.borderColor = 'transparent'; }}
    b.textContent = label; b.onclick = () => {{ mcMetric = k; buildMCControls(); drawMCAll(); }}; mt.appendChild(b);
  }});
  const md = $('mcModeToggle'); md.innerHTML = '';
  MC_MODES.forEach(([k, label]) => {{
    const b = document.createElement('div'); b.className = 'mod-tab' + (mcMode === k ? ' active' : '');
    if (mcMode === k) {{ b.style.background = '#22c55e'; b.style.borderColor = 'transparent'; }}
    b.textContent = label; b.onclick = () => {{ mcMode = k; buildMCControls(); drawMCAll(); }}; md.appendChild(b);
  }});
}}
function buildMCFestChips() {{
  const el = $('mcFestChips'); el.innerHTML = '';
  const lab = document.createElement('span');
  lab.textContent = '同比往期(开场日对齐)：'; lab.style.cssText = 'font-size:11px;color:var(--text-muted);align-self:center;margin-right:2px';
  el.appendChild(lab);
  (modCompare.prevOrder || []).forEach(k => {{
    const p = modCompare.prev[k]; if (!p) return;
    const on = mcFestSel.has(k);
    const b = document.createElement('div'); b.className = 'mod-tab' + (on ? ' active' : '');
    if (on) {{ b.style.background = '#f59e0b'; b.style.borderColor = 'transparent'; }}
    b.textContent = p.name;
    b.onclick = () => {{ if (mcFestSel.has(k)) mcFestSel.delete(k); else mcFestSel.add(k); buildMCFestChips(); drawMCAll(); }};
    el.appendChild(b);
  }});
}}
function buildMCLegend(elId, group) {{
  const el = $(elId); el.innerHTML = '';
  mcEntries(group, true).forEach(e => {{
    const off = mcFocus && e.mod !== mcFocus;
    const sp = document.createElement('span');
    sp.style.cssText = 'display:flex;align-items:center;gap:5px;cursor:pointer;user-select:none;' + (off ? 'opacity:.35' : '');
    const sw = e.dash
      ? '<span style="width:14px;height:0;border-top:2px dashed ' + e.color + ';display:inline-block"></span>'
      : '<span style="width:10px;height:10px;border-radius:3px;background:' + e.color + ';display:inline-block"></span>';
    sp.innerHTML = sw + '<span style="color:' + (off ? 'var(--text-muted)' : '#e2e8f0') + '">' + e.label + '</span>';
    sp.onclick = () => {{ mcFocus = (mcFocus === e.mod ? null : e.mod); drawMCAll(); }};
    el.appendChild(sp);
  }});
}}
function drawMC(canvasId, group) {{
  const canvas = $(canvasId), W0 = canvas.offsetWidth, H = 280;
  canvas.width = W0 * dpr; canvas.height = H * dpr;
  const ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr);
  const pad = {{ top: 16, right: 140, bottom: 28, left: 56 }}, cW = W0 - pad.left - pad.right, cH = H - pad.top - pad.bottom;
  const entries = mcEntries(group, false);
  let maxV = 0;
  entries.forEach(e => {{ e.s = mcCalc(e.D, e.mod); maxV = Math.max(maxV, ...e.s); }});
  maxV = (maxV || 1) * 1.12;
  const nX = Math.max(modCompare.cur.dailyPayers.length, ...entries.map(e => e.s.length));
  const xp = i => pad.left + (nX > 1 ? i / (nX - 1) * cW : cW / 2);
  const yp = v => pad.top + cH - v / maxV * cH;
  ctx.strokeStyle = '#2e3248'; ctx.lineWidth = 0.5;
  for (let i = 0; i <= 4; i++) {{
    const yy = pad.top + cH * i / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke();
    const gv = maxV * (4 - i) / 4;
    ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right';
    ctx.fillText(mcMetric === 'payrate' ? gv.toFixed(1) + '%' : '$' + Math.round(gv).toLocaleString(), pad.left - 6, yy + 3);
  }}
  ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'center';
  for (let i = 0; i < nX; i++) ctx.fillText('D' + i, xp(i), H - pad.bottom + 14);
  entries.forEach(e => {{
    const s = e.s, n = s.length; if (!n) return;
    ctx.setLineDash(e.dash || []);
    ctx.beginPath(); ctx.moveTo(xp(0), yp(s[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(s[i]));
    ctx.strokeStyle = e.color; ctx.lineWidth = e.dash ? 1.6 : 2.2; ctx.stroke();
    ctx.setLineDash([]);
    if (!e.dash) for (let i = 0; i < n; i++) {{ ctx.beginPath(); ctx.arc(xp(i), yp(s[i]), 2.6, 0, Math.PI * 2); ctx.fillStyle = e.color; ctx.fill(); }}
  }});
  // 末点标签（右侧留白区，防重叠：按 y 排序后强制 12px 间距）
  const lbl = entries.filter(e => e.s.length).map(e => ({{ e: e, y: yp(e.s[e.s.length - 1]) }})).sort((a, b) => a.y - b.y);
  for (let i = 1; i < lbl.length; i++) if (lbl[i].y - lbl[i - 1].y < 12) lbl[i].y = lbl[i - 1].y + 12;
  ctx.textAlign = 'left'; ctx.font = '10px -apple-system,sans-serif';
  lbl.forEach(o => {{ ctx.fillStyle = o.e.color; ctx.globalAlpha = o.e.dash ? 0.75 : 1; ctx.fillText(o.e.label + ' ' + mcFmt(o.e.s[o.e.s.length - 1]), W0 - pad.right + 6, o.y + 3); ctx.globalAlpha = 1; }});
}}
function drawMCAll() {{
  buildMCLegend('mcLegendBig', 'big');
  buildMCLegend('mcLegendSmall', 'small');
  drawMC('mcBigChart', 'big');
  drawMC('mcSmallChart', 'small');
}}

// ===== 整体节日同比（大盘四指标 × 分日/累计 × 四节日） =====
let fcMetric = 'arpu', fcMode = 'daily', fcFocus = null;
const FC_METRICS = [['arpu','节日ARPU'],['payrate','付费率'],['arppu','ARPPU'],['share','节日占比']];
const FC_FESTS = [
  {{ key: 'cur', name: '{FESTIVAL_NAME}', color: '#f472b6', dash: null }},
  {{ key: 'anniv', name: '周年庆', color: '#a78bfa', dash: [5, 4] }},
  {{ key: 'circus', name: '马戏节', color: '#fb923c', dash: [5, 4] }},
  {{ key: 'deepsea', name: '深海节', color: '#38bdf8', dash: [5, 4] }},
  {{ key: 'worldcup', name: '世界杯', color: '#c08a17', dash: [5, 4] }},
];
function fcData(key) {{
  if (key === 'cur') return {{
    festRev: modCompare.cur.festRev, totalRev: modCompare.cur.totalRev,
    dailyPayers: modCompare.cur.dailyPayers, totNew: modCompare.totNew,
    festPayers: modCompare.fest.payers, festNewp: modCompare.fest.newp
  }};
  const p = modCompare.prev[key]; if (!p || !p.festPayers) return null;
  const festRev = [];
  for (let i = 0; i < p.days; i++) {{ let s = 0; for (const m in p.mods) s += p.mods[m].rev[i] || 0; festRev.push(s); }}
  return {{ festRev: festRev, totalRev: p.totalRev, dailyPayers: p.dailyPayers,
            totNew: p.totNew, festPayers: p.festPayers, festNewp: p.festNewp }};
}}
function fcCalc(D) {{
  const cfr = mcRun(D.festRev), ctr = mcRun(D.totalRev), cfp = mcRun(D.festNewp), ctp = mcRun(D.totNew), out = [];
  for (let i = 0; i < D.festRev.length; i++) {{
    let v = 0;
    if (fcMode === 'daily') {{
      if (fcMetric === 'arpu') v = D.dailyPayers[i] > 0 ? D.festRev[i] / D.dailyPayers[i] : 0;
      else if (fcMetric === 'payrate') v = D.dailyPayers[i] > 0 ? D.festPayers[i] / D.dailyPayers[i] * 100 : 0;
      else if (fcMetric === 'arppu') v = D.festPayers[i] > 0 ? D.festRev[i] / D.festPayers[i] : 0;
      else v = D.totalRev[i] > 0 ? D.festRev[i] / D.totalRev[i] * 100 : 0;
    }} else {{
      if (fcMetric === 'arpu') v = ctp[i] > 0 ? cfr[i] / ctp[i] : 0;
      else if (fcMetric === 'payrate') v = ctp[i] > 0 ? cfp[i] / ctp[i] * 100 : 0;
      else if (fcMetric === 'arppu') v = cfp[i] > 0 ? cfr[i] / cfp[i] : 0;
      else v = ctr[i] > 0 ? cfr[i] / ctr[i] * 100 : 0;
    }}
    out.push(v);
  }}
  return out;
}}
function fcFmt(v) {{
  if (fcMetric === 'payrate' || fcMetric === 'share') return v.toFixed(1) + '%';
  return '$' + (v >= 100 ? Math.round(v).toLocaleString() : v.toFixed(2));
}}
function buildFCControls() {{
  const mt = $('fcMetricTabs'); mt.innerHTML = '';
  FC_METRICS.forEach(([k, label]) => {{
    const b = document.createElement('div'); b.className = 'mod-tab' + (fcMetric === k ? ' active' : '');
    if (fcMetric === k) {{ b.style.background = '#6c63ff'; b.style.borderColor = 'transparent'; }}
    b.textContent = label; b.onclick = () => {{ fcMetric = k; buildFCControls(); drawFC(); }}; mt.appendChild(b);
  }});
  const md = $('fcModeToggle'); md.innerHTML = '';
  MC_MODES.forEach(([k, label]) => {{
    const b = document.createElement('div'); b.className = 'mod-tab' + (fcMode === k ? ' active' : '');
    if (fcMode === k) {{ b.style.background = '#22c55e'; b.style.borderColor = 'transparent'; }}
    b.textContent = label; b.onclick = () => {{ fcMode = k; buildFCControls(); drawFC(); }}; md.appendChild(b);
  }});
}}
function drawFC() {{
  const el = $('fcLegend'); el.innerHTML = '';
  const fests = FC_FESTS.map(f => ({{ ...f, D: fcData(f.key) }})).filter(f => f.D);
  fests.forEach(f => {{
    const off = fcFocus && fcFocus !== f.key;
    const sp = document.createElement('span');
    sp.style.cssText = 'display:flex;align-items:center;gap:5px;cursor:pointer;user-select:none;' + (off ? 'opacity:.35' : '');
    const sw = f.dash
      ? '<span style="width:14px;height:0;border-top:2px dashed ' + f.color + ';display:inline-block"></span>'
      : '<span style="width:10px;height:10px;border-radius:3px;background:' + f.color + ';display:inline-block"></span>';
    sp.innerHTML = sw + '<span style="color:' + (off ? 'var(--text-muted)' : '#e2e8f0') + '">' + f.name + '</span>';
    sp.onclick = () => {{ fcFocus = (fcFocus === f.key ? null : f.key); drawFC(); }};
    el.appendChild(sp);
  }});
  const act = fcFocus ? fests.filter(f => f.key === fcFocus) : fests;
  const canvas = $('fcChart'), W0 = canvas.offsetWidth, H = 280;
  canvas.width = W0 * dpr; canvas.height = H * dpr;
  const ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr);
  const pad = {{ top: 16, right: 140, bottom: 28, left: 56 }}, cW = W0 - pad.left - pad.right, cH = H - pad.top - pad.bottom;
  let maxV = 0;
  act.forEach(f => {{ f.s = fcCalc(f.D); maxV = Math.max(maxV, ...f.s); }});
  maxV = (maxV || 1) * 1.12;
  const nX = Math.max(...act.map(f => f.s.length));
  const xp = i => pad.left + (nX > 1 ? i / (nX - 1) * cW : cW / 2);
  const yp = v => pad.top + cH - v / maxV * cH;
  ctx.strokeStyle = '#2e3248'; ctx.lineWidth = 0.5;
  for (let i = 0; i <= 4; i++) {{
    const yy = pad.top + cH * i / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke();
    const gv = maxV * (4 - i) / 4;
    ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right';
    ctx.fillText((fcMetric === 'payrate' || fcMetric === 'share') ? gv.toFixed(1) + '%' : '$' + Math.round(gv).toLocaleString(), pad.left - 6, yy + 3);
  }}
  ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'center';
  for (let i = 0; i < nX; i++) ctx.fillText('D' + i, xp(i), H - pad.bottom + 14);
  act.forEach(f => {{
    const s = f.s, n = s.length; if (!n) return;
    ctx.setLineDash(f.dash || []);
    ctx.beginPath(); ctx.moveTo(xp(0), yp(s[0])); for (let i = 1; i < n; i++) ctx.lineTo(xp(i), yp(s[i]));
    ctx.strokeStyle = f.color; ctx.lineWidth = f.dash ? 1.6 : 2.4; ctx.stroke();
    ctx.setLineDash([]);
    if (!f.dash) for (let i = 0; i < n; i++) {{ ctx.beginPath(); ctx.arc(xp(i), yp(s[i]), 2.6, 0, Math.PI * 2); ctx.fillStyle = f.color; ctx.fill(); }}
  }});
  const lbl = act.filter(f => f.s.length).map(f => ({{ f: f, y: yp(f.s[f.s.length - 1]) }})).sort((a, b) => a.y - b.y);
  for (let i = 1; i < lbl.length; i++) if (lbl[i].y - lbl[i - 1].y < 12) lbl[i].y = lbl[i - 1].y + 12;
  ctx.textAlign = 'left'; ctx.font = '10px -apple-system,sans-serif';
  lbl.forEach(o => {{ ctx.fillStyle = o.f.color; ctx.fillText(o.f.name + ' ' + fcFmt(o.f.s[o.f.s.length - 1]), W0 - pad.right + 6, o.y + 3); }});
}}

function renderAll() {{
  buildDayTabs(); renderKPI(); renderARPU(); renderModBars();
  drawTrend('totalChart', 'total', '#6c63ff', 'rgba(108,99,255,.1)', {bl_total_int}, '基线 {bl_total_str}');
  drawTrend('festChart', 'festival', '#ffd166', 'rgba(255,209,102,.1)', 0, '', true);
  renderModTotals();
  buildModTabs(); drawModTrend();
  buildMCControls(); buildMCFestChips(); drawMCAll();
  buildFCControls(); drawFC();
  buildRFilter(); buildHrChips(); buildHrModeToggle(); buildHrBaselineToggle(); drawHourly(); drawHourlyAll();
  renderRLevels();
  buildRDistMode(); renderRDist();
  renderRGain();
  buildModrFilter(); renderModR();
  renderAlerts();
  buildViewTabs();
}}
renderAll();
renderCompare();
</script>
</body>
</html>"""

    # ARPC 周走势（核心指标，2026-10-08 用户定；通用模块 _arpc_weekly.py，克隆新节日脚本时保留这三行）
    from _arpc_weekly import inject_arpc
    html = inject_arpc(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS,   # 周块从实际开场时刻起切
                       fest_cond=fest_cond, server_filter=SERVER_FILTER,
                       prev=("周年庆", BENCHMARK_LAUNCH_TS, 4, list(_ANNIV_PACK_IDS)))  # 上一个节日=周年庆（按时开场）
    # 分R级付费面 X3 vs P2 近三节日（同期对齐；2026-11-03 用户定每月节日日报都带；通用模块 _rtier_paysurface.py，克隆时保留这两行）
    from _rtier_paysurface import inject_rtier
    html = inject_rtier(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, pack_ids=pack_ids,
                        server_filter=SERVER_FILTER, rev_expr=REV_EXPR, name=FESTIVAL_NAME)
    filename = f"X3{FESTIVAL_NAME}日报_D{day_num}_{report_date}.html"
    output_path = os.path.join(OUTPUT_DIR, filename)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    # 固定名"最新"副本，方便长期开着同一链接（每小时被覆盖刷新）
    latest_path = os.path.join(OUTPUT_DIR, f"X3{FESTIVAL_NAME}日报_latest.html")
    with open(latest_path, "w", encoding="utf-8") as f:
        f.write(html)

    last_day = all_days[-1]
    print(f"HTML 日报已生成: {output_path}")
    print(f"最新副本: {latest_path}")
    print(f"D{day_num} | {report_date} | 总流水 {fmt_money(last_day['total'])} | 节日 {fmt_money(last_day['festival'])} | 付费 {last_day['payers']}人")

    # 一式两份：同步推一份到内网 demo 站（带登录闸门，固定 URL https://demo.tap4fun.com/x3_halloween_daily/）
    # 发布失败只打日志，不影响本地日报
    try:
        import subprocess
        r = subprocess.run([sys.executable, "C:/ADHD_agent/KB/方法论/tools/demo_publish.py", latest_path,
                            "--name", "x3_halloween_daily", "--login"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        print((r.stdout or r.stderr).strip())
    except Exception as e:
        print(f"[demo_publish] 调用异常: {e}")


if __name__ == "__main__":
    from _festival_autostop import autostop_if_ended  # 节日下线满1天自动禁用本任务收工
    autostop_if_ended(FESTIVAL_END_TS)
    main()
