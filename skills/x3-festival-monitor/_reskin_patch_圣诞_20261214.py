# -*- coding: utf-8 -*-
"""2026-12-14 圣诞日报换皮补丁：x3_blackfriday_daily.py → x3_xmas_daily.py（对比侧＝黑五）。
范本＝_reskin_patch_黑五_20261113.py。每条替换断言 count==1，模板漂了当场报错。
跑法：python _reskin_patch_圣诞_20261214.py   （幂等：每次从黑五脚本重新生成）
黑五生成脚本已带 11-18 流水 / 12-01 同时长对比 / 原子写，本补丁只换节日相关部分。
"""
import io, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "x3_blackfriday_daily.py")
DST = os.path.join(HERE, "x3_xmas_daily.py")
BUG_SRC = os.path.join(HERE, "_blackfriday_bug_digest.py")
BUG_DST = os.path.join(HERE, "_xmas_bug_digest.py")
GT = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_整体回归_20261208\gt.json"

t = io.open(SRC, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global t
    n = t.count(old)
    assert n == cnt, f"期望 {cnt} 处，实际 {n} 处：{old[:80]!r}"
    t = t.replace(old, new)


def cut(start_anchor, end_anchor, new):
    global t
    assert t.count(start_anchor) == 1, start_anchor
    assert t.count(end_anchor) == 1, end_anchor
    a = t.index(start_anchor); b = t.index(end_anchor)
    assert a < b
    t = t[:a] + new + t[b:]


def grab(pattern):
    """从黑五脚本里原样抠一段定义（万圣常量要留给往期侧用）。"""
    m = re.search(pattern, t, re.S)
    assert m, pattern
    return m.group(0)


# ---------- 黑五（对比侧）口径＝黑五整体回归 gt.json：218 包 + 模块 ----------
g = json.load(io.open(GT, encoding="utf-8"))
bf_pm = g["pack_module"]
assert len(bf_pm) == 218, len(bf_pm)
bf_ids = sorted(bf_pm, key=int)
bf_pm_lit = "{\n" + "\n".join(
    "    " + ", ".join(f'"{p}": "{bf_pm[p]}"' for p in bf_ids[i:i + 6]) + ","
    for i in range(0, len(bf_ids), 6)) + "\n}"

# 往期侧要保留的常量（原样搬）
BF_SERVERS_DEF = grab(r'_BF_SERVERS = \("[^)]*"\)')
HW_SERVERS_DEF = grab(r'_HW_SERVERS_102 = \((?:\s*"[^"]*")+\)')
ANNIV_SERVERS_DEF = grab(r'_ANNIV_SERVERS = \((?:\s*"[^"]*")+\)')
HW_PM_DEF = grab(r'_HW_PACK_MODULE = \{.*?\n\}')
EXCLUDE_DEF = grab(r'EXCLUDE_PACKS = \{.*?\| \{f"49200\{i:02d\}" for i in range\(0, 100\)\}')

XM_SERVERS = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
              "1900,1910,1930,1960,1980,2000,2050,2060,2100,2110,2140,2190,2200,2240,2280,2290,2320,2360,2370,2400,"
              "2430,2440,2470,2480,2510,2520,2550,2560,2590,2600,2650,2660,2680,2700,2730,2740,2750,2760,2770,2780,"
              "2790,2800,2810,2820,2830,2840,2850,2860,2870,2880,2890,2900,2910,2920,2930,2940,2950,2960,2970,2980,"
              "2990,3000,3010,3020,3030,3040,3050,3060,3070,3080,3090,3100")
assert len(XM_SERVERS.split(",")) == 92

