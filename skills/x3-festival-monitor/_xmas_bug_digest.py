# -*- coding: utf-8 -*-
"""X3 万圣节 BUG 汇总 —— 从 Jira 三源捞「跟万圣节可能有关」的单，分级 + 按模块聚类 + 渲染 HTML 片段。

2026-10-21 克隆自 _anniv_bug_digest.py（判定/拉取/渲染逻辑不变，节日相关的东西全部收进下面的「节日配置块」+ 三个词表）。
★ 下个节日克隆：只改 FEST_* 配置块、STRONG / MODULE / HERO_WORDS 三个词表、FALLBACK_MODULES，其余不用动。

被 x3_halloween_daily.py import，渲染到日报的「🐞 BUG汇总」大页签里。
也可单独跑：python _halloween_bug_digest.py   → 打印分类结果，用于调词表。

## 三个来源（2026-09-07 实测，沿用）
- `AI`    项目 = AI客服（玩家工单自动建单）⚠️ 全游戏混在一起，**必须 `component=X3`**
- `CS`    项目 = 项目支持中心（人工客诉工单），同样靠 `component=X3` 筛
- `X3NEW` 项目 = 研发缺陷，本身就是 X3，不用 component

## 判定分级
- T1 确证：命中节日**专有**词（万圣/halloween/хэллоуин/南瓜/亡灵花…）或配置表里含 FEST_KEY 的活动名
- T2 疑似：命中节日**模块**词（大富翁/福箱/珍宝集市/星光集结/弹珠/拼图/夜玫瑰…）——模块名可能和常驻玩法撞名，要人看一眼
- ☠ 泛词黑名单：「活动」「礼包」「排行榜」「宝箱」会把整个项目捞进来，**绝不能进词表**

## ☠ 已知缺陷：不能拿「状态」判断修没修
- `AI` 项目是只进不出的记录池，单子永远「打开」，不代表没修。
"""
import io, json, os, re, ssl, base64, urllib.request, urllib.parse
from collections import Counter
from datetime import datetime, timezone

JIRA = "https://jira.tap4fun.com/rest/api/2/"
_AUTH = base64.b64encode(b"linkang:DXaUieFe4s2cgObnlH5RxSEX1GFvdx1NMm2NfI").decode()
_CTX = ssl.create_default_context()
_CTX.check_hostname = False          # curl 直连偶发 SSL 握手失败 / 吊销检查离线；urllib 关校验绕过
_CTX.verify_mode = ssl.CERT_NONE

HERE = os.path.dirname(os.path.abspath(__file__))

# ================= 节日配置块（克隆下个节日只改这里 + 下方词表） =================
FEST_NAME = "圣诞"                  # 页签标题/说明里的节日名
FEST_KEY = "圣诞"                     # ActvOnline 圈本节日行的关键词（内部长名/活动名/描述任一含它）
FEST_STRIP = "圣诞节-"                # 活动名里带这个前缀的是策划内部名，不当模块名
CACHE = os.path.join(HERE, "_xmas_bug_cache.json")
CACHE_TTL_MIN = 30                    # 每小时任务跑 → 30 分钟缓存足够
SCAN_SINCE = "2026-12-11"             # 圣诞 D0=12-14，往前放 3 天（预热/入口类反馈会早于 D0）
# ==============================================================================

# X3NEW 只收缺陷单。☠ 10-21 实测窗口内 X3NEW 141 单里只有 54 张是「缺陷/故障」，其余 87 张需求/任务/子任务
#   （【11月】下期节日开发单、黑五配置单）会被「累充/扭蛋/大富翁」等模块词全部捞进 T2，把真 BUG 淹掉
X3NEW_BUG_TYPES = {"缺陷/故障"}

GDCONFIG_GIT = r"C:\x3-project\.git"
GDCONFIG_TSV = r"C:\x3-project\gdconfig\tsv"

