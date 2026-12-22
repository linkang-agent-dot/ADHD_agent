# -*- coding: utf-8 -*-
"""X3 节日 BUG 钉钉闭环：新节日 BUG → 自动排查出方案 → 机器人私聊发给我 → 我在 Claude Code 对话里定处理方式 → `--decide` 交给后台按方式改 → 改完更新 Jira。

每次运行（计划任务 X3NewBugDingTalk，每天全天每 5 分钟（10-27 由 20 分钟缩短）；10-23 用户定「关了窗口也要盯」）做一轮状态推进，本身几秒就结束；
真正干活的是后台起的无头 claude（cwd=C:\\x3-project，能用项目级 bug-fix skill）。两个槽位各同时只跑一个：
  opus 槽＝X3NEW 研发单；sonnet 槽＝AICS 客服工单（客服群通知）+ 舆情预警（10-23 用户：「AICS 可以用 sonnet 盯」），互不排队。

阶段：new → investigating → proposed（等我回复）→ fixing → done
  - 排查：bug-fix 阶段 1-4，只读不改，输出 ===REPORT=== 块 → 机器人私聊发我（有提醒）
  - 回复：用户 10-20 定「处理方式在对话里解决」——不读钉钉回复（机器人私聊的回复用户 API 读不到）；
    对话里的会话据用户的话跑 `--decide X3NEW-1234 "方案1"`（或直接在会话里按 bug-fix 处理）
  - 修复：按回复执行（配置/代码一律走 MR + 审查合并 + 导表验证），验证完才改 Jira 状态，结果再私聊发我
两个来源，判定口径都照搬节日日报 BUG 汇总（见 FESTIVALS）：
  ① 当前节日相关、未完成的 X3NEW 缺陷单（不限经办人）；
  ② 钉钉群「X3-客服问题反馈专用」里的节日反馈（10-21 加：上游客服机器人判「非bug/转运营」或客服人工贴的问题不会建 X3NEW，
     只扫 Jira 会漏——例：万圣酒馆之战阶段奖励显示已领取 2 人撞、万圣商店卖铲子）。带 X3NEW 单号的消息跳过（走①）。
  ③ 钉钉群「x3 舆情群」的「1090 新舆情」自动预警（10-23 加）：不限节日，一出现先私聊转发原文，再用 sonnet 排查「波及哪些玩法/节日、要找谁」。
     背景：10-23 黑金之海出事 → 玩家集中点修复 → 退回母包 → 万圣入口消失，单看客服单会误判成个例。
  ④ AICS 工单（10-23 加，替代②做主来源）：直接轮询 iGame 客服系统，挑 AI 打了「AI交互/BUG」标签、AI总结判为节日相关的，用 sonnet 排查。
     ②客服群从此**不再入队**，只当复核材料（用户：「AIBUG 群里面的内容作为复核就行」；`--add-cs` 手动入队仍可用）。
     auto-L2 后来建的 X3NEW 描述里有「session <AICS 工单号前 14 位>」，对应 AICS 已在查就跳过，免得一单两查。
首次运行把现有单记为已见，不排查老单。
12-01 加圣诞条目（leader linkang-3a 派）。

用法:
  python x3_bug_dingtalk_loop.py             # 推进一轮（计划任务调用）
  python x3_bug_dingtalk_loop.py --status    # 打印各单阶段
  python x3_bug_dingtalk_loop.py --add X3NEW-1234   # 手动把某单塞进排查队列（只收节日相关单）
  python x3_bug_dingtalk_loop.py --add-cs "2026-10-19 08:21:00"   # 手动把客服群这一时刻起 1 分钟内的节日反馈入队
  python x3_bug_dingtalk_loop.py --decide X3NEW-1234 "方案1"   # 记下处理方式，下一轮后台按此修复
  python x3_bug_dingtalk_loop.py --investigate AICS-6ae0394de94d   # 只报不查的单（AICS/舆情，10-27 起默认）转后台排查
  python x3_bug_dingtalk_loop.py --dry       # 不发钉钉、不起 claude、不写状态
依赖: ~/.jira-auth.json；dws.exe 已登录；claude CLI（订阅授权）。
状态/日志: ~/.x3-bug-loop/  报告归档: KB\\_自动流水\\BUG排查\\
"""
import ctypes, datetime, io, json, os, pathlib, re, subprocess, sys, time
import requests, urllib3

urllib3.disable_warnings()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HOME = pathlib.Path.home()
DIR = HOME / ".x3-bug-loop"; DIR.mkdir(exist_ok=True)
STATE = DIR / "state.json"; LOG = DIR / "loop.log"; LOCK = DIR / "lock"
KB_OUT = pathlib.Path(r"C:\ADHD_agent\KB\_自动流水\BUG排查")
DWS = str(HOME / "bin" / "dws.exe")
# 直接调 claude.exe：经 claude.cmd(cmd.exe) 传多行参数会在第一个换行处截断
CLAUDE = os.path.join(os.environ.get("APPDATA", str(HOME / "AppData/Roaming")), "npm", "node_modules", "@anthropic-ai",
                      "claude-code", "bin", "claude.exe")
CODEX_JS = os.path.join(os.environ.get("APPDATA", str(HOME / "AppData/Roaming")), "npm", "node_modules", "@openai",
                        "codex", "bin", "codex.js")
# codex 兜底时加在提示最前：它没有 Claude 的项目 skill / memory 自动加载，路径给全
CODEX_PREFIX = ("（你是 Codex，替没额度的 Claude 跑这一单。文中说的「bug-fix skill」= 先读 "
                r"C:\x3-project\.claude\skills\bug-fix\SKILL.md 照做；「memory」= C:\Users\linkang\.claude\projects\C--Users-linkang\memory\ 下同名 .md；"
                "远航赛相关先读 KB\\产出-数据分析\\X3_公会远航赛_灰度监控_20261029\\ 下最新 README。"
                "输出格式块（===REPORT=== / ===RESULT=== … ===END===）必须原样给出。）\n\n")
REPO = r"C:\x3-project"
ROBOT = "dingjmwomovvvles2xfc"
DING_USER = "6469094858846336"            # 林康 钉钉 userId
CS_GROUP = "cidTFAF1g46ePAC830nNHb/Vw=="  # 钉钉群「X3-客服问题反馈专用」（用户身份 dws 可读）
YQ_GROUP = "cidCHXNyAzmv1My7yOEXZAKaw=="  # 钉钉群「x3 舆情群」（自动预警发送人=消息通知；人工消息加密读不到）
SONNET_SRC = ("aics", "cs", "yq")         # 这些来源用 sonnet 排查、走 sonnet 槽
# 10-27 用户：「机器人太慢了，不用查具体BUG，先给我报有这个问题」⇒ 入队即私聊报警；这些来源只报不查，
# 要查在对话里说，跑 `--investigate <单号>`。X3NEW 仍自动出方案（报警照发）。
ALERT_ONLY_SRC = ("aics", "cs", "yq")
ARK = "https://webgw-cn.tap4fun.com/ark"  # iGame 网关；AICS 工单列表 POST /ticket/all/page，消息 GET /ticket-chat/ticket-message-all（10-23 从 igame 前端 js 翻出来的）
JIRA = "https://jira.tap4fun.com"
BUG_TYPES = {"缺陷/故障", "BUG", "Bug"}

