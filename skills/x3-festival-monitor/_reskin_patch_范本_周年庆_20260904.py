# -*- coding: utf-8 -*-
# ============================================================================
# 【换节日监控脚本 · 补丁范本】2026-09-04 周年庆克隆马戏节时的真脚本，原样留档当下次的模子。
#
# 用法：① cp 上期.py 新期.py  ② 照下面结构改 R(old,new) 列表  ③ 跑本脚本
#      每条 R() 都带 assert count==1，模板漂了会当场炸，不会静默漏改。
#      要改的 12 处清单见 memory/reference_x3_festival_monitor.md「换节日克隆脚本」一节。
#
# ⚠️ 前置：脚本读一个 wl.txt（一行一个 pack id = 累充白名单）。重新生成：
#   cd C:/x3/gdconfig && git show origin/dev:tsv/ActvOnline__ActvOnline.tsv | python -c "
#   import sys,csv
#   rows=list(csv.reader(sys.stdin,delimiter=chr(9)))
#   ci=[i for r in rows[:12] for i,c in enumerate(r) if 'RechargePointPackWhitelist' in c][0]
#   for r in rows:
#       if r and r[0]=='<累充ContentID>':
#           open('wl.txt','w').write(chr(10).join(p for p in r[ci].split('|') if p.strip()))"
# ============================================================================
import json, io, os, sys

P = r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py"
src = io.open(P, encoding="utf-8").read()
reps = []


def R(old, new, cnt=1):
    reps.append((old, new, cnt))


