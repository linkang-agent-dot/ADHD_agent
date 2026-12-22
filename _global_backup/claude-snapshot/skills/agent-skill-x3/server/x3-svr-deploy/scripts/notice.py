#!/usr/bin/env python3
"""x3-svr-deploy 的钉钉通知:部署前(提交成功后、首批停服前)、部署完成、部署中止、部署后监控结论。

通道复用 qa/x3-dlc-update 的 notify-dlc.js:与 x3-svr-hotfix 发布通知同一个群、同一道「先预览才能发正式群」闸门。
`run --apply` 是人确认的唯一卡点(铁律 2),同时授权本次部署的通知,所以这里预览后直接发送(同 hotfix 铁律 1)。
通知失败只告警 + 记待补,不影响部署本身;补发走 `notice --resend --apply`。

子命令:notice(列最近的通知 / 补发失败的)。
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import analyze as A
import build_gate as B
import rounds as R

# 正式发布群的机器人关键词是 entrance;正文不带它,notify-dlc.js 会在标题后补「(entrance已生效)」误导读者
KEYWORD_LINE = "本次未操作客户端 entrance。"
NOTICE_KEEP = 30
PROBLEM_LINES = 5
HALT_SENT = False  # 本进程已发过中止通知(auto 暂停时不再重复发)


def enabled(env, pref):
    """auto:只有 gold 通知(beta/dev 发到正式发布群是噪声);on / off 显式覆盖。"""
    return pref == "on" or (pref == "auto" and env == "gold")


def pref(env):
    return D.state_get(env, "notice_pref") or "auto"


def _node(argv):
    script = Path(D.REPO_ROOT or Path.home()) / "qa/x3-dlc-update/scripts/notify-dlc.js"
    try:
        r = subprocess.run(["node", str(script), *argv], check=False, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, "调用 node 失败:%s" % e
    return r.returncode, r.stdout + r.stderr


def _record(env, rec):
    st = D.load_state()
    lst = st.setdefault(env, {}).setdefault("notices", [])
    lst.append(rec)
    del lst[:-NOTICE_KEEP]
    D.save_state(st)


def send(env, kind, title, versions, content, label=None, *, mid=None):
    """预览(落 notify-dlc.js 的戳记)→ --send。返回是否发出;失败不抛异常。label 是内容段分隔标签的唯一来源(默认 CONTENT_LABEL;记录里存的也是它,补发沿用)。
    参数顺序对上 message() 的 (标题, 正文, 内容段, 标签):send(env, kind, *message(...), mid=mid)。"""
    if label not in (None, CONTENT_LABEL, NOTE_LABEL):  # 老写法 send(env, k, t, v, c, mid) 会把单号当标签发进群
        raise TypeError("send() 第 6 个参数是内容段标签(%r 不是),维护单号要写 mid=" % (label,))
    label = label if label is not None else CONTENT_LABEL
    argv = ["--env", env, "--title", title, "--versions", versions,
            "--content-label", label, "--content", content]
    rc, out = _node(argv)
    if rc == 0:
        rc, out = _node(argv + ["--send"])
    ok = rc == 0 and '"errcode":0' in out.replace(" ", "")
    _record(env, {"ts": int(time.time()), "kind": kind, "mid": mid, "ok": ok, "title": title,
                  "versions": versions, "content": content, "content_label": label,
                  "resp": out.strip()[-300:]})
    if ok:
        print("  ✔ 钉钉通知已发出:%s" % title)
    else:
        print("  ⚠⚠ 钉钉通知没发出(%s):%s" % (title, out.strip()[-200:]))
        print("     ▶ 部署本身不受影响。排除原因后补发:deploy_cli.py notice --env %s --resend --apply" % env)
    return ok


def _hm(ms):
    return time.strftime("%m-%d %H:%M", time.localtime(ms / 1000)) if ms else "?"


def _title(env, text):
    return "【X3 %s】%s" % (env.capitalize(), text)


def _scope_line(recs):
    """按服(play + map 算一个)分跨服 / 中心服 / 游戏服:完成通知只写「113 服」时读者对不上开始通知的「游戏服 107 服」。"""
    types = {}
    for r in recs:
        types.setdefault(R._base_of(r), set()).add(r.get("typeName"))
    n = {"跨服": 0, "中心服": 0, "游戏服": 0}
    for ts in types.values():
        n["跨服" if "KvkMapService" in ts else "中心服" if "CenterService" in ts else "游戏服"] += 1
    parts = ["%s %d" % (k, v) for k, v in n.items() if v]
    if len(parts) == 1:
        return parts[0] + " 服"
    return "共 %d 服(%s)" % (len(types), " + ".join(parts))


def _mids(mids):
    """1963,1964,…,1968 → 1963~1968。"""
    ms = [int(m) for m in mids if str(m).isdigit()]
    if len(ms) == len(mids) and len(ms) > 2 and ms == list(range(ms[0], ms[0] + len(ms))):
        return "%d~%d" % (ms[0], ms[-1])
    return ",".join(str(m) for m in mids)


BULLET = "· "  # 概要 / 处置类列表前缀。正式群 msgtype=text,不渲染 Markdown(加粗不可用,X2 经验):节标题用 sect() 的 ━━线,更新内容条目按类内编号


def sect(h):
    """纯文本节标题:━━ 标题 ━━。"""
    return "━━ %s ━━" % h


CONTENT_LABEL = "━━ 更新内容 ━━"  # 内容段分隔标签:经 --content-label 传给 notify-dlc.js(默认「更新内容：」),与节标题统一
# 过程通知(切导量 / 暂停 / 卡住 / 中止)的内容段只有一句指回开始通知:标题不承诺「更新内容」。
# 不用空标签:notify-dlc.js 把空串当裸 flag,会回落到默认「更新内容：」(它是 hotfix / DLC 共用的通道,不为此改)
NOTE_LABEL = "━━ 备注 ━━"


def compose(sections):
    """[(节标题, [行…])] → 正文:「━━ 节标题 ━━」+「· 行」,节间空行,开头空一行和标题隔开;空节不出。"""
    return "\n" + "\n\n".join("\n".join([sect(h)] + [BULLET + x for x in rows]) for h, rows in sections if rows)


def sheet_url(env, mid=None):
    """本次部署 Sheets 登记行的链接(没登记 / 没写成 = None)。按批次号找,不会拿到上一次部署的行。"""
    import record as REC  # record 导入了本模块,放函数里避免循环导入

    rd = REC._round_of(env, mid)
    ts = rd.get("started") if rd else (D.state_get(env, "submit") or {}).get("ts")
    if not ts:
        return None
    bid = REC.batch_id(env, ts)
    return next((x["detail"] for x in reversed(D.state_get(env, "records") or [])
                 if x.get("ok") and x["row"]["batch_id"] == bid and x.get("detail")), None)


def tail(env, mid=None, link=False):
    """(内容段, 标签)。notify-dlc.js 在正文后插标签再接这段,群关键词句放全文末尾。
    link:完成 / 监控结论放 Sheets 登记行链接(读的人会回头看这次改了什么),标签「更新内容」;
    过程中的切导量 / 暂停 / 卡住、以及没有登记行的,只指回开始通知,标签「备注」。"""
    url = sheet_url(env, mid) if link else None
    if url:
        return "完整清单:" + url + "\n" + KEYWORD_LINE, CONTENT_LABEL
    return "更新清单见部署开始通知\n" + KEYWORD_LINE, NOTE_LABEL


def message(env, title, sections, mid=None, link=False):
    """各阶段推送统一格式:(标题, 正文, 内容段, 内容段标签),直接 send(env, kind, *message(...), mid=mid)。
    处置写给群里的人看的判据(什么问题、大概怎么处理),不写命令行。"""
    return (_title(env, title), compose(sections)) + tail(env, mid, link)


PER_CATEGORY = 4  # 通知里每类列几条;完整清单在 Sheets 登记行
# 停服原因给群里的人看结论:analyze 的路径分类原因(给操作人的)换成人话
HUMAN_REASON = (
    ("主工程代码", "服务端主程序改动"),
    ("镜像构建 / 运行时", "服务器镜像构建配置改动"),
    ("服务端启动资源", "服务端启动时加载的配置 / 寻路网格改动"),
)


def _table_families(tables):
    """没有代表功能名时退回表名前缀(ActvFishingGameCfg / ActvFishingGameDrop → ActvFishingGame)。"""
    fam = {}
    for t in tables:
        head = "".join(re.findall(r"[A-Z][a-z0-9]*", t)[:3]) or t
        fam[head] = fam.get(head, 0) + 1
    return "、".join(sorted(fam, key=lambda k: -fam[k])[:2])


def stop_lines(analysis, force_update=None):
    """为什么要停服(人话)。不出现「确认…」这类操作人待办,不直接罗列英文表名(2026-11-05 gold 复盘)。
    force_update:True / False 写明强不强更;None(不知道,如 Sheets 收尾补写)只说协议有调整。"""
    out = []
    tables = analysis.get("schema_tables") or []
    if tables:
        feats = []
        for t in analysis.get("schema_features") or []:
            head, sep, _ = t.partition("：")  # 「金海时代:上线即开类型…」只取主题
            f = head if sep and len(head) <= 8 else A.brief(t, 12).rstrip("…")
            if f not in feats:
                feats.append(f)
        out.append("新增 / 调整配置表结构 %d 张(%s 等)" % (len(tables), "、".join(feats[:2]) or _table_families(tables)))
    protocol = analysis.get("protocol")
    for r in analysis.get("stop_reasons") or []:
        if r.startswith("表结构变更"):
            continue
        if r.startswith("协议变更"):
            protocol = True
            continue
        line = next((h for k, h in HUMAN_REASON if r.startswith(k)), r)
        if line not in out:
            out.append(line)
    if protocol:
        strong = "强更与否见部署前通知" if force_update is None else (
            "本次强更(所有批次最后统一放服)" if force_update else "本次不强更")
        out.append("协议有调整," + strong)
    return out or ["未发现必须停服的改动(分析结论:%s)" % A.NAME[analysis["verdict"]]]


def update_items(analysis):
    """更新条目(全量)。升级前落的 analysis 没有 items,从它存的单元现算。"""
    if analysis.get("items") is not None:
        return analysis["items"]
    return A.digest(analysis.get("units") or [])


def untitled_units(analysis):
    """没有功能标题、没列进更新条目的单元。升级前落的 analysis 没有这项,从它存的单元现算。"""
    if analysis.get("untitled") is not None:
        return analysis["untitled"]
    return A.untitled(analysis.get("units") or [])


def untitled_line(analysis):
    """「另有 N 项改动没有功能标题,未列入(其中 M 项需停服)」;没有就 None。"""
    un = untitled_units(analysis)
    if not un:
        return None
    n_stop = sum(1 for x in un if x["verdict"] == A.STOP)
    return "另有 %d 项改动没有功能标题,未列入%s" % (len(un), "(其中 %d 项需停服)" % n_stop if n_stop else "")


def sheet_ref(sheet):
    """完整清单指向别人也能打开的地方:Sheets 登记行;写失败时给页签 + 批次号(补写后同一行)。"""
    if not sheet:
        return None
    if sheet.get("url"):
        return "完整清单:" + sheet["url"]
    return "完整清单:Google Sheets 发布文档「X3_服务器部署」页签,批次号 %s" % sheet["batch_id"]


def _in_category(cat, text):
    """「海螺通讯:引导期间…」列在【海螺通讯】下时去掉重复的前缀。"""
    head, sep, rest = text.partition("：")
    return rest if sep and rest and len(head) <= 6 and head in cat else text


def analysis_blocks(analysis, force_update=None, sheet=None):
    """(停服原因段, 更新内容)。更新内容按功能聚类,每类列前几条,单条在标点处断开,不硬截半句。"""
    if not analysis:
        return sect("为什么要停服") + "\n" + BULLET + "未做改动分析", "(未做改动分析)\n\n" + KEYWORD_LINE
    head = "\n".join([sect("为什么要停服")] + [BULLET + r for r in stop_lines(analysis, force_update)])
    blocks = []
    for cat, rows in A.grouped(update_items(analysis)):
        lines = ["【%s %d 项】" % (cat, len(rows))] + ["%d. %s" % (i, A.brief(_in_category(cat, r["text"])))
                                                     for i, r in enumerate(rows[:PER_CATEGORY], 1)]
        if len(rows) > PER_CATEGORY:
            lines.append("  …另 %d 项" % (len(rows) - PER_CATEGORY))
        blocks.append("\n".join(lines))
    tail = [x for x in (untitled_line(analysis), sheet_ref(sheet)) if x]
    if analysis.get("expand_dropped"):
        tail.append("另有 %d 条改动超出统计上限未列入(不影响停服判断)" % analysis["expand_dropped"])
    blocks.append("\n".join(tail + [KEYWORD_LINE]))
    return head, "\n\n".join(blocks if len(blocks) > 1 else ["(无服务端改动)"] + blocks)


def sectioned(overview, analysis, force_update=None, sheet=None):
    """版本块:部署概要一段、停服原因一段,段间空行;开头空一行和标题隔开。
    notify-dlc.js 在版本块后插内容标签(默认「更新内容：」;deploy 经 --content-label 传「━━ 更新内容 ━━」)再接更新内容,群关键词放在更新内容末尾。"""
    head, content = analysis_blocks(analysis, force_update, sheet)
    return "\n" + "\n\n".join(["\n".join([sect("部署概要")] + [BULLET + x for x in overview]), head]), content


def pre_message(env, mid, batches, tag, force_update, analysis, build, phase, operator, sheet=None):
    recs = R.recs_from_order({"batches": batches})
    stops = [b["stopTime"] for b in batches if b.get("stopTime")]
    servings = [b["servingTime"] for b in batches if b.get("servingTime")]
    lines = [
        "时间:%s 首批停服,预计 %s 末批放服" % (_hm(min(stops) if stops else None), _hm(max(servings) if servings else None)),
        "范围:%s,分 %d 批%s" % (_scope_line(recs), len(batches), ";所有批次最后统一放服" if force_update else ""),
        "维护单:%s%s" % (mid, "(轮次阶段 %s)" % phase if phase else ""),
    ]
    if analysis:
        lines.append("版本:%s → %s%s" % (analysis["base"][:7], analysis["head"][:7],
                                        "(%s 构建 #%s)" % (tag, build.get("hid")) if build else ""))
    elif build:
        lines.append("版本:%s(%s 构建 #%s)" % ((build.get("commit") or "")[:7], tag, build.get("hid")))
    lines.append("操作人:%s" % operator)
    return (_title(env, "服务器停服部署即将开始"),) + sectioned(lines, analysis, bool(force_update), sheet)


def _version(env, commit):
    """base → head:分析的 head 就是这次部署的 commit 时带上 base。"""
    a = D.state_get(env, "analysis") or {}
    c = (commit or "")[:7] or "未知"
    return "%s → %s" % (a["base"][:7], c) if commit and a.get("head") == commit and a.get("base") else c


def done_message(env, mids, recs, commit, checkpoints):
    return message(env, "服务器停服部署完成,已放服", [
        ("结果", ["%s,全部起服并通过验活" % _scope_line(recs), "版本:%s" % _version(env, commit)]),
        ("接下来", ["放服后第 %s 分钟自动检查报错与玩家登录,有异常另发通知" % "/".join(str(c) for c in checkpoints)
                 if checkpoints else "本次未开启部署后监控"]),
        ("记录", ["iGame 维护单 %s" % _mids(mids)]),
    ], mids[-1] if mids else None, link=True)


# 中止原因关键词 → (影响, 处置):同一句「去 iGame 重试」对盯盘超时、维护单被中断并不对
HALT_GUIDE = (
    ("起服失败", "失败的服玩家进不去;不止损的话影响会扩大到后面的批次",
     "操作人先中断后续批次止损,再看失败服的报错:在 iGame 维护页「继续 / 重试」,或在 kadmin 单独拉起"),
    ("盯盘时限", "iGame 可能还在推进,但工具不再跟进,后面完成的批次也不会自动验活",
     "操作人在 iGame 维护页确认实际进度;全部完成后逐服确认都起来了"),
    ("被中断", "中断不回滚:已停服的服不会自己起来,玩家暂时进不去",
     "操作人逐个确认各服状态,没起来的在 kadmin 拉起或在 iGame 重试"),
    # 必须排在「验活」前:原因里也有「验活」二字,但这是工具不知道本单有哪些服,不是有服没通过验活
    ("service 列表", "iGame 显示全部完成,但工具不知道本单有哪些服,没法逐服确认都起来了",
     "操作人按 iGame 维护单里的服清单逐个确认都已起服,没起来的在 kadmin 拉起"),
    ("验活","部分服可能没起来或无法确认,玩家可能进不去",
     "操作人逐个核对没通过验活的服,没起来的在 kadmin 拉起"),
)


def halt_message(env, mid, reason):
    impact, todo = next(((i, t) for k, i, t in HALT_GUIDE if k in reason),
                        ("已停服的服不会自己起来,玩家暂时进不去(中断不回滚)", "操作人在 iGame 维护页看报错,用「继续 / 重试」恢复"))
    return message(env, "服务器部署中止,需人工处理", [
        ("发生了什么", ["维护单 %s 中止:%s" % (mid, reason)]),
        ("影响", [impact]),
        ("谁来处理", [todo]),
    ], mid)


def _sample(s):
    """报错样例只取首行:原样截 100 字会把「**StackTrace**」和半行堆栈带进群里(2026-11-05 gold)。"""
    first = re.split(r"\*\*StackTrace\*\*|\n", s or "", maxsplit=1)[0]
    return A.brief(re.sub(r"\s+", " ", first.replace("*", "")).strip(), 70)


def _problem_line(p):
    if p["kind"] == "silent":
        return "放服后无人登录:服 %s(停服前 1 小时有 %s 个玩家登录)" % (p["sid"], p["base"])
    if p["kind"] == "truncated":
        return "报错量超出单次查询上限,无法完整统计"
    what = "新增报错" if p["kind"] == "new" else "报错激增"
    return "%s %d 条(%d 个服务):%s" % (what, p["cnt"], p["nsvc"], _sample(p["sample"]))


def observe_message(env, mids, res):
    rec = ("记录", ["iGame 维护单 %s" % _mids(mids)])
    mid = mids[-1] if mids else None
    cps = "/".join(str(c) for c in res.get("checkpoints") or [])
    if res["result"] == "PASS":
        return message(env, "部署后监控通过", [
            ("结果", ["放服后第 %s 分钟:没有新增或激增的报错,各服放服后都有玩家登录" % cps]), rec], mid, link=True)
    if res["result"] == "CHECK":
        hits = res.get("hits") or [res.get("checkpoint")]
        if res.get("partial"):  # 首个检查点命中就先报,监控继续
            head = "第 %s 分钟检查发现(继续观察到第 %s 分钟,结束后再发结论)" % (hits[0], (res.get("checkpoints") or ["?"])[-1])
        else:
            head = "第 %s 分钟检查发现" % "/".join(str(c) for c in hits)
        found = [_problem_line(p) for p in res["problems"][:PROBLEM_LINES]]
        if len(res["problems"]) > PROBLEM_LINES:
            found.append("…另有 %d 项" % (len(res["problems"]) - PROBLEM_LINES))
        if res.get("error") and not res.get("partial"):
            found.append("第 %s 分钟起监控查询失败,后续检查点没跑完:%s" % (res.get("failed_at"), res["error"][:100]))
        return message(env, "部署后监控发现异常,请相关负责人确认", [
            (head, found),
            ("谁来处理", ["相关功能负责人确认是否本次改动引起:是 → 热更修复或再发版;已有问题 → 记录",
                       "部署已完成,工具不做处置"]), rec], mid, link=True)
    return message(env, "部署后监控查询失败,需人工处理", [
        ("发生了什么", ["Loki 查询失败,部署后的报错与登录检查没做成:%s" % res.get("error", "")[:120]]),
        ("影响", ["部署本身已完成;只是不知道放服后有没有新报错,不能当作监控通过"]),
        ("谁来处理", ["操作人等 Loki 恢复后补跑部署后监控,或人工看放服后的报错与登录"]), rec], mid, link=True)


def _operator(args):
    who = (getattr(args, "operator", "") or "").strip()
    if who:
        return who
    try:
        r = subprocess.run(["git", "-C", str(D.REPO_ROOT or "."), "config", "user.name"],
                           check=False, capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or "未知"
    except (OSError, subprocess.TimeoutExpired):
        return "未知"


def pre(args, mid, payload, phase, sheet=None):
    """run 的部署前通知。dry-run 打印草稿(--apply 时原样发);--apply 提交成功、Sheets 登记之后发(要带登记行链接)。"""
    env = args.env
    if R.legacy(R._active(env)):
        print("\n  通知:本轮是升级前开的,沿用原行为不发(新开的轮次才发)")
        return
    p = getattr(args, "notify", "auto")
    on = enabled(env, p) and not getattr(args, "quiet_pre", False)  # auto 开始时已发过总通知
    msg = pre_message(env, mid if mid else "<提交后生成>", payload["batches"], payload["serverVersion"],
                      bool(payload.get("releaseAfterAllDone")), D.state_get(env, "analysis"),
                      B.frozen_for(env).get("build"), phase, _operator(args), sheet)
    if not getattr(args, "apply", False):
        if not on:
            print("\n  通知:关(beta / dev 默认不发;--notify on 打开)")
            return
        print("\n=== 部署前通知草稿(--apply 提交成功后发到钉钉发布群;部署完成 / 中止 / 监控结论另发)===")
        title, versions, content = msg
        print("\n".join([title, versions, "", CONTENT_LABEL, content]))  # 与 notify-dlc.js 的拼法一致,草稿即实发
        return
    D.state_put(env, "notice_pref", p)  # 收尾 / 中止 / verify-phase 收尾沿用本次的选择
    D.state_put(env, "record_pref", getattr(args, "record", "auto"))
    if on:
        send(env, "pre", *msg, mid=mid)


def on_halt(env, mid, reason):
    global HALT_SENT
    if enabled(env, pref(env)) and not R.legacy(R._active(env)):
        HALT_SENT = True
        send(env, "halt", *halt_message(env, mid, reason), mid=mid)


def on_stuck(env, mid, err):
    """盯盘取维护单持续失败:部署本身仍由 iGame 按时刻表推进,工具看不到进度、也验不了活。"""
    if not enabled(env, pref(env)) or R.legacy(R._active(env)):
        return
    fix = ("iGame 登录凭据失效:操作人重新登录 iGame,把执行机上的 token 与 clientId 换成新的"
           "(.env 的 X3_IGAME_TOKEN_%s / X3_IGAME_CLIENTID_%s,须同一浏览器会话),换完盯盘自动恢复"
           % (env.upper(), env.upper()) if err == "401" else "执行机连不上 iGame:操作人检查执行机网络,恢复后盯盘自动继续")
    send(env, "stuck", *message(env, "部署盯盘取不到进度,需人工处理", [
        ("发生了什么", ["维护单 %s:取 iGame 进度失败(%s),已持续 5 分钟以上" % (mid, err)]),
        ("影响", ["维护单仍由 iGame 按时刻表推进,但工具看不到进度、验不了起服"]),
        ("谁来处理", [fix]),
    ], mid), mid=mid)


def on_batch_stuck(env, mid, batch_no, step_name, minutes, n_ok, bad):
    """一批在同一步停留过久(iGame autoException 可能一直是 0)。bad = 没起 / 查不到的 service 明细行。"""
    if not enabled(env, pref(env)) or R.legacy(R._active(env)):
        return
    bad_lines = [x[:140] for x in bad[:PROBLEM_LINES]]
    if len(bad) > PROBLEM_LINES:
        bad_lines.append("…另有 %d 个" % (len(bad) - PROBLEM_LINES))
    send(env, "batch_stuck", *message(env, "部署批次卡住,需人工处理", [
        ("发生了什么", ["维护单 %s 第 %s 批停在「%s」已 %d 分钟" % (mid, batch_no, step_name, minutes),
                   "已起 %d 个服务,没起 / 查不到 %d 个" % (n_ok, len(bad))]),
        ("没起来的", bad_lines),
        ("谁来处理", ["操作人在 iGame 维护页看该批报错 →「继续 / 重试」(会重跑整批启动,已起的服会再重启一次)",
                   "个别服也可以在 kadmin 单独拉起"]),
    ], mid), mid=mid)


def on_overtime(env, mid, progress):
    """到了预计时限仍未全批 END:盯盘顺延继续,先让人知道。"""
    if not enabled(env, pref(env)) or R.legacy(R._active(env)):
        return
    send(env, "overtime", *message(env, "部署超出预计时间,请人工确认", [
        ("发生了什么", ["维护单 %s 到了预计时限仍未全部完成,盯盘已顺延继续" % mid,
                   "iGame 当前:%s" % (progress or "未知")[:200]]),
        ("影响", ["不代表部署失败;放服可能比预告的时间晚"]),
        ("谁来处理", ["操作人在 iGame 维护页看是否有批次卡住或报错,有服没起来的在 kadmin 拉起"]),
    ], mid), mid=mid)


def cmd_notice(args):
    env = args.env
    lst = D.state_get(env, "notices") or []
    if not args.resend:
        if not lst:
            print("%s 没有通知记录" % env)
        for x in lst[-10:]:
            print("%s  %-7s 单 %-6s %s  %s" % (time.strftime("%m-%d %H:%M", time.localtime(x["ts"])), x["kind"],
                                             x.get("mid") or "-", "✔" if x["ok"] else "✗ 待补", x["title"]))
        return
    todo = next((x for x in reversed(lst) if not x["ok"] and not x.get("resent_ts")), None)
    if todo and any(y["ok"] and y["ts"] > todo["ts"] and y.get("mid") == todo.get("mid") for y in lst):
        print("%s 最近一条没发出的(%s)之后同一单已有更新的通知发出,补发会是过期信息,跳过;要发请人工判断" % (env, todo["title"]))
        return
    if not todo:
        print("%s 没有待补发的通知" % env)
        return
    label = todo.get("content_label") or CONTENT_LABEL
    if not getattr(args, "apply", False):
        _, out = _node(["--env", env, "--title", todo["title"], "--versions", todo["versions"],
                         "--content-label", label,
                         "--content", todo["content"]])
        print(out)
        print("[dry-run] 加 --apply 补发上面这条")
        return
    if send(env, todo["kind"], todo["title"], todo["versions"], todo["content"], label, mid=todo.get("mid")):
        st = D.load_state()
        for x in st[env]["notices"]:
            if x["ts"] == todo["ts"] and x["kind"] == todo["kind"]:
                x["resent_ts"] = int(time.time())
        D.save_state(st)


def register(sub, add):
    q = add("notice", "部署通知记录;--resend 补发最近一条没发出去的", apply_=True)
    q.add_argument("--resend", action="store_true", help="补发最近一条失败的通知(不加 --apply 只预览)")


COMMANDS = {"notice": cmd_notice}