CONFIG = '''# ============ 配置 ============
DATASOURCE = "TRINO_HF"
FESTIVAL_NAME = "圣诞"
# 圣诞 = 21 天三周：W1 12-14~12-20（福箱/福箱通行证/集市/酒馆/许愿池/倒数日历/累充/幸运转盘/大富翁P1/凌霜换装/折扣券12-18）·
#   W2 12-21~12-27（挖孔·极地冰海/礼物工坊/星辉礼堡/小红帽典藏/大富翁P2/抢购P2 12-24/双倍券 12-24~30/纪念册S1 12-24）·
#   W3 12-28~01-03（异族大富翁/打飞艇/猜酒杯/抢购P3/跨年折扣）。挚礼累充·每日礼包·预购·鉴藏册全程。
#   排期＝KB\\产出-数值设计\\X3_12月圣诞节\\iGame主批提单清单_草稿_20261211.md。
#   D0 口径：2026-12-14 00:00 UTC = 12-14 08:00 北京 → UTC 日切后 D0=12-14。由 x3_blackfriday_daily.py 用 _reskin_patch_圣诞_20261214.py 生成，别手改本文件。
FESTIVAL_D0 = "2026-12-14"
FESTIVAL_END_TS = "2027-01-04 08:00:00"  # 窗口 12-14 08:00 -> 01-04 08:00 北京（D0-D20，W3 收在 01-03 UTC 24:00）
FEST_TIME_GUARD = f"o.created_at < TIMESTAMP '{FESTIVAL_END_TS}'"
# 基线 = UTC 12-07~12-13（黑五 12-07 08:00 北京=12-07 00:00 UTC 收，基线不跨进黑五；7 天纯空窗）。
BASELINE_START = "2026-12-07"
BASELINE_END = "2026-12-13"
# 服段：
# - 主报告(圣诞) = iGame W1 单 15784~15800 同一份 92 服清单（12-14 iGame 列表实读）；最年轻 3100 首单 11-09 → 12-14 时 D35，全是成熟服。
# - 对比侧(黑五) = 黑五 W1 93 服（黑五整体回归主口径，x3_blackfriday_daily._BF_SERVERS）。92 vs 93 服，绝对值不可比、只比比率。
_XM_SERVERS = ("%s")
%s
%s
%s
SERVER_FILTER = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_XM_SERVERS})"         # 圣诞 92 服
SERVER_FILTER_VAL = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_BF_SERVERS})"     # 对比侧黑五 93 服
N_SERVERS = len(_XM_SERVERS.split(","))
SERVER_LABEL = (f"【UTC 日切】圣诞 {N_SERVERS} 服(iGame W1 单同一份服清单，全部 D35+)；"
                "对比侧黑五 93 服(回归主口径)，服数不同->绝对值不可比、仅比率可比")
BASELINE_HOURLY_DAYS = 3
OUTPUT_DIR = r"C:\\ADHD_agent\\KB\\产出-数据分析\\节日日报_实时"
os.makedirs(OUTPUT_DIR, exist_ok=True)
DEMO_PUBLISH = False   # 推 demo 站要用户点头后再开

# === 节日礼包口径：从配置表读（真源 = x3-project origin/dev_festival:gdconfig/tsv/，⛔不读老仓 C:\\x3\\gdconfig）===
GDCONFIG_TSV = r"C:\\x3-project\\gdconfig\\tsv"
GDCONFIG_GIT = r"C:\\x3-project\\.git"
GDCONFIG_REF = "origin/dev_festival"   # 圣诞内容在 df；入口 ps1 先 fetch，脚本只 git show
# 圣诞累充白名单（2026-12-14 origin/dev_festival 15797ac3fc8 实测）：10072154 圣诞累充 = 10072147 挚礼 = 10072155 每日豪礼，同一份 215 包。
RECHARGE_ACTV_ID = "10072154"
# 白名单若混进非节日包，沿用黑五的剔除名单（金海/海誓/誓约）；12-14 实测 215 包里没有这几类。
%s
# 白名单外但属圣诞的包：双倍券专区 103741 原位改圣诞包装（12-24~30，iGame 单待重提），独立付费 SKU 不在白名单。
COUPON_PACK_IDS = [str(i) for i in range(3740001, 3740020)]
ALWAYS_INCLUDE_PACKS = [*COUPON_PACK_IDS]

# PackType → 模块名（往期对比侧兜底用；圣诞本期全部走 XM_OVERRIDE，漏映射的进「其他节日礼包」不丢）
PACKTYPE_MODULE = {
    "11": "付费连锁", "15": "抽奖券锚点", "16": "礼包",
    "18": "通行证", "26": "成就礼包", "29": "BP基金", "3": "常规礼包", "7": "每日特惠", "1": "皮肤礼包",
}
HW_UNMAPPED_MODULE = "其他节日礼包"
_R = lambda a, b: [str(i) for i in range(a, b + 1)]
# 圣诞 215+19 包逐一归模块（12-14 按 AO → ChainPack/BattlePass/ActvPack/ContentID 反查；模块名＝玩家可见名·形式）
XM_OVERRIDE = {
    **dict.fromkeys(COUPON_PACK_IDS, "双倍券礼包"),                                       # 103741（W2 12-24~30）
    # W1 圣诞福箱（10072142）：连锁 ChainPack 5111 付费档 / 圣诞钥匙锚点
    **dict.fromkeys(["5826522", "5826524", "5826526", "5826528", "5826530", "5826532"], "圣诞福箱·连锁"),
    **dict.fromkeys(_R(5826579, 5826583), "圣诞福箱·钥匙锚点"),
    **dict.fromkeys(_R(5826534, 5826535), "福箱通行证"),                                   # 10072143
    "5826536": "许愿池",                                                                   # 10072146
    "5826537": "圣诞预购",                                                                 # 10072148 D0 $99.99
    **dict.fromkeys(_R(5826541, 5826545), "圣诞每日礼包"),                                 # 10072149
    # 限时抢购 P1 10072150（12-18~19 单已撤）/ P2 10072160（12-24~25）/ P3 10072161（12-31~01-01）
    **dict.fromkeys(_R(5826547, 5826554) + _R(5826585, 5826592) + _R(5826594, 5826601), "限时抢购"),
    # 普通大富翁（航海之路 P1/P2/P3 共用 ChainPack 5113）
    **dict.fromkeys(["5826559", "5826561", "5826563", "5826565", "5826567", "5826569"], "航海之路·罗盘连锁"),
    **dict.fromkeys(_R(5826571, 5826572) + _R(5826625, 5826626) + _R(5826633, 5826634), "巡航通行证"),
    **dict.fromkeys(_R(5826573, 5826578) + _R(5826619, 5826624) + _R(5826627, 5826632), "航海之路·成就礼包"),
    **dict.fromkeys(_R(5826555, 5826557), "航海之路·存钱罐"),
    # W3 异族大富翁·圣夜猎雪（10072421 ChainPack 970 / 通行证 10072422）
    **dict.fromkeys(_R(5826651, 5826654), "圣夜猎雪·连锁"),
    **dict.fromkeys(_R(5826655, 5826660), "圣夜猎雪·成就礼包"),
    **dict.fromkeys(_R(5826661, 5826662), "圣夜通行证"),
    # W2 挖孔·极地冰海（10072162 主活动复用 208501-07 直售 / 13701-05 铲锚点 / 208531-33 储蓄罐；成就 5826602-616；通行证 10072163）
    **dict.fromkeys(_R(13701, 13705) + _R(208501, 208507) + _R(208531, 208533) + _R(5826602, 5826616), "极地冰海(挖孔)"),
    **dict.fromkeys(_R(5826617, 5826618), "极地冰海通行证"),
    # W2 星辉礼堡（战车抽奖）
    **dict.fromkeys(_R(2026401, 2026411), "星辉礼堡"),
    # W2 圣诞礼物工坊（10072201~208；照钓鱼大师）：补给/特权/冲刺/每日特惠/成就/存钱罐 + 工坊战令
    **dict.fromkeys(_R(4905001, 4905008) + ["4905010", "4905011", "4905013", "4905015", "4905017"]
                    + _R(4905018, 4905029) + ["4905031"] + _R(4905049, 4905055), "圣诞礼物工坊"),
    **dict.fromkeys(_R(4905047, 4905048), "工坊战令"),
    # W1 圣诞幸运转盘（小额随机，150901）
    **dict.fromkeys(_R(5090002, 5090006) + _R(5090008, 5090012) + _R(5090014, 5090018)
                    + _R(5090020, 5090024) + _R(5090026, 5090030), "圣诞幸运转盘"),
    # 圣夜永冬鉴藏册（10072301 全程）
    **dict.fromkeys(_R(2081101, 2081106), "圣夜永冬鉴藏册"),
    # 换装直购：凌霜·圣夜松翠（106154 W1）/ 爱莉希雅·冰蓝银霜（106156，12-11 暂不上）
    "2081008": "圣夜松翠换装(凌霜)", "2081012": "冰蓝银霜换装(爱莉希雅)",
    # W2 糖杖小红帽典藏阶梯（106157 ChainPack 914）
    **dict.fromkeys(["19454", "19455", "19456"], "糖杖小红帽典藏(弗莱彻)"),
    # 圣夜纪念册 S1（10072431 锚点/触发/纪念卡特惠，12-24 起）+ 圣夜纪念令（10072432）
    **dict.fromkeys(_R(5826671, 5826680), "圣夜纪念册S1"),
    **dict.fromkeys(_R(5826681, 5826682), "圣夜纪念令"),
}
# 圣诞累充/挚礼/珍宝集市/酒馆/倒数日历/每日豪礼/星海拼图 本身无付费包（累充/钻石/免费），不成模块。

# 黑五（对比侧 BENCHMARK + PREV_FESTS）逐包模块＝黑五整体回归 gt.json.pack_module（218 包，含团购/港湾之夜补圈）
_BF_PACK_MODULE = %s
_BF_PACK_IDS = list(_BF_PACK_MODULE)
_BF_END_TS = "2026-12-07 08:00:00"

# 万圣（往期侧）逐包模块＝万圣回归 FINAL gt.json.pack_module（139 包）
%s
_HW_PACK_IDS = list(_HW_PACK_MODULE)
_HW_END_TS = "2026-11-07 08:00:00"

''' % (XM_SERVERS, BF_SERVERS_DEF, HW_SERVERS_DEF, ANNIV_SERVERS_DEF, EXCLUDE_DEF, bf_pm_lit, HW_PM_DEF)