# 配置读不到时的兜底（= 2026-10-21 origin/master ActvOnline 含「万圣」行的 24 个模块名）
FALLBACK_MODULES = {n: n for n in [
    "圣诞福箱", "福箱通行证", "圣诞珍宝集市", "圣诞累充", "圣诞挚礼", "圣诞每日礼包", "圣诞酒馆", "许愿池", "圣诞预购",
    "圣诞倒数日历", "航海之路", "巡航通行证", "巡航珍宝集市", "星海拼图", "航海累充", "每日豪礼", "限时抢购",
    "圣诞幸运转盘", "极地冰海", "圣诞礼物工坊", "星辉礼堡", "糖杖小红帽", "圣夜猎雪", "圣夜纪念册", "圣夜永冬鉴藏册",
]}


def load_module_words():
    """读 ActvOnline 含 FEST_KEY 的行 → {模块名: 模块名}。读不到回退 FALLBACK_MODULES 快照。"""
    import csv, subprocess
    rows = None
    try:
        out = subprocess.run(["git", "--git-dir", GDCONFIG_GIT, "show",
                              "origin/master:gdconfig/tsv/ActvOnline__ActvOnline.tsv"],
                             capture_output=True, timeout=60)
        if out.returncode == 0 and out.stdout:
            rows = list(csv.reader(io.StringIO(out.stdout.decode("utf-8", "replace")), delimiter="\t"))
    except Exception:
        pass
    if rows is None:
        try:
            rows = list(csv.reader(io.open(os.path.join(GDCONFIG_TSV, "ActvOnline__ActvOnline.tsv"),
                                           encoding="utf-8"), delimiter="\t"))
        except Exception:
            return dict(FALLBACK_MODULES)
    # 列位：[0]=ID [1]=列1(策划内部长名) [2]=ActvName(玩家可见活动名) [3]=ActvDesc
    # ☠ 只能取 r[2]，别把 ActvDesc 的整句宣传文案捞成模块名
    mods = {}
    for r in rows:
        if not r or not r[0].isdigit() or len(r) < 3:
            continue
        if FEST_KEY not in "\t".join(r[:4]):
            continue
        c = (r[2] or "").strip()
        if (len(c) >= 3 and not c.isdigit() and FEST_STRIP not in c
                and not any(p in c for p in "！，。!,")):
            mods.setdefault(c, c)
    return mods or dict(FALLBACK_MODULES)