# ---- 「节日相关 BUG」判定：照搬节日日报 BUG 汇总（skills\x3-festival-monitor\_anniv_bug_digest.py）的口径 ----
# 只扫 X3NEW 研发单：AI 客服单/CS 客诉单是 X3NEW 的上游原始单（auto-L2 会据此建 X3NEW），全排会重复烧 token。
# 新节日=在 FESTIVALS 里加一项：since=D0 往前 3 天；cfg_kw=ActvOnline 里圈本节日行的关键词（模块名自动从配置读）；
# strong=节日专有词（命中=确证，含客服单常见俄/乌/日文）；heroes=本节日池子英雄（只靠英雄名命中=多半是英雄自身 bug，跳过）。
# 10-27 起模块表每天自动扫（同 GroupId 扩展 + 14 语种活动名，见 festival_modules）；MODULE_ALIAS 只需手补道具名/玩家口语叫法。
FESTIVALS = [
    {"name": "万圣", "since": "2026-10-13", "until": "2026-11-09", "cfg_kw": "万圣",
     "strong": ["万圣", "halloween", "хэллоуин", "хелловін", "гелловін", "ハロウィン", "南瓜", "pumpkin"],
     "heroes": ["夜玫瑰", "阿迪娜", "哈妮", "露娜"]},
    # 11-16 补：万圣 11-09 下线后没人加黑五 ⇒ 黑五期间 BUG 全被 OTHER_FESTIVALS 当「别的节日」滤掉，用户一条没收到。
    # cfg_kw「黑五」靠行名圈 + 同 GroupId(168 黑五 / 173 巡航) 带进来（航海之路/巡航通行证/星海拼图/金秋黑金鉴藏册等）。
    {"name": "黑五", "since": "2026-11-10", "until": "2026-12-10", "cfg_kw": "黑五",
     "strong": ["黑五", "black friday", "чёрная пятница", "черная пятница", "чорна п'ятниця", "schwarzer freitag",
                "感恩", "thanksgiving", "黑金", "鉴藏册", "集卡册", "金秋", "巡航", "星海拼图", "深渊探宝", "省省卡",
                "老虎机", "多倍券", "双倍券", "钓鱼大师"],
     "heroes": ["艾琳娜", "星璃", "阿米娜", "哈妮", "秋林宁芙", "塞德娜", "赛德娜"]},
    # 12-01 加（leader linkang-3a 派）：D0=12-08，since 往前 3 天。cfg_kw「圣诞」12-01 查配置：
    #   origin/master、origin/dev_festival(d25a6664fce) 都还没有 GroupId 10024(圣诞狂欢)/10025(圣诞巡航)，df 只圈到组 180
    #   圣诞礼物工坊 7 行 + 106902 星辉礼堡（描述含「圣诞」）；第 1 包在 feature/xmas-pkg1-reuse-df-20261201-b(e71758508f7)
    #   上，「圣诞」行名(圣诞福箱/珍宝集市/酒馆/挚礼/预购/每日礼包/倒数日历/累充)带出 10024+10025 全部 20 行(10072142~161)。
    #   ☠ festival_modules 读的是 origin/master ⇒ 圣诞行合进 master 之前模块词表为空，期间只靠 strong + MODULE_ALIAS。
    # 与黑五重叠 12-05~12-10：classify 先判 strong(T1)，OTHER_FESTIVALS 只拦 T2 ⇒ 两边各自的单靠自己的 strong 命中，不会被对方滤掉。
    {"name": "圣诞", "since": "2026-12-05", "until": "2027-01-10", "cfg_kw": "圣诞",
     "strong": ["圣诞", "christmas", "xmas", "рождество", "рождеств", "різдво", "різдв", "クリスマス", "weihnachten",
                "圣诞币", "倒数日历", "狂猎", "wild hunt", "圣诞福箱", "圣夜狂猎女王降临", "圣诞钥匙", "圣诞纪念勋章",
                "圣诞狂欢", "圣诞巡航", "礼物工坊", "姜饼兑换铺", "雪花特惠"],
     "heroes": ["赛米拉", "爱莉希雅"]},
    # 10-30 用户：「把远航赛的 BUG 查询加上」。公会远航赛（联盟总动员，ActvOnline 109401 / ActvType 93）不是节日，
    # 但上线初期出过「约一半服进不去 / event not started」（!4726），先当一个「伪节日」盯；cfg_kw 用 109401 行名里的
    # 「公会远航赛」圈模块（自动带 14 语种活动名）。strong 里的词命中即算；稳定后把 until 收回来即可。
    {"name": "远航赛", "since": "2026-10-27", "until": "2026-12-31", "cfg_kw": "公会远航赛",
     "strong": ["远航赛", "联盟总动员", "公会远航", "公會遠航", "guild regatta", "regatta", "регата", "регата гильдий",
                "регата гільдій", "gildenregatta", "régate", "regata", "regaty", "lonca regatası", "ギルド遠航",
                "길드 원항", "การแข่งเรือกิลด์", "tear & board", "tear and board", "无法登船", "不能登船"],
     "heroes": [], "strong_only": True},
]
# 模块别名（玩家/QA 常用叫法 → 模块），沿用日报词表里非周年专属的部分
MODULE_ALIAS = {
    "大富翁": "大富翁", "monopoly": "大富翁", "航海之路": "大富翁", "福箱": "福箱", "珍宝集市": "珍宝集市",
    "集市钥匙": "珍宝集市", "星光集结": "星光集结", "弹珠": "弹珠", "弹弹乐": "弹珠", "扭蛋": "扭蛋机",
    "许愿池": "许愿池", "纪念卡": "纪念卡", "至尊套装": "至尊套装", "头衔": "至尊套装", "铭牌": "至尊套装",
    "限时抢购": "限时抢购", "累充": "累充", "累计充值": "累充", "每日礼包": "每日礼包", "签到奖励": "签到",
    "拜访": "拜访礼包", "门头": "拜访礼包", "动态表情": "动态表情", "预购": "预购", "猜酒杯": "猜酒杯",
    "福箱通行证": "通行证", "巡航通行证": "通行证", "至尊通行证": "通行证", "拼图": "拼图",
    # 10-27 AI-43538 漏判：猜酒杯 109301 行名不含「万圣」，festival_modules 圈不到；AI总结又写成「船长地窖」+俄文原名
    # ⇒ 补中文变体 + 各语种活动名 + 专属道具（放大镜/朗姆酒券）
    "船长的酒窖": "猜酒杯", "船长酒窖": "猜酒杯", "船长地窖": "猜酒杯", "船长的地窖": "猜酒杯",
    "погреб капитана": "猜酒杯", "льох капітана": "猜酒杯", "captain's cellar": "猜酒杯",
    "weinkeller der kapitänin": "猜酒杯", "cave de la capitaine": "猜酒杯",
    "放大镜": "猜酒杯", "朗姆酒券": "猜酒杯", "лупа": "猜酒杯", "лупы": "猜酒杯", "лупу": "猜酒杯",
}
OTHER_FESTIVALS = ["周年", "anniversary", "嘉年华", "马戏", "circus", "世界杯", "world cup", "深海", "尼罗", "夏日",
                   "黑五", "black friday", "感恩节", "圣诞", "christmas",
                   # 12-01 补圣诞多语：黑五/圣诞重叠期，玩家只写 xmas/俄文「圣诞」+福箱等共用模块时，别被黑五当 T2 认领（圣诞自己的 strong 里有这些词，不受影响）
                   "xmas", "рождеств", "різдв", "クリスマス", "weihnachten"]
# ☠ 泛词「活动」「礼包」「排行榜」「宝箱」「寻宝」「签到」「通行证」不能进词表（日报实测会把整个项目捞进来）
RESIDENT = ["股票", "风暴", "竞技场", "先锋路线", "海上贸易港", "餐饮图鉴", "美食画廊", "醉酒", "道场", "公会战",
            "远征商店", "拍卖", "黑色市场", "寻宝龟", "海盗龟", "远征护送", "expedition escort"]