cut("# ============ 配置 ============", "# ===== 往期（周年/马戏/深海）逐包模块归类", CONFIG)

cut("# 合并表：黑五优先", "# 周年庆（对比侧 BENCHMARK）礼包全集",
    '''# 合并表：圣诞优先（共用 ID 如 208501/13701/3740001 在本期显示圣诞名）；往期侧走各自 over 保持原名
PACK_OVERRIDE = {**LEGACY_OVERRIDE, **_HW_PACK_MODULE, **_BF_PACK_MODULE, **XM_OVERRIDE}
# 配置读不到时的兜底快照（= XM_OVERRIDE 的全部包，即 2026-12-14 df 10072154 白名单 215 包 + 双倍券 19 包）
FALLBACK_PACK_IDS = sorted(XM_OVERRIDE, key=int)

''')

rep("pack_module[pid] = HW_UNMAPPED_MODULE   # 黑五本期", "pack_module[pid] = HW_UNMAPPED_MODULE   # 圣诞本期")

# 配色：黑五本期块换成圣诞本期（同位模块与黑五同色）
cut("    # 黑五本期模块（同位模块与万圣同色：实线本期·虚线往期）", '    "常规礼包": "#00d4aa", "每日特惠": "#818cf8", "其他": "#8892a4",',
    '''    # 黑五（对比侧）模块
    "黑五福箱·连锁": "#6c63ff", "黑五福箱·钥匙锚点": "#ffd166", "黑五每日礼包": "#f472b6", "黑五预购": "#facc15",
    "黑五省省卡": "#34d399", "深渊探宝(挖孔)": "#0ea5e9", "深渊探宝通行证": "#22d3ee",
    "黑天鹅典藏(克里斯塔尔)": "#ec4899", "秋林宁芙典藏(爱莉希雅)": "#d946ef", "3735黑五特惠": "#ef4444",
    "星璃老虎机·连锁": "#a78bfa", "星璃老虎机·锚点": "#ddd6fe", "星璃老虎机通行证": "#c4b5fd", "黑五之约": "#fb7185",
    "黑金鉴藏册": "#eab308", "黑金至尊直购": "#f43f5e", "黑五团购": "#f97316", "港湾之夜·宴席": "#94a3b8",
    # 圣诞本期模块（同位模块与黑五同色：实线本期·虚线往期）
    "圣诞福箱·连锁": "#6c63ff", "圣诞福箱·钥匙锚点": "#ffd166", "圣诞每日礼包": "#f472b6", "圣诞预购": "#facc15",
    "极地冰海(挖孔)": "#0ea5e9", "极地冰海通行证": "#22d3ee", "糖杖小红帽典藏(弗莱彻)": "#ec4899",
    "圣夜永冬鉴藏册": "#eab308", "圣夜松翠换装(凌霜)": "#10b981", "冰蓝银霜换装(爱莉希雅)": "#93c5fd",
    "圣诞幸运转盘": "#34d399", "星辉礼堡": "#a78bfa", "圣诞礼物工坊": "#f59e0b", "工坊战令": "#fcd34d",
    "圣夜猎雪·连锁": "#2dd4bf", "圣夜猎雪·成就礼包": "#5eead4", "圣夜通行证": "#99f6e4",
    "圣夜纪念册S1": "#fb7185", "圣夜纪念令": "#fda4af",
''')