# T1 节日专有词 → 命中即确证（含玩家客户端多语言原文：ru/uk 常出现在客服单里）
STRONG = {
    "圣诞": "圣诞通用", "christmas": "圣诞通用", "xmas": "圣诞通用", "рождеств": "圣诞通用", "різдв": "圣诞通用",
    "圣夜": "圣诞通用", "鉴藏册": "圣诞通用", "礼物工坊": "圣诞通用", "极地冰海": "圣诞通用", "星辉礼堡": "圣诞通用",
}
# T2 节日模块词 → 疑似（模块名可能与常驻玩法撞名）
MODULE = {
    "巡游": "巡航大富翁", "大富翁": "巡航大富翁", "monopoly": "巡航大富翁", "航海之路": "巡航大富翁",
    "罗盘": "巡航大富翁",
    "福箱": "福箱开箱", "开箱豪礼": "福箱开箱",
    "珍宝集市": "珍宝集市", "巡游集市": "珍宝集市", "集市钥匙": "珍宝集市",
    "星光集结": "星光集结", "星光巡演": "星光集结",
    "弹珠": "弹珠Gacha", "弹弹乐": "弹珠Gacha",
    "星海拼图": "拼图", "万圣拼图": "拼图",
    "扭蛋": "扭蛋", "许愿池": "许愿池", "庆功宴": "庆功宴",
    "存钱罐": "存钱罐", "储蓄罐": "存钱罐", "piggy": "存钱罐",
    # ☠ 裸「通行证」会捞到常驻「远征护送通行证 Expedition Escort Pass」，只能用本节日专有名
    "巡航通行证": "通行证/BP", "福箱通行证": "通行证/BP", "至尊通行证": "通行证/BP",
    "纪念卡": "纪念卡", "至尊套装": "至尊套装", "至尊皮": "至尊套装", "私密皮": "皮肤",
    "典藏": "典藏礼包", "预购": "预购",
    "凌霜": "英雄(凌霜)", "弗莱彻": "英雄(弗莱彻)", "小红帽": "英雄(弗莱彻)", "柳柳": "英雄(柳柳)", "赛米拉": "英雄(赛米拉)",
    "挖孔": "极地冰海", "工坊": "礼物工坊", "战车": "星辉礼堡", "转盘": "幸运转盘", "集卡": "集卡册", "纪念册": "纪念册",
    "倒数日历": "倒数日历", "折扣券": "折扣券", "双倍券": "双倍券", "换装": "换装",
    "限时抢购": "限时抢购", "累充": "累充", "累计充值": "累充",
    "周卡": "节日周卡", "每日礼包": "每日礼包",
    # ☠「签到」裸词会捞到「签到查看离线收益」这种登录动作描述，用具体词
    "签到奖励": "签到", "登录奖励": "签到",
    "拜访": "拜访礼包", "门头": "拜访礼包", "动态表情": "动态表情",
    "联盟总动员": "联盟总动员",
}
# 本节日英雄名：只靠这些进来的单＝多半是英雄自身 bug，跟节日玩法无关，单独标出来
HERO_WORDS = {"凌霜", "弗莱彻", "小红帽", "柳柳", "赛米拉"}
HERO_MODS = {"英雄(凌霜)", "英雄(弗莱彻)", "英雄(柳柳)", "英雄(赛米拉)"}
GENERIC_MOD = FEST_KEY + "通用"
# 其他节日的专有词（小写比较）：只靠模块词命中、却明说是别的节日的单剔掉。同口径见 x3_bug_dingtalk_loop.py
OTHER_FESTIVALS = ["周年", "anniversary", "嘉年华", "马戏", "circus", "世界杯", "world cup", "深海", "尼罗", "夏日",
                   "万圣", "halloween", "南瓜", "黑五", "black friday"]

# ★ 把配置表真源的模块名并进来（同名不覆盖手工别名）；含 FEST_KEY 的自动升 T1
_CFG_MODULES = load_module_words()
for _n in _CFG_MODULES:
    MODULE.setdefault(_n, _n)
    if FEST_KEY in _n:
        STRONG.setdefault(_n, _n)
# 误报上下文：命中节日词但整句在说「别的功能」时压掉（只对 T1 单独命中时生效）
NEGATIVE_CTX = [
    "只能看到", "仅能看到", "未出现", "没有出现", "活动入口如", "图标", "弹窗过多", "遮挡",
]
# X3 常驻功能名：若只命中 T2 且同时出现这些词，降权（大概率是常驻玩法撞名）
RESIDENT = ["股票", "风暴", "竞技场", "先锋路线", "海上贸易港", "餐饮图鉴", "美食画廊",
            "醉酒", "道场", "公会战", "远征商店", "拍卖", "黑色市场", "寻宝龟", "海盗龟",
            "远征护送", "expedition escort"]


def _get(path):
    req = urllib.request.Request(JIRA + path, headers={"Authorization": "Basic " + _AUTH})
    return json.loads(urllib.request.urlopen(req, timeout=90, context=_CTX).read().decode("utf-8"))


def _search_all(jql, cap=600):
    fields = "summary,created,status,issuetype,priority,components,description"
    out, start = [], 0
    while start < cap:
        d = _get("search?maxResults=100&startAt=%d&fields=%s&jql=%s"
                 % (start, fields, urllib.parse.quote(jql)))
        out += d["issues"]
        start += len(d["issues"])
        if start >= d["total"] or not d["issues"]:
            break
    return out