LIMIT_MIN = {"investigating": 45, "fixing": 120}


def slot(b):
    return "sonnet" if b.get("src") in SONNET_SRC else "opus"
ARGS = sys.argv[1:]
DRY = "--dry" in ARGS


def now():
    return datetime.datetime.now()


def log(msg):
    line = "%s %s" % (now().strftime("%m-%d %H:%M"), msg)
    print(line)
    if not DRY:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"seen": [], "bugs": {}, "group_cursor": now().strftime("%Y-%m-%d %H:%M:%S")}


def save(st):
    if not DRY:
        # 先写临时文件再替换：11-02 C 盘写满时 write_text 把 state.json 截成 0 字节，此后每轮 JSONDecodeError
        tmp = STATE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, STATE)


# ---------------- Jira ----------------
MODS_CACHE = DIR / "festival_modules.json"
I18N_DIR = "gdconfig/Tools/table_exporter/protogen-csharp/win/temp_master/data/i18n/"
GROUP_COL = 38  # ActvOnline.GroupId


def _git_show(path):
    return subprocess.run(["git", "-C", REPO, "show", "origin/master:" + path],
                          capture_output=True, timeout=120).stdout.decode("utf-8", "replace")


def _build_festival_modules(cfg_kw):
    """ActvOnline(origin/master) 圈节日活动 → 玩家可能说出口的活动名（中文 + 各语种）。
    圈法：行名含 cfg_kw 的行 + 与它们同 GroupId 的行（10-27 AI-43538：猜酒杯 109301 行名不带「万圣」，只能靠组 174 圈进来）。
    名字：r[2] 中文活动名 + ActvGroup 入口名 + i18n 各语种 TXT_ActvOnline_ActvName_<id>（客服单多是俄/乌文）。
    撞了非节日行同名的名字丢掉（防「每日礼包」这类泛名把常驻单捞进来）。"""
    import csv
    rows = [r for r in csv.reader(io.StringIO(_git_show("gdconfig/tsv/ActvOnline__ActvOnline.tsv")), delimiter="\t",
                                  quoting=csv.QUOTE_NONE) if r and r[0].isdigit() and len(r) > 3]
    kw_rows = [r for r in rows if cfg_kw in "\t".join(r[:4])]
    groups = {r[GROUP_COL] for r in kw_rows if len(r) > GROUP_COL and r[GROUP_COL].strip()}
    fest = {r[0]: r for r in kw_rows}
    fest.update({r[0]: r for r in rows if len(r) > GROUP_COL and r[GROUP_COL] in groups})
    names = {(r[2] or "").strip() for r in fest.values()}
    for r in csv.reader(io.StringIO(_git_show("gdconfig/tsv/ActvOnline__ActvGroup.tsv")), delimiter="\t",
                        quoting=csv.QUOTE_NONE):
        if r and r[0] in groups and len(r) > 2:
            names.add(r[2].strip())
    resident = {(r[2] or "").strip() for r in rows if r[0] not in fest}
    for lang in ("en", "ru", "ua", "de", "fr", "jp", "kr", "pl", "tr", "sp", "po", "it", "id", "th"):
        for i, v in re.findall(r'"TXT_ActvOnline_ActvName_(\d+)":\s*"""(.*?)"""', _git_show(I18N_DIR + lang + ".py"), re.S):
            (names if i in fest else resident).add(v.strip())
    return sorted(c for c in names if len(c) >= 3 and not c.isdigit() and c not in resident
                  and not any(p in c for p in "！，。!,\n"))


def festival_modules(cfg_kw):
    """节日模块名，每天刷新一次（刷新前 fetch origin/master，新上的节日活动当天就进词表；新增的名字记 loop.log）。"""
    try:  # 11-14 盘满把缓存截成 0 字节→此后每轮 JSONDecodeError 整个循环停摆 37h；缓存坏了当空表重建
        cache = json.loads(MODS_CACHE.read_text(encoding="utf-8")) if MODS_CACHE.exists() else {}
    except Exception as e:
        log("节日模块缓存损坏，重建: %r" % e); cache = {}
    c = cache.get(cfg_kw) or {}
    today = now().strftime("%Y-%m-%d")
    if c.get("date") == today:
        return set(c["names"])
    try:
        subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "master"], capture_output=True, timeout=300)
        names = _build_festival_modules(cfg_kw)
    except Exception as e:
        log("节日模块表刷新失败(%s)，沿用旧表: %s" % (cfg_kw, e))
        return set(c.get("names") or [])
    if not names:
        return set(c.get("names") or [])
    new = sorted(set(names) - set(c.get("names") or []))
    if new and c:
        log("节日模块表(%s)新增 %d 个名字: %s" % (cfg_kw, len(new), " / ".join(new[:30])))
    if not DRY:
        cache[cfg_kw] = {"date": today, "names": names}
        tmp = MODS_CACHE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, MODS_CACHE)
    return set(names)


AUTO_L2_MARKS = ("auto-L2", "【排查结论】", "【数据层】")


def festival_text(summary, description):
    """拿来判节日的文本。☠ auto-L2 自动建的线上单，描述里【排查结论】【策划层】【数据层】是机器人顺手查的，
    会顺带提到节日道具/模块（10-21 X3NEW-3865 夜钓单因「【数据层】纪念卡无流水」、3864 希腊区标价单因提到「累充」被误判节日）
    ⇒ 这类单只看标题 + 【玩家原话】；QA 手工提的单描述就是问题本身，照旧全文判。"""
    d = description or ""
    if any(m in d for m in AUTO_L2_MARKS):
        return summary + " " + " ".join(re.findall(r"【玩家原话】(.*?)(?:\n|【)", d))
    return summary + " " + d


def classify(text, summary, fest, mods):
    """返回 (等级, 命中词) 或 None。T1=节日专有词；T2=节日模块词（撞常驻玩法名/只靠英雄名的不算）"""
    t = text.lower()
    strong = [w for w in fest["strong"] if w.lower() in t]
    module = sorted({m for k, m in MODULE_ALIAS.items() if k.lower() in t} | {m for m in mods if m.lower() in t})
    heroes = [h for h in fest["heroes"] if h in t]
    if strong:
        return "T1", strong + module
    if fest.get("strong_only"):  # 远航赛这类非节日玩法：MODULE_ALIAS 是节日共用词表，只认自己的专有词/活动名
        own = [m for m in mods if m.lower() in t]
        return ("T1", own) if own else None
    # 模块名各节日共用（福箱/大富翁/累充…）：正文明说是别的节日、又没提当前节日 → 不算（例 X3NEW-3729「周年福箱」）
    if any(w in t for w in OTHER_FESTIVALS if w not in fest["strong"]):
        return None
    if module and not any(r in t for r in RESIDENT):
        return "T2", module
    return None  # 只靠英雄名命中的也到这里：多半是英雄自身 bug，不算节日玩法 bug