# 对比基准块：黑五
cut("# 上期节日对比基准 = 万圣节", "# 往期马戏节（PREV_FESTS 同比用",
    '''# 上期节日对比基准 = 黑五（93 服，11-13 08:00 北京按时开场；分时/同比/快评按「开场后小时数」对齐，见 BENCHMARK_LAUNCH_TS）
BENCHMARK_NAME = "黑五"
BENCHMARK_D0 = "2026-11-13"
BENCHMARK_DAYS = 24   # 黑五 D0-D23
BENCHMARK_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _BF_PACK_IDS) + ")"
                       f" AND o.created_at < TIMESTAMP '{_BF_END_TS}')")
# 万圣往期谓词（PREV_FESTS 用）
_HW_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _HW_PACK_IDS) + ")"
                 f" AND o.created_at < TIMESTAMP '{_HW_END_TS}')")
# 周年庆往期谓词（PREV_FESTS 用）
_ANNIV_FEST_PRED = ("(o.iap_id IN (" + ",".join(f"'{p}'" for p in _ANNIV_PACK_IDS) + ")"
                    f" AND o.created_at < TIMESTAMP '{_ANNIV_END_TS}')")
# 同比快评：本期模块 → 黑五同位模块（同名自动对，异名走这里）
VERDICT_PAIRS = {
    "圣诞福箱·连锁": "黑五福箱·连锁", "圣诞福箱·钥匙锚点": "黑五福箱·钥匙锚点",
    "圣诞每日礼包": "黑五每日礼包", "圣诞预购": "黑五预购",
    "极地冰海(挖孔)": "深渊探宝(挖孔)", "极地冰海通行证": "深渊探宝通行证",
    "糖杖小红帽典藏(弗莱彻)": "黑天鹅典藏(克里斯塔尔)", "圣夜永冬鉴藏册": "黑金鉴藏册",
    "圣夜松翠换装(凌霜)": "黑金至尊直购", "圣诞礼物工坊": "钓鱼大师",
    "圣夜猎雪·连锁": "航海之路·罗盘连锁", "圣夜猎雪·成就礼包": "航海之路·成就礼包", "圣夜通行证": "巡航通行证",
}
''')