def fetch_raw(force=False):
    """拉三源原始单，带 30min 磁盘缓存。Jira 挂了就退回旧缓存（fail-open，不让日报整份挂掉）。"""
    if not force and os.path.exists(CACHE):
        try:
            c = json.load(io.open(CACHE, encoding="utf-8"))
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(c["at"])).total_seconds() / 60
            if age < CACHE_TTL_MIN:
                return c["rows"], c["at"], True
        except Exception:
            pass
    srcs = {
        "AI":    "project=AI AND component=X3 AND created>='%s' ORDER BY created DESC" % SCAN_SINCE,
        "CS":    "project=CS AND component=X3 AND created>='%s' ORDER BY created DESC" % SCAN_SINCE,
        "X3NEW": "project=X3NEW AND created>='%s' ORDER BY created DESC" % SCAN_SINCE,
    }
    rows = {}
    try:
        for k, q in srcs.items():
            rows[k] = _search_all(q)
    except Exception as e:
        if os.path.exists(CACHE):
            c = json.load(io.open(CACHE, encoding="utf-8"))
            print("WARN Jira 查询失败(%s)，退回缓存 %s" % (e, c["at"]))
            return c["rows"], c["at"], True
        raise
    at = datetime.now(timezone.utc).isoformat()
    tmp = CACHE + ".tmp"                    # 原子写，防半截文件
    with io.open(tmp, "w", encoding="utf-8") as f:
        json.dump({"at": at, "rows": rows}, f, ensure_ascii=False)
    os.replace(tmp, CACHE)
    return rows, at, False


AUTO_L2_MARKS = ("auto-L2", "【排查结论】", "【数据层】")


def _norm(i):
    f = i["fields"]
    sm = f.get("summary") or ""
    raw = f.get("description") or ""
    # ☠ auto-L2 自动建的 X3NEW 线上单，描述里【排查结论】【策划层】【数据层】是机器人顺手查的，会顺带提到节日道具
    #   （10-21 夜钓单 3865 因「纪念卡无流水」、希腊区标价单 3864 因「累充」被误捞）⇒ 只看标题 + 【玩家原话】。
    #   同口径见 KB\方法论\tools\x3_bug_dingtalk_loop.py festival_text()
    if any(m in raw for m in AUTO_L2_MARKS):
        raw = " ".join(re.findall(r"【玩家原话】(.*?)(?:\n|【)", raw))
    de = re.sub(r"\s+", " ", raw)
    return sm, de, (sm + " " + de).lower()


def classify_one(src, i):
    sm, de, t = _norm(i)
    s_mods = sorted({m for k, m in STRONG.items() if k.lower() in t})
    m_mods = sorted({m for k, m in MODULE.items() if k.lower() in t})
    if not s_mods and not m_mods:
        return None
    tier = "T1" if s_mods else "T2"
    # 模块名各节日共用（福箱/大富翁/累充…）：只靠模块词进来、正文又明说是别的节日 → 不算（例 X3NEW-3729「周年福箱」）
    if tier == "T2" and any(w in t for w in OTHER_FESTIVALS):
        return None
    # T1 但只在正文里被顺带提及 + 命中误报上下文 → 降到 T2
    if tier == "T1" and not any(k.lower() in sm.lower() for k in STRONG):
        if any(n in t for n in NEGATIVE_CTX) and not m_mods:
            tier = "T2"
    resident = [r for r in RESIDENT if r in t] if tier == "T2" else []
    hero_only = (tier == "T2"
                 and any(h in t for h in HERO_WORDS)
                 and all(m in HERO_MODS for m in m_mods))
    mods = s_mods + [m for m in m_mods if m not in s_mods]
    if mods == [GENERIC_MOD] and m_mods:
        mods = m_mods
    return {
        "key": i["key"], "src": src, "tier": tier,
        "summary": sm, "status": i["fields"]["status"]["name"],
        "type": i["fields"]["issuetype"]["name"],
        "created": (i["fields"].get("created") or "")[:16].replace("T", " "),
        "mods": [m for m in mods if m != GENERIC_MOD] or [GENERIC_MOD],
        "resident": resident,
        "hero_only": bool(hero_only),
    }


