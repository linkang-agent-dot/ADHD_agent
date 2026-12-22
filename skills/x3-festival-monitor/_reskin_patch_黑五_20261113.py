# -*- coding: utf-8 -*-
"""2026-11-13 黑五日报换皮补丁：x3_halloween_daily.py → x3_blackfriday_daily.py（对比侧＝万圣）。
范本＝_reskin_patch_范本_周年庆_20260904.py。每条替换断言 count==1，模板漂了当场报错。
跑法：python _reskin_patch_黑五_20261113.py   （幂等：每次从万圣脚本重新生成）
12-01 修老虎机漏登礼包 + 同时长对比（依据 X3_老虎机付费诊断_20261201）
"""
import io, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "x3_halloween_daily.py")
DST = os.path.join(HERE, "x3_blackfriday_daily.py")
BUG_SRC = os.path.join(HERE, "_halloween_bug_digest.py")
BUG_DST = os.path.join(HERE, "_blackfriday_bug_digest.py")
GT = r"C:\ADHD_agent\KB\产出-数据分析\X3_万圣_整体回归_20261109\gt.json"

t = io.open(SRC, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global t
    n = t.count(old)
    assert n == cnt, f"期望 {cnt} 处，实际 {n} 处：{old[:80]!r}"
    t = t.replace(old, new)


def cut(start_anchor, end_anchor, new):
    """把 [start_anchor, end_anchor) 整段换成 new（两个锚点都必须唯一）。"""
    global t
    assert t.count(start_anchor) == 1, start_anchor
    assert t.count(end_anchor) == 1, end_anchor
    a = t.index(start_anchor); b = t.index(end_anchor)
    assert a < b
    t = t[:a] + new + t[b:]


def lit_list(ids, per=12, indent="    "):
    out, row = [], []
    for i, p in enumerate(ids):
        row.append(f'"{p}"')
        if len(row) == per:
            out.append(indent + ", ".join(row) + ","); row = []
    if row:
        out.append(indent + ", ".join(row) + ",")
    return "\n".join(out)


# ---------- 万圣（对比侧）口径＝回归 FINAL gt.json：139 包 + 模块 ----------
g = json.load(io.open(GT, encoding="utf-8"))
hw_pm = g["pack_module"]
assert len(hw_pm) == 139, len(hw_pm)
hw_ids = sorted(hw_pm, key=int)
hw_pm_lit = "{\n" + "\n".join(
    "    " + ", ".join(f'"{p}": "{hw_pm[p]}"' for p in hw_ids[i:i + 6]) + ","
    for i in range(0, len(hw_ids), 6)) + "\n}"

BF_SERVERS = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
              "1900,1910,1930,1960,1980,2000,2010,2030,2040,2050,2060,2080,2100,2110,2120,2140,2160,2180,2190,2200,"
              "2240,2280,2290,2320,2360,2370,2400,2430,2440,2470,2480,2510,2520,2550,2560,2570,2580,2590,2600,2610,"
              "2620,2630,2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,"
              "2820,2830,2840,2850,2860,2870,2880,2890,2900,2910,2920,2930,2940")
assert len(BF_SERVERS.split(",")) == 93

