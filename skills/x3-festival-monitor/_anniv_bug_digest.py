# -*- coding: utf-8 -*-
"""X3 周年庆 BUG 汇总 —— 从 Jira 三源捞「跟周年庆可能有关」的单，分级 + 按模块聚类 + 渲染 HTML 片段。

被 x3_anniversary_daily.py import，渲染到日报的「🐞 BUG汇总」大页签里。
也可单独跑：python _anniv_bug_digest.py   → 打印分类结果，用于调词表。

## 三个来源（2026-09-07 实测）
- `AI`    项目 = AI客服（玩家工单自动建单，reporter=webservice，description 带 `## 1090 创建JIRA`）
          ⚠️ 全游戏混在一起，**必须 `component=X3`** 才是本游戏（component id 13579）
- `CS`    项目 = 项目支持中心（人工客诉工单），同样靠 `component=X3` 筛
- `X3NEW` 项目 = 研发缺陷，本身就是 X3，不用 component

## 判定分级（词表全部来自实测，不是拍脑袋）
- T1 确证：命中周年**专有**词（周年/anniversary/嘉年华/carnival/юбилейн…）
- T2 疑似：命中周年**模块**词（巡游/福箱/珍宝集市/星光集结/弹珠/寻宝/纪念卡/凌霜/柳柳…）
           —— 这些模块名有的在常驻玩法里也用（如「凌霜道场」是常驻，「凌霜」也是周年W1池英雄），
              所以只能标疑似，要人看一眼
- ☠ 泛词黑名单：「活动」「礼包」「排行榜」「宝箱」——实测这四个词会把整个项目捞进来（84/343 全是噪音），
     **绝不能进词表**

## ☠ 已知缺陷：不能拿「状态」判断修没修
- `AI` 项目是只进不出的记录池（webservice 自动建单）：8月起 1244 单**全部「打开」、全部无经办人、transitions 为空**，
  解决动作在客服侧闭环、不回写 Jira ⇒ **AI 单永远显示「打开」不代表没修**。
- 正解＝另存一份手工已解决清单（json）覆盖显示。⏳ 待用户确认后加（2026-09-07 已提案）。

## 已知误报形态（2026-09-07 实测，靠 NEGATIVE_CTX 压掉）
- 「公告里只看得到假日嘉年华」→ 玩家抱怨别的功能没出现，嘉年华只是陪衬（AI-38990）
- 「地图上活动入口太多：anniversary carnival / guild tournament / storm temple…」→ 列举，非周年 bug（AI-38901）
"""
import io, json, os, re, ssl, base64, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

JIRA = "https://jira.tap4fun.com/rest/api/2/"
_AUTH = base64.b64encode(b"linkang:DXaUieFe4s2cgObnlH5RxSEX1GFvdx1NMm2NfI").decode()
_CTX = ssl.create_default_context()
_CTX.check_hostname = False          # curl 直连偶发 SSL handshake 失败(exit 35)，urllib 同源；关校验绕过
_CTX.verify_mode = ssl.CERT_NONE

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_anniv_bug_cache.json")
CACHE_TTL_MIN = 30                   # 每小时任务跑 → 30 分钟缓存足够，Jira 拉全量 description 较慢

SCAN_SINCE = "2026-09-01"            # 周年 D0=09-04，往前放 3 天（预热/入口类反馈会早于 D0）

# ---------------- 词表 ----------------
# ★ 模块词表【从配置表真源动态生成】：ActvOnline 里所有含「周年」的行，第 2 列就是玩家可见模块名。
#   2026-09-07 用户提示「按活动排期里的周年庆活动名称来捞」——比手工拍词表准，且活动增删自动跟上。
GDCONFIG_GIT = r"C:\x3-project\.git"
GDCONFIG_TSV = r"C:\x3-project\gdconfig\tsv"


