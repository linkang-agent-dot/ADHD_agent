#!/usr/bin/env python3
"""x3-svr-deploy 的部署前改动分析:线上版本 C_prev 到新构建 C_new 之间,哪些必须停服、哪些热更就能上。

子命令:analyze。结果落 state[env].analysis,run 门禁(gold master)与部署前通知读它。

判定单元 = master 的 first-parent 节点(一个 MR 合并 / 一次直接提交 / 一次导表机器人推送),
与人在 GitLab 上看到的粒度一致。路径口径与 x3-svr-hotfix 铁律 3/4 相同,区别是这里能机器识别表结构变更:
Config/Proto/<表>.proto 是每张表的列定义(明文,不走 LFS),它变了就是增删列 / 改类型,只能停服
(2026-10-28 9be691b:ShipSkin 加 UnlockTime 列,同时改了 CSShared/.../CfgProtos/ShipSkin.cs)。
"""

from __future__ import annotations

import os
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

import build_gate as B
import rounds as R

STOP, REVIEW, HOT, COMPANION, NONE = "stop", "review", "hot", "companion", "none"
NAME = {STOP: "需停服", REVIEW: "需人工判定", HOT: "可热更", COMPANION: "导表伴随", NONE: "不进服务端"}
RANK = {STOP: 4, REVIEW: 3, HOT: 2, COMPANION: 1, NONE: 0}

CONFIG_BYTES = "client/Assets/Res/Config/ProtoGen/"
CONFIG_SCHEMA = ("client/Assets/Res/Config/Proto/", "client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/")
# 每次导表 merge 的固定伴随改动(hotfix 铁律 3):TABLE_DATA_VERSION bump,不算主工程改动
COMPANIONS = ("client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs",
              "client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt")
HOTFIX_DIRS = ("server/GameServer.Hotfix/", "server/MapServer.Hotfix/", "server/CenterServer.Hotfix/",
               "client/Assets/Scripts/CSSharedHotfix/")
MAINLINE_DIRS = ("server/GameServer/", "server/MapServer/", "server/CenterServer/", "server/ServerCommon/",
                 "server/Libs/", "client/Assets/Scripts/CSShared/")
BUILD_DIRS = ("server/docker/", "server/AllBuild/", "server/LocalPackages/")
# 热更 reload 只把 reload 目录的 Assets、Hotfix 拷进工作目录(ServerCommon/GameService.Reload.cs CopyFiles),
# 且 ReloadTable 只重载 AllTableDataMd5 有差异的配置表。Resource 下的 env 配置 / log4net / 寻路网格 / 兼容数据
# 都只在启动时加载,热更带不上
RUNTIME_RESOURCE = "server/Resource/"
# server 根目录里进镜像构建的:common.targets 被 GameServer / AllBuild.csproj Import;MakeLink.py 的 link_config
# 决定 Docker 构建复制哪些 client 目录(server/docker/Dockerfile 注释)。其余根目录脚本判人工
SERVER_BUILD_ROOT = ("server/common.targets", "server/MakeLink.py")
# 协议生成代码落在 CSSharedHotfix(热更可带),但新旧客户端能否互通、要不要强更只有人能判
PROTOCOL_DIRS = ("client/Assets/TFWConfig/Protobuf/",)
NON_RUNTIME_SERVER = ("server/Tests", "server/ACBattle.Tests", "server/Tools/", "server/.idea/")

MERGE_RE = re.compile(r"^Merge (?:remote-tracking )?branch '([^']+)'")
# 长期分支之间的同步合并(qa → dev、origin/dev → dev、master → qa…):本身说明不了改了什么,
# 判定时照算(带进来的改动是真的),列「更新内容」时展开成它带进来的 MR / 提交
SYNC_RE = re.compile(r"^Merge (?:remote-tracking )?branch '(?:origin/)?(?:qa|dev|master|master_bugfix)'"
                     r"|^(?:\S+:\s*)?merge (?:origin/)?(?:qa|dev|master|master_bugfix) into ", re.I)
SYNC_DEPTH = 3
SYNC_CHILD_CAP = 300  # 每个同步合并最多展开这么多条(gold 2026-10-29 最大的同步合并去重后带进 144 条);超了在 report / 通知里显式标出
UNIT_CAP = 300  # 单元数上限:远超即说明 base 取错(比如拿了很老的提交),截断并告警
TABLES_CAP = 8
ROBOT = "c6robot"  # 导表机器人:它的「可热更」单元是所属 MR 的导出产物,通知里不重复列