CONFIG = '''# ============ 配置 ============
DATASOURCE = "TRINO_HF"
FESTIVAL_NAME = "黑五"
# 黑五 = 24 天三周：W1 11-13~11-22（福箱/大富翁P1-P2/累充/集市/每日P1/酒馆/许愿池/省省卡11-18）· W2 11-23~11-29（深渊探宝挖孔/大富翁P3/典藏/3735）·
#   W3 11-30~12-06（星璃老虎机/大富翁P4/门头/抢购2/每日P3）。预购 106911 全程。排期＝KB\\产出-数值设计\\X3_11月黑五节日\\iGame提单总表_20261103.md（11-05 顺延版）。
#   D0 口径：2026-11-13 00:00 UTC = 11-13 08:00 北京 → UTC 日切后 D0=11-13。2026-11-13 由 x3_halloween_daily.py 用 _reskin_patch_黑五_20261113.py 生成，别手改本文件。
FESTIVAL_D0 = "2026-11-13"
FESTIVAL_END_TS = "2026-12-07 08:00:00"  # 窗口 11-13 08:00 -> 12-07 08:00 北京（D0-D23，W3 收在 12-06 UTC 24:00）
FEST_TIME_GUARD = f"o.created_at < TIMESTAMP '{FESTIVAL_END_TS}'"
# 基线 = UTC 11-07~11-12（万圣 11-07 08:00 北京=11-07 00:00 UTC 才收，基线不跨进万圣；只有 6 天纯空窗）。
BASELINE_START = "2026-11-07"
BASELINE_END = "2026-11-12"
# 服段：
# - 主报告(黑五) = iGame W1 9 张单（15456~15465）同一份 93 服清单（11-13 query-activity 实读）；11-13 时服龄全部 ≥ D36（2940 最年轻），全是成熟服，无需再筛。
# - 对比侧(万圣) = 万圣 W1 102 服（回归 FINAL 主口径，x3_halloween_daily._HW_SERVERS_102）。93 vs 102 服，绝对值不可比、只比比率。
_BF_SERVERS = ("%s")
_HW_SERVERS_102 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
                   "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
                   "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
                   "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
                   "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630,2760,2770,2780,2790,2800,2810,"
                   "2820,2830")
_ANNIV_SERVERS = ("1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1560,1570,1590,1610,1620,"
                  "1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,"
                  "2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,"
                  "2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,"
                  "2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,"
                  "2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630")
SERVER_FILTER = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_BF_SERVERS})"          # 黑五 93 服
SERVER_FILTER_VAL = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_HW_SERVERS_102})"  # 对比侧万圣 102 服
N_SERVERS = len(_BF_SERVERS.split(","))
SERVER_LABEL = (f"【UTC 日切】黑五 {N_SERVERS} 服(iGame W1 单同一份服清单，全部 D35+)；"
                "对比侧万圣 102 服(回归 FINAL 主口径)，服数不同->绝对值不可比、仅比率可比")
BASELINE_HOURLY_DAYS = 3
OUTPUT_DIR = r"C:\\ADHD_agent\\KB\\产出-数据分析\\节日日报_实时"
os.makedirs(OUTPUT_DIR, exist_ok=True)
DEMO_PUBLISH = False   # 推 demo 站要 leader/用户点头后再开（11-13：第一份先交 leader 看）

# === 节日礼包口径：从配置表读（真源 = x3-project origin/dev_festival:gdconfig/tsv/，⛔不读老仓 C:\\x3\\gdconfig）===
GDCONFIG_TSV = r"C:\\x3-project\\gdconfig\\tsv"
GDCONFIG_GIT = r"C:\\x3-project\\.git"
GDCONFIG_REF = "origin/dev_festival"   # 黑五内容在 df；脚本只 git show 不 fetch
# 黑五累充 9 行白名单（2026-11-13 origin/dev_festival ec7fbea031f / master edd23aba64a 实测）：100652 黑五累充 / 103911·103912 每日充值 /
#   100653~100656 罗盘累充 P1-P4 / 100657 节日总累充·私密皮 —— 8 份完全相同 = 234 包（101048 挖孔专属 32 包是子集），读 100652 一份即可。
RECHARGE_ACTV_ID = "100652"
# ☠ 白名单混进了非节日包（同万圣 10-20 起的做法：为了让它们计累充）⇒ 剔出节日口径（万圣回归 口径统一.md §4 先例）。
#   ⚠️ 待 leader 确认：金海时代 19079-93 / 1125xxx、海誓之约 130192-4、誓约礼包 4920xxx。
EXCLUDE_PACKS = {"19079", "19080", "19081", "19082", "19083", "19086", "19087", "19092", "19093",
                 "130192", "130193", "130194"} | {f"11250{i:02d}" for i in range(0, 100)} | {f"11251{i:02d}" for i in range(0, 100)} \\
                | {f"49200{i:02d}" for i in range(0, 100)}
# 白名单外但属黑五的包（开放扫描后补；补的同时要进 BF_OVERRIDE）
# 11-21：103741 双倍券专区独立付费SKU不在100652白名单，必须补入；原包不连带纳入。
COUPON_PACK_IDS = [str(i) for i in range(3740001, 3740020)]
# 钓鱼大师 10072106：ActivityBoundPacks + 鱼竿 ChainPack 960（含全购）+ 战令 9203。
FISHING_PACK_IDS = [str(i) for i in (*range(4903063, 4903071), *range(4903077, 4903085),
                                    *range(4903086, 4903090), *range(4903120, 4903125), 4903130, 4903131)]
ALWAYS_INCLUDE_PACKS = [*COUPON_PACK_IDS, *FISHING_PACK_IDS]

# PackType → 模块名（往期对比侧兜底用；黑五本期全部走 BF_OVERRIDE，漏映射的进「其他节日礼包」不丢）
PACKTYPE_MODULE = {
    "11": "付费连锁", "15": "抽奖券锚点", "16": "礼包",
    "18": "通行证", "26": "成就礼包", "29": "BP基金", "3": "常规礼包", "7": "每日特惠", "1": "皮肤礼包",
}
HW_UNMAPPED_MODULE = "其他节日礼包"
# 黑五 160 包逐一归模块（234 白名单 − 74 非节日；模块名＝玩家可见名·形式）
BF_OVERRIDE = {
    **{str(i): "双倍券礼包" for i in range(3740001, 3740020)},
    **dict.fromkeys(FISHING_PACK_IDS, "钓鱼大师"),
    # W1 黑五福箱（101047 艾琳娜）：连锁 212140-150 付费 1-5+5+ / 黑五钥匙锚点 130109-113
    **{p: "黑五福箱·连锁" for p in ["212140", "212142", "212144", "212146", "212148", "212150"]},
    **{str(i): "黑五福箱·钥匙锚点" for i in range(130109, 130114)},
    "130114": "福箱通行证", "130115": "福箱通行证",                                   # 102267 高级/至尊
    # 航海之路四期 P1 艾琳娜 / P2 克里斯塔尔 / P3 爱莉希雅 / P4 星璃
    **{str(i): "巡航通行证" for i in range(130116, 130124)},                          # 102268/269/277/276
    **{str(i): "航海之路·成就礼包" for i in range(2801125, 2801149)},                  # 4 期 x 6 档
    **{p: "航海之路·抽奖券" for p in ["13017", "13018", "13019", "13020", "13039"]},   # 常驻复用包
    **{p: "航海之路·罗盘连锁" for p in ["207104", "207106", "207108", "207110", "207112", "207130"]},  # 常驻复用包
    **{p: "航海之路·存钱罐" for p in ["280002", "280004", "280005"]},                 # 跨节日同 ID，靠时间窗分账
    # 每日礼包 P1 800050-54（103015 W1）/ P2 800055-59（103016 W2）/ P3 800060-64（103017 W3）
    **{str(i): "黑五每日礼包" for i in range(800050, 800065)},
    "1002001": "许愿池",                                                               # 105017
    "19404": "黑五预购",                                                               # 106911 D0 $99.99 档
    **{str(i): "黑五省省卡" for i in range(130195, 130200)},                           # 100691（11-18 开）
    # 限时抢购 第1期 211201-208（101049，11-21~22）/ 第2期 211241-248（101051，12-05~06）
    **{str(i): "限时抢购" for i in list(range(211201, 211209)) + list(range(211241, 211249))},
    # W2 深渊探宝（108502 海妖挖孔）：铲锚点 13701-05 / 直售 208501-07 / 成就 208511-25 / 储蓄罐 208531-33 / BP 208561-62(102278)
    **{str(i): "深渊探宝(挖孔)" for i in list(range(13701, 13706)) + list(range(208501, 208508))
       + list(range(208511, 208526)) + [208531, 208532, 208533]},
    "208561": "深渊探宝通行证", "208562": "深渊探宝通行证",
    # W2 皮肤阶梯典藏：黑天鹅(克里斯塔尔 106111) / 秋林宁芙(爱莉希雅 106112)
    "19408": "黑天鹅典藏(克里斯塔尔)", "19409": "黑天鹅典藏(克里斯塔尔)", "19410": "黑天鹅典藏(克里斯塔尔)",
    "19411": "秋林宁芙典藏(爱莉希雅)", "19412": "秋林宁芙典藏(爱莉希雅)", "19413": "秋林宁芙典藏(爱莉希雅)",
    # W2 3735 黑五特惠（106150 海妖期 / 106151 英雄期 / 106152 船只期）
    **{str(i): "3735黑五特惠" for i in range(3735001, 3735010)},
    # W3 星璃老虎机（103791）连锁 + 老虎机通行证（103794）
    # 12-01 补登（KB\\产出-数据分析\\X3_老虎机付费诊断_20261201）：ChainPack 3791 的特惠首购 3791111 进连锁；
    #   ContentID=103791 的 PackType30 锚点 3791121~25 单列「星璃老虎机·锚点」（对位弹弹乐·锚点，同福箱连锁/钥匙锚点拆法）。
    **{str(i): "星璃老虎机·连锁" for i in [*range(3791101, 3791107), 3791111]},
    **{str(i): "星璃老虎机·锚点" for i in range(3791121, 3791126)},
    "3791201": "星璃老虎机通行证", "3791202": "星璃老虎机通行证",
    # W3 黑五之约（105609 拜访门头 黑金名品大厦 $99.99）
    "211173": "黑五之约",
    # 集卡册 金秋黑金鉴藏册（106113，等 DLC 暂缓）：每日礼包 2081001-005 + 鉴赏证 2081006
    **{str(i): "黑金鉴藏册" for i in range(2081001, 2081007)},
    # 黑金至尊直购位（106153，等 DLC）
    "2081007": "黑金至尊直购",
}
# 黑五累充/私密皮总累充/珍宝集市/酒馆/每日豪礼/星海拼图 本身无付费包（累充/钻石/免费），不成模块。

# 万圣（对比侧 BENCHMARK + PREV_FESTS）逐包模块＝万圣回归 FINAL gt.json.pack_module（139 包，已剔 74 个非节日包）
_HW_PACK_MODULE = %s
_HW_PACK_IDS = list(_HW_PACK_MODULE)
_HW_END_TS = "2026-11-07 08:00:00"

''' % (BF_SERVERS, hw_pm_lit)