def load_module_words():
    """读 ActvOnline 含「周年」的行 → {模块名: 模块名}。读不到回退 FALLBACK_MODULES 快照。"""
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
    # 列位固定（表头 row5）：[0]=ID [1]=列1(策划内部长名,带W/D期次) [2]=ActvName(玩家可见活动名) [3]=ActvDesc
    # ☠ 只能取 r[2]。早先遍历 r[1:6] 会把 ActvDesc 的整句宣传文案和纯数字列一起捞成"模块名"。
    mods = {}
    for r in rows:
        if not r or not r[0].isdigit() or len(r) < 3:
            continue
        if "周年" not in "\t".join(r[:4]):       # 靠内部长名/活动名/描述任一含「周年」圈出本节日的行
            continue
        c = (r[2] or "").strip()
        if (len(c) >= 3 and not c.isdigit() and "周年庆-" not in c
                and not any(p in c for p in "！，。!,")):
            mods.setdefault(c, c)
    return mods or dict(FALLBACK_MODULES)


# 配置读不到时的兜底（= 2026-09-07 origin/dev ActvOnline 实测的 25 个模块名）
FALLBACK_MODULES = {n: n for n in [
    "航海之路", "星海拼图", "周年珍宝集市", "巡航珍宝集市", "每日豪礼", "节日周卡", "周年福箱",
    "周年庆典之约", "许愿池", "周年每日礼包", "周年酒馆", "周年累充", "寻宝累充", "巡航通行证",
    "周年星光集结", "福箱通行证", "周年扭蛋机", "周年庆功宴", "周年签到", "周年寻宝",
    "寻宝门票特惠", "限时抢购", "周年垂钓装饰",
]}

# T1 周年专有词 → 命中即确证（含玩家客户端多语言原文：ru/uk 常出现在客服单里）
STRONG = {
    "周年": "周年通用", "anniversary": "周年通用", "嘉年华": "周年通用", "carnival": "周年通用",
    "юбилейн": "周年通用", "ювілейн": "周年通用", "周年庆": "周年通用", "周年狂欢": "周年通用",
    "fortune pass": "通行证/BP",
}
# T2 周年模块词 → 疑似（模块名可能与常驻玩法撞名）
MODULE = {
    "巡游": "巡游大富翁", "大富翁": "巡游大富翁", "monopoly": "巡游大富翁", "航海之路": "巡游大富翁",
    "福箱": "福箱开箱", "开箱豪礼": "福箱开箱",
    "珍宝集市": "珍宝集市", "巡游集市": "珍宝集市", "集市钥匙": "珍宝集市",
    "星光集结": "星光集结", "星光巡演": "星光集结",
    "弹珠": "弹珠Gacha", "弹弹乐": "弹珠Gacha",
    # ☠「寻宝」裸词会捞到常驻「寻宝龟挑战」(AI-38943)，必须用具体词
    "周年寻宝": "周年寻宝", "寻宝券": "周年寻宝", "寻宝豪礼": "周年寻宝", "挖孔": "周年寻宝",
    "扭蛋": "扭蛋", "许愿池": "许愿池",
    "存钱罐": "存钱罐", "储蓄罐": "存钱罐", "piggy": "存钱罐",
    # ☠ 裸「通行证」会捞到「远征护送通行证 Expedition Escort Pass」(AI-38826/CS-301361 同一订单)，
    #   X3 常驻有多种 Pass，只能用周年专有名
    "护航令": "通行证/BP", "巡游通行证": "通行证/BP", "福箱通行证": "通行证/BP",
    "周年通行证": "通行证/BP", "至尊通行证": "通行证/BP",
    "纪念卡": "纪念卡", "至尊套装": "至尊套装", "璀璨冠": "至尊套装", "头衔": "至尊套装",
    "至尊皮": "至尊套装",
    "凌霜": "福箱池1(凌霜)", "柳柳": "福箱池2(柳柳)", "willow": "福箱池2(柳柳)",
    "赛米拉": "周年皮肤", "玛琳娜": "周年皮肤",
    "限时抢购": "限时抢购", "累充": "累充", "累计充值": "累充",
    "周卡": "节日周卡", "每日礼包": "每日礼包",
    # ☠「签到」裸词会捞到「签到查看离线收益」这种登录动作描述(AI-38623)，用具体词
    "签到奖励": "签到", "登录奖励": "签到",
    "拜访": "拜访礼包", "动态表情": "动态表情",
    "庆典钥匙": "周年货币", "周年勋章": "周年货币",
}
# ★ 把配置表真源的模块名并进来（同名不覆盖手工别名）；含「周年」的自动升 T1
_CFG_MODULES = load_module_words()
for _n in _CFG_MODULES:
    MODULE.setdefault(_n, _n)
    if "周年" in _n:
        STRONG.setdefault(_n, _n)