def build(force=False):
    raw, at, cached = fetch_raw(force)
    items, scanned = [], 0
    for src in ("X3NEW", "AI", "CS"):
        for i in raw.get(src, []):
            if src == "X3NEW" and i["fields"]["issuetype"]["name"] not in X3NEW_BUG_TYPES:
                continue
            scanned += 1
            r = classify_one(src, i)
            if r:
                items.append(r)
    items.sort(key=lambda r: (r["tier"], r["created"]))
    return items, at, scanned, cached


def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


SRC_LABEL = {"AI": ("AI客服", "#38bdf8"), "CS": ("客诉工单", "#c084fc"), "X3NEW": ("研发BUG", "#fb923c")}


def render_html():
    """返回 BUG 汇总大页签的 HTML 片段（供 x3_halloween_daily.py 内嵌）。"""
    try:
        items, at, scanned, cached = build()
    except Exception as e:
        return ('<div id="viewBugs" style="display:none"><div class="section">'
                '<div class="section-title">🐞 %s BUG 汇总</div>'
                '<div style="padding:20px;color:var(--text-muted)">Jira 查询失败：%s</div></div></div>'
                % (FEST_NAME, _esc(str(e))))

    t1 = [x for x in items if x["tier"] == "T1"]
    t2 = [x for x in items if x["tier"] == "T2"]
    cnt = Counter(m for x in items for m in x["mods"])   # 按模块聚类，扎堆的模块＝可能同根因

    def rows_html(lst):
        if not lst:
            return '<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:18px">无</td></tr>'
        out = []
        for x in sorted(lst, key=lambda r: r["created"], reverse=True):
            lab, col = SRC_LABEL.get(x["src"], (x["src"], "#8892a4"))
            flags = ""
            if x["resident"]:
                flags += ('<span class="bug-flag" title="正文同时出现常驻玩法名，可能是撞名误报">⚠常驻撞名 %s</span>'
                          % _esc("/".join(x["resident"][:2])))
            if x.get("hero_only"):
                flags += ('<span class="bug-flag" title="仅靠节日英雄名匹配，多半是英雄自身 bug，非节日玩法 bug">'
                          '⚠仅英雄名</span>')
            st = x["status"]
            stc = "#22c55e" if st in ("完成", "已解决", "关闭") else ("#fb923c" if st in ("处理中", "待验证", "待PD审核") else "#f43f5e")
            out.append(
                '<tr>'
                '<td><a href="https://jira.tap4fun.com/browse/%s" target="_blank" class="bug-key">%s</a></td>'
                '<td><span class="bug-src" style="background:%s22;color:%s">%s</span></td>'
                '<td><span style="color:%s;font-weight:600">%s</span></td>'
                '<td class="bug-mod">%s</td>'
                '<td class="bug-sum">%s%s</td>'
                '<td style="color:var(--text-muted);font-size:11px;white-space:nowrap">%s</td>'
                '</tr>' % (x["key"], x["key"], col, col, lab, stc, _esc(st),
                           _esc(" / ".join(x["mods"])), _esc(x["summary"][:110]), flags, _esc(x["created"])))
        return "".join(out)

    hot = " · ".join("%s <b>%d</b>" % (_esc(m), c) for m, c in cnt.most_common(8))
    return """<div id="viewBugs" style="display:none">
  <div class="section">
    <div class="section-title">🐞 {fest} BUG 汇总 —— 确证 {n1} 单 / 疑似 {n2} 单</div>
    <div class="bug-note">
      来源＝Jira 三个项目：<b>AI客服</b>(project=AI,component=X3) · <b>客诉工单</b>(project=CS,component=X3) · <b>研发BUG</b>(project=X3NEW)，
      扫描窗口 {since} 起共 <b>{scanned}</b> 单。
      判定词表<b>从配置表真源动态生成</b>——取 <code>ActvOnline</code> 里所有含「{key}」行的活动名（当前 {nmod} 个模块名），活动增删自动跟上。
      <br><b>T1 确证</b>＝命中{fest}专有词（圣诞/christmas/рождество/圣夜/鉴藏册/礼物工坊）或含「{key}」的活动名；<b>T2 疑似</b>＝命中{fest}模块名，需人工过一眼。
      带 <span class="bug-flag">⚠常驻撞名</span> / <span class="bug-flag">⚠仅英雄名</span> 的大概率是误报。
      AI客服单只进不出、永远「打开」，状态不代表没修。数据 {at} UTC{cachetag}。
    </div>
    <div class="bug-hot">模块扎堆（同模块多单＝可能同根因）：{hot}</div>
  </div>
  <div class="section">
    <div class="section-title" style="color:#f43f5e">T1 · 确证{fest}（{n1}）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>单号</th><th>来源</th><th>状态</th><th>模块</th><th>摘要</th><th>创建</th></tr></thead>
      <tbody>{r1}</tbody>
    </table></div>
  </div>
  <div class="section">
    <div class="section-title" style="color:#fb923c">T2 · 疑似{fest}（{n2}）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>单号</th><th>来源</th><th>状态</th><th>模块</th><th>摘要</th><th>创建</th></tr></thead>
      <tbody>{r2}</tbody>
    </table></div>
  </div>
</div>""".format(fest=FEST_NAME, key=FEST_KEY, n1=len(t1), n2=len(t2), since=SCAN_SINCE, scanned=scanned,
                 nmod=len(_CFG_MODULES), at=at[:16].replace("T", " "), cachetag="（缓存）" if cached else "",
                 hot=hot or "—", r1=rows_html(t1), r2=rows_html(t2))