cut("# ============ 配置 ============", "# ===== 往期（周年/马戏/深海）逐包模块归类", CONFIG)

# 合并表 + 兜底快照
cut("# 合并表：万圣优先", "# 周年庆（对比侧 BENCHMARK）礼包全集",
    '''# 合并表：黑五优先（共用 ID 如 1002001/280002/13017/207104 在本期显示黑五名）；往期侧走各自 over 保持原名
PACK_OVERRIDE = {**LEGACY_OVERRIDE, **_HW_PACK_MODULE, **BF_OVERRIDE}   # 万圣专属包也要在表里，否则对比侧掉进 PackType 兜底桶
# 配置读不到时的兜底快照（= BF_OVERRIDE 的全部包，即 2026-11-13 df 100652 白名单 234 包去掉 74 个非节日包＝160）
FALLBACK_PACK_IDS = sorted(BF_OVERRIDE, key=int)

''')

# 剔除非节日包
rep('''    if not pack_ids:
        pack_ids = list(FALLBACK_PACK_IDS)
''', '''    if not pack_ids:
        pack_ids = list(FALLBACK_PACK_IDS)
    pack_ids = [p for p in pack_ids if p not in EXCLUDE_PACKS]   # 白名单里的非节日包（金海/海誓/誓约）剔出
''')
rep("pack_module[pid] = HW_UNMAPPED_MODULE   # 万圣本期", "pack_module[pid] = HW_UNMAPPED_MODULE   # 黑五本期")

# 配色
rep('''    "常规礼包": "#00d4aa", "每日特惠": "#818cf8", "其他": "#8892a4",''',
    '''    # 黑五本期模块（同位模块与万圣同色：实线本期·虚线往期）
    "黑五福箱·连锁": "#6c63ff", "黑五福箱·钥匙锚点": "#ffd166", "黑五每日礼包": "#f472b6", "黑五预购": "#facc15",
    "黑五省省卡": "#34d399", "深渊探宝(挖孔)": "#0ea5e9", "深渊探宝通行证": "#22d3ee",
    "黑天鹅典藏(克里斯塔尔)": "#ec4899", "秋林宁芙典藏(爱莉希雅)": "#d946ef", "3735黑五特惠": "#ef4444",
    "星璃老虎机·连锁": "#a78bfa", "星璃老虎机·锚点": "#ddd6fe", "星璃老虎机通行证": "#c4b5fd", "黑五之约": "#fb7185",
    "黑金鉴藏册": "#eab308", "黑金至尊直购": "#f43f5e",
    "常规礼包": "#00d4aa", "每日特惠": "#818cf8", "其他": "#8892a4",''')

# 对比基准块
cut("# 上期节日对比基准 = 周年庆", "# 往期马戏节（PREV_FESTS 同比用",
    '''# 上期节日对比基准 = 万圣节（102 服，10-16 15:46 北京审批放行才开场；分时/同比/快评按「开场后小时数」对齐，见 BENCHMARK_LAUNCH_TS）
BENCHMARK_NAME = "万圣节"
BENCHMARK_D0 = "2026-10-16"
BENCHMARK_DAYS = 22   # 万圣 D0-D21
BENCHMARK_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _HW_PACK_IDS) + ")"
                       f" AND o.created_at < TIMESTAMP '{_HW_END_TS}')")
# 周年庆往期谓词（PREV_FESTS 用，原万圣脚本的 BENCHMARK_FEST_PRED 原样写死）
_ANNIV_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _ANNIV_PACK_IDS) + ")"
                    f" AND o.created_at < TIMESTAMP '{_ANNIV_END_TS}')")
# 同比快评：本期模块 → 万圣同位模块（同名自动对，异名走这里）
VERDICT_PAIRS = {
    "黑五福箱·连锁": "万圣福箱·连锁", "黑五福箱·钥匙锚点": "万圣福箱·钥匙锚点",
    "黑五每日礼包": "万圣每日礼包", "黑五预购": "万圣预购", "黑五之约": "万圣之约",
    "黑天鹅典藏(克里斯塔尔)": "万圣魔女典藏(哈妮)", "秋林宁芙典藏(爱莉希雅)": "亡灵花祭典藏(露娜)",
    "星璃老虎机·连锁": "阿迪娜弹弹乐·连锁", "星璃老虎机·锚点": "阿迪娜弹弹乐·锚点", "星璃老虎机通行证": "猜酒杯通行证",
}
''')