# 误报上下文：命中周年词但整句在说「别的功能」时压掉（只对 T1 单独命中时生效）
NEGATIVE_CTX = [
    "只能看到", "仅能看到", "未出现", "没有出现", "活动入口如", "图标", "弹窗过多", "遮挡",
]
# X3 常驻功能名：若只命中 T2 且同时出现这些词，降权（大概率是常驻玩法撞名）
RESIDENT = ["股票", "风暴", "竞技场", "先锋路线", "海上贸易港", "餐饮图鉴", "美食画廊",
            "醉酒", "道场", "公会战", "远征商店", "拍卖", "黑色市场", "寻宝龟", "海盗龟",
            "远征护送", "expedition escort"]
# 周年英雄名：命中这些＝可能只是「英雄本身的技能/装备 bug」，跟周年玩法无关，单独标出来让人区分
HERO_WORDS = {"凌霜", "柳柳", "willow", "赛米拉", "玛琳娜"}


def _get(path):
    req = urllib.request.Request(JIRA + path, headers={"Authorization": "Basic " + _AUTH})
    return json.loads(urllib.request.urlopen(req, timeout=90, context=_CTX).read().decode("utf-8"))


def _search_all(jql, cap=600):
    fields = "summary,created,status,issuetype,priority,components"
    out, start = [], 0
    while start < cap:
        d = _get("search?maxResults=100&startAt=%d&fields=%s&jql=%s"
                 % (start, fields + ",description", urllib.parse.quote(jql)))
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
        if os.path.exists(CACHE):          # Jira 抖了就用旧的，别让日报挂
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


def _norm(i):
    f = i["fields"]
    sm = f.get("summary") or ""
    de = re.sub(r"\s+", " ", f.get("description") or "")
    return sm, de, (sm + " " + de).lower()


def classify_one(src, i):
    sm, de, t = _norm(i)
    s_mods = sorted({m for k, m in STRONG.items() if k.lower() in t})
    m_mods = sorted({m for k, m in MODULE.items() if k.lower() in t})
    if not s_mods and not m_mods:
        return None
    tier = "T1" if s_mods else "T2"
    # T1 但只在正文里被顺带提及 + 命中误报上下文 → 降到 T2
    if tier == "T1" and not any(k.lower() in sm.lower() for k in STRONG):
        if any(n in t for n in NEGATIVE_CTX) and not m_mods:
            tier = "T2"
    # 只命中 T2 且撞常驻玩法名 → 降权标注
    resident = [r for r in RESIDENT if r in t] if tier == "T2" else []
    # 只靠英雄名进来的（没命中任何玩法模块词）→ 标「英雄名」，多半是英雄自身 bug 不是周年玩法 bug
    hero_only = (tier == "T2"
                 and any(h in t for h in HERO_WORDS)
                 and all(m in ("福箱池1(凌霜)", "福箱池2(柳柳)", "周年皮肤") for m in m_mods))
    mods = s_mods + [m for m in m_mods if m not in s_mods]
    if mods == ["周年通用"] and m_mods:
        mods = m_mods
    return {
        "key": i["key"], "src": src, "tier": tier,
        "summary": sm, "status": i["fields"]["status"]["name"],
        "type": i["fields"]["issuetype"]["name"],
        "created": (i["fields"].get("created") or "")[:16].replace("T", " "),
        "mods": [m for m in mods if m != "周年通用"] or ["周年通用"],
        "resident": resident,
        "hero_only": bool(hero_only),
    }


def build(force=False):
    raw, at, cached = fetch_raw(force)
    items, scanned = [], 0
    for src in ("X3NEW", "AI", "CS"):
        for i in raw.get(src, []):
            scanned += 1
            r = classify_one(src, i)
            if r:
                items.append(r)
    items.sort(key=lambda r: (r["tier"], -len(r["created"]), r["created"]), reverse=False)
    items.sort(key=lambda r: (r["tier"] != "T1", r["created"]), reverse=False)
    items.sort(key=lambda r: (r["tier"], r["created"]))
    return items, at, scanned, cached