cut('LAUNCH_TS = "2026-11-13 08:00:00"', "\n\ndef query(sql",
    '''# 圣诞：iGame W1 单 15784~15800 startTime 12-14 00:00 UTC，12-14 上午已是「上线中」(status 5)，92 服 deploy success。
#   15794 限时抢购第1轮、15798 贯穿每日礼包已撤回（每日礼包改 15800 只排 W1）。
LAUNCH_TS = "2026-12-14 08:00:00"            # 北京时间（数仓 created_at 同为北京时间）；首笔成交时刻待数仓到数后复核
BENCHMARK_LAUNCH_TS = "2026-11-13 08:00:00"  # 黑五：11-13 08:01:07 北京转上线中，按时开场
# 开场后的事件（分时图竖线标注）：(北京时间, 文案)
LAUNCH_EVENTS = [
    ("2026-12-18 08:00:00", "折扣券第1轮"),
    ("2026-12-21 08:00:00", "W2 挖孔·工坊·小红帽·大富翁P2"),
    ("2026-12-24 08:00:00", "双倍券·抢购P2·纪念册S1"),
    ("2026-12-28 08:00:00", "W3 异族大富翁"),
    ("2026-12-31 08:00:00", "抢购P3·跨年折扣"),
]
# 报告顶部口径栏（12-14 定：沿用黑五先例，对比侧换成黑五）
KOUJING_HTML = \'\'\'  <div class="section"><div class="section-title">口径（12-14 定，沿用黑五先例）</div>
    <div class="verdict-box" style="font-size:12px;line-height:1.8">
      <div>· <b>对齐方式</b>：圣诞 92 服（iGame W1 单同一份服清单，全部 D35+）对黑五 93 服；按<b>开场后同等小时</b>对齐（圣诞 12-14 08:00 北京开场 ↔ 黑五 11-13 08:00）。服数不同，绝对金额不可比，只比比率（ARPC、付费率、ARPU、ARPPU）。</div>
      <div>· <b>节日包</b>：圣诞累充 10072154 白名单（215 包，与挚礼 10072147 同一份），另纳入双倍券专区 3740001~019。黑五侧用整体回归的 218 包（含团购、港湾之夜补圈）。</div>
      <div>· <b>联盟总动员</b>（远航赛）不算节日收入。<b>圣诞预购</b> 5826537 算节日，单列模块。</div>
      <div>· <b>复用包</b>（挖孔直售 208501~507、铲锚点 13701~705、储蓄罐 208531~533、双倍券）跨节日靠时间窗分账。</div>
      <div>· 挖孔、工坊、星辉礼堡、小红帽 W2 开，异族大富翁 W3 开，纪念册 S1 12-24 开；这些模块已预先挂好，没开之前为 $0。ARPU / 付费率的分母都是服段内总付费人数。</div>
    </div></div>
\'\'\'
# 已知事件（报告「关注点」上方标注）
KNOWN_EVENTS = [
    ("2026-12-14", "限时抢购第1轮（15794）与贯穿每日礼包（15798）的 iGame 单已撤回；每日礼包只排了 W1（15800），W2/W3 要另提。双倍券 15765/15766 也已撤回，12-24 前要重提。"),
    ("2026-12-14", "冰蓝银霜换装 106156 暂不上（12-11 定），该模块为 $0 属正常。"),
]''')