# 开场时刻 + 事件
cut("LAUNCH_TS = \"2026-10-16 15:46:00\"", "\n\ndef query(sql",
    '''# 黑五：iGame W1 单 15456~15465 startTime 11-13 00:00 UTC，11-12 21:18 北京建单，11-13 08:01:07 北京同步转「上线中」(status 5)，93 服 deploy success。
LAUNCH_TS = "2026-11-13 08:00:00"            # 北京时间（数仓 created_at 同为北京时间）；首笔成交时刻待数仓到数后复核
BENCHMARK_LAUNCH_TS = "2026-10-16 15:46:00"  # 万圣：审批人 10-16 15:46 北京才放行，数仓首笔 15:49:10
# 开场后的事件（分时图竖线标注）：(北京时间, 文案)
LAUNCH_EVENTS = [
    ("2026-11-18 08:00:00", "大富翁P2·省省卡开"),
    ("2026-11-21 08:00:00", "限时抢购第1期"),
    ("2026-11-23 08:00:00", "W2 深渊探宝·大富翁P3"),
    ("2026-11-30 08:00:00", "W3 老虎机·大富翁P4"),
]
# 已知事件（报告「关注点」上方标注）
KNOWN_EVENTS = [
    ("2026-11-13", "集卡册 106113 / 黑金至尊直购 106153 / 私密皮累充 100657 等 DLC 后再开（用户 11-12 定），这几个模块 D0 起为 $0 属正常。"),
]''')

# ---------- 头部 ----------
rep('"""X3 万圣节收入日监控 — 全天页签 HTML 日报（2026-10-16 克隆 x3_anniversary_daily.py，改配置块 + 对比侧换成周年庆，沿用 UTC 日切模型）',
    '"""X3 黑五收入日监控 — 全天页签 HTML 日报（2026-11-13 由 _reskin_patch_黑五_20261113.py 从 x3_halloween_daily.py 生成，对比侧＝万圣，沿用 UTC 日切 + 开场时刻对齐）\n12-01 修老虎机漏登礼包 + 同时长对比（依据 X3_老虎机付费诊断_20261201）')
rep("import _halloween_bug_digest as bugdigest  # 🐞 BUG汇总大页签（Jira 三源，万圣词表；10-21 由周年版克隆）",
    "import _blackfriday_bug_digest as bugdigest  # 🐞 BUG汇总大页签（Jira 三源，黑五词表；11-13 由万圣版克隆）")

# ---------- main() 及模板 ----------
rep('print(f"开场对齐：万圣开场 {LAUNCH_TS}', 'print(f"开场对齐：黑五开场 {LAUNCH_TS}')
rep('f" vs 周年 {BENCHMARK_LAUNCH_TS} ~ {bench_cut_ts}")', 'f" vs 万圣 {BENCHMARK_LAUNCH_TS} ~ {bench_cut_ts}")')
rep("口径：UTC 日切 · 万圣 W1 {N_SERVERS} 服 · 累充", "口径：UTC 日切 · 黑五 {N_SERVERS} 服 · 累充")

# PREV_FESTS：头部插万圣；周年那项写死字面量（BENCHMARK_* 已改指万圣）
rep('''        {"key": "anniv", "name": "周年庆", "short": "周年", "d0": BENCHMARK_D0, "days": BENCHMARK_DAYS,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,''',
    '''        {"key": "halloween", "name": "万圣节", "short": "万圣", "d0": BENCHMARK_D0, "days": BENCHMARK_DAYS,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": dict(_HW_PACK_MODULE), "like": {}, "enum_prefixes": []},
        {"key": "anniv", "name": "周年庆", "short": "周年", "d0": "2026-09-04", "days": 31,
         "pred": _ANNIV_FEST_PRED, "sf": f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_ANNIV_SERVERS})",''')
rep('''         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": {k: LEGACY_OVERRIDE[k] for k in _circus_ids if k in LEGACY_OVERRIDE},''',
    '''         "pred": "(o.iap_id IN (" + _CIRCUS_PACKS + "))",
         "sf": "AND TRY_CAST(o.server_id AS INTEGER) IN (" + _CIRCUS_SERVERS + ")",   # 走缓存，不会重查
         "over": {k: LEGACY_OVERRIDE[k] for k in _circus_ids if k in LEGACY_OVERRIDE},''')
rep('"_prev_modcmp_cache_halloween.json"', '"_prev_modcmp_cache_blackfriday.json"')
rep('_ds = prev_cache.get("anniv")', '_ds = prev_cache.get("halloween")')
rep('_halloween_user_notes.json（[{date, dn, note}]）', '_blackfriday_user_notes.json（[{date, dn, note}]）')
rep('"_halloween_user_notes.json")', '"_blackfriday_user_notes.json")')
rep("agent 写入 _halloween_user_notes.json 后重渲日报", "agent 写入 _blackfriday_user_notes.json 后重渲日报")
rep('_anniv_over = PREV_FESTS[0]["over"]   # 周年侧模块名与往期同比缓存一致（207130 等不串成万圣名）',
    '_anniv_over = PREV_FESTS[0]["over"]   # 万圣侧模块名与往期同比缓存一致（共用 ID 不串成黑五名）')
rep("val_id2mod = {i: _anniv_over.get(i) or LEGACY_OVERRIDE.get(i) or module_of(i, ptm) for i in val_iaps}",
    "val_id2mod = {i: _anniv_over.get(i) or module_of(i, ptm) for i in val_iaps}")