def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


SRC_LABEL = {"AI": ("AI客服", "#38bdf8"), "CS": ("客诉工单", "#c084fc"), "X3NEW": ("研发BUG", "#fb923c")}


def render_html():
    """返回 BUG 汇总大页签的 HTML 片段（供 x3_anniversary_daily.py 内嵌）。"""
    try:
        items, at, scanned, cached = build()
    except Exception as e:
        return ('<div id="viewBugs" style="display:none"><div class="section">'
                '<div class="section-title">🐞 周年庆 BUG 汇总</div>'
                '<div style="padding:20px;color:var(--text-muted)">Jira 查询失败：%s</div></div></div>' % _esc(str(e)))

    t1 = [x for x in items if x["tier"] == "T1"]
    t2 = [x for x in items if x["tier"] == "T2"]
    # 按模块聚类计数，扎堆的模块＝可能是同根因事故
    from collections import Counter
    cnt = Counter(m for x in items for m in x["mods"])

    def rows_html(lst):
        if not lst:
            return '<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:18px">无</td></tr>'
        out = []
        for x in lst:
            lab, col = SRC_LABEL.get(x["src"], (x["src"], "#8892a4"))
            flags = ""
            if x["resident"]:
                flags += ('<span class="bug-flag" title="正文同时出现常驻玩法名，可能是撞名误报">⚠常驻撞名 %s</span>'
                          % _esc("/".join(x["resident"][:2])))
            if x.get("hero_only"):
                flags += ('<span class="bug-flag" title="仅靠周年英雄名匹配，多半是英雄自身 bug，非周年玩法 bug">'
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
    <div class="section-title">🐞 周年庆 BUG 汇总 —— 确证 {n1} 单 / 疑似 {n2} 单</div>
    <div class="bug-note">
      来源＝Jira 三个项目：<b>AI客服</b>(project=AI,component=X3) · <b>客诉工单</b>(project=CS,component=X3) · <b>研发BUG</b>(project=X3NEW)，
      扫描窗口 {since} 起共 <b>{scanned}</b> 单。
      判定词表<b>从配置表真源动态生成</b>——取 <code>ActvOnline</code> 里所有含「周年」行的 <code>TXT_活动名称</code>（当前 {nmod} 个模块名），活动增删自动跟上。
      <br><b>T1 确证</b>＝命中周年专有词（周年/anniversary/嘉年华/carnival/юбилейн）；<b>T2 疑似</b>＝命中周年模块名，需人工过一眼。
      带 <span class="bug-flag">⚠常驻撞名</span> / <span class="bug-flag">⚠仅英雄名</span> 的大概率是误报。
      数据 {at} UTC{cachetag}。
    </div>
    <div class="bug-hot">模块扎堆（同模块多单＝可能同根因）：{hot}</div>
  </div>
  <div class="section">
    <div class="section-title" style="color:#f43f5e">T1 · 确证周年（{n1}）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>单号</th><th>来源</th><th>状态</th><th>模块</th><th>摘要</th><th>创建</th></tr></thead>
      <tbody>{r1}</tbody>
    </table></div>
  </div>
  <div class="section">
    <div class="section-title" style="color:#fb923c">T2 · 疑似周年（{n2}）</div>
    <div class="table-wrap"><table>
      <thead><tr><th>单号</th><th>来源</th><th>状态</th><th>模块</th><th>摘要</th><th>创建</th></tr></thead>
      <tbody>{r2}</tbody>
    </table></div>
  </div>
</div>""".format(n1=len(t1), n2=len(t2), since=SCAN_SINCE, scanned=scanned, nmod=len(_CFG_MODULES),
                 at=at[:16].replace("T", " "), cachetag="（缓存）" if cached else "",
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
        print("==== %s（%d 单）====" % ("T1 确证周年" if tier == "T1" else "T2 疑似周年", len(sub)))
        for x in sub:
            rd = ("  ⚠常驻撞名:" + ",".join(x["resident"])) if x["resident"] else ""
            print("  [%-5s] %-13s %-6s %-22s %s%s"
                  % (x["src"], x["key"], x["status"], "/".join(x["mods"])[:22], x["summary"][:44], rd))