# ---- 「更新内容」:给群里的 QA / 运营 / 策划看,按功能聚类,不带分支名 / 单号(2026-11-05 gold 复盘) ----
# 收尾 / 同步类提交说明不了功能(「合并 dev 与 dev_festival_11 后重新导表」),判定照算,不进更新内容
NOISE_RE = re.compile(r"重新导表|解决冲突|修冲突|conflicts? resolved|\bmerge\b.*\binto\b|^Merge (?:remote-tracking )?branch", re.I)
_CLEAN_SUBS = (
    (re.compile(r"\s*#comment\b.*$", re.I | re.S), ""),
    (re.compile(r"(?:-robot-\d+)+"), ""),
    (re.compile(r"\s*!\d+\s*$"), ""),
    (re.compile(r"!\d+"), "MR"),  # 句中的「修复 !4701 导致的…」去掉号会断句
    (re.compile(r"\b(?:X3NEW|X3|AI|QA)-\d+(?:-\d+)?\b\s*[:：]?\s*"), ""),  # 单号;「X3NEW-1112后续」的 1112 是实验号,\b 不命中,保留
    (re.compile(r"\bX3NEW-"), ""),
    (re.compile(r"\s*[(（\[](?:master|dev|qa|beta|gold)[)）\]]", re.I), ""),
    (re.compile(r"\s*[,，]\s*(?:master|dev|qa)(?=[)）])", re.I), ""),  # (…,master)/(…,dev):同一改动的两条合并
    (re.compile(r"\s*合入\s*(?:master|dev|qa)\s*$", re.I), ""),
    (re.compile(r"\s+-\s*服务器\s*$"), ""),
    (re.compile(r"[(（][\x00-\x7f]*[)）]\s*$"), ""),  # 行尾纯 ASCII 括注:日期(11-05)、(AI review R2)
    (re.compile(r"\s{2,}"), " "),
)
_PREFIX_RES = (
    re.compile(r"^【[^】]*】\s*"),
    re.compile(r"^[A-Za-z][\w./()-]*\s*[:：]\s*", re.A),  # dev_festival: / hero-ai-chat: / fix(herochat):;「BP基金:」不动
    re.compile(r"^[A-Za-z][\w.]*(?:-[\w.]+)+\s+(?=[^\x00-\x7f])", re.A),  # guide-pin-fix 新手主线… 这类英文 slug + 中文
    re.compile(r"^[\w./-]+\s*合入\s*[\w./-]+\s*[:：]\s*", re.A),  # dev_festival 合入 dev:
)
# 按顺序取第一个命中的类;先排信号强的(稳定性 / 海螺 / 退款),兜不住的进「其他」
CATEGORIES = (
    ("服务端稳定性", re.compile(r"(?<![A-Za-z])ALC(?![A-Za-z])|泄漏|卸载|卡顿|TGS|脱敏|\b(?:fix|refactor)\(hotfix\)|日志降级|GitCommit|镜像|可靠消息|"
                         r"DebugUtils|hotfix ABI|热更兼容|\breload\b", re.I)),
    ("海螺通讯", re.compile(r"海螺|hero-?ai-?chat|hero-?chat|贝拉", re.I)),
    ("退款回收", re.compile(r"退款|收回|死账")),
    ("新功能 / 活动", re.compile(r"全量开启|二期|2\.0|体系|新功能|改版|节日|黑五|万圣|特惠|海誓|家园拜访|召回推送|皮肤|礼包|"
                          r"美术|视频|套装|金海|开服|活动|天赋")),
    ("实验与数据", re.compile(r"(?<![A-Za-z])(?:AB|BI)(?![A-Za-z])|入组|漏斗|打点|埋点|分组", re.I)),
    ("战斗 / 地图 / 公会", re.compile(r"集结|驻防|迁城|合服|KVK|公会|联盟|竞技场|部队|舰队|护盾|远航赛|采集|侦察|地图|援军|战力|旗舰|"
                              r"城防|shield", re.I)),
    ("引导 / 体验", re.compile(r"引导|任务|新手|主线|续跑|入口|提示|文案|命名|译名|本地化|红点|按钮|邮件")),
)
OTHER = "其他"
# 展示顺序(与上面的匹配顺序无关):群里最关心的新功能在前
CATEGORY_ORDER = ["新功能 / 活动", "服务端稳定性", "海螺通讯", "退款回收", "实验与数据", "战斗 / 地图 / 公会", "引导 / 体验", OTHER]
assert set(CATEGORY_ORDER) == {c for c, _ in CATEGORIES} | {OTHER}
BRIEF_CAP = 28  # 通知里单条最长字数:超了在标点处断开加「…」,不硬截半句