# 快评/同比文案：本期 万圣→黑五，上期 周年→万圣
for old, new in [
    ("（对位周年·{pm}）</span>\" if pm != m else \"\"", "（对位万圣·{pm}）</span>\" if pm != m else \"\""),
    ("<span class='vpair'>（对位周年·{pm}）</span>：周年同位开场后同时长 $0，", "<span class='vpair'>（对位万圣·{pm}）</span>：万圣同位开场后同时长 $0，"),
    ("：新形式无周年基准——累计", "：新形式无万圣基准——累计"),
    ('tone = "🟢 整体跑赢周年同期" if d_all >= 15 else ("🔴 整体跑输周年同期" if d_all <= -15 else "🟡 整体与周年同期大体持平")',
     'tone = "🟢 整体跑赢万圣同期" if d_all >= 15 else ("🔴 整体跑输万圣同期" if d_all <= -15 else "🟡 整体与万圣同期大体持平")'),
    ("同比快评 · 开场后 {elapsed_h:.1f}h vs 周年开场后", "同比快评 · 开场后 {elapsed_h:.1f}h vs 万圣开场后"),
    ("节日流水 <b>${c_fest:,.0f}</b> vs 周年 <b>", "节日流水 <b>${c_fest:,.0f}</b> vs 万圣 <b>"),
    ("节日付费玩家ARPU <b>${c_arpu:.2f}</b> vs 周年 <b>", "节日付费玩家ARPU <b>${c_arpu:.2f}</b> vs 万圣 <b>"),
    ("窗口：万圣 {LAUNCH_TS[5:16]}~{cutoff_ts[5:16]} ↔ 周年 {BENCHMARK_LAUNCH_TS[5:16]}",
     "窗口：黑五 {LAUNCH_TS[5:16]}~{cutoff_ts[5:16]} ↔ 万圣 {BENCHMARK_LAUNCH_TS[5:16]}"),
    ("服数不同（{N_SERVERS} vs 96）绝对金额不可比，本区只比比率。🆕=万圣新增形式", "服数不同（{N_SERVERS} vs 102）绝对金额不可比，本区只比比率。🆕=黑五新增形式"),
    ('对齐] 万圣 节日流水', '对齐] 黑五 节日流水'),
    ('对齐] 周年 节日流水', '对齐] 万圣 节日流水'),
    ("Jira 三源捞万圣相关单", "Jira 三源捞黑五相关单"),
    ("Dk = 开场后第 k 个 24h · 万圣 vs 周年/马戏/深海/世界杯）", "Dk = 开场后第 k 个 24h · 黑五 vs 万圣/周年/马戏/深海/世界杯）"),
    ("各期分母 = 各自服段（万圣{N_SERVERS} / 周年96 / 马戏87", "各期分母 = 各自服段（黑五{N_SERVERS} / 万圣102 / 周年96 / 马戏87"),
    ("「叠加周年", "「叠加万圣"),
    ("强制并入（白名单漏配的弹弹乐锚点/哈妮 CP644）共 {pack_count} 个 Pack", "剔除非节日包（金海/海誓/誓约）共 {pack_count} 个 Pack"),
    ("模块按配置块 HW_OVERRIDE 逐包归类", "模块按配置块 BF_OVERRIDE 逐包归类"),
    ("let hrShowBench = true;  // 分时图是否叠加周年", "let hrShowBench = true;  // 分时图是否叠加万圣"),
    ("// --- 两条 100% 堆叠条：上期(周年) / 本期(万圣) ---", "// --- 两条 100% 堆叠条：上期(万圣) / 本期(黑五) ---"),
    ("  {{ key: 'anniv', name: '周年庆', color: '#a78bfa', dash: [5, 4] }},",
     "  {{ key: 'halloween', name: '万圣节', color: '#f97316', dash: [5, 4] }},\n  {{ key: 'anniv', name: '周年庆', color: '#a78bfa', dash: [5, 4] }},"),
    ('prev=("周年庆", BENCHMARK_LAUNCH_TS, 4, list(_ANNIV_PACK_IDS)))  # 上一个节日=周年庆（按时开场）',
     'prev=("万圣节", BENCHMARK_LAUNCH_TS, 3, list(_HW_PACK_IDS)))  # 上一个节日=万圣（10-16 15:46 放行起 3 个整周，口径统一.md §2）'),
    ("固定 URL https://demo.tap4fun.com/x3_halloween_daily/", "固定 URL https://demo.tap4fun.com/x3_blackfriday_daily/"),
    ('"--name", "x3_halloween_daily", "--login"]', '"--name", "x3_blackfriday_daily", "--login"]'),
]:
    rep(old, new)
# 模块分日对比口径句里的「万圣开场」
n = t.count("万圣开场 {LAUNCH_TS[5:16]")
assert n == 1, n
t = t.replace("万圣开场 {LAUNCH_TS[5:16]", "黑五开场 {LAUNCH_TS[5:16]")
# demo 发布加开关
rep("    try:\n        import subprocess\n        r = subprocess.run([sys.executable, \"C:/ADHD_agent/KB/方法论/tools/demo_publish.py\"",
    "    try:\n        if not DEMO_PUBLISH:\n            raise RuntimeError(\"DEMO_PUBLISH=False，跳过 demo 发布\")\n        import subprocess\n        r = subprocess.run([sys.executable, \"C:/ADHD_agent/KB/方法论/tools/demo_publish.py\"")
# 顶部口径栏（leader 11-13 定：5 条口径按万圣先例 + 对齐方式写明）
rep("{verdict_html}{events_html}{notes_html}  <div class=\"section\"><div class=\"kpi-grid\" id=\"kpiGrid\"></div></div>",
    "{KOUJING_HTML}{verdict_html}{events_html}{notes_html}  <div class=\"section\"><div class=\"kpi-grid\" id=\"kpiGrid\"></div></div>")
rep("# 已知事件（报告「关注点」上方标注）\nKNOWN_EVENTS = [\n    (\"2026-11-13\"",
    """# 报告顶部口径栏（leader linkang-64 11-13 定：全部按万圣先例，对齐上期才可比；用户有异议再改）
KOUJING_HTML = '''  <div class="section"><div class="section-title">口径（11-13 定，按万圣先例）</div>
    <div class="verdict-box" style="font-size:12px;line-height:1.8">
      <div>· <b>对齐方式</b>：黑五 93 服（iGame W1 单同一份服清单，全部 D35+）对万圣 102 服；按<b>开场后同等小时</b>对齐（黑五 11-13 08:00 北京开场 ↔ 万圣 10-16 15:46 放行）。服数不同，绝对金额不可比，只比比率（ARPC、付费率、ARPU、ARPPU）。</div>
      <div>· <b>节日包</b>：沿用黑五累充 100652 白名单，剔除非节日包（金海时代、海誓之约、誓约礼包），另纳入双倍券专区与钓鱼大师专属付费包。万圣侧用回归 FINAL 的 139 包。</div>
      <div>· <b>联盟总动员</b>（远航赛）不算节日收入。<b>黑五预购</b> 19404 算节日，单列模块。</div>
      <div>· <b>常驻复用包</b>（航海抽奖券、罗盘连锁、存钱罐、许愿池）算进节日，跨节日靠时间窗分账；挖孔包归 W2「深渊探宝」（<b>挖孔包与周年共用</b>）。</div>
      <div>· 集卡册、黑金至尊直购、私密皮累充等 DLC 后才开，老虎机 W3 才开；这些模块已预先挂好，没开之前为 $0。ARPU / 付费率的分母都是服段内总付费人数。</div>
    </div></div>
'''
# 已知事件（报告「关注点」上方标注）
KNOWN_EVENTS = [
    ("2026-11-13\"""")