# ---------- 头部 ----------
rep('"""X3 黑五收入日监控 — 全天页签 HTML 日报（2026-11-13 由 _reskin_patch_黑五_20261113.py 从 x3_halloween_daily.py 生成，对比侧＝万圣，沿用 UTC 日切 + 开场时刻对齐）\n12-01 修老虎机漏登礼包 + 同时长对比（依据 X3_老虎机付费诊断_20261201）',
    '"""X3 圣诞收入日监控 — 全天页签 HTML 日报（2026-12-14 由 _reskin_patch_圣诞_20261214.py 从 x3_blackfriday_daily.py 生成，对比侧＝黑五，沿用 UTC 日切 + 开场时刻对齐）')
rep("import _blackfriday_bug_digest as bugdigest  # 🐞 BUG汇总大页签（Jira 三源，黑五词表；11-13 由万圣版克隆）",
    "import _xmas_bug_digest as bugdigest  # 🐞 BUG汇总大页签（Jira 三源，圣诞词表；12-14 由黑五版克隆）")

# ---------- main() 及模板 ----------
rep('print(f"开场对齐：黑五开场 {LAUNCH_TS}', 'print(f"开场对齐：圣诞开场 {LAUNCH_TS}')
rep('f" vs 万圣 {BENCHMARK_LAUNCH_TS} ~ {bench_cut_ts}")', 'f" vs 黑五 {BENCHMARK_LAUNCH_TS} ~ {bench_cut_ts}")')
rep("口径：UTC 日切 · 黑五 {N_SERVERS} 服 · 累充", "口径：UTC 日切 · 圣诞 {N_SERVERS} 服 · 累充")

# PREV_FESTS：头部插黑五；万圣那项改用字面量
rep('''        {"key": "halloween", "name": "万圣节", "short": "万圣", "d0": BENCHMARK_D0, "days": BENCHMARK_DAYS,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": dict(_HW_PACK_MODULE), "like": {}, "enum_prefixes": []},''',
    '''        {"key": "blackfriday", "name": "黑五", "short": "黑五", "d0": BENCHMARK_D0, "days": BENCHMARK_DAYS,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": dict(_BF_PACK_MODULE), "like": {}, "enum_prefixes": []},
        {"key": "halloween", "name": "万圣节", "short": "万圣", "d0": "2026-10-16", "days": 22,
         "pred": _HW_FEST_PRED, "sf": f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_HW_SERVERS_102})",
         "over": dict(_HW_PACK_MODULE), "like": {}, "enum_prefixes": []},''')
rep('"_prev_modcmp_cache_blackfriday.json"', '"_prev_modcmp_cache_xmas.json"')
rep('_ds = prev_cache.get("halloween")', '_ds = prev_cache.get("blackfriday")')
rep('_blackfriday_user_notes.json（[{date, dn, note}]）', '_xmas_user_notes.json（[{date, dn, note}]）')
rep('"_blackfriday_user_notes.json")', '"_xmas_user_notes.json")')
rep("agent 写入 _blackfriday_user_notes.json 后重渲日报", "agent 写入 _xmas_user_notes.json 后重渲日报")
rep('_anniv_over = PREV_FESTS[0]["over"]   # 万圣侧模块名与往期同比缓存一致（共用 ID 不串成黑五名）',
    '_anniv_over = PREV_FESTS[0]["over"]   # 黑五侧模块名与往期同比缓存一致（共用 ID 不串成圣诞名）')