def jira_open_bugs():
    """当前进行中节日的、未完成的 X3NEW 缺陷单（不限经办人）"""
    a = json.loads((HOME / ".jira-auth.json").read_text(encoding="utf-8"))
    today = now().strftime("%Y-%m-%d")
    out = {}
    for fest in FESTIVALS:
        if not (fest["since"] <= today <= fest["until"]):
            continue
        mods = festival_modules(fest["cfg_kw"])
        jql = "project=X3NEW AND statusCategory != Done AND created >= '%s' ORDER BY created DESC" % fest["since"]
        start = 0
        while True:
            r = requests.get(JIRA + "/rest/api/2/search", auth=(a["user"], a["token"]), verify=False, timeout=90,
                             params={"jql": jql, "maxResults": 100, "startAt": start,
                                     "fields": "summary,description,issuetype,customfield_10205,reporter,assignee"})
            r.raise_for_status()
            d = r.json()
            for i in d["issues"]:
                f = i["fields"]
                # JQL 按中文 issuetype 过滤会报错，客户端筛（见 memory reference_jira）
                if f["issuetype"]["name"] not in BUG_TYPES and not f.get("customfield_10205"):
                    continue
                hit = classify(festival_text(f.get("summary") or "", f.get("description")), f.get("summary") or "",
                               fest, mods)
                if hit:
                    out[i["key"]] = {"summary": f["summary"], "level": (f.get("customfield_10205") or {}).get("value") or "-",
                                     "reporter": (f.get("reporter") or {}).get("displayName", ""),
                                     "assignee": (f.get("assignee") or {}).get("displayName", ""),
                                     "festival": fest["name"], "tier": hit[0], "hits": hit[1][:5],
                                     "aics_sid": (re.search(r"session\s+([0-9a-f]{10,})", f.get("description") or "") or [None, None])[1]}
            start += len(d["issues"])
            if not d["issues"] or start >= d.get("total", 0):
                break
    return out


# ---------------- 客服群 ----------------
def cs_title(m):
    """拿来判节日的文本：通知=两道横线中间的工单标题；客服人工贴=全文（就是玩家原话）；
    客服机器人摘要不看（正文是它查的证据，会顺带提福箱/钥匙，同 auto-L2 坑）。跳过：带 X3NEW 单号（走 Jira）、@回复、日报汇总、图片/链接。"""
    t = (m.get("text") or m.get("content") or "").strip()
    if not t or "X3NEW-" in t or t.startswith(("@", "[")) or "今日去重" in t or "本周新增" in t:
        return None
    if m.get("sender") == "消息通知":
        x = re.search(r"-{5,}\s*(.+?)\s*-{5,}", t, re.S)
        return x.group(1).strip() if x else None
    if m.get("sendType") == "robot":
        return None  # 客服机器人摘要＝同一张工单通知的复述（标题常把「万圣节」省掉），只认通知那条，免得一单两报
    return t if len(t) >= 20 else None


# 纯咨询（问开放时间/改动原因/怎么操作）不是 BUG，不排查；10-19~21 回测「新服是否有万圣节活动」「罗盘奖励改动原因」被挡
CS_CONSULT = ("咨询", "是否", "如何", "何时", "怎么", "能否", "原因", "什么时候", "用途", "返场")


def cs_fetch(since):
    p = subprocess.run([DWS, "chat", "message", "list", "--conversation-id", CS_GROUP, "--time", since,
                        "--direction", "newer", "--page-all", "--max-items", "500", "--format", "json"],
                       capture_output=True, timeout=180)
    msgs = json.loads(p.stdout.decode("utf-8", "replace"))["messages"]
    return [m for m in msgs if m.get("createTime", "") >= since]


def cs_group_bugs(st, since=None, until=None):
    """客服群里当前节日相关的反馈 → {CS-<时间>: {...}}；同标题只收一次。
    通知一到就处理（10-23 用户：「群里那个机器人作为后面核实，不优先监控」）——不再等客服机器人 ~10 分钟后的摘要；
    已经到了的摘要照样附上，没到的由排查方自己去 Jira AI 项目找玩家信息。"""
    fmt = "%Y-%m-%d %H:%M:%S"
    today = now().strftime("%Y-%m-%d")
    fests = [f for f in FESTIVALS if f["since"] <= today <= f["until"]]
    cut = until or now().strftime(fmt)
    since = since or st.get("cs_cursor") or cut
    if until is None:
        st["cs_cursor"] = max(since, cut)
    msgs = cs_fetch(since)  # 拉到现在：cut 之后的只当摘要上下文
    cands = [m for m in msgs if m["createTime"] < cut]
    out, titles = {}, set(st.get("cs_titles", []))
    for fest in fests:
        mods = festival_modules(fest["cfg_kw"])
        for m in sorted(cands, key=lambda m: m["createTime"]):
            title = cs_title(m)
            if not title or title[:40] in titles or (m.get("sendType") == "robot" and any(w in title for w in CS_CONSULT)):
                continue
            hit = classify(title, title, fest, mods)
            if not hit:
                continue
            k = "CS-" + re.sub(r"\D", "", m["createTime"])[4:12]  # CS-月日时分
            titles.add(title[:40])
            # 客服机器人会在通知后 ~20 分钟内发摘要，带玩家 ID/服号/它查的流水——单靠通知没有玩家 ID（CS-10190821 卡在这）
            t0 = datetime.datetime.strptime(m["createTime"], "%Y-%m-%d %H:%M:%S")
            near = [x.get("text") or "" for x in msgs if x.get("sendType") == "robot" and x.get("sender") != "消息通知"
                    and 0 <= (datetime.datetime.strptime(x["createTime"], "%Y-%m-%d %H:%M:%S") - t0).total_seconds() <= 1800]
            extra = ("\n\n【通知后 30 分钟内客服机器人的摘要（可能含本单玩家ID/服号，按标题自己对应）】\n"
                     + "\n---\n".join(t[:700] for t in near[:4])) if near else ""
            out[k] = {"summary": title.split(chr(10))[0][:80], "level": "客服", "assignee": "", "reporter": str(m.get("sender", "")),
                      "festival": fest["name"], "tier": hit[0], "hits": hit[1][:5], "src": "cs",
                      "cs_time": m["createTime"], "cs_text": (m.get("text") or "")[:800] + extra}
    st["cs_titles"] = sorted(titles)[-300:]
    return out


def ark(path, body=None):
    a = json.loads((HOME / ".igame-auth.json").read_text(encoding="utf-8"))
    ui = "https://igame.tap4fun.com"
    h = {"accept": "*/*", "content-type": "application/json", "authorization": "Bearer " + a["token"],
         "clientid": a.get("clientId"), "gameid": a.get("gameId", "1090"), "regionid": a.get("regionId", "201"),
         "origin": ui, "referer": ui + "/"}
    r = (requests.post(ARK + path, json=body, headers=h, verify=False, timeout=60) if body is not None
         else requests.get(ARK + path, headers=h, verify=False, timeout=60))
    r.raise_for_status()
    return r.json().get("data")


AICS_DONE = ("CLOSED", "SOLVED", "COMPLETED")