# ---- 服列表 ----
d = json.load(io.open(r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\w1_igame_payload_20260904.json", encoding="utf-8"))
srv = sorted({int(x) for a in d for g in a.get("servers", []) for x in g})
assert len(srv) == 96, len(srv)


def fmt(lst, indent):
    out, chunk = [], 16
    for i in range(0, len(lst), chunk):
        seg = ",".join(str(x) for x in lst[i:i + chunk])
        out.append(seg + ("," if i + chunk < len(lst) else ""))
    body = ('"\n' + " " * indent + '"').join(out)
    return '("' + body + '")'


ANNIV_SRV = fmt(srv, 18)

# ---- 1. docstring / 名称 / 日期 ----
R('"""X3 马戏节收入日监控 — 全天页签 HTML 日报（2026-07-31 克隆 x3_deepsea_daily.py，仅改配置块，沿用 UTC 日切模型）',
  '"""X3 周年庆收入日监控 — 全天页签 HTML 日报（2026-09-04 克隆 x3_circus_daily.py，仅改配置块，沿用 UTC 日切模型）')

R('FESTIVAL_NAME = "马戏节"\n', 'FESTIVAL_NAME = "周年庆"\n')

R('''# 马戏节 = D35+ 老服 87 个一次性铺开的双周节日（W1 开箱/许愿池/累充 breadth / W2 扭蛋机+寻宝+大富翁 depth）。
#   主体 14 天 = UTC 2026-07-31 00:00 → 2026-08-14 00:00（D1\u2013D14 = 7/31\u20138/13），iGame 部署单 14397\u201314415。
#   D0 口径：2026-07-31 00:00 UTC = 07-31 08:00 北京 \u2192 UTC 日切后 D0=07-31、开场 UTC hour=0。
FESTIVAL_D0 = "2026-07-31"''',
  '''# 周年庆 = D35+ 老服 96 个一次性铺开的**四周**节日（W1 09-04 凌霜池/福箱 · W2 09-11 弹珠/星光集结 ·
#   W3 09-18 柳柳池切换 · W4 09-25 挖孔寻宝；节末 10-01）。iGame W1 部署单 14733 起 13 条（96 服）。
#   D0 口径：2026-09-04 00:00 UTC = 09-04 08:00 北京 \u2192 UTC 日切后 D0=09-04、开场 UTC hour=0。
FESTIVAL_D0 = "2026-09-04"''')

old_end = src[src.index('FESTIVAL_END_TS = "2026-08-14'):src.index("# 服段（马戏=固定 87 服")]
new_end = '''FESTIVAL_END_TS = "2026-10-02 08:00:00"  # 周年窗口（09-04 08:00 -> 10-02 08:00 北京 = UTC 9/4 0点 -> 10/2 0点，四周 D0-D27）
FEST_TIME_GUARD = f"o.created_at < TIMESTAMP '{FESTIVAL_END_TS}'"
BASELINE_START = "2026-08-25"       # 基线 10 日（马戏 UTC 8/14 收 -> 8/25~9/3 为周年上线前的常态盘；
BASELINE_END = "2026-09-03"         #   窗口内尼罗滚动 / 航海之路常驻 102804 在跑，属常态盘）
'''
R(old_end, new_end)

# ---- 2. 服段 ----
old_srv = src[src.index("# 服段（马戏=固定 87 服"):src.index("BASELINE_HOURLY_DAYS")]
new_srv = '''# 服段（周年=固定 96 服 D35+ 单段，沿用马戏"全服单段"模型；清单取自 iGame W1 部署单 w1_igame_payload_20260904.json）：
# - 主报告(周年) = D35+ 老服 96 个，server_id 1170-2630 非连续。
# - 对比侧(马戏节) = 87 服 1170-2290 非连续（同为 D35+ 口径）；96 vs 87 服，
#   绝对值（流水/人数）不可比，只可比率（付费率/ARPU/ARPPU）。
_ANNIV_SERVERS = ''' + ANNIV_SRV + '''
_CIRCUS_SERVERS = ("1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1540,1550,1560,1570,1580,"
                   "1590,1600,1610,1620,1630,1640,1650,1660,1670,1680,1690,1700,1710,1720,1730,1740,"
                   "1750,1760,1770,1780,1790,1800,1810,1820,1830,1840,1850,1860,1870,1880,1890,1900,"
                   "1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,"
                   "2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,"
                   "2230,2240,2250,2260,2270,2280,2290")
SERVER_FILTER = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_ANNIV_SERVERS})"        # 周年 96 服（iGame 单实清单）
SERVER_FILTER_VAL = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({_CIRCUS_SERVERS})"   # 对比侧马戏 87 服
SERVER_LABEL = ("【UTC 日切】周年庆 96 服 D35+(server_id 1170-2630 非连续显式清单，取自 iGame W1 部署单)；"
                "对比侧马戏节 87 服(1170-2290)，服数不同->绝对值不可比、仅比率可比")
'''
R(old_srv, new_srv)

# ---- 3. 累充活动 ----
old_rec = src[src.index("# \u26a0\ufe0f 马戏节累充是双份"):src.index("ALWAYS_INCLUDE_PACKS = []")]
new_rec = '''# 周年庆累充是三份：100601 周年累充 + 100602 第二条 + 100604 罗盘累充（绑大富翁 102806）。
#   三行的 RechargePointPackWhitelist 集合相同（2026-09-04 origin/dev 实测 104 包 identical），读一份即可。
#   注：origin/dev(104) 比 origin/dev_festival(99) 多 207104/06/08/10/12 五个「航海之路 常驻罗盘连锁」复用包
#       —— 它们非周年期也常年在卖，会带常驻背景进来；本报表单列成「大富翁罗盘连锁」模块，便于一眼剔看。
RECHARGE_ACTV_ID = "100601"   # 周年庆-累充 ContentID（其 RechargePointPackWhitelist = 周年礼包全集 104 包）
'''
R(old_rec, new_rec)

# ---- 4. PACK_OVERRIDE ----
old_po = src[src.index("PACK_OVERRIDE = {"):src.index("# 配置读不到时的兜底快照")]


def blk(mod, ids, note=""):
    lines = ["    # " + note] if note else []
    cur = "    "
    for i in ids:
        piece = '"%s": "%s", ' % (i, mod)
        if len(cur) + len(piece) > 116:
            lines.append(cur.rstrip())
            cur = "    "
        cur += piece
    lines.append(cur.rstrip())
    return "\n".join(lines) + "\n"


ANNIV = [
    ("每日礼包", ["800015", "800016", "800017", "800018", "800019", "800020", "800021", "800022", "800023", "800024"],
     "周年每日礼包 W1 第1-5日(800015-19) + W3 第1-5日(800020-24)，$4.99x5 档（ActvType29 进度礼包 102995/102997）"),
    ("开箱豪礼连锁", ["211110", "211112", "211114", "211116", "211118"],
     "开箱豪礼连锁（26周年活-连锁礼包1-5，$4.99-$99.99 五档；对位马戏 211036-044 同名模块）"),
    ("钥匙锚点", ["130063", "130064", "130065", "130066", "130067"],
     "周年庆典钥匙快捷锚点 5 档（发 1226 周年庆典券；对位马戏「门票锚点」，走 VERDICT_PAIRS）"),
    ("扭蛋券礼包", ["13042", "13043", "13044"], "扭蛋高级券-道具获取 3 档（$19.99/$49.99/$99.99）"),
    ("航海抽奖券", ["13017", "13018", "13019", "13020", "13039"],
     "航海之路抽奖券-道具获取 5 档（$4.99-$99.99）—— 常驻航海之路复用，马戏无同位"),
    ("大富翁罗盘连锁", ["207104", "207106", "207108", "207110", "207112"],
     "航海之路-连锁礼包2-6 —— 常驻复用包，非周年期也在卖，看模块曲线时可单独剔除"),
    ("寻宝豪礼阶梯", ["81341", "81343", "81345", "81347", "81349"], "寻宝豪礼 档2-6（$4.99-$99.99，发 1228 周年寻宝券）"),
    ("寻宝门票特惠", ["81323", "81324", "81325"], "寻宝门票特惠 1-3（$19.99x3）"),
    ("大富翁成就礼包", ["2801030", "2801031", "2801032", "2801033", "2801034", "2801035",
                   "2801041", "2801042", "2801043", "2801044", "2801045", "2801046",
                   "2801052", "2801053", "2801054", "2801055", "2801056", "2801057",
                   "2801063", "2801064", "2801065", "2801066", "2801067", "2801068"],
     "巡游大富翁成就礼包 四期(W1/W2/W3/W4) x 6 档(10-60圈)，PackType26；合并为一个模块跟马戏 11 档对打"),
    ("巡游通行证", ["130057", "130058", "130059", "130060"],
     "巡游BP：130057/58 = W1W2 凌霜 高级/至尊；130059/60 = W3W4 柳柳 高级/至尊（挂大富翁 102806-09 线）"),
    ("福箱通行证", ["130061", "130062"], "福箱BP：W1-W2 凌霜 高级/至尊（挂福箱开箱 101031 线）"),
    ("星光巡演BP", ["820021", "820022", "820029", "820031", "820032", "820039"],
     "星光集结 W2(820021/22/29) + W4(820031/32/39)：通行票 / 贵宾席位票 / 庆典热潮解锁"),
    ("限时抢购", ["211130", "211131", "211132", "211133", "211143", "211138", "211139", "211140", "211141", "211144"],
     "限时抢购 W1 直购1-5(211130-133+211143) + W3 直购1-5(211138-141+211144) —— 周年新增形式，马戏无同位"),
    ("弹珠直购连锁", ["231602", "231604", "231606", "231608", "231610"],
     "弹弹乐/弹珠-连锁礼包1-5（W2 上线）—— 周年新增形式，马戏无同位"),
    ("装饰礼包", ["211145", "211146", "211147"], "周年装饰特惠 1-3（$19.99x3，ChainPack 714）"),
    ("拜访礼包", ["211142"], "周年拜访门头礼包 $99.99"),
    ("存钱罐", ["280002", "280004", "280005"], "巡游大富翁存钱罐 三档（与马戏同 ID，靠 FEST_TIME_GUARD 时间窗分账）"),
    ("许愿池", ["1002001"], "许愿池（跨节日复用包，靠时间窗分账）"),
    ("节日周卡", ["2026114", "2026115", "2026116", "2026117"], "周年节日周卡 4 档（新建 61002 tier 表）"),
]
body = "\n".join(blk(m, ids, note) for m, ids, note in ANNIV)
circus_part = old_po[old_po.index("    # ===== 马戏节（本期） ====="):]
circus_part = circus_part.replace("# ===== 马戏节（本期） =====",
                                  "# ===== 马戏节（对比侧专用；同名模块自动对位，异名走 VERDICT_PAIRS） =====", 1)
for dead in ['    "280002": "存钱罐", "280004": "存钱罐", "280005": "存钱罐",   # 马戏大富翁存钱罐 三档\n',
             '    "1002001": "许愿池",\n']:
    assert dead in circus_part, dead
    circus_part = circus_part.replace(dead, "")
new_po = "PACK_OVERRIDE = {\n    # ===== 周年庆（本期，104 包 = 累充 100601 白名单）=====\n" + body + circus_part
R(old_po, new_po)

# ---- 5. FALLBACK ----
old_fb = src[src.index("FALLBACK_PACK_IDS = ["):src.index("# USD 收入表达式（X3 口径）")]
wl = [l.strip() for l in io.open(r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\ef64d802-8f54-4868-89ee-f3cafd832476\scratchpad\wl.txt") if l.strip()]
assert len(wl) == 104, len(wl)
lines, cur = [], "    "
for p in wl:
    piece = '"%s", ' % p
    if len(cur) + len(piece) > 100:
        lines.append(cur.rstrip())
        cur = "    "
    cur += piece
lines.append(cur.rstrip().rstrip(","))
new_fb = ("# 配置读不到时的兜底快照（= 2026-09-04 origin/dev ActvOnline 100601 白名单全量 104 包，"
          "与 100602/100604 完全相同）\nFALLBACK_PACK_IDS = [\n" + "\n".join(lines) + "\n]\n\n")
R(src[src.index("# 配置读不到时的兜底快照"):src.index("# USD 收入表达式（X3 口径）")], new_fb)
reps = [r for r in reps if r[0] != old_fb]

# ---- 6. 配色 ----
R('''    "开箱豪礼连锁": "#6c63ff", "门票锚点": "#ffd166", "扭蛋券礼包": "#f59e0b",''',
  '''    "开箱豪礼连锁": "#6c63ff", "钥匙锚点": "#ffd166", "门票锚点": "#ffd166", "扭蛋券礼包": "#f59e0b",
    "限时抢购": "#ef4444", "弹珠直购连锁": "#a78bfa", "航海抽奖券": "#7dd3fc",''')

# ---- 7. BENCHMARK ----
old_bm = src[src.index("# 上期节日首日对比基准（深海节 D0=2026-07-03"):src.index("LAUNCH_HOUR = 0")]
new_bm = '''# 上期节日首日对比基准（马戏节 D0=2026-07-31，87 服 D35+ = 周年的直接前代，同为 D35+ 老服铺开口径）
# 两节日均 北京08:00=UTC00:00 开场，对比按"已跑小时数"对齐
BENCHMARK_NAME = "马戏节"
BENCHMARK_D0 = "2026-07-31"
# 马戏节礼包判定（= 马戏累充 100599 白名单 61 包显式 IN 清单；马戏窗口 7/31-8/13 与周年窗口 9/4+ 不重叠，
#  共用的 1002001 / 280002・280004・280005 不会双计）
_CIRCUS_PACKS = ("'13025','13026','13027','13028','13029','13030','13031','13032','13033','13034','13035',"
                 "'13036','13037','13038','81302','81303','81304','81305','81306','81320','81321','81322',"
                 "'130047','130048','130051','130052','211032','211033','211034','211036','211038','211040',"
                 "'211042','211044','211046','280002','280004','280005','800010','800011','800012','800013',"
                 "'800014','820011','820012','1002001','2026101','2026102','2026103','2026104','2801012',"
                 "'2801013','2801014','2801015','2801016','2801017','2801018','2801019','2801020','2801021',"
                 "'2801022'")
BENCHMARK_FEST_PRED = f"(o.iap_id IN ({_CIRCUS_PACKS}))"
'''
R(old_bm, new_bm)
R('LAUNCH_HOUR = 0  # 两节日开场时点（UTC 小时）：马戏&深海均 北京08:00=UTC00:00 开场，UTC 日切后落在 0 时',
  'LAUNCH_HOUR = 0  # 两节日开场时点（UTC 小时）：周年&马戏均 北京08:00=UTC00:00 开场，UTC 日切后落在 0 时')

# ---- 8. 页脚口径行 ----
R("口径：UTC 日切 · 马戏节 87 服 D35+(1170\u20132290) · 累充 {RECHARGE_ACTV_ID}。",
  "口径：UTC 日切 · 周年庆 96 服 D35+(1170-2630) · 累充 {RECHARGE_ACTV_ID}。")

# ---- 9. PREV_FESTS 加马戏 + 快评基准换马戏 ----
R('''    PREV_FESTS = [
        {"key": "deepsea", "name": "深海节", "short": "深海", "d0": "2026-07-03", "days": 14,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": {}, "like": {}, "enum_prefixes": []},''',
  '''    _circus_ids = [x.strip("'") for x in _CIRCUS_PACKS.replace('"', "").split(",")]
    PREV_FESTS = [
        {"key": "circus", "name": "马戏节", "short": "马戏", "d0": "2026-07-31", "days": 14,
         "pred": BENCHMARK_FEST_PRED, "sf": SERVER_FILTER_VAL,
         "over": {k: PACK_OVERRIDE[k] for k in _circus_ids if k in PACK_OVERRIDE},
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
         "over": {}, "like": {}, "enum_prefixes": []},''')

R('_prev_cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_prev_modcmp_cache.json")',
  '_prev_cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_prev_modcmp_cache_anniv.json")')

R('''    VERDICT_PAIRS = {"开箱豪礼连锁": "转盘连锁", "门票锚点": "藏宝图锚点",
                     "福箱通行证": "深海通行证", "巡游通行证": "航海通行证"}''',
  '''    VERDICT_PAIRS = {"钥匙锚点": "门票锚点"}''')
R('    _ds = prev_cache.get("deepsea")', '    _ds = prev_cache.get("circus")')

R('_notes_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_circus_user_notes.json")',
  '_notes_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_anniv_user_notes.json")')
R("agent 追加进 _circus_user_notes.json（[{date, dn, note}]）", "agent 追加进 _anniv_user_notes.json（[{date, dn, note}]）")
R("agent 写入 _circus_user_notes.json 后重渲日报", "agent 写入 _anniv_user_notes.json 后重渲日报")

# ---- 10. 前端文案 ----
R("服数不同（87 vs 59）绝对金额不可比，本区只比比率。\U0001f195=马戏新增形式，无同位基准。",
  "服数不同（96 vs 87）绝对金额不可比，本区只比比率。\U0001f195=周年新增形式，无同位基准。")
R("整体节日同比 · 大盘四指标（D0 对齐 · 马戏 vs 深海/世界杯/夏日）",
  "整体节日同比 · 大盘四指标（D0 对齐 · 周年 vs 马戏/深海/世界杯）")
R("各期分母 = 各自服段（马戏87 / 深海59 / 世界杯98 / 夏日88 服），比率跨期可比。",
  "各期分母 = 各自服段（周年96 / 马戏87 / 深海59 / 世界杯98 服），比率跨期可比。")
R("跨期服段不同（马戏87 / 深海59 / 世界杯98 / 夏日88 服）",
  "跨期服段不同（周年96 / 马戏87 / 深海59 / 世界杯98 服）")
R("  // --- 两条 100% 堆叠条：上期(深海) / 本期(马戏) ---",
  "  // --- 两条 100% 堆叠条：上期(马戏) / 本期(周年) ---")
R("""  {{ key: 'deepsea', name: '深海节', color: '#38bdf8', dash: [5, 4] }},
  {{ key: 'worldcup', name: '世界杯', color: '#c08a17', dash: [5, 4] }},
  {{ key: 'summer', name: '夏日恋语', color: '#2ea856', dash: [5, 4] }},""",
  """  {{ key: 'circus', name: '马戏节', color: '#fb923c', dash: [5, 4] }},
  {{ key: 'deepsea', name: '深海节', color: '#38bdf8', dash: [5, 4] }},
  {{ key: 'worldcup', name: '世界杯', color: '#c08a17', dash: [5, 4] }},""")

# ---- apply ----
for old, new, cnt in reps:
    n = src.count(old)
    if n != cnt:
        print("!! MISMATCH count=%d expect=%d for:\n%s\n---" % (n, cnt, old[:200]))
        sys.exit(1)
    src = src.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("OK patched %d replacements" % len(reps))