BUG_CSS = """
  .bug-note { font-size:12px; color:var(--text-muted); line-height:1.8; padding:12px 14px; background:var(--surface2); border-radius:8px; }
  .bug-note code { background:var(--surface); padding:1px 5px; border-radius:3px; font-size:11px; }
  .bug-hot { margin-top:10px; font-size:12px; color:var(--text); padding:10px 14px; background:var(--surface2); border-radius:8px; }
  .bug-key { color:var(--accent); font-weight:700; text-decoration:none; font-size:12px; white-space:nowrap; }
  .bug-key:hover { text-decoration:underline; }
  .bug-src { padding:2px 7px; border-radius:4px; font-size:11px; font-weight:600; white-space:nowrap; }
  .bug-mod { font-size:11px; color:var(--accent3); white-space:nowrap; }
  .bug-sum { font-size:12px; line-height:1.6; }
  .bug-flag { display:inline-block; margin-left:6px; padding:1px 6px; border-radius:4px; background:#8892a422; color:#8892a4; font-size:10px; white-space:nowrap; }
  .view-tabs { display:flex; gap:8px; margin-bottom:18px; }
  .view-tab { padding:11px 26px; border-radius:9px; cursor:pointer; font-size:14px; font-weight:700; background:var(--surface); border:1px solid var(--border); color:var(--text-muted); transition:all .15s; }
  .view-tab:hover { background:var(--surface2); color:var(--text); }
  .view-tab.active { background:var(--accent); border-color:var(--accent); color:#fff; }
  .view-tab .vt-badge { display:inline-block; margin-left:8px; padding:1px 7px; border-radius:9px; background:#ffffff33; font-size:11px; }
"""


if __name__ == "__main__":
    its, at, n, cached = build(force=True)
    print("扫描 %d 单（%s 起，%s）→ 命中 %d" % (n, SCAN_SINCE, at[:16], len(its)))
    for tier in ("T1", "T2"):
        sub = [x for x in its if x["tier"] == tier]
        print("\n" + "=" * 76)
        print("==== %s（%d 单）====" % (("T1 确证" if tier == "T1" else "T2 疑似") + FEST_NAME, len(sub)))
        for x in sub:
            rd = ("  ⚠常驻撞名:" + ",".join(x["resident"])) if x["resident"] else ""
            ho = "  ⚠仅英雄名" if x["hero_only"] else ""
            print("  [%-5s] %-13s %-6s %-22s %s%s%s"
                  % (x["src"], x["key"], x["status"], "/".join(x["mods"])[:22], x["summary"][:44], rd, ho))