for old, new in [
    ("（对位万圣·{pm}）</span>\" if pm != m else \"\"", "（对位黑五·{pm}）</span>\" if pm != m else \"\""),
    ("<span class='vpair'>（对位万圣·{pm}）</span>{win_note}：万圣同位开场后同时长 $0，", "<span class='vpair'>（对位黑五·{pm}）</span>{win_note}：黑五同位开场后同时长 $0，"),
    ("：新形式无万圣基准——累计", "：新形式无黑五基准——累计"),
    ('tone = "🟢 整体跑赢万圣同期" if d_all >= 15 else ("🔴 整体跑输万圣同期" if d_all <= -15 else "🟡 整体与万圣同期大体持平")',
     'tone = "🟢 整体跑赢黑五同期" if d_all >= 15 else ("🔴 整体跑输黑五同期" if d_all <= -15 else "🟡 整体与黑五同期大体持平")'),
    ("同比快评 · 开场后 {elapsed_h:.1f}h vs 万圣开场后", "同比快评 · 开场后 {elapsed_h:.1f}h vs 黑五开场后"),
    ("节日流水 <b>${c_fest:,.0f}</b> vs 万圣 <b>", "节日流水 <b>${c_fest:,.0f}</b> vs 黑五 <b>"),
    ("节日付费玩家ARPU <b>${c_arpu:.2f}</b> vs 万圣 <b>", "节日付费玩家ARPU <b>${c_arpu:.2f}</b> vs 黑五 <b>"),
    ("窗口：黑五 {LAUNCH_TS[5:16]}~{cutoff_ts[5:16]} ↔ 万圣 {BENCHMARK_LAUNCH_TS[5:16]}",
     "窗口：圣诞 {LAUNCH_TS[5:16]}~{cutoff_ts[5:16]} ↔ 黑五 {BENCHMARK_LAUNCH_TS[5:16]}"),
    ("服数不同（{N_SERVERS} vs 102）", "服数不同（{N_SERVERS} vs 93）"),
    ("🆕=黑五新增形式", "🆕=圣诞新增形式"),
    ('对齐] 黑五 节日流水', '对齐] 圣诞 节日流水'),
    ('对齐] 万圣 节日流水', '对齐] 黑五 节日流水'),
    ("Jira 三源捞黑五相关单", "Jira 三源捞圣诞相关单"),
    ("Dk = 开场后第 k 个 24h · 黑五 vs 万圣/周年/马戏/深海/世界杯）", "Dk = 开场后第 k 个 24h · 圣诞 vs 黑五/万圣/周年/马戏/深海/世界杯）"),
    ("各期分母 = 各自服段（黑五{N_SERVERS} / 万圣102 / 周年96", "各期分母 = 各自服段（圣诞{N_SERVERS} / 黑五93 / 万圣102 / 周年96"),
    ("「叠加万圣", "「叠加黑五"),
    ("剔除非节日包（金海/海誓/誓约），另纳入双倍券专区和钓鱼大师专属付费包", "另纳入双倍券专区"),
    ("模块按配置块 BF_OVERRIDE 逐包归类", "模块按配置块 XM_OVERRIDE 逐包归类"),
    ("let hrShowBench = true;  // 分时图是否叠加万圣", "let hrShowBench = true;  // 分时图是否叠加黑五"),
    ("// --- 两条 100% 堆叠条：上期(万圣) / 本期(黑五) ---", "// --- 两条 100% 堆叠条：上期(黑五) / 本期(圣诞) ---"),
    ("  {{ key: 'halloween', name: '万圣节', color: '#f97316', dash: [5, 4] }},",
     "  {{ key: 'blackfriday', name: '黑五', color: '#94a3b8', dash: [5, 4] }},\n  {{ key: 'halloween', name: '万圣节', color: '#f97316', dash: [5, 4] }},"),
    ('prev=("万圣节", BENCHMARK_LAUNCH_TS, 3, list(_HW_PACK_IDS)))  # 上一个节日=万圣（10-16 15:46 放行起 3 个整周，口径统一.md §2）',
     'prev=("黑五", BENCHMARK_LAUNCH_TS, 3, list(_BF_PACK_IDS)))  # 上一个节日=黑五（11-13 08:00 起 3 个整周，黑五口径统一.md §2）'),
    ("固定 URL https://demo.tap4fun.com/x3_blackfriday_daily/", "固定 URL https://demo.tap4fun.com/x3_xmas_daily/"),
    ('"--name", "x3_blackfriday_daily", "--login"]', '"--name", "x3_xmas_daily", "--login"]'),
]:
    rep(old, new)
n = t.count("黑五开场 {LAUNCH_TS[5:16]")
if n:
    assert n == 1, n
    t = t.replace("黑五开场 {LAUNCH_TS[5:16]", "圣诞开场 {LAUNCH_TS[5:16]")

io.open(DST, "w", encoding="utf-8", newline="\n").write(t)

left = [(i + 1, l.strip()[:120]) for i, l in enumerate(t.splitlines())
        if ("黑五" in l or "万圣" in l) and i > 700]
print(f"写出 {DST}；main 区残留含 黑五/万圣 的行 {len(left)} 条（应只剩注释/往期侧）：")
for ln, s in left:
    print(f"  {ln}: {s}")

# ---------- BUG 汇总模块 ----------
b = io.open(BUG_SRC, encoding="utf-8").read()


def brep(old, new):
    global b
    assert b.count(old) == 1, old[:60]
    b = b.replace(old, new)