def aics_bugs(st):
    """AICS 工单（iGame 客服）里 AI 打了「AI交互/BUG」标签、且 AI总结判为当前节日相关的 → {AICS-<工单号>: {...}}。
    工单先由 AI 对话，BUG 标签和「AI总结」备注是聊完才打的 ⇒ 没打标签/没总结的新单不记已见，下一轮再看；超过 36 小时或已结单的才放弃。"""
    today = now().strftime("%Y-%m-%d")
    fests = [f for f in FESTIVALS if f["since"] <= today <= f["until"]]
    first = "aics_seen" not in st
    seen = set(st.get("aics_seen", []))
    horizon = (time.time() - 36 * 3600) * 1000
    rows = []
    for page in (1, 2, 3):
        got = ark("/ticket/all/page", {"pageIndex": page, "pageSize": 100, "waitTimeAsc": False}) or []
        rows += [x for x in got if (x.get("createdAt") or 0) >= horizon]
        if len(got) < 100:
            break
    if first:  # 首次只记已见，不排查存量
        st["aics_seen"] = sorted(x["id"] for x in rows); log("AICS 首次运行，记 %d 张为已见" % len(rows)); return {}
    out = {}
    mods = {f["name"]: festival_modules(f["cfg_kw"]) for f in fests}
    for x in rows:
        tid = x["id"]
        if tid in seen:
            continue
        tags = [((t.get("firstLevelTag") or "").strip(), (t.get("secondLevelTag") or "").strip()) for t in x.get("tags") or []]
        # 11-24 补：AI 还会打一级标签「疑似BUG」（二级空），AI-45360 双倍券 1010064 就是「AI交互/充值类」+「疑似BUG」，只认 AI交互/BUG 漏报
        if ("AI交互", "BUG") not in tags and not any(a == "疑似BUG" for a, _ in tags):
            if x.get("status") in AICS_DONE:
                seen.add(tid)  # 结单了还没 BUG 标签 = 不是 BUG
            continue
        msgs = ark("/ticket-chat/ticket-message-all?ticketId=" + tid) or []
        summ = " ".join(re.sub(r"<[^>]+>", " ", m.get("content") or "") for m in msgs
                        if m.get("messageType") == "REMARK" and "AI总结" in (m.get("content") or "")).strip()
        if not summ:
            continue  # 总结还没出，下一轮再看
        seen.add(tid)
        jira = re.findall(r"browse/(AI-\d+)", " ".join(m.get("content") or "" for m in msgs))
        dv = x.get("deviceInfo") or {}
        for fest in fests:
            hit = classify(summ, summ, fest, mods[fest["name"]])
            if not hit:
                continue
            info = "玩家 %s · 服 %s · %s · 包版本 %s（末段=DLC 号）· %s%s" % (
                dv.get("userId"), dv.get("serverId"), dv.get("platform"), dv.get("storeVersion"), dv.get("rlevel"),
                (" · Jira " + jira[-1]) if jira else "")
            out["AICS-" + tid] = {"summary": re.sub(r"^\s*AI总结[:：]\s*", "", summ)[:80], "level": "AICS",
                                  "assignee": "", "reporter": "AICS", "festival": fest["name"], "tier": hit[0],
                                  "hits": hit[1][:5], "src": "aics", "cs_time": now().strftime("%Y-%m-%d %H:%M:%S"),
                                  "cs_text": "%s\n%s\n工单 %s/#/aics/all?ticketId=%s&gameId=1090" % (info, summ[:1200], "https://igame.tap4fun.com", tid)}
            break
    st["aics_seen"] = sorted(seen)[-3000:]
    return out


def yq_alerts(st):
    """舆情群新预警 → {YQ-<月日时分>: {...}}。只认发送人「消息通知」且含「新舆情」的自动预警。"""
    fmt = "%Y-%m-%d %H:%M:%S"
    since = st.get("yq_cursor") or now().strftime(fmt)
    p = subprocess.run([DWS, "chat", "message", "list", "--conversation-id", YQ_GROUP, "--time", since,
                        "--direction", "newer", "--page-all", "--max-items", "200", "--format", "json"],
                       capture_output=True, timeout=180)
    msgs = json.loads(p.stdout.decode("utf-8", "replace"))["messages"]
    out = {}
    for m in msgs:
        t = m.get("text") or ""
        if m.get("createTime", "") < since or m.get("sender") != "消息通知" or "新舆情" not in t:
            continue
        tag = re.search(r"aics标签[:：]\s*(\S+)", t)
        k = "YQ-" + re.sub(r"\D", "", m["createTime"])[4:12]
        while k in out or k in st["bugs"]:
            k += "b"
        out[k] = {"summary": (tag.group(1) if tag else t.split("---------------")[-1].strip()[:40])[:80], "level": "舆情",
                  "assignee": "", "reporter": "舆情群", "festival": "-", "tier": "舆情", "hits": [], "src": "yq",
                  "cs_time": m["createTime"], "cs_text": t[:1200]}
    # cursor 必须每轮都落盘：没新消息也要记住 since，否则下一轮又从「现在」读，两轮之间的预警全漏
    st["yq_cursor"] = since
    if msgs:
        last = datetime.datetime.strptime(max(m.get("createTime", "") for m in msgs)[:19], fmt)
        st["yq_cursor"] = max(since, (last + datetime.timedelta(seconds=1)).strftime(fmt))
    return out


def bug_url(k, b):
    if b.get("src") == "aics":
        return "https://igame.tap4fun.com/#/aics/all?ticketId=%s&gameId=1090" % k[5:]
    if b.get("src") == "yq":
        return "钉钉「x3 舆情群」%s 的预警" % b.get("cs_time", "")
    return "钉钉群「X3-客服问题反馈专用」%s 的消息" % b.get("cs_time", "") if b.get("src") == "cs" else "%s/browse/%s" % (JIRA, k)


CS_NOTE = """
⚠️ 这条来自钉钉客服群「X3-客服问题反馈专用」，**没有 Jira 单**（上游客服机器人的「非bug/转运营」判定只作参考，它常只看流水没查配置）。原始消息：
{cs_text}
- 涉及 Jira 的步骤一律跳过；确认是 BUG 且需要建单/改数据的，写进结果让林康决定。
- 通知里没有玩家 ID 时，自己找：Jira `project=AI AND component=X3 AND created >= -2h` 按标题意思对上那张（描述里有 user_id/server_id/version，version 末段=DLC 号），
  或稍后客服群「运营策划先查看解决问题机器人」的摘要（它只作核实参考）。拿到 user_id 先跑 `python KB\\方法论\\tools\\x3_player_dlc_history.py <uid>` 排除 DLC 回退/没拉到新 DLC。
"""


AICS_NOTE = """
⚠️ 这条来自 AICS（iGame 客服系统）工单，AI 已打「BUG」标签，下面是工单的设备信息和 AI 总结（AI 总结只是转述，要自己核实）：
{cs_text}
- 先用设备信息排除客户端环境：`python KB\\方法论\\tools\\x3_player_dlc_history.py <玩家ID>` 看 DLC 有没有回退/没拉到新 DLC，
  线上当前 DLC 用 gateway2/entrance 查（memory reference_x3_dlc_eligibility）；配置修复要进了线上 DLC 才到玩家手里。
- 复核材料：钉钉客服群「X3-客服问题反馈专用」里同一张工单的通知和「运营策划先查看解决问题机器人」的摘要（只作参考），auto-L2 可能已据此建了 X3NEW。
- 涉及 Jira 的写操作一律跳过；确认是 BUG 且需要建单/改数据的，写进结果让林康决定。
"""


YQ_NOTE = """
⚠️ 这条是钉钉「x3 舆情群」的**舆情自动预警**（多名玩家短时间内集中反馈同一问题），**没有 Jira 单**，涉及 Jira 的步骤一律跳过。原文：
{cs_text}
- 重点：①问题落在哪个玩法、谁负责（git shortlog 看模块提交人）；②**有没有波及节日**——例如玩家集中点「修复」会退回母包、节日入口消失：
  跑 `python KB\\方法论\\tools\\x3_repair_wave.py --since <前一天> --spike "<预警前 1 小时>"` 看修复潮和暴涨的报错；
  ③影响多少人（Datain v1090.ods_pb_client_application_log / ods_user_asset）。判定那行写「舆情：<玩法> / 是否波及节日」。
"""