def clean_title(t):
    """MR 标题 → 给人看的功能描述:去单号、分支名、robot 后缀、fix(...) 前缀、(master) 这类分支标注。"""
    t = (t or "").strip()
    for rx, rep in _CLEAN_SUBS:
        t = rx.sub(rep, t)
    prev = None
    while prev != t:
        prev = t
        for rx in _PREFIX_RES:
            t = rx.sub("", t, count=1).strip()
    return t.strip(" \t:：-—,，;；")


def _key(t):
    return re.sub(r"[\W_]+", "", t or "").lower()


_TAIL_NUM = re.compile(r"[\s_.-]*\d+$")


def _branch_key(branch):
    """同一功能的分支归一:去目录前缀、分隔符和尾部编号(dev_festival / dev_festival_11 / feature/dev-festival 是同一个)。"""
    return _key(_TAIL_NUM.sub("", (branch or "").split("/")[-1]))


def _is_slug(t, branch=None):
    """只剩分支名样的英文 slug(导表机器人单元没有 MR 标题),或 MR 标题就是分支名(「Dev festival」配 dev_festival_11):
    不是给人看的描述。"""
    return (not t or re.fullmatch(r"[\w./-]+", t, re.A) is not None
            or bool(branch and _key(_TAIL_NUM.sub("", t)) == _branch_key(branch)))


def _usable(u):
    """单元的可读功能标题;收尾提交 / 标题只是分支名 → None。"""
    t = clean_title(u.get("title"))
    return None if NOISE_RE.search((u.get("title") or "") + " " + t) or _is_slug(t, u.get("branch")) else t


def branch_titles(units):
    """归一后的分支 → 该分支第一个可读标题。MR 标题只是分支名时借它(2026-11-05 改了 20 张表的 MR 标题是「Dev festival」)。"""
    out = {}
    for u in units:
        k = _branch_key(u.get("branch"))
        if k and k not in out:
            t = _usable(u)
            if t:
                out[k] = t
    return out


BREAKS = ("，", "；", "：", "、", "（", "。", ", ", "; ", ": ", " (", " + ", " / ")