brep('FEST_NAME = "黑五"', 'FEST_NAME = "圣诞"')
brep('FEST_KEY = "黑五"  ', 'FEST_KEY = "圣诞"  ')
brep('FEST_STRIP = "黑五节-"', 'FEST_STRIP = "圣诞节-"')
brep('"_blackfriday_bug_cache.json"', '"_xmas_bug_cache.json"')
s0 = b.index('SCAN_SINCE = "'); s1 = b.index("\n", s0)
b = b[:s0] + 'SCAN_SINCE = "2026-12-11"             # 圣诞 D0=12-14，往前放 3 天（预热/入口类反馈会早于 D0）' + b[s1:]
s0 = b.index("STRONG = {"); s1 = b.index("}", s0) + 1
b = b[:s0] + '''STRONG = {
    "圣诞": "圣诞通用", "christmas": "圣诞通用", "xmas": "圣诞通用", "рождеств": "圣诞通用", "різдв": "圣诞通用",
    "圣夜": "圣诞通用", "鉴藏册": "圣诞通用", "礼物工坊": "圣诞通用", "极地冰海": "圣诞通用", "星辉礼堡": "圣诞通用",
}''' + b[s1:]
brep('"艾琳娜": "英雄(艾琳娜)", "克里斯塔尔": "英雄(克里斯塔尔)", "爱莉希雅": "英雄(爱莉希雅)", "星璃": "英雄(星璃)",\n'
     '    "挖孔": "深渊探宝", "深渊探宝": "深渊探宝", "老虎机": "星璃老虎机", "省省卡": "省省卡", "集卡": "集卡册",',
     '"凌霜": "英雄(凌霜)", "弗莱彻": "英雄(弗莱彻)", "小红帽": "英雄(弗莱彻)", "柳柳": "英雄(柳柳)", "赛米拉": "英雄(赛米拉)",\n'
     '    "挖孔": "极地冰海", "工坊": "礼物工坊", "战车": "星辉礼堡", "转盘": "幸运转盘", "集卡": "集卡册", "纪念册": "纪念册",\n'
     '    "倒数日历": "倒数日历", "折扣券": "折扣券", "双倍券": "双倍券", "换装": "换装",')
brep('HERO_WORDS = {"艾琳娜", "克里斯塔尔", "爱莉希雅", "星璃"}', 'HERO_WORDS = {"凌霜", "弗莱彻", "小红帽", "柳柳", "赛米拉"}')
brep('HERO_MODS = {"英雄(艾琳娜)", "英雄(克里斯塔尔)", "英雄(爱莉希雅)", "英雄(星璃)"}',
     'HERO_MODS = {"英雄(凌霜)", "英雄(弗莱彻)", "英雄(柳柳)", "英雄(赛米拉)"}')
brep('''"万圣", "halloween", "南瓜", "圣诞", "christmas"]''', '''"万圣", "halloween", "南瓜", "黑五", "black friday"]''')
f0 = b.index("FALLBACK_MODULES = {n: n for n in ["); f1 = b.index("]}", f0) + 2
b = b[:f0] + '''FALLBACK_MODULES = {n: n for n in [
    "圣诞福箱", "福箱通行证", "圣诞珍宝集市", "圣诞累充", "圣诞挚礼", "圣诞每日礼包", "圣诞酒馆", "许愿池", "圣诞预购",
    "圣诞倒数日历", "航海之路", "巡航通行证", "巡航珍宝集市", "星海拼图", "航海累充", "每日豪礼", "限时抢购",
    "圣诞幸运转盘", "极地冰海", "圣诞礼物工坊", "星辉礼堡", "糖杖小红帽", "圣夜猎雪", "圣夜纪念册", "圣夜永冬鉴藏册",
]}''' + b[f1:]
brep("专有词（黑五/black friday/чёрная пятница/黑金/鉴藏册）或含", "专有词（圣诞/christmas/рождество/圣夜/鉴藏册/礼物工坊）或含")
io.open(BUG_DST, "w", encoding="utf-8", newline="\n").write(b)
bl = [(i + 1, l.strip()[:100]) for i, l in enumerate(b.splitlines()) if "黑五" in l]
print(f"写出 {BUG_DST}；残留含「黑五」行 {len(bl)} 条：")
for ln, s in bl:
    print(f"  {ln}: {s}")

# 往期缓存：复制黑五那份（万圣/周年/马戏/深海/世界杯 已收官），首跑只查黑五
ca = os.path.join(HERE, "_prev_modcmp_cache_blackfriday.json")
cb = os.path.join(HERE, "_prev_modcmp_cache_xmas.json")
if not os.path.exists(cb):
    shutil.copyfile(ca, cb)
    print("已复制往期缓存 →", cb)