# ---------------- 钉钉 ----------------
def ding_dm(title, text):
    if DRY:
        print("[DM]", title, "\n", text); return True
    p = subprocess.run([DWS, "chat", "message", "send-by-bot", "--robot-code", ROBOT, "--users", DING_USER,
                        "--title", title, "--text", text, "--format", "json"], capture_output=True, timeout=120)
    ok = p.returncode == 0 and b'"success": true' in p.stdout
    if not ok:
        log("钉钉私聊发送失败: %r %r" % (p.stdout[-300:], p.stderr[-300:]))
    return ok


# ---------------- 后台 claude ----------------
def alive(pid):
    if not pid:
        return False
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))  # QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259  # STILL_ACTIVE


def spawn(key, kind, prompt, model=None, engine="claude"):
    pf = DIR / ("%s.%s.prompt.txt" % (key, kind)); of = DIR / ("%s.%s.%sout.txt" % (key, kind, "codex." if engine == "codex" else ""))
    pf.write_text(prompt, encoding="utf-8")
    if engine == "codex":
        # 10-30 用户：「用 codex 兜底，有时候 cc 没 token」。codex exec 不认 Claude 的 skill 名，提示里给 SKILL.md 绝对路径。
        # 直接 node codex.js（同 claude.exe：经 codex.cmd 传多行参数会被 cmd.exe 拆坏）；--json 落盘，out_text() 能解析。
        prompt = CODEX_PREFIX + prompt
        cmd = ["node", CODEX_JS, "exec", "--json", "--skip-git-repo-check", "-C", REPO,
               "--dangerously-bypass-approvals-and-sandbox", prompt]
    else:
        # prompt 走参数不走 stdin 管道（stdin 管道中文会乱码，见 memory reference_headless_claude_cli）；关 Stop hook 防输出被收工自检顶掉
        # ☠ --settings 传空 Stop hooks 盖不掉用户级 Stop hook（10-21 实测）：后台 claude 动过临时文件 → 收工自检拦一次 →
        # 它再回一轮自检，text 模式只输出最后一条 ⇒ REPORT 块丢、判「排查失败」（CS-10190821/CS-10212120）。
        # 修：①stream-json 全量落盘，out_text() 拼全部 assistant 文本再找块；②X3_HEADLESS_LOOP=1 让收工闸门直接放行。
        cmd = [CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose", "--permission-mode", "bypassPermissions",
               "--settings", json.dumps({"hooks": {"Stop": []}})] + (["--model", model] if model else [])
    env = dict(os.environ, X3_HEADLESS_LOOP="1")
    fl = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    fo = open(of, "wb")
    try:
        pr = subprocess.Popen(cmd, cwd=REPO, stdout=fo, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env,
                              creationflags=fl | 0x01000000)  # BREAKAWAY_FROM_JOB：计划任务退出时不连带杀掉
    except OSError:
        pr = subprocess.Popen(cmd, cwd=REPO, stdout=fo, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env,
                              creationflags=fl)
    return pr.pid, str(of)


def out_text(path):
    """stream-json(claude) / --json(codex) 输出 → 全部 assistant 文本拼起来（旧 text 格式的文件原样返回）"""
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="replace") if path else ""
    parts = []
    for line in raw.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            parts += [c.get("text", "") for c in d.get("message", {}).get("content", []) if c.get("type") == "text"]
        elif d.get("type") == "item.completed" and (d.get("item") or {}).get("type") == "agent_message":
            parts.append(d["item"].get("text", ""))
    return "\n".join(parts) if parts else raw


# claude 没额度/被限流时 stream-json 里会出现这些字样（result.is_error 或 assistant 文本）⇒ 换 codex 重跑同一阶段
QUOTA_MARKS = ("usage limit", "rate_limit", "rate limit", "credit balance", "hit your limit", "overloaded",
               "out of extra usage", "limit reached", "invalid api key", "/login", "authentication")


def claude_quota_hit(path):
    """只看 stream-json 的最终 result 事件：is_error 且错误文本像额度/限流/没登录。超时被杀（没 result）不算——那是活太重，换引擎也一样。"""
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="replace") if path and os.path.exists(path) else ""
    if not raw.strip():
        return True  # 一个字都没输出就退出 = 没起来（鉴权/额度），换 codex
    for line in reversed(raw.splitlines()):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") != "result":
            continue
        msg = json.dumps(d, ensure_ascii=False).lower()
        return bool(d.get("is_error")) and any(m in msg for m in QUOTA_MARKS)
    low = raw[-3000:].lower()  # 没有 result 事件：只有明确的额度/登录报错才换
    return any(m in low for m in ("usage limit", "credit balance", "hit your limit", "invalid api key", "please run /login"))


def block(txt, tag):
    m = re.search(r"===%s===(.*?)===END===" % tag, txt, re.S)
    return m.group(1).strip() if m else None


INVESTIGATE = """你在无人值守模式下排查一张 BUG 单，结果会通过钉钉发给林康，由他回复处理方式。
单号：{key}（{url}）  标题：{summary}

要求：
- 用项目里的 bug-fix skill，**只做阶段 1-4（复现/定位/根因/方案）**，按它的铁律先拿运行时证据（Loki/Datain/DB/配置真源 origin/<分支>），证据拿不到就如实写「未实证」。
- **严禁**：改任何文件、git 提交/推送、开 MR、改 Jira 状态或写 Jira 评论、iGame 写操作（提单/撤单/改单）、发邮件。只读。
- 允许且应该做的只读查询：iGame 活动单（`~/.claude/skills/igame-x3-activity-deploy/query-activity.py <单号>`、`/ark/activity/list`）看服列表/状态/逐服下发结果；单上给了设备 IP 就用 feval（`IP:9999`，见 memory reference_x3_feval_device_probe）取运行时实证。
- 先对照已知根因库：memory 里 reference_x3_server_activity_duplicate / reference_x3_server_merge_shield 等同类 BUG 记录；命中已知模式就跑对应扫描器找同类受影响项（例：合服后活动重复 → `python KB\\方法论\\tools\\x3_merge_ticket_audit.py --since "<合服UTC时刻>"`）。
- 方案要具体到「改哪个表哪一行/哪个文件哪个函数、改成什么、影响哪些分支和别的活动」；**每个方案写清副作用**（例：删活动实例会触发 OnRemoveActivity 回收道具）。优先「代码修 + 热更」这类一次修好且不再复发的方案，GM 删数据 / 撤单重提只当兜底；注意 server/GameServer 主程序不可热更，热更层是 *.Hotfix / CSSharedHotfix。需要别人（支付平台/策划/其他程序）处理的，写清找谁、怎么说。
- 用中文、说人话，林康在手机钉钉上看，整块控制在 25 行内。

最后**只在末尾**输出一个块（不要用代码围栏包起来）：
===REPORT===
判定：是 BUG / 非 BUG（按设计）/ 无法确认
问题：一句话
根因：≤3 行，标证据来源
方案1：……（改哪里 / 影响面 / 风险 / 谁来改）
方案2：……（可选）
推荐：方案 N，理由一句
===END===
"""