def brief(t, cap=BRIEF_CAP):
    """太长时在 cap 内最后一个标点处断开加「…」,不硬截半句;找不到合适断点、又只超一点的保留全句。"""
    if len(t) <= cap:
        return t
    cut = max(t.rfind(p, 0, cap) for p in BREAKS)
    if cut >= cap // 2:
        return t[:cut].rstrip() + "…"
    if len(t) <= cap + 8:
        return t
    cut = t.rfind(" ", 0, cap + 8)  # 英文为主的标题(/ark/maintain/servers 的 db_cluster…)在词间断
    return (t[:cut] if cut >= cap // 2 else t[:cap]) + "…"


def category(text):
    return next((name for name, rx in CATEGORIES if rx.search(text)), OTHER)


def _digest(units, titles=None):
    """展开后的单元 → (按功能聚类、去重的更新条目 [{cat, text, verdict}](全量,不截断), 没有功能标题的单元 [{sha, branch, verdict}])。
    不列:导表伴随 / 不进服务端、已热更上线的非停服项、导表机器人的可热更产物、收尾同步类提交。
    标题只剩分支名的,借同一功能分支(branch_titles)的标题;借不到的进第二个返回值,由通知 / Sheets 写明数量,不无声消失。
    同一改动分别合进 master / dev 是不同提交,按清洗后的标题去重只列一次(qa 分支 2026-11-03 已下线,
    但部署范围跨过那天时仍有合进 qa 的老 MR,清洗规则里的 qa 保留)。"""
    titles = branch_titles(units) if titles is None else titles
    out, seen, untitled = [], set(), []
    rows = [u for u in units if u["verdict"] in (STOP, REVIEW, HOT)]
    rows.sort(key=lambda u: -RANK[u["verdict"]])  # 稳定排序:同级保持原顺序(新的在前);停服项先借到标题
    for u in rows:
        if (u.get("live") and u["verdict"] != STOP) or (u["verdict"] == HOT and u.get("author") == ROBOT):
            continue
        raw = u.get("title") or ""
        text = clean_title(raw)
        if NOISE_RE.search(raw) or NOISE_RE.search(text):
            continue
        if _is_slug(text, u.get("branch")):
            text = titles.get(_branch_key(u.get("branch")))
            if not text:
                # 同一改动分别合进 master / dev 是两个单元:按归一后的分支只记一次(rows 已按判定降序,留下的是最高判定)
                ukey = "branch:" + _branch_key(u.get("branch")) if u.get("branch") else "sha:" + u["sha"]
                if ukey not in seen:
                    seen.add(ukey)
                    untitled.append({"sha": u["sha"], "branch": u.get("branch") or "", "verdict": u["verdict"]})
                continue
        key = _key(text)
        if key in seen:
            continue
        seen.add(key)
        out.append({"cat": category(raw + " " + text), "text": text, "verdict": u["verdict"]})
    return out, untitled


def digest(units):
    return _digest(units)[0]


def untitled(units):
    """没有功能标题、借也借不到的单元(升级前落的 analysis 没存这项时现算)。"""
    return _digest(display_units(units))[1]


def grouped(items):
    """[(类名, [条目…])],按 CATEGORY_ORDER 排,空类不出现。"""
    by = {}
    for it in items:
        by.setdefault(it["cat"], []).append(it)
    return [(c, by[c]) for c in CATEGORY_ORDER if c in by]


def classify(path):
    """单个路径 → (判定, 原因)。"""
    p = path.removesuffix(".meta")
    if p in COMPANIONS:
        return COMPANION, "导表版本号"
    if p.endswith(".md"):
        return NONE, "文档"
    if p.startswith("server/") and p.count("/") == 1:
        if p in SERVER_BUILD_ROOT or p.endswith((".targets", ".props")):
            return STOP, "镜像构建 / 运行时(server 根目录构建配置)"
        return REVIEW, "server 根目录脚本(确认是否进镜像构建)"
    if p.startswith(CONFIG_SCHEMA) and p.endswith((".proto", ".cs")):
        return STOP, "表结构变更 " + os.path.splitext(os.path.basename(p))[0]
    if p.startswith(CONFIG_BYTES) and p.endswith(".bytes"):
        return HOT, "配置改值"
    if p.startswith(HOTFIX_DIRS):
        return HOT, "Hotfix 代码"
    if p.startswith(MAINLINE_DIRS):
        return STOP, "主工程代码"
    if p.startswith(BUILD_DIRS):
        return STOP, "镜像构建 / 运行时"
    if p.startswith(RUNTIME_RESOURCE):
        return STOP, "服务端启动资源(env 配置 / 寻路网格等)"
    if p.startswith(PROTOCOL_DIRS):
        return REVIEW, "协议变更(确认新旧客户端兼容 / 是否强更)"
    if p.startswith(NON_RUNTIME_SERVER):
        return NONE, "服务端测试 / 工具"
    if p.startswith("server/"):
        return REVIEW, "server 其他路径 " + "/".join(p.split("/")[:2])
    return NONE, "客户端 / 源表 / 其他"


def _git(repo, *a, check=True):
    r = subprocess.run(["git", "-C", repo, *a], check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError("git %s 失败:%s" % (" ".join(a[:3]), r.stderr.strip()[:300]))
    return r


def _mr_title(body):
    """GitLab 合并提交 body 的第一行非空内容就是 MR 标题(其后是「See merge request x3/x3-project!N」)。"""
    for s in (body or "").splitlines():
        s = s.strip()
        if s and not s.startswith("See merge request"):
            return s
    return ""


def _title(repo, sha, ps, subject):
    """(分支名, 标题)。合并提交优先取 MR 标题:MR 里最新一条提交常是「重新导表」「修冲突」这类收尾(2026-11-05
    dev_festival 显示成「合并 dev 与 dev_festival_11 后重新导表」,MR 标题是「黑五特惠/海妖挖孔、公会远航赛组榜…」);
    取不到退回第二父提交的标题,第二父也是合并时取 MR 里最新的非合并提交。"""
    m = MERGE_RE.match(subject)
    if not m:
        return None, subject.strip()
    if len(ps) < 2:  # 导表机器人推送的「Merge branch 'X' into 'dev'-robot-N」:单父,没有 MR 标题
        return m.group(1), m.group(1)
    title = _mr_title(_git(repo, "log", "-1", "--format=%b", sha).stdout)
    if not title:
        title = _git(repo, "log", "-1", "--format=%s", ps[1]).stdout.strip()
    if not title or title.startswith("Merge "):
        title = _git(repo, "log", "--no-merges", "--format=%s", "-n", "1", "%s..%s" % (ps[0], sha)).stdout.strip()
    return m.group(1), title or m.group(1)


def _unit(repo, line, live):
    sha, parents, author, subject = line.split("\x1f", 3)
    ps = parents.split()
    if not ps:  # 2026-11-05:别的会话按 --depth 重新 fetch 后,范围内的提交成了浅克隆边界(没有父),原先直接 IndexError
        D.die("%s 是浅克隆边界(看不到它的父提交),diff 不出改动:git -C %s fetch --deepen=500 origin master 后重跑"
              % (sha[:12], repo))
    files = [f for f in _git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", ps[0], sha)
             .stdout.splitlines() if f.strip()]
    branch, title = _title(repo, sha, ps, subject)
    reasons, verdict = {}, NONE
    for f in files:
        v, why = classify(f)
        if v in (STOP, REVIEW, HOT):
            reasons[why] = reasons.get(why, 0) + 1
        if RANK[v] > RANK[verdict]:
            verdict = v
    is_live = bool(live) and _git(repo, "merge-base", "--is-ancestor", sha, live, check=False).returncode == 0
    return {"sha": sha, "author": author, "branch": branch, "title": title[:200], "verdict": verdict,
            "reasons": sorted(reasons, key=lambda k: -reasons[k]), "files": len(files), "live": is_live,
            "sync": len(ps) > 1 and bool(SYNC_RE.search(subject)), "_p2": ps[1] if len(ps) > 1 else None}


def _expand(repo, exclude, tip, live, depth, budget):
    """同步合并带进来的提交:沿第二父的 first-parent 链取主线(exclude)还没有的,嵌套同步合并继续展开。
    广度优先:先收外层链,嵌套同步合并排队最后展开 —— 深度优先时嵌套先吃预算,外层更老的提交被静默丢掉
    (2026-10-29 review:gold 范围丢了一条需停服回退 MR)。返回 (提交列表, 没展开的条数)。
    按 sha 去重:嵌套链常与外层链重叠(gold 最大的同步合并带进 178 条,34 条重复),重复不占预算、不计入没展开数。"""
    out, dropped, queue, seen = [], 0, [(tip, depth)], set()
    while queue:
        t, dep = queue.pop(0)
        rng = "%s..%s" % (exclude, t)
        if len(out) >= budget:  # 排队的嵌套同步合并没机会展开:按它链上没见过的提交计入
            shas = _git(repo, "rev-list", "--first-parent", rng).stdout.split()
            dropped += sum(1 for s in shas if s not in seen)
            seen.update(shas)
            continue
        for line in _git(repo, "log", "--first-parent", "--format=%H%x1f%P%x1f%an%x1f%s", rng).stdout.splitlines():
            sha = line.split("\x1f", 1)[0]
            if sha in seen:
                continue
            seen.add(sha)
            if len(out) >= budget:
                dropped += 1
                continue
            u = _unit(repo, line, live)
            if u["sync"] and dep > 0:
                queue.append((u["_p2"], dep - 1))
            else:
                out.append(u)
    return out, dropped


def units(repo, base, head, live=None):
    """base..head 的 first-parent 单元,逐个判定。live = 已热更上线的提交(C_prev),它及之前的可热更单元标已上线。
    分支同步合并(merge qa into dev 等)本身仍参与判定;它带进来的提交挂在 children 上,通知里列这些而不是合并本身。"""
    log = _git(repo, "log", "--first-parent", "--format=%H%x1f%P%x1f%an%x1f%s", "%s..%s" % (base, head)).stdout
    out = []
    for line in log.splitlines()[:UNIT_CAP]:
        u = _unit(repo, line, live)
        if u["sync"]:
            u["children"], u["dropped"] = _expand(repo, line.split("\x1f")[1].split()[0], u["_p2"], live,
                                                  SYNC_DEPTH, SYNC_CHILD_CAP)
        out.append(u)
    return out


def display_units(us):
    """列「更新内容」用:同步合并换成它带进来的提交(同一提交经多条同步路径进来只列一次)。
    展不出提交的同步合并(只有冲突解决等)列它本身,不让它整条消失。"""
    out, seen = [], set()
    for u in us:
        for x in (u.get("children") or [u]) if u.get("sync") else [u]:
            if x["sha"] not in seen:
                seen.add(x["sha"])
                out.append(x)
    return out


def summarize(us):
    """单元列表 → 整体结论 + 部署前通知用的停服原因与新增内容。"""
    # 判定 / 停服原因用全部 first-parent 单元(含同步合并本身,合并里直接解决的冲突也不漏);
    # 计数与「更新内容」用展开后的单元
    verdict = max((u["verdict"] for u in us), key=RANK.get, default=NONE)
    listed = display_units(us)
    counts = {}
    for u in listed:
        counts[u["verdict"]] = counts.get(u["verdict"], 0) + 1
    stop_reasons, tables, schema_by = [], [], {}
    every = list({x["sha"]: x for x in us + listed}.values())
    for u in every:
        if u["verdict"] != STOP:
            continue
        for r in u["reasons"]:
            if r.startswith("表结构变更 "):
                tables.append(r.split(" ", 1)[1])
                schema_by[u["sha"]] = schema_by.get(u["sha"], 0) + 1
            elif r not in stop_reasons and not r.startswith("配置") and not r.startswith("Hotfix"):
                stop_reasons.append(r)
    tables = sorted(set(tables))
    if tables:
        shown = "、".join(tables[:TABLES_CAP]) + (" 等 %d 张" % len(tables) if len(tables) > TABLES_CAP else "")
        stop_reasons.insert(0, "表结构变更 " + shown)
    # 表结构变更的代表功能:改表最多的几个 MR 的标题(群里的人认功能名,不认表名);标题只是分支名时借同一功能分支的
    titles = branch_titles(every)
    schema_features = []
    for sha in sorted(schema_by, key=lambda s: -schema_by[s]):
        u = next(x for x in every if x["sha"] == sha)
        t = _usable(u) or titles.get(_branch_key(u.get("branch")))
        if t and t not in schema_features:
            schema_features.append(t)
    protocol = any(r.startswith("协议变更") for u in every for r in u["reasons"])
    dropped = sum(u.get("dropped") or 0 for u in us)
    items, no_title = _digest(listed, titles)
    return {"verdict": verdict, "counts": counts, "stop_reasons": stop_reasons, "schema_tables": tables,
            "schema_features": schema_features[:3], "protocol": protocol, "items": items, "untitled": no_title,
            "expand_dropped": dropped, "units": us}


def report(a):
    """打印分析结论。同步合并不单列,列它带进来的提交。"""
    us = display_units(a["units"])
    n_sync = sum(1 for u in a["units"] if u.get("sync"))
    if n_sync:
        print("ℹ %d 个分支同步合并(qa → dev 等)已展开成它们带进来的 MR / 提交;判定仍按合并本身的改动算" % n_sync)
    print("\n结论:%s" % NAME[a["verdict"]] + (" —— " + ";".join(a["stop_reasons"]) if a["stop_reasons"] else ""))
    for v in (STOP, REVIEW, HOT):
        rows = [u for u in us if u["verdict"] == v]
        if not rows:
            continue
        print("\n[%s] %d 项" % (NAME[v], len(rows)))
        for u in rows:
            print("  %s %s%s%s  (%s;%s)" % (u["sha"][:9], u["title"], "  [%s]" % u["branch"] if u.get("branch") else "",
                                           "  [已热更上线]" if u["live"] else "", "、".join(u["reasons"][:4]), u["author"]))
    quiet = [u for u in us if u["verdict"] in (COMPANION, NONE)]
    if quiet:
        print("\n[导表伴随 / 不进服务端] %d 项(不影响停服判定,略)" % len(quiet))
    if a.get("untitled"):
        print("\n⚠ %d 项 MR 标题只有分支名、同分支也借不到标题,通知「更新内容」不列(尾部写数量,Sheets 列分支名):%s"
              % (len(a["untitled"]), "、".join("%s %s" % (x["sha"][:9], x["branch"] or "?") for x in a["untitled"])))
    for u in a["units"]:
        if u.get("dropped"):
            print("\n⚠ 同步合并 %s「%s」带进来的提交超过 %d 条上限,还有 %d 条未全部展开(结论仍按合并本身的改动算,不受影响)"
                  % (u["sha"][:9], u["title"][:40], SYNC_CHILD_CAP, u["dropped"]))
    if len(a["units"]) >= UNIT_CAP:  # first-parent 单元数,不是展开后的条数
        print("\n⚠ 单元数到上限 %d,已截断:base 可能取得太老,核对线上版本" % UNIT_CAP)
    if a["verdict"] == STOP:
        print("\n▶ 有必须停服的改动,走本 skill 停服部署。可热更项会随镜像一起上线。")
    elif a["verdict"] in (HOT, REVIEW):
        print("\n⚠ 没有必须停服的改动:建议改走 x3-svr-hotfix(停服对玩家有代价)。"
              + ("「需人工判定」项先确认再定。" if a["verdict"] == REVIEW else "")
              + "仍要停服部署(如顺带重启)由人决定。")
    else:
        print("\n⚠ 没有进服务端镜像的改动,停服部署对玩家没有收益,确认是否真的要发")


def cprev_main_base(env):
    """没有全服部署记录时取线上部署 commit:跑 x3-svr-hotfix 的 c-prev(与手工步骤同一条命令,不加 --no-loki ——
    那样会用不全的偏离名单覆盖 hotfix 的 cprev_exclude)。c-prev 有 CHECK 时 exit 2,但 MAIN_BASE 照样打印
    (它只取决于各服部署时刻)。返回 (MAIN_BASE, MAIN_BASE_OLDEST, 失败原因)。
    2026-11-05 gold 首次 auto:没有部署记录,analyze FATAL,要人手工跑 c-prev 再传 --base。"""
    cli = Path(__file__).resolve().parents[2] / "x3-svr-hotfix/scripts/hotfix_cli.py"
    try:
        r = subprocess.run([sys.executable, str(cli), "c-prev", "--env", env], check=False, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=900,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, None, "调用 c-prev 失败:%s" % e
    m = re.search(r"^MAIN_BASE=([0-9a-f]{7,40})\s*$", r.stdout, re.M)
    if not m:
        return None, None, (r.stdout + r.stderr).strip()[-300:] or "c-prev 退出码 %s,没有输出 MAIN_BASE" % r.returncode
    old = re.search(r"^MAIN_BASE_OLDEST=(\S+)", r.stdout, re.M)
    return m.group(1), old.group(1) if old else None, None


def _repo(args):
    repo = getattr(args, "repo", None) or os.environ.get("X3_PROJECT_PATH")
    if not repo:
        D.die("需要 x3-project 工程目录:--repo <路径> 或 .env 的 X3_PROJECT_PATH")
    return repo


def cmd_analyze(args):
    env = args.env
    repo = _repo(args)
    head = (args.head or "").strip() or ((B.frozen_for(env).get("build") or {}).get("commit"))
    if not head:
        D.die("没有 --head,也没有冻结确认的构建:先 build freeze --env %s --apply,或显式 --head <commit>" % env)
    dep = D.state_get(env, "deployed") or {}
    base = (args.base or "").strip() or (dep.get("commit") if dep.get("full") else None)
    if not base:
        why = "(上次是单张部署 %s,不代表全服)" % dep.get("mids") if dep else ""
        print("ℹ 本工具没有 %s 的全服部署记录%s:调 x3-svr-hotfix c-prev 取 MAIN_BASE(当前部署 commit)作 base…" % (env, why),
              flush=True)
        base, oldest, err = cprev_main_base(env)
        if not base:
            D.die("不知道线上版本:自动取 MAIN_BASE 失败(%s)。手工跑 x3-svr-hotfix 的 "
                  "`hotfix_cli.py c-prev --env %s` 取 MAIN_BASE(当前部署 commit),再 --base <MAIN_BASE>;"
                  "可另加 --live <C_prev> 标出已热更上线的部分" % (err, env))
        print("  base = %s(c-prev MAIN_BASE)" % base[:12])
        if oldest:
            print("  ⚠ 有服跑着更老的主程序集(MAIN_BASE_OLDEST=%s):结论按 MAIN_BASE 算,那些服实际改动更多;"
                  "要覆盖它们就 --base %s 重跑" % (oldest[:12], oldest))
    if not getattr(args, "no_fetch", False):
        r = _git(repo, "fetch", "--quiet", "origin", "master", check=False)
        if r.returncode:
            print("⚠ git fetch origin master 失败,按本地已有历史分析:%s" % r.stderr.strip()[:200])
    live = (getattr(args, "live", None) or "").strip() or None
    for name, sha in (("base", base), ("head", head), ("live", live)):
        if sha and _git(repo, "cat-file", "-e", sha + "^{commit}", check=False).returncode:
            D.die("%s %s 不在本地历史里(x3-project 是浅克隆):git -C %s fetch --deepen=500 origin master 后重跑"
                  % (name, sha[:12], repo))
    if _git(repo, "merge-base", "--is-ancestor", base, head, check=False).returncode:
        D.die("base %s 不是 head %s 的祖先:线上版本不在 master 历史上?核对 --base" % (base[:12], head[:12]))

    print("=== 部署前改动分析 %s:%s..%s ===" % (env, base[:12], head[:12]))
    a = summarize(units(repo, base, head, live))
    total = int(_git(repo, "rev-list", "--first-parent", "--count", "%s..%s" % (base, head)).stdout.strip() or 0)
    a["truncated"] = total > UNIT_CAP
    if a["truncated"]:
        # 逐单元只看了最近 UNIT_CAP 个,结论用整段 diff 兜底,免得最老的需停服改动被截掉
        whole = _git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", base, head).stdout.splitlines()
        for f in whole:
            v, why = classify(f)
            if RANK[v] > RANK[a["verdict"]]:
                a["verdict"] = v
            if v == STOP and not any(why.split(" ")[0] in r for r in a["stop_reasons"]):
                a["stop_reasons"].append(why)
        a["stop_reasons"].append("⚠ %d 个单元超过 %d,清单只列最近的,结论按整段 diff 兜底" % (total, UNIT_CAP))
    report(a)
    rec = {k: a[k] for k in ("verdict", "counts", "stop_reasons", "schema_tables", "schema_features", "protocol", "items",
                             "untitled", "expand_dropped", "truncated")}
    rec.update(ts=int(time.time()), base=base, head=head, live=live,
               units=[{k: u.get(k) for k in ("sha", "branch", "title", "author", "verdict", "reasons", "live")}
                      for u in display_units(a["units"])])
    D.state_put(env, "analysis", rec)
    print("\n✔ 已记录(%s analysis);run 的部署前通知会带上停服原因与新增内容" % env)


def problems(env, tag):
    """None = 不受管;[] = 通过;否则为拦截原因。只管 gold 的 master:那是对玩家停服、需要说清为什么停的发版。"""
    if env != "gold" or tag not in B.BUILD_WORKFLOW or R.legacy(R._active(env)):
        return None
    a = D.state_get(env, "analysis")
    if not a:
        return ["没有部署前改动分析(analyze)"]
    want = (B.frozen_for(env).get("build") or {}).get("commit")
    if want and a.get("head") != want:
        return ["分析的 head %s 不是冻结确认的构建 %s" % ((a.get("head") or "")[:12], want[:12])]
    return []


def enforce(args, what):
    probs = problems(args.env, args.tag)
    if probs is None:
        return
    if not probs:
        a = D.state_get(args.env, "analysis")
        print("  ✔ 改动分析:%s %s" % (NAME[a["verdict"]], ";".join(a.get("stop_reasons") or [])))
        if a["verdict"] != STOP:
            print("  ⚠ 分析结论不是「需停服」:先确认是否改走 x3-svr-hotfix(analyze 输出有依据)")
        return
    if not getattr(args, "apply", False):
        print("  ⚠ 改动分析门禁未满足(加 --apply 时会拒绝):" + ";".join(probs))
        print("     ▶ analyze --env %s(默认 head = 冻结确认的构建)" % args.env)
        return
    if D._force_ok(args, "%s 改动分析门禁" % what):
        return
    D.gate_die("发单前没有分析冻结的那次构建", probs,
               ["analyze --env %s(base 默认取上次部署记录;没有时自动取 hotfix c-prev 的 MAIN_BASE)" % args.env])


def register(sub, add):
    q = add("analyze", "部署前改动分析:C_prev..C_new 逐 MR 判需停服 / 可热更 / 需人工判定")
    q.add_argument("--repo", help="x3-project 工程目录(默认 .env 的 X3_PROJECT_PATH)")
    q.add_argument("--base", help="线上版本(默认上次部署记录;没有时自动取 hotfix c-prev 的 MAIN_BASE)")
    q.add_argument("--head", help="新构建 commit(默认冻结确认的构建)")
    q.add_argument("--live", help="已热更上线的提交(hotfix c-prev 的 C_prev):其之前的可热更项不算新增")
    q.add_argument("--no-fetch", action="store_true", help="不先 git fetch origin master")


COMMANDS = {"analyze": cmd_analyze}