# 每日 09:00 计划任务用 --yesterday：报 UTC 昨天完整日（09:00 北京时数仓才到 ~05:00 北京，UTC 今天几乎没数）
rep("""    if len(sys.argv) > 1:
        report_date = sys.argv[1]""",
    """    if len(sys.argv) > 1 and sys.argv[1] == "--yesterday":
        report_date = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    elif len(sys.argv) > 1:
        report_date = sys.argv[1]""")
# 数仓还没到开场后的数据：别把截止当成「报告日末」去和万圣整 24h 比，直接退出（不覆盖 latest）
rep("    _cut = min(_cut, _ts(FESTIVAL_END_TS))\n",
    "    _cut = min(_cut, _ts(FESTIVAL_END_TS))\n"
    "    if not (_wm and _wm[0].get(\"m\")) or _cut <= _ts(LAUNCH_TS):\n"
    "        print(f\"INFO: 数仓尚无 {report_date}（UTC）开场后的成交，跳过本次生成\"); return\n")

# Black Friday's daily window starts on its own D0, not Halloween's.
rep("D0 = 10-16 08:00 北京起，其中 08:00–15:46 无节日流水",
    "D0 = {FESTIVAL_D0[5:]} 08:00 北京起")
rep("(14日均值)", "(基线窗口日均值)")
rep("{BENCHMARK_NAME}按时开场", "{BENCHMARK_NAME}实际开场")
rep("集卡册、黑金至尊直购、私密皮累充等 DLC 后才开，老虎机 W3 才开；这些模块已预先挂好，没开之前为 $0。",
    "集卡册、黑金至尊直购等模块按实际成交计入；尚未开放或没有成交的模块为 $0。")
# Publish complete files atomically; a failed run must keep the previous report.
rep('''    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)''', '''    with open(output_path + ".tmp", "w", encoding="utf-8") as f:
        f.write(html)
    os.replace(output_path + ".tmp", output_path)''')
rep('''    with open(latest_path, "w", encoding="utf-8") as f:
        f.write(html)''', '''    with open(latest_path + ".tmp", "w", encoding="utf-8") as f:
        f.write(html)
    os.replace(latest_path + ".tmp", latest_path)''')

# ---------- 11-18 整体节日同比加「流水」（用户：对比监控缺了个流水）----------
# 节日流水 = 节日收入绝对值；服段总流水 = 服段全部收入。两者都是 $ 绝对值，各期服段数不同，不能直接横比。
rep("const FC_METRICS = [['arpu','节日ARPU'],['payrate','付费率'],['arppu','ARPPU'],['share','节日占比']];",
    "const FC_METRICS = [['arpu','节日ARPU'],['payrate','付费率'],['arppu','ARPPU'],['share','节日占比'],['rev','节日流水'],['total','服段总流水']];")
rep("""      if (fcMetric === 'arpu') v = D.dailyPayers[i] > 0 ? D.festRev[i] / D.dailyPayers[i] : 0;""",
    """      if (fcMetric === 'rev') v = D.festRev[i] || 0;
      else if (fcMetric === 'total') v = D.totalRev[i] || 0;
      else if (fcMetric === 'arpu') v = D.dailyPayers[i] > 0 ? D.festRev[i] / D.dailyPayers[i] : 0;""")
rep("""      if (fcMetric === 'arpu') v = ctp[i] > 0 ? cfr[i] / ctp[i] : 0;""",
    """      if (fcMetric === 'rev') v = cfr[i] || 0;
      else if (fcMetric === 'total') v = ctr[i] || 0;
      else if (fcMetric === 'arpu') v = ctp[i] > 0 ? cfr[i] / ctp[i] : 0;""")
rep("""    ctx.fillText((fcMetric === 'payrate' || fcMetric === 'share') ? gv.toFixed(1) + '%' : '$' + Math.round(gv).toLocaleString(), pad.left - 6, yy + 3);""",
    """    ctx.fillText((fcMetric === 'payrate' || fcMetric === 'share') ? (+gv.toFixed(1)) + '%' : (maxV >= 10000 && gv > 0 ? '$' + (+(gv / 1000).toFixed(1)).toLocaleString() + 'k' : '$' + (gv < 10 && gv % 1 ? gv.toFixed(1) : Math.round(gv).toLocaleString())), pad.left - 6, yy + 3);""")
# 11-18 leader：Y 轴取整刻度（原 maxV×1.12 出 $6,289 这种不整的值）→ 4 格、步长取 1/2/2.5/5×10^n
rep("""  act.forEach(f => {{ f.s = fcCalc(f.D); maxV = Math.max(maxV, ...f.s); }});
  maxV = (maxV || 1) * 1.12;""",
    """  act.forEach(f => {{ f.s = fcCalc(f.D); maxV = Math.max(maxV, ...f.s); }});
  let fcTickN = 4;
  {{ const top = (maxV || 1) * 1.05, st0 = top / 5, mag = Math.pow(10, Math.floor(Math.log10(st0))), nrm = st0 / mag;
     const step = (nrm <= 1 ? 1 : nrm <= 2 ? 2 : nrm <= 2.5 ? 2.5 : nrm <= 5 ? 5 : 10) * mag;
     fcTickN = Math.max(1, Math.ceil(top / step - 1e-9)); maxV = step * fcTickN; }}""")
# 刻度格数随步长走（3~5 格），网格和标签按 fcTickN 画，顶格贴近数据
rep("""  for (let i = 0; i <= 4; i++) {{
    const yy = pad.top + cH * i / 4; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke();
    const gv = maxV * (4 - i) / 4;
    ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right';
    ctx.fillText((fcMetric === 'payrate'""",
    """  for (let i = 0; i <= fcTickN; i++) {{
    const yy = pad.top + cH * i / fcTickN; ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(W0 - pad.right, yy); ctx.stroke();
    const gv = maxV * (fcTickN - i) / fcTickN;
    ctx.fillStyle = '#8892a4'; ctx.font = '10px -apple-system,sans-serif'; ctx.textAlign = 'right';
    ctx.fillText((fcMetric === 'payrate'""")
rep("比率跨期可比。点图例聚焦单个节日，再点恢复。</div>",
    "比率跨期可比。节日流水 = 节日收入（$ 绝对值），服段总流水 = 服段全部收入；这两项是绝对值，各期服段数不同（服数见上），不能直接横比，看自身走势或换算成比率再比。点图例聚焦单个节日，再点恢复。</div>")