TRIAGE = """你在无人值守模式下读一条线上玩家反馈，结果会通过钉钉发给林康。**只读问题、加判断，不要出解决方案**（10-23 用户：「先读问题，反馈给我，加一些判断是 OK 的，不需要解决方案」）。
来源：{key}（{url}）  标题：{summary}

要做的（全部只读，控制在 15 分钟内）：
- 读懂玩家到底遇到了什么，别照抄 AI 总结的推测。
- 快速判断，每条给出依据（查了什么）：
  ① 是不是 BUG：BUG / 按设计 / 玩家误解 / 无法确认；
  ② 落在哪个玩法、是不是节日的；
  ③ 疑似原因类别：客户端环境（DLC 没拉到/回退、点了修复、网络）/ 配置 / 代码 / 服务端数据 / 运营操作。有玩家 ID 就先跑
     `python KB\\方法论\\tools\\x3_player_dlc_history.py <玩家ID>`，需要时查 Datain（ods_user_asset 看到没到账）；
  ④ 是不是已知问题：对照 `KB\\_自动流水\\BUG排查\\` 最近的记录和 memory（如私密皮 IsHide、DLC 回退、修复潮），是就写对应单号/记录；
  ⑤ 影响面：个例还是一批（同类工单/舆情预警数量）。
- **严禁**：改文件、git 提交推送、MR、Jira/iGame 写操作、发邮件；也**不要写修复方案**。
- 中文、说人话，林康在手机钉钉上看，整块 12 行内。

最后**只在末尾**输出一个块（不要用代码围栏包起来）：
===REPORT===
问题：一句话（玩家原话意思）
判定：BUG / 按设计 / 玩家误解 / 无法确认 · 玩法：xx · 节日：是/否
判断依据：≤3 行，标查了什么
已知关联：对应的单号/记录，没有写「无」
影响面：个例 / 一批（数量）
===END===
"""

FIX = """你在无人值守模式下按林康在钉钉里给的处理方式处理一张 BUG 单。
单号：{key}（{url}）  标题：{summary}

之前的排查报告：
{report}

林康的回复（以这句为准）：「{decision}」

规则：
- 照回复执行，不要自作主张扩大范围；回复不清楚、或者执行中发现需要他拍板（改数值口径、动线上服、影响别的在途案子）→ 停下不改，在结果里写清要问什么。
- 改配置/代码：按 bug-fix skill 阶段 5-8 + x3-config-mr skill：从对应 origin 分支开**稀疏 worktree**（只检出要改的文件，C 盘紧；Git Bash 下加 MSYS_NO_PATHCONV=1）→ 改 → 必要时本地 ExportTable.py 校验 → 推分支开 MR（KB\\方法论\\tools\\gitlab_mr.py）→ x3_mr_wait_review_merge.py 等审查通过后合并 → 查导表构建 branch 对得上且 console 有 FLOW=new。用完 `git worktree remove` 删 worktree。
- 改服务端/客户端代码（不是配置）：master（线上热更用）+ dev_festival 各一份 MR，各自基线上重做、别 cherry-pick；worktree 里编服务端前按 server/MakeLink.py 的 link_config 建 junction（memory workflow_x3_multiagent_worktree），`dotnet build GameServer.Hotfix` 0 错误，改到客户端共享文件再跑 `KB\\方法论\\tools\\x3_offline_csc_check.py`。**代码 MR 不自动合并**（林康回复里明说「合」才合），线上热更由服务端同事发。
- 能在本地服复现的就复现验证：3080 有人用（Unity isPlaying + 日志里不是你的 GM/登录）就跳过并写明；能用就按 skill x3-local-server 起停服，`KB\\方法论\\tools\\x3_local_mongo.py` 造数据（☠ 玩家约 5 分钟存一次盘、优雅停服不补存，造完先确认落库再停服），给出修复前/修复后对比；验完逐字节还原 dll/源码/Mongo，用原版起服。
- 结果另写一份五节报告（问题 / 根因 / 修复说明 / 验证结果 / 新老兼容；**已自测的不写测试建议**），存 `KB\\产出-验证报告\\<单号或案名>_<日期>\\BUG修复报告.md`，用 `python KB\\方法论\\tools\\x3_dingtalk_report.py <报告.md>` 私聊发林康。
- **只有修复确认合并 + 导表成功后**才改 Jira（代码 MR 未合时不改状态，只写评论说明 MR 和验证结果）：已修=transition 51「已解决」（fixVersions 沿用单上已有的、customfield_12916 修复端 12607配置/12608服务器/12609客户端）；回复说不修/非缺陷=91「非缺陷」或 101「不解决」；转人=PUT assignee 并评论。每种都写一条 Jira 评论（问题/根因/改了什么/MR/导表号）。Jira 凭证在 ~/.jira-auth.json。
- 不做：iGame 提单/改线上服时间/发补偿邮件/删数据——需要的话写进结果让林康决定。

最后**只在末尾**输出（不要用代码围栏）：
===RESULT===
结果：已修复 / 已关单 / 已转人 / 未处理（原因）
改动：……（MR 号、分支、导表构建号；没改就写无）
Jira：……（现在的状态）
需要你：……（没有就写「无」）
===END===
"""


def archive(key, kind, text):
    if DRY:
        return
    KB_OUT.mkdir(parents=True, exist_ok=True)
    f = KB_OUT / ("%s.md" % key)
    head = "" if f.exists() else "# %s 自动排查/处理记录\n\n" % key
    with open(f, "a", encoding="utf-8") as fp:
        fp.write("%s## %s · %s\n\n%s\n\n" % (head, kind, now().strftime("%Y-%m-%d %H:%M"), text))


def alert(k, b):
    """入队即报：只报「有这个问题」，不等排查。"""
    url = bug_url(k, b)
    head = {"aics": "玩家反馈", "yq": "新舆情", "cs": "客服群反馈"}.get(b.get("src"), "新BUG")
    body = b.get("cs_text") or b.get("summary", "")
    tail = ("要查就在 Claude Code 对话里说「%s 查一下」" % k[:16]) if b.get("src") in ALERT_ONLY_SRC \
        else "已自动排查，方案稍后私聊"
    ding_dm("%s %s" % (head, b.get("summary", "")[:16]),
            "**[%s](%s)** · %s节 · 命中 %s\n\n%s\n\n---\n%s" % (
                k[:16], url, b.get("festival", "-"), "/".join(b.get("hits") or []) or "-", body[:900], tail))


def enqueue(bugs, k, v):
    only = v.get("src") in ALERT_ONLY_SRC
    bugs[k] = dict(v, stage="alerted" if only else "new", since=now().isoformat(timespec="seconds"))
    alert(k, bugs[k])