rep("整体节日同比 · 大盘四指标（", "整体节日同比 · 大盘指标（")

# 双倍券专项观察与总额使用同一截止/93服；展示是已计收入的子集，不再次相加。
rep('    filename = f"X3{FESTIVAL_NAME}日报_D{day_num}_{report_date}.html"',
    '''    # 外显投放线收入（既有11-19模块原样保留，并补进生成源防止再生成丢失）
    from _placement_line import inject_placement
    html = inject_placement(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, pack_module=pack_module,
                            server_filter=SERVER_FILTER, name=FESTIVAL_NAME)
    from _coupon_pack_payments import inject_coupon_payments
    html = inject_coupon_payments(html, query, d0_ts=LAUNCH_TS, cutoff_ts=cutoff_ts,
                                  server_filter=SERVER_FILTER, rev_expr=REV_EXPR,
                                  config_rows=_gd_tsv_rows, name=FESTIVAL_NAME)
    filename = f"X3{FESTIVAL_NAME}日报_D{day_num}_{report_date}.html"''')
rep("累充白名单 ∪ 剔除非节日包（金海/海誓/誓约）共 {pack_count} 个 Pack",
    "累充白名单剔除非节日包（金海/海誓/誓约），另纳入双倍券专区和钓鱼大师专属付费包，去重后共 {pack_count} 个 Pack")

# ---------- 12-01 同比快评改「各模块自己的开场起、同等时长」（依据 KB\产出-数据分析\X3_老虎机付费诊断_20261201）----------
# 原逻辑：全部模块都按节日开场对齐 → 晚开模块（W3 老虎机开 1.4 天）去比上期早已开了 3.7 天的同位（弹弹乐），报 −64%。
# 新逻辑（通用，不按模块名写特例）：模块开场 = max(节日开场, 该模块首笔成交所在 UTC 日 0 点 = 北京 08:00)；
#   两侧都在节日开场就开的模块，仍用节日累计窗口（数字与原来一致）；任一侧晚开 → 两侧各自从模块开场起取同等时长，
#   分母换成该窗口服段去重总付费。
rep('''        rows_v, n_g, n_y, n_r = [], 0, 0, 0
''', '''        rows_v, n_g, n_y, n_r = [], 0, 0, 0
        # 12-01 同时长对比（X3_老虎机付费诊断_20261201）：模块开场 = max(节日开场, 首笔成交所在 UTC 日 0 点=北京 08:00)；
        #   两侧都在节日开场就开 → 沿用上面节日累计窗口；任一侧晚开 → 两侧各自从模块开场起取同等时长，分母=该窗去重总付费。
        _bench_end = _BL + timedelta(days=BENCHMARK_DAYS)

        def _first_sale(a, b, fpred, sf, id2mod):
            out = {}
            for r in query(f"SELECT o.iap_id, min(o.created_at) f FROM v1090.ods_user_order o "
                           f"WHERE o.pay_status=1 AND {ts_where(_tss(a), _tss(b))} AND {fpred} {sf} GROUP BY 1", limit=5000):
                if not r.get("f"):
                    continue
                mm = id2mod(str(r["iap_id"]))
                f = _ts(str(r["f"]))
                day0 = (f - timedelta(hours=8)).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=8)
                o = max(a, day0)
                if mm not in out or o < out[mm][0]:
                    out[mm] = [o, []]
                out[mm][1].append(str(r["iap_id"]))
            return out

        _c_open = _first_sale(_L, _cut, summer_pred, SERVER_FILTER, lambda i: pack_module.get(i, "其他"))
        _p_open = _first_sale(_BL, _bench_end, BENCHMARK_FEST_PRED, SERVER_FILTER_VAL,
                              lambda i: _anniv_over.get(i) or module_of(i, ptm))

        def _win_stat(a, b, ids, fpred, sf):
            inl = ",".join(f"'{i}'" for i in ids) or "''"
            r = query(f"SELECT count(distinct o.user_id) payers, "
                      f"count(distinct CASE WHEN o.iap_id IN ({inl}) AND {fpred} THEN o.user_id END) buyers, "
                      f"round(sum(CASE WHEN o.iap_id IN ({inl}) AND {fpred} THEN {REV_EXPR} ELSE 0 END),0) rev "
                      f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {ts_where(_tss(a), _tss(b))} {sf}")
            r = r[0] if r else {}
            return int(r.get("payers") or 0), int(r.get("buyers") or 0), round(float(r.get("rev") or 0))

        def _own_window(m, pm):
            co, po = _c_open.get(m), _p_open.get(pm)
            if not co or not po or (co[0] == _L and po[0] == _BL):
                return None
            dur = _cut - co[0]
            if dur.total_seconds() <= 0:
                return None
            pe = min(po[0] + dur, _bench_end)
            c_pay, c_buy, c_rev = _win_stat(co[0], _cut, co[1], summer_pred, SERVER_FILTER)
            p_pay, p_buy, p_rev = _win_stat(po[0], pe, po[1], BENCHMARK_FEST_PRED, SERVER_FILTER_VAL)
            note = (f"<span class='vpair'>（各自开场后 {dur.total_seconds() / 3600:.1f}h：{FESTIVAL_NAME} {co[0]:%m-%d %H:%M} 起"
                    f" ↔ {BENCHMARK_NAME} {po[0]:%m-%d %H:%M} 起）</span>")
            print(f"[同时长对比] {m} {co[0]:%m-%d %H:%M}~{_cut:%m-%d %H:%M} ${c_rev:,} / {c_buy} 人 / 分母 {c_pay}"
                  f" ↔ {pm} {po[0]:%m-%d %H:%M}~{pe:%m-%d %H:%M} ${p_rev:,} / {p_buy} 人 / 分母 {p_pay}")
            return c_rev, c_buy, max(c_pay, 1), {"rev": p_rev, "buyers": p_buy}, max(p_pay, 1), note
''')
rep('''            arpu_c, rate_c = crev / c_tot, cpay / c_tot * 100
            arppu_c = crev / cpay if cpay else 0
            pm = m if m in pmods else VERDICT_PAIRS.get(m)
            if pm and pm in pmods and pmods[pm]["rev"] > 0:
                prev_rev, ppay = pmods[pm]["rev"], pmods[pm]["buyers"]
                arpu_p, rate_p = prev_rev / p_tot, ppay / p_tot * 100''',
    '''            pm = m if m in pmods else VERDICT_PAIRS.get(m)
            c_den, p_den, win_note, pmods_m = c_tot, p_tot, "", pmods
            _w = _own_window(m, pm) if pm else None
            if _w:
                crev, cpay, c_den, _pm_row, p_den, win_note = _w
                pmods_m = {pm: _pm_row}
                if crev <= 0:
                    continue
            arpu_c, rate_c = crev / c_den, cpay / c_den * 100
            arppu_c = crev / cpay if cpay else 0
            if pm and pm in pmods_m and pmods_m[pm]["rev"] > 0:
                prev_rev, ppay = pmods_m[pm]["rev"], pmods_m[pm]["buyers"]
                arpu_p, rate_p = prev_rev / p_den, ppay / p_den * 100''')
rep("{pair_note}：付费玩家ARPU", "{pair_note}{win_note}：付费玩家ARPU")
rep("（对位万圣·{pm}）</span>：万圣同位开场后同时长 $0，", "（对位万圣·{pm}）</span>{win_note}：万圣同位开场后同时长 $0，")
rep("无同位基准。开场头几个小时",
    "无同位基准。晚开模块（任一侧首笔成交晚于节日开场当天）按各自开场（首笔成交所在 UTC 日 08:00 北京）起算同等时长，分母换成该窗口去重总付费，行内括号注明窗口。开场头几个小时")

io.open(DST, "w", encoding="utf-8", newline="\n").write(t)

# 剩余「万圣/周年」字样清单（人工过目：应只剩注释、往期对比侧、_HW_* 常量）
left = [(i + 1, l.strip()[:120]) for i, l in enumerate(t.splitlines())
        if ("万圣" in l or "周年" in l) and i > 600]
print(f"写出 {DST}；main 区残留含 万圣/周年 的行 {len(left)} 条：")
for ln, s in left:
    print(f"  {ln}: {s}")

# ---------- BUG 汇总模块 ----------
b = io.open(BUG_SRC, encoding="utf-8").read()


def brep(old, new):
    global b
    assert b.count(old) == 1, old[:60]
    b = b.replace(old, new)


brep('FEST_NAME = "万圣节"', 'FEST_NAME = "黑五"')
brep('FEST_KEY = "万圣"  ', 'FEST_KEY = "黑五"  ')
brep('FEST_STRIP = "万圣节-"', 'FEST_STRIP = "黑五节-"')
brep('"_halloween_bug_cache.json"', '"_blackfriday_bug_cache.json"')
brep('SCAN_SINCE = "2026-10-13"             # 万圣 D0=10-16', 'SCAN_SINCE = "2026-11-10"             # 黑五 D0=11-13')
s0 = b.index("STRONG = {"); s1 = b.index("}", s0) + 1
b = b[:s0] + '''STRONG = {
    "黑五": "黑五通用", "black friday": "黑五通用", "blackfriday": "黑五通用", "чёрная пятница": "黑五通用",
    "черная пятница": "黑五通用", "чорна п'ятниця": "黑五通用", "黑金": "黑五通用", "鉴藏册": "黑五通用",
}''' + b[s1:]
brep('"夜玫瑰": "英雄(夜玫瑰)", "哈妮": "英雄(哈妮)", "露娜": "英雄(露娜)", "阿迪娜": "英雄(阿迪娜)",',
     '"艾琳娜": "英雄(艾琳娜)", "克里斯塔尔": "英雄(克里斯塔尔)", "爱莉希雅": "英雄(爱莉希雅)", "星璃": "英雄(星璃)",\n'
     '    "挖孔": "深渊探宝", "深渊探宝": "深渊探宝", "老虎机": "星璃老虎机", "省省卡": "省省卡", "集卡": "集卡册",')
brep('"周卡": "节日周卡", "每日礼包": "每日礼包", "挚礼": "万圣挚礼",', '"周卡": "节日周卡", "每日礼包": "每日礼包",')
brep('"拜访": "拜访礼包", "门头": "拜访礼包", "邀请函": "万圣之约", "动态表情": "动态表情",',
     '"拜访": "拜访礼包", "门头": "拜访礼包", "动态表情": "动态表情",')
brep('HERO_WORDS = {"夜玫瑰", "哈妮", "露娜", "阿迪娜"}', 'HERO_WORDS = {"艾琳娜", "克里斯塔尔", "爱莉希雅", "星璃"}')
brep('HERO_MODS = {"英雄(夜玫瑰)", "英雄(哈妮)", "英雄(露娜)", "英雄(阿迪娜)"}',
     'HERO_MODS = {"英雄(艾琳娜)", "英雄(克里斯塔尔)", "英雄(爱莉希雅)", "英雄(星璃)"}')
brep('''                   "黑五", "black friday", "感恩节", "圣诞", "christmas"]''',
     '''                   "万圣", "halloween", "南瓜", "圣诞", "christmas"]''')
f0 = b.index("FALLBACK_MODULES = {n: n for n in ["); f1 = b.index("]}", f0) + 2
b = b[:f0] + '''FALLBACK_MODULES = {n: n for n in [
    "黑五福箱", "福箱通行证", "黑五珍宝集市", "黑五累充", "黑五每日礼包", "黑五酒馆", "许愿池", "黑五预购",
    "航海之路", "巡航通行证", "巡航珍宝集市", "星海拼图", "航海累充", "每日豪礼", "限时抢购", "黑五省省卡",
    "深渊探宝", "黑五之约", "黑天鹅典藏", "秋林宁芙典藏", "金秋黑金鉴藏册",
]}''' + b[f1:]
brep("专有词（万圣/halloween/хэллоуин/南瓜/亡灵花）或含", "专有词（黑五/black friday/чёрная пятница/黑金/鉴藏册）或含")
io.open(BUG_DST, "w", encoding="utf-8", newline="\n").write(b)
bl = [(i + 1, l.strip()[:100]) for i, l in enumerate(b.splitlines()) if "万圣" in l]
print(f"写出 {BUG_DST}；残留含「万圣」行 {len(bl)} 条：")
for ln, s in bl:
    print(f"  {ln}: {s}")

# 往期缓存：复制万圣那份（周年/马戏/深海/世界杯 已收官，数据不变），首跑只查万圣
ca = os.path.join(HERE, "_prev_modcmp_cache_halloween.json")
cb = os.path.join(HERE, "_prev_modcmp_cache_blackfriday.json")
if not os.path.exists(cb):
    shutil.copyfile(ca, cb)
    print("已复制往期缓存 →", cb)