def step(st):
    bugs = st["bugs"]
    # 1) 新单入队
    cur = jira_open_bugs()
    if not st["seen"] and not bugs:
        st["seen"] = sorted(cur); log("首次运行，记 %d 个现有单为已见（不排查）" % len(cur)); return
    # AICS 先于 X3NEW 入队：auto-L2 建的 X3NEW 是同一张 AICS 工单转出来的（描述里「session <工单号前14位>」），
    # AICS 那条已在查就不再用 opus 重查（10-23 CS-10231149 和 X3NEW-3886 同一单被查了两遍）。
    # 客服群（X3-客服问题反馈专用）不再入队，只当复核材料（10-23 用户：「AIBUG 群里面的内容作为复核就行」）。
    try:
        for k, v in aics_bugs(st).items():
            if k not in bugs:
                enqueue(bugs, k, v)
                log("AICS 新工单已报 %s %s" % (k, v["summary"][:30]))
    except Exception as e:  # AICS 读失败不挡 Jira 那条路
        log("AICS 读取失败: %r" % e)
    aics_ids = [k[5:] for k in bugs if k.startswith("AICS-")]
    for k, v in cur.items():
        if k in st["seen"] or k in bugs:
            continue
        dup = next((i for i in aics_ids if v.get("aics_sid") and i.startswith(v["aics_sid"])), None)
        if dup:
            log("跳过 %s：auto-L2 单，AICS-%s 已在查同一张工单" % (k, dup))
        else:
            enqueue(bugs, k, v)
            log("新单入队 %s" % k)
    st["seen"] = sorted(set(st["seen"]) | set(cur))
    try:
        for k, v in yq_alerts(st).items():
            enqueue(bugs, k, v)
            log("舆情预警已报 %s %s" % (k, v["summary"][:30]))
    except Exception as e:
        log("舆情群读取失败: %r" % e)

    # 2) 收后台任务
    for k, b in bugs.items():
        if b["stage"] not in ("investigating", "fixing"):
            continue
        if alive(b.get("pid")):
            age = (now() - datetime.datetime.fromisoformat(b["started"])).total_seconds() / 60
            if age <= LIMIT_MIN[b["stage"]]:
                continue  # 还在跑
            subprocess.run(["taskkill", "/PID", str(b["pid"]), "/T", "/F"], capture_output=True)
            log("%s %s 超时 %.0f 分钟，已终止" % (k, b["stage"], age))
        txt = out_text(b.get("out"))
        url = bug_url(k, b)
        # Claude 没额度/被限流 ⇒ 同一阶段换 Codex 重跑一次（10-30 用户：「用 codex 兜底，有时候 cc 没 token」）
        want = "REPORT" if b["stage"] == "investigating" else "RESULT"
        if b.get("engine", "claude") == "claude" and not block(txt, want) and claude_quota_hit(b.get("out")):
            b["pid"], b["out"] = spawn(k, b["stage"], (DIR / ("%s.%s.prompt.txt" % (k, b["stage"]))).read_text(encoding="utf-8"),
                                       engine="codex")
            b["engine"] = "codex"; b["started"] = now().isoformat(timespec="seconds")
            log("%s Claude 没额度/没起来，换 Codex 重跑%s pid=%s" % (k, b["stage"], b["pid"]))
            continue
        if b["stage"] == "investigating":
            rep = block(txt, "REPORT")
            if not rep:
                b["stage"] = "failed"; log("%s 排查没产出报告，见 %s" % (k, b.get("out")))
                ding_dm("排查失败 %s" % k, "**[%s](%s)** 自动排查没出结果（超时或报错），需要你看一下。\n\n日志：%s" % (k, url, b.get("out")))
                continue
            b["report"] = rep; b["stage"] = "proposed"; archive(k, "排查报告", rep)
            if b.get("src") in ("aics", "yq"):  # 只读问题+判断，没有方案
                ding_dm("%s %s" % ("舆情判断" if b["src"] == "yq" else "玩家反馈", b["summary"][:16]),
                        "**[%s](%s)** · %s\n\n%s\n\n%s\n\n---\n要深查/修就在 Claude Code 对话里说（如「%s 查一下」）"
                        % (k[:16], url, b.get("festival", "-"), b["summary"][:80], rep, k[:16]))
                log("%s 判断已发" % k)
                continue
            ding_dm("BUG 方案 %s" % k, "**[%s](%s)** · %s · %s级 · 经办 %s\n\n%s\n\n%s\n\n---\n处理方式在 Claude Code 对话里告诉我（如「%s 方案1 / 不修 / 转某某」）"
                    % (k, url, b.get("festival", "-"), b["level"], b.get("assignee") or "无", b["summary"][:60], rep,
                       k.split("-")[-1]))
            log("%s 方案已发" % k)
        else:
            res = block(txt, "RESULT") or "（没拿到结果块，见日志 %s）" % b.get("out")
            b["result"] = res; b["stage"] = "done"; archive(k, "处理结果", res)
            ding_dm("BUG 处理结果 %s" % k, "**[%s](%s)**\n\n%s" % (k, url, res))
            log("%s 处理完成" % k)

    # 3) 起下一个后台任务：opus / sonnet 两个槽位各同时只跑一个
    busy = {slot(b) for b in bugs.values() if b["stage"] in ("investigating", "fixing")}
    for k, b in sorted(bugs.items(), key=lambda kv: kv[1]["since"]):
        if slot(b) in busy:
            continue
        url = bug_url(k, b)
        note = {"aics": AICS_NOTE, "cs": CS_NOTE, "yq": YQ_NOTE}.get(b.get("src"), "").format(cs_text=b.get("cs_text", ""))
        if b["stage"] == "decided":
            prompt = FIX.format(key=k, url=url, summary=b["summary"], report=b.get("report", ""), decision=b["decision"]) + note
            nxt = "fixing"
        elif b["stage"] == "new":
            tpl = TRIAGE if b.get("src") in ("aics", "yq") else INVESTIGATE  # AICS/舆情只读问题+判断，不出方案
            prompt = tpl.format(key=k, url=url, summary=b["summary"]) + note; nxt = "investigating"
        else:
            continue
        busy.add(slot(b))
        if DRY:
            print("[would spawn]", k, nxt, slot(b)); continue
        b["pid"], b["out"] = spawn(k, nxt, prompt, model="sonnet" if slot(b) == "sonnet" else None)
        b["stage"] = nxt; b["started"] = now().isoformat(timespec="seconds"); b["engine"] = "claude"
        log("%s 开始%s pid=%s 槽=%s" % (k, "处理" if nxt == "fixing" else "排查", b["pid"], slot(b)))


def main():
    st = load()
    if "--status" in ARGS:
        for k, b in st["bugs"].items():
            print(k, b["stage"], b.get("since"), b.get("decision", ""))
        print("已见", len(st["seen"])); return
    if "--decide" in ARGS:
        i = ARGS.index("--decide"); k, text = ARGS[i + 1], " ".join(ARGS[i + 2:])
        b = st["bugs"].get(k)
        if not b or b["stage"] not in ("proposed", "done", "failed"):
            log("不能定处理方式 %s：不在队列或还在跑（%s）" % (k, b and b["stage"])); return
        b["decision"] = text; b["stage"] = "decided"; save(st); log("%s 处理方式：%s" % (k, text)); return
    if "--add-cs" in ARGS:
        t0 = ARGS[ARGS.index("--add-cs") + 1]
        t1 = (datetime.datetime.strptime(t0, "%Y-%m-%d %H:%M:%S") + datetime.timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
        got = cs_group_bugs(st, since=t0, until=t1)
        if not got:
            log("拒绝入队 客服群 %s：这一分钟没有当前节日相关的反馈" % t0); return
        for k, v in got.items():
            st["bugs"][k] = dict(v, stage="new", since=now().isoformat(timespec="seconds")); log("手动入队 %s %s" % (k, v["summary"][:30]))
        save(st); return
    if "--investigate" in ARGS:  # 只报不查的单，用户要查时手动转排查
        k = ARGS[ARGS.index("--investigate") + 1]
        b = st["bugs"].get(k) or next((v for kk, v in st["bugs"].items() if kk.startswith(k)), None)
        if not b or b["stage"] != "alerted":
            log("不能转排查 %s：不在队列或不是只报状态（%s）" % (k, b and b["stage"])); return
        b["stage"] = "new"; save(st); log("%s 转排查，下一轮起后台" % k); return
    if "--add" in ARGS:
        k = ARGS[ARGS.index("--add") + 1]
        cur = jira_open_bugs()
        if k not in cur:  # 用户 10-20：「BUG 一定要只筛查节日」——非节日单一律不进闭环
            log("拒绝入队 %s：不是当前节日相关的未完成缺陷单" % k); return
        st["bugs"][k] = dict(cur[k], stage="new", since=now().isoformat(timespec="seconds"))
        save(st); log("手动入队 %s" % k); return
    if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 600:
        log("上一轮还在跑，跳过"); return
    if not DRY:
        LOCK.write_text(str(os.getpid()))
    try:
        step(st); save(st)
    finally:
        if not DRY and LOCK.exists():
            LOCK.unlink()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log("运行失败: %r" % e)
        sys.exit(1)
