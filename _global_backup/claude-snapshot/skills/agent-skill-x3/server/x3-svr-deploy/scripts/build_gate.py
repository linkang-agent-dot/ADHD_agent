#!/usr/bin/env python3
# ruff: noqa: UP031
# pyright: reportOptionalSubscript=false, reportOptionalMemberAccess=false
# 全文件统一用 % 格式化、且没有为 kadmin/jolt 的响应建 TypedDict(2026-10 之前就是这套写法),
# 不为风格/类型标注把整份门禁 90+ 行重写。
"""x3-svr-deploy 的镜像构建门禁:build status / freeze / thaw,以及 run / recover 提交前的校验。

master 是覆盖式 tag:部署进行中只要有一次 master 构建完成,后面的批次 / 阶段拉到的就是另一份镜像。
2026-10-15 gold 维护单 1924 正是如此 —— full 阶段进行中坏提交覆盖了 master,36 服起服失败
(references/stuck-and-recovery.md §八)。所以部署 master 前:

    关闭构建工作流的自动触发 → 等在途 / 排队的构建跑完 → 最后一个 master 构建必须成功,记下它
    → 每次提交维护单都核对 master 仍是这次构建 → 部署完成(单张 run 收尾 / 轮次六步收尾)再打开自动触发
    → 冻结期间有推送被拦(比对冻结前后的分支 HEAD)就补触发构建;判断不了就无条件补一次 master

kadmin 两套认证:openapi(accessKey)只能查询和执行;开关自动触发只有前端接口,要登录态 token
(X3_KADMIN_WEB_TOKEN,与 x3-svr-hotfix 共用)。构建工作流在 dev inner kadmin 上,与部署到哪个 env 无关。
接口来源与实测见 references/build-freeze.md。

x3-svr-hotfix 也用本模块(bind 宿主为 hotfix_cli):开关全局只有一个,两套工具必须共用一份冻结记录,
否则一方收尾时会把另一方还在依赖的开关打开。
"""

from __future__ import annotations

import base64
import contextlib
import json
import os
import subprocess
import sys
import threading
import time
import urllib.parse
from pathlib import Path


class _Host:
    """延迟代理:运行期反查宿主 CLI(默认 deploy_cli),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(_HOST or sys.modules["deploy_cli"], k)


D = _Host()
_HOST = None
TOOL, JOB = "deploy", "部署"
CLI = {"deploy": "deploy_cli.py", "hotfix": "hotfix_cli.py"}
AFTER_FREEZE = (
    "之后每次 run / recover 提交前都会核对 master 仍是这次构建;部署完成后自动恢复触发,并补触发冻结期间被拦的构建",
    "▶ 下一步:问用户是否分析这次构建所含提交的可靠性(SKILL.md「镜像构建冻结」)",
)
FREEZE_FILE = None  # None = <仓库根>/.x3_build_freeze.json;单测指向临时文件
LOCK_TIMEOUT = 600  # 等另一个 deploy / hotfix 进程放开冻结记录锁的最长秒数
LOCK_POLL = 0.5
# True(部署):最后一个已结束的构建必须成功,否则发的是旧版本,中断。
# False(热更):认 tag 实际指向的最近一个成功构建,其后的失败构建只告警 —— master 坏着时热更仍要能做,
# 发的内容由 hotfix release 的 tag == plan.head 核对兜底
LATEST_MUST_SUCCEED = True


def bind(host, tool, job, after_freeze, latest_must_succeed=True):
    """宿主不是 deploy_cli 时调用。宿主需提供 REPO_ROOT / curl_json / die / gate_die(forceable=) /
    _force_ok / _ago / GATE_EXIT。after_freeze 每行可含 {env}。"""
    global _HOST, TOOL, JOB, AFTER_FREEZE, LATEST_MUST_SUCCEED
    _HOST, TOOL, JOB, AFTER_FREEZE = host, tool, job, tuple(after_freeze)
    LATEST_MUST_SUCCEED = latest_must_succeed

KA_HOST = "https://api-kadmin-inner.tap4fun.com"
KA_ACCESS_KEY_DEFAULT = "76f13089-3318-11f1-8ffb-0242ac1f0003"  # 与 x3-svr-hotfix KA_CONF["dev"] 同一把
# 镜像 tag → 产出它的构建工作流。tag 同时是触发构建的分支名(history 的 sign 字段)
BUILD_WORKFLOW = {"master": "Dockerfile-构建服务器镜像-Release"}
PENDING = ("init", "executing")  # 前端 history 页:init = 排队,executing = 执行中,其余为终态
ACTIVE_ON, ACTIVE_OFF = 1, 0  # 前端「触发器」卡片开关 active-value=1 / inactive-value=0
HISTORY_LIMIT = 30
WAIT_POLL = 30
WAIT_TIMEOUT = 1800  # 一次 Release 构建约 8 分钟,排队两三个也够
# 触发器 821 的分支匹配 ^(master|master_bugfix)$:冻结期间这两个分支的推送都会被拦,恢复后要补构建。
# kadmin 不记被拦的 webhook,只能比对冻结前后的远端 HEAD。不能拿「HEAD == 最后一次构建的 commit」判断:
# 触发器带目录过滤,不是每次推送都出构建(2026-10-16 实测 master HEAD c31fafd9 ≠ 最后构建 0fa12cf7)
WATCH_BRANCHES = ("master", "master_bugfix")
X3_REPO_URL = "git@git.tap4fun.com:x3/x3-project.git"
REPLAY_WAIT = 15  # 恢复后先等一会:kadmin 若自己补放了 webhook,就不重复触发
# 关和开用的是同一个 token,中间隔着整个部署(六步轮次可达数小时),关之前就要确认它撑得到恢复那一刻
TOKEN_MIN_LEFT = 12 * 3600
# 导表:Jenkins「X3导配置」把 gdconfig 导出的 ProtoGen 产物由 c6robot 推回同名分支,镜像 COPY client/ 会带上。
# 冻结时它还在跑,关开关后它的推送就被拦,确认的构建只有代码、没有配套配置(配置 md5 对不上起服失败,同 1924)。
# 所以关开关之前先等该分支的导表结束。经 jolt 查(test-env-prepare-x3 约定不直连 Jenkins):
# param_history 带参数(result=null 即在跑);队列项自 jolt 2026-10-30 起也带参数(actions[parameters]),没有 branch 的按未知算。
# 2026-10-26 实测队列里挂着几个月前的项,超过 EXPORT_QUEUE_STALE 的视为卡死,不等
JOLT_URL = os.environ.get("JOLT_SERVER_URL", "http://172.20.110.33:8901")
EXPORT_JOB = "X3导配置"
EXPORT_WAIT_TIMEOUT = 2400  # master CI 导表一轮 10~20 分钟,前面再排一个也够
EXPORT_QUEUE_STALE = 6 * 3600
UNKNOWN_QUEUED = "排队中(分支未知"  # 排队项没有 branch 参数(手工触发 / 老 jolt)时的前缀,保守算上
UNKNOWN_QUEUE_WAIT = 300  # 只剩分支未知的排队项时最多等这么久
ASK_TIMEOUT = 10  # 问「等不等导表」,不选默认等
# 导表推了新 HEAD 后,等 kadmin 出现该 HEAD 的构建再关开关。2026-10-26 实测 7 次机器人推送,构建都比
# 导表 job 结束早约 1 分钟登记,常态下一查就有。7 分钟只是兜底上限:没有观察到在途构建推迟登记
REPLAY_TIMEOUT = 420
PENDING_EXIT = 3  # 还在跑、什么都没动,重跑接着等(同 hotfix 的 3);区别于 2 = 构建失败已中断
REFRESH_HOWTO = (  # 续期操作提示文本
    "续期(不依赖 wmux,专用 profile 浏览器 + CDP):"
              "python <agent_skill>/server/x3-svr-hotfix/scripts/hotfix_cli.py refresh-kadmin-token;"
              "手工:登录 https://kadmin.tap4fun.com → F12 Console → localStorage.getItem('token') → 写进仓库根 .env 的 X3_KADMIN_WEB_TOKEN")


# ---------------- kadmin 访问 ----------------


def _ka(path, body):
    key = os.environ.get("X3_KADMIN_KEY_DEV") or KA_ACCESS_KEY_DEFAULT
    res = D.curl_json(KA_HOST + path, body=dict(body, accessKey=key), timeout=90)
    if res.get("success") is False:
        D.die("kadmin %s 失败:%s" % (path, res.get("error") or res))
    return res


def _web_put(path, form):
    """kadmin 前端接口(登录态 token)。url / token 经 stdin 的 curl 配置传入,不进进程命令行。"""
    tok = os.environ.get("X3_KADMIN_WEB_TOKEN", "").strip()
    if not tok:
        D.die("缺 X3_KADMIN_WEB_TOKEN(kadmin 前端登录态;开关构建自动触发只有前端接口)。" + REFRESH_HOWTO)
    cfg = "\n".join([
        'url = "%s/api%s"' % (KA_HOST, path),
        'request = "PUT"',
        'header = "token: %s"' % tok,
        'header = "Content-Type: application/x-www-form-urlencoded"',
        'data = "%s"' % urllib.parse.urlencode(form),
        "",
    ])
    # 沿用宿主的 TLS 参数(hotfix 在 Windows 上带 --ssl-revoke-best-effort);deploy 没定义就不带
    r = subprocess.run(["curl", "-s", "--max-time", "60", *getattr(D, "CURL_TLS_OPTS", []), "-K", "-"],
                       input=cfg.encode(), capture_output=True)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        D.die("kadmin %s curl 失败(%s):%s" % (path, r.returncode, r.stderr.decode(errors="replace")[:200]))
    try:
        return json.loads(out)
    except ValueError:
        D.die("kadmin %s 返回非 JSON:请核对服务 / SSO 错误及登录态(不一定是 token 过期)。响应:%s\n  %s"
              % (path, out[:200], REFRESH_HOWTO))


def workflow(tag):
    name = BUILD_WORKFLOW[tag]
    for w in (_ka("/api/workflow-key/query", {"page": 1, "limit": 100}).get("info") or {}).get("list") or []:
        if w.get("name") == name:
            return w
    D.die("kadmin 上找不到构建工作流「%s」" % name)


def history(wf_id):
    """构建记录,新 → 旧。updated 取 task.updatedAt,终态时即完成时刻。"""
    res = _ka("/api/workflow-key/history", {"page": 1, "limit": HISTORY_LIMIT, "workflowId": wf_id})
    out = []
    for h in (res.get("info") or {}).get("list") or []:
        t = (h.get("tasks") or [{}])[0]
        out.append({"hid": h.get("workflowExecuteHistoryId"), "status": h.get("status"), "branch": h.get("sign"),
                    "commit": h.get("commitId") or "", "created": t.get("createdAt") or 0,
                    "updated": t.get("updatedAt") or 0})
    return sorted(out, key=lambda b: b["hid"] or 0, reverse=True)


def snapshot(tag):
    """(工作流, 在途构建[], 最近一个已结束的 tag 分支构建 | None)。
    LATEST_MUST_SUCCEED=False 时取最近一个成功构建,即 tag 实际指向的那个。"""
    wf = workflow(tag)
    hist = history(wf["id"])
    pending = [b for b in hist if b["status"] in PENDING]
    done = [b for b in hist if b["branch"] == tag and b["status"] not in PENDING]
    if not LATEST_MUST_SUCCEED:
        done = [b for b in done if b["status"] == "success"]
    return wf, pending, next(iter(done), None)


def _jwt_exp(tok):
    """JWT payload 的 exp(不验签);非 JWT / 无 exp 返回 None。同 hotfix_cli._jwt_exp。"""
    parts = (tok or "").strip().split(".")
    if len(parts) != 3:
        return None
    try:
        seg = parts[1] + "=" * (-len(parts[1]) % 4)
        exp = json.loads(base64.urlsafe_b64decode(seg)).get("exp")
        return int(exp) if exp else None
    except (ValueError, TypeError):
        return None


def token_problem():
    """开关前的 token 预检:None = 可用;否则为原因。"""
    tok = os.environ.get("X3_KADMIN_WEB_TOKEN", "").strip()
    if not tok:
        return "未设 X3_KADMIN_WEB_TOKEN"
    exp = _jwt_exp(tok)
    if exp and exp - time.time() < TOKEN_MIN_LEFT:
        return "X3_KADMIN_WEB_TOKEN %s 到期(剩不到 %d 小时,撑不到%s完成后的恢复)" % (
            _t(exp), TOKEN_MIN_LEFT // 3600, JOB)
    return None


def set_active(tag, on):
    """开关自动触发;失败返回原因字符串,成功返回 None。不 die:调用方要转成给操作人的手工步骤。"""
    want = ACTIVE_ON if on else ACTIVE_OFF
    tok = os.environ.get("X3_KADMIN_WEB_TOKEN", "").strip()
    if not tok:
        return "未设 X3_KADMIN_WEB_TOKEN"
    if (_jwt_exp(tok) or float("inf")) < time.time():
        return "X3_KADMIN_WEB_TOKEN 已于 %s 过期" % _t(_jwt_exp(tok))
    try:
        wf = workflow(tag)
        res = _web_put("/workflow/active", {"id": wf["id"], "activeStatus": want})
        if res.get("success") is not True:
            return "kadmin 拒绝:%s" % (res.get("error") or res)
        now = workflow(tag).get("activeStatus")
    except (SystemExit, RuntimeError) as e:
        return "请求失败(%s)" % e
    if (now == ACTIVE_ON) != on:
        return "接口回了 success,但复查 activeStatus=%s,与期望 %s 不符" % (now, want)
    return None


def remote_heads():
    """WATCH_BRANCHES 的远端 HEAD {branch: sha};拿不到返回 None(恢复后退回无条件补一次构建)。
    stdin 置空 + ssh BatchMode:要口令 / 确认 host key 时立即失败,不卡满超时。"""
    env = dict(os.environ, GIT_SSH_COMMAND=(os.environ.get("GIT_SSH_COMMAND") or "ssh") + " -o BatchMode=yes",
               GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(["git", "ls-remote", X3_REPO_URL] + ["refs/heads/" + b for b in WATCH_BRANCHES],
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=60, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    heads = {}
    for line in r.stdout.decode(errors="replace").splitlines():
        sha, _, ref = line.partition("\t")
        heads[ref.rsplit("/", 1)[-1]] = sha.strip()
    return heads or None


def _jolt(path, params):
    res = D.curl_json(JOLT_URL + path + ("?" + urllib.parse.urlencode(params) if params else ""), timeout=30)
    if "error" in res:
        raise RuntimeError("jolt %s:%s" % (path, res["error"]))
    return res


def exports(tag):
    """tag 分支在跑 / 排队的 X3导配置,每项一行描述。jolt 不通时抛 RuntimeError。"""
    # job_name 传编码后的 job 路径:原文会被 jolt 当别名解析(2026-10-26 实测回 UNKNOWN_ALIAS_OR_PATH)。
    # 先取最新若干条再按分支过滤:master 导表卡住时,dev 导表(10~20 分钟一轮)会陆续把它挤出窗口,30 条约够 5 小时。
    # 只认 params.branch:手工触发不带 branch 的导表看不到,CI 导表都带
    hist = _jolt("/api/param_history", {"job_name": urllib.parse.quote(EXPORT_JOB), "limit": 30})
    out = ["#%s 执行中" % b.get("number") for b in hist.get("builds") or []
           if b.get("result") is None and (b.get("params") or {}).get("branch") == tag]
    now_ms = time.time() * 1000
    for inst in _jolt("/api/nodes", {}).get("instances") or []:
        for q in inst.get("queued") or []:
            if urllib.parse.unquote(q.get("task") or "") != EXPORT_JOB:
                continue
            # 认分支:不是本分支的排队项与本次冻结无关,不再一律算上
            branch = (q.get("params") or {}).get("branch")
            if branch and branch != tag:
                continue
            who = "排队中(%s" % tag if branch else UNKNOWN_QUEUED
            since = q.get("in_queue_since")
            if not since:  # 缺字段判断不了卡没卡死,往等的方向算
                out.append("%s,已排 ? 分钟)" % who)
            elif (now_ms - since) / 1000 < EXPORT_QUEUE_STALE:
                out.append("%s,已排 %d 分钟)" % (who, (now_ms - since) // 60000))
    return out


def _print_exports(tag):
    try:
        pend = exports(tag)
    except (SystemExit, RuntimeError) as e:
        print("%s 导表(%s):查不了(jolt 不通?%s);freeze --apply 时查不通会拒绝" % (tag, EXPORT_JOB, e))
        return
    print("%s 导表(%s):%s" % (tag, EXPORT_JOB, "无在跑 / 排队" if not pend else ", ".join(pend)))


def _ask_wait(pend):
    """问操作人等不等导表;ASK_TIMEOUT 秒没回答、回车或 stdin 已关(agent 非交互调用)都算等。
    读 stdin 放在线程里:Windows 上 select 不支持控制台句柄,没法带超时读。"""
    print("  ? 导表还在:%s。等它结束再关开关?[Y/n](%d 秒不选默认等待;非交互可 echo n | … 选不等)"
          % (", ".join(pend), ASK_TIMEOUT), flush=True)
    if sys.stdin is None:
        return True
    ans = []
    t = threading.Thread(target=lambda: ans.append(sys.stdin.readline()), daemon=True)
    t.start()
    t.join(ASK_TIMEOUT)
    return (ans[0] if ans else "").strip().lower() not in ("n", "no", "否")


def _await_export_build(tag, head0):
    """导表等完后:HEAD 变了(推了产物)就等 kadmin 出现新 HEAD 的构建;等不到大声告警,不静默。
    head0 = 开始等之前的 HEAD,没变就不查。看到变化后 ls-remote 一时失败不放弃,照样等到上限。"""
    seen, last, deadline = set(), None, time.time() + REPLAY_TIMEOUT
    while True:
        head = (remote_heads() or {}).get(tag)
        if head and head0 and head != head0:
            seen.add(head)
            last = head
        elif not seen:
            if not head0 or not head:
                print("  ⚠ 拿不到 %s HEAD(git ls-remote 失败),核对不了导表推送是否已出构建;"
                      "冻结后用 build status 核对确认的 commit" % tag)
            return
        try:
            hit = next((b for b in history(workflow(tag)["id"]) if b["branch"] == tag and b["commit"] in seen), None)
        except (SystemExit, RuntimeError) as e:
            hit, why = None, "查构建记录失败(%s)" % e
        else:
            why = "%d 秒内 kadmin 没有出现它的构建" % REPLAY_TIMEOUT
        if hit:
            print("  ✔ 导表推送 %s 已有构建:%s" % (hit["commit"][:10], _fmt(hit)))
            return
        if time.time() >= deadline:
            print("\n" + "!" * 64)
            print("⚠⚠ 导表推了 %s %s,但%s:本次确认的构建可能不含该配置" % (tag, last[:12], why))
            print("   可能是 kadmin 登记慢、触发器目录过滤没覆盖,或推送前后又有别的提交")
            print("   ▶ 冻结后先 build status 核对确认的 commit;不含就 build thaw → 等它出构建 → 重新 freeze")
            print("!" * 64)
            return
        time.sleep(WAIT_POLL)


def _wait_exports(tag, args):
    """关开关前等 tag 分支导表结束,并确认导表推送已出构建;返回是否等过。
    超时 exit PENDING_EXIT(此时还没动开关,重跑接着等)。发现导表时先问一次,选不等就直接返回。"""
    deadline, last, waited, head0 = time.time() + EXPORT_WAIT_TIMEOUT, None, False, None
    pend = []  # 先绑一次:except 分支里有 return / D.gate_die(exit),不让类型检查以为它可能未绑
    unknown_since = None
    while True:
        try:
            pend = exports(tag)
        except (SystemExit, RuntimeError) as e:
            if D._force_ok(args, "冻结前的 %s 导表检查" % tag):
                return waited
            D.gate_die("查不了 %s 导表(%s)是否在跑:%s" % (tag, EXPORT_JOB, e),
                       ["导表在跑时关开关,它推回 %s 的配置产物会被拦,确认的构建缺配置" % tag],
                       ["jolt(%s)恢复后重跑同一条命令" % JOLT_URL,
                        "jolt 长时间不通:人工在 Jenkins 确认 %s 没有 %s 分支在跑 / 排队后,加 --force --force-reason" % (
                            EXPORT_JOB, tag)])
        # 只剩「分支未知」的排队项(没有 branch 参数 = 手工触发 / 老 jolt):等 UNKNOWN_QUEUE_WAIT 仍在排就放行
        # (2026-10-29 gold:一个分支未知的排队导表排了 64 分钟始终没跑、不是 master 的,freeze 后台默认等,
        # 开关 9 分钟以上没关。给 jolt 加了排队项参数后,这种项只能来自手工触发/旧版本)
        if pend and all(x.startswith(UNKNOWN_QUEUED) for x in pend):
            unknown_since = unknown_since or time.time()
            if time.time() - unknown_since >= UNKNOWN_QUEUE_WAIT:
                print("\n⚠ 只剩分支未知的排队导表(%s),已等 %d 秒仍没开跑:按非 %s 导表放行。"
                      "若它其实是 %s 的,本次确认的构建不含它的配置" % (", ".join(pend), UNKNOWN_QUEUE_WAIT, tag, tag))
                pend = []
        else:
            unknown_since = None
        if not pend:
            if waited:
                _await_export_build(tag, head0)
            return waited
        if not waited:
            choice = getattr(args, "export_wait", None)
            if not (choice == "yes" if choice else _ask_wait(pend)):
                print("\n⚠ 选了不等:%s 导表推回的配置产物会被拦,本次确认的构建不含它" % tag)
                return False
            head0 = (remote_heads() or {}).get(tag)
        waited = True
        if pend != last:
            print("  ⏳ 等 %s 导表(%s)结束后再关开关:%s  —— ⚠ 自动触发开关尚未关闭" % (tag, EXPORT_JOB, ", ".join(pend)),
                  flush=True)
            last = pend
        if time.time() >= deadline:
            print("\n⛔ 等了 %d 秒 %s 导表仍没结束。自动触发没动。" % (EXPORT_WAIT_TIMEOUT, tag))
            print("   ▶ 去 Jenkins 看 %s 是不是卡住了;重跑 build freeze --apply 会接着等" % EXPORT_JOB)
            sys.exit(PENDING_EXIT)
        time.sleep(WAIT_POLL)


def execute(tag, branch):
    """手动触发一次构建。返回 (historyId, None) 或 (None, 原因)。"""
    try:
        res = _ka("/api/workflow-key/execute", {"name": [BUILD_WORKFLOW[tag]], "srcType": "branch",
                                                "srcTarget": branch, "executeParams": "", "executeImages": ""})
    except (SystemExit, RuntimeError) as e:
        return None, "请求失败(%s)" % e
    ns = (res.get("info") or {}).get("nameStatus") or []
    if not ns or not ns[0].get("status"):
        return None, "kadmin 未受理:%s" % json.dumps(res, ensure_ascii=False)[:200]
    return ns[0].get("workflowExecuteHistoryId"), None


def rebuild(env, rec, just_enabled):
    """自动触发恢复后,补触发冻结期间被拦的构建。返回是否办妥(失败已打印给操作人的手工步骤)。"""
    tag, before, now = rec["tag"], rec.get("heads"), remote_heads()
    if before and now:
        todo = [b for b in WATCH_BRANCHES if now.get(b) and now.get(b) != before.get(b)]
        if not todo:
            print("  ✔ 冻结期间 %s 没有新推送,不用补构建" % "/".join(WATCH_BRANCHES))
            return True
        print("  ℹ 冻结期间有推送被拦:" + ", ".join(
            "%s %s → %s" % (b, (before.get(b) or "无")[:10], now[b][:10]) for b in todo))
    else:
        todo, now = [tag], now or {}
        print("  ⚠ 拿不到冻结前后的分支 HEAD,判断不了有没有推送被拦 —— 按约定补触发一次 %s 构建" % tag)
    if just_enabled:
        time.sleep(REPLAY_WAIT)
    try:
        hist = history(rec["wf_id"])
    except (SystemExit, RuntimeError) as e:
        manual_build(env, tag, [(b, "查构建记录失败(%s)" % e) for b in todo])
        return False
    failed = []
    for b in todo:
        # 只认「构建的就是新 HEAD」(在途或已结束)。在途的若是旧 commit(如 kadmin 补放的旧 webhook)不算,
        # 宁可多构建一次也不能漏;拿不到新 HEAD 时没有可比对的,按约定直接补
        dup = next((h for h in hist if h["branch"] == b and now.get(b) and h["commit"] == now[b]), None)
        if dup:
            print("  ✔ %s 已有对应构建,不重复触发:%s" % (b, _fmt(dup)))
            continue
        hid, why = execute(tag, b)
        if why:
            failed.append((b, why))
        else:
            print("  ✔ 已补触发 %s 构建,historyId=%s" % (b, hid))
    if failed:
        manual_build(env, tag, failed)
        return False
    return True


def manual_build(env, tag, failed):
    print("\n" + "=" * 64)
    print("⚠⚠ 需要操作人手工触发构建 —— 冻结期间被拦的推送还没出镜像(自动触发已恢复)")
    print("=" * 64)
    for b, why in failed:
        print("   ✗ %s:%s" % (b, why))
    print("   二选一:")
    print("   a. 重试:排除上面的原因后重跑 build thaw --env %s --apply(冻结记录与 HEAD 快照已保留,"
          "只补构建,已有对应构建的分支会跳过)" % env)
    print("   b. 手工:浏览器登录 https://kadmin.tap4fun.com(环境选 Kadmin Inner)→ 工作流,搜「%s」→「执行」,"
          "来源选分支,依次填 %s;做完重跑 a 的命令清掉记录" % (BUILD_WORKFLOW[tag], ",".join(b for b, _ in failed)))
    print("   不补的后果:这些提交要等下一次推送才出镜像,%s tag 一直停在冻结前的构建" % tag)


def manual(env, tag, on, why):
    """工具没开关成功:打印给操作人的手工步骤。调用方(agent)必须把这段原样转告用户。"""
    verb = "打开" if on else "关闭"
    print("\n" + "=" * 64)
    print("⚠⚠ 需要操作人手工%s构建自动触发 —— 工具没做成:%s" % (verb, why))
    print("=" * 64)
    print("   1. 浏览器登录 https://kadmin.tap4fun.com(环境选 Kadmin Inner)→ 工作流,搜「%s」" % BUILD_WORKFLOW[tag])
    print("   2. 把该行「激活状态」开关拨到「%s」(编辑页「触发器」卡片右上角是同一个开关)" % ("开" if on else "关"))
    print("   3. 拨完重跑:build %s --env %s --tag %s --apply(工具会复查开关状态%s)" % (
        "thaw" if on else "freeze", env, tag, ",已开就只清本地记录" if on else ",已关就接着等在途构建"))
    print("   或让工具自己做:" + REFRESH_HOWTO + ",然后重跑第 3 步的命令")


# ---------------- 本地记录 ----------------
# <仓库根>/.x3_build_freeze.json = {"wf_id", "wf_name", "tag", "by_us": 本工具关的才由本工具打开,
#     "ts", "holders": ["deploy:gold", "hotfix:beta", ...] 正在依赖这次冻结的 工具:env,
#     "build": {"hid","commit","updated"} | None, "heads": 关闭前 WATCH_BRANCHES 的远端 HEAD | None(拿不到)}
# 工作流是全局的,所以 deploy / hotfix 共用这一个文件(不放各自的状态文件);最后一个持有者释放时才打开自动触发。


def _freeze_file():
    return FREEZE_FILE or Path(D.REPO_ROOT or Path.home()) / ".x3_build_freeze.json"


def _rec():
    f = _freeze_file()
    if not f.exists():
        return {}
    try:
        rec = json.loads(f.read_text(encoding="utf-8")) or {}
    except ValueError as e:
        D.die("冻结记录 %s 解析失败(%s):先人工查看再决定是否删除(开关实况以 build status 为准)" % (f, e))
        sys.exit(1)  # D.die 已 exit;这行只为让类型检查知道不会往下走
    # 合法 JSON 但不是对象(手改成 5 / "x" / true):当空记录继续会把别的 env 的 holder 丢掉
    if not isinstance(rec, dict):
        D.die("冻结记录 %s 不是 JSON 对象(%r):先人工查看再决定是否删除(开关实况以 build status 为准)" % (f, rec))
        sys.exit(1)
    return rec


def _retry_busy(fn):
    for i in range(3):
        try:
            return fn()
        except PermissionError:  # Windows:别的进程(build status)正开着记录读,删 / 替换都会撞,稍等即放
            if i == 2:
                raise
            time.sleep(0.05)


def _rec_put(rec):
    f = _freeze_file()
    if not rec:
        _retry_busy(lambda: f.unlink(missing_ok=True))
        return
    tmp = f.with_name(f.name + ".%d.tmp" % os.getpid())
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    _retry_busy(lambda: os.replace(tmp, f))


def _try_lock(fh):
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fh):
    if os.name == "nt":
        import msvcrt
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


_LOCK_DEPTH = 0


@contextlib.contextmanager
def _locked():
    """冻结记录的跨进程互斥。deploy / hotfix 两个进程可能同时 freeze / thaw:各自读到旧记录、在内存里
    加 / 删自己的 holder 再写回,后写的覆盖先写的 —— 丢掉的持有者会让先收尾的一方误判自己是最后一个,
    提前打开自动触发。所以「读记录 → 改 holders → 写回 → 据此开关」必须在锁内一气呵成。

    锁的是旁边的 .lock 文件(不锁记录本身:Windows 上被锁的文件不能 os.replace)。OS 级锁,进程退出
    (含崩溃)即释放,不会留死锁。同进程内可重入。等导表 / 等在途构建 / 补构建这类长等待不能放进来。
    """
    global _LOCK_DEPTH
    if _LOCK_DEPTH:
        _LOCK_DEPTH += 1
        try:
            yield
        finally:
            _LOCK_DEPTH -= 1
        return
    f = _freeze_file()
    with open(f.with_name(f.name + ".lock"), "a+") as fh:
        deadline, waited = time.time() + LOCK_TIMEOUT, False
        while not _try_lock(fh):
            if not waited:
                print("  ⏳ 另一个 deploy / hotfix 进程正在改冻结记录,等它完成…")
                waited = True
            if time.time() > deadline:
                D.die("等冻结记录锁(%s.lock)超过 %d 秒:先确认没有别的 deploy / hotfix 进程卡在 build freeze / thaw"
                      % (f, LOCK_TIMEOUT))
            time.sleep(LOCK_POLL)
        _LOCK_DEPTH = 1
        try:
            yield
        finally:
            _LOCK_DEPTH = 0
            _unlock(fh)


def _me(env):
    return "%s:%s" % (TOOL, env)


def _thaw_cmd(holder):
    tool, _, env = holder.partition(":")
    return "%s build thaw --env %s --apply" % (CLI.get(tool, tool), env)


def frozen_for(env):
    rec = _rec()
    return rec if _me(env) in (rec.get("holders") or []) else {}


def _t(ts):
    return time.strftime("%m-%d %H:%M:%S", time.localtime(ts)) if ts else "-"


def _fmt(b):
    return "构建 %s  %s  分支=%s  commit=%s  开始 %s  更新 %s" % (
        b["hid"], b["status"], b["branch"], b["commit"][:12], _t(b["created"]), _t(b["updated"]))


def _print_snapshot(wf, pending, latest):
    print("工作流:%s(id=%s)  自动触发:%s" % (
        wf.get("name"), wf.get("id"), "开" if wf.get("activeStatus") == ACTIVE_ON else "关(activeStatus=%s)" % wf.get("activeStatus")))
    print("在途 / 排队:%s" % ("无" if not pending else "%d 个" % len(pending)))
    for b in pending:
        print("  ⏳ " + _fmt(b))
    print(("最近结束的 master 构建:" if LATEST_MUST_SUCCEED else "tag master 当前(最近一个成功构建):")
          + (_fmt(latest) if latest else "无"))


# ---------------- 冻结 / 解冻 ----------------


def _wait(tag, timeout):
    deadline, last = time.time() + timeout, None
    while True:
        _, pending, latest = snapshot(tag)
        if not pending:
            return latest
        sig = [(b["hid"], b["status"]) for b in pending]
        if sig != last:
            print("  ⏳ 等 %d 个在途构建:%s" % (len(pending), ", ".join("%s(%s)" % x for x in sig)))
            last = sig
        if time.time() > deadline:
            print("\n⛔ 等了 %d 秒仍有构建没结束。自动触发保持关闭。" % timeout)
            print("   ▶ 去 kadmin 看是不是卡住了;重跑 build freeze --apply 会接着等(幂等)")
            sys.exit(PENDING_EXIT)
        time.sleep(WAIT_POLL)


def release(env):
    """env 不再依赖冻结;没有别的 env 在用且恢复归本次部署,就打开自动触发并补被拦的构建。
    返回 none / kept(别的 env 还在用)/ untouched(开关不归我们)/ failed(没打开)/ rebuild_failed / restored。
    「是不是最后一个持有者」与开关在锁内判定和执行;补构建(可达数分钟)在锁外,rebuild_pending 已落盘挡住新 freeze。"""
    with _locked():
        status, rec, just_enabled = _release(env)
    if status != "rebuild":
        return status
    if not rebuild(env, rec, just_enabled):
        return "rebuild_failed"
    with _locked():
        if _rec().get("rebuild_pending"):
            _rec_put(None)
    return "restored"


def _release(env):
    rec = _rec()
    if _me(env) not in (rec.get("holders") or []):
        return "none", None, None
    others = [e for e in rec["holders"] if e != _me(env)]
    if others:
        rec["holders"] = others
        _rec_put(rec)
        print("  ℹ %s 也在依赖这次冻结,构建自动触发保持关闭(最后一个收尾的负责恢复)" % ",".join(others))
        return "kept", None, None
    if not rec.get("by_us"):
        _rec_put(None)
        print("  ℹ 冻结前自动触发就是关的(不是本工具关的),保持原样")
        return "untouched", None, None
    tag = rec["tag"]
    try:
        already_on = workflow(tag).get("activeStatus") == ACTIVE_ON
    except (SystemExit, RuntimeError) as e:
        manual(env, tag, True, "查不到工作流状态(%s)" % e)
        return "failed", None, None
    if not already_on:
        why = set_active(tag, True)
        if why:
            manual(env, tag, True, why)  # 记录保留:state 会一直提示,直到有人开了并重跑 thaw
            return "failed", None, None
    # 开关已开但补构建还没办妥:记录(含 HEAD 快照)留着,thaw 重跑只补构建;中途崩了也能续
    rec["rebuild_pending"] = True
    _rec_put(rec)
    print("  ✔ 构建自动触发已恢复(%s)%s" % (rec.get("wf_name"), "(已有人手工打开)" if already_on else ""))
    return "rebuild", rec, not already_on


def auto_release(env):
    """部署 / 热更完成时调用。恢复失败只提醒人手工处理,不把一次成功的部署 / 热更报成失败。"""
    if frozen_for(env):
        print("\n=== %s已完成,恢复构建自动触发 ===" % JOB)
        release(env)


def remind(env):
    """部署 / 热更中断或放弃时:自动触发仍关着,提醒人决定。"""
    rec = frozen_for(env)
    if rec.get("rebuild_pending"):
        print("   ▶ 构建自动触发已恢复,但冻结期间被拦的构建还没补上:build thaw --env %s --apply 重试" % env)
    elif rec:
        print("   ▶ 构建自动触发仍关着(build freeze)。放弃本次%s或要出新镜像修复时:"
              "build thaw --env %s --apply" % (JOB, env))


def _need_tag(tag):
    if tag not in BUILD_WORKFLOW:
        D.die("tag=%s 没有接入构建门禁(只管 %s)" % (tag, ",".join(BUILD_WORKFLOW)))


def cmd_build(args):
    env, tag = args.env, args.tag
    _need_tag(tag)

    if args.action == "status":
        wf, pending, latest = snapshot(tag)
        _print_snapshot(wf, pending, latest)
        _print_exports(tag)
        rec = _rec()
        if rec:
            b = rec.get("build") or {}
            print("\n冻结记录:持有者=%s  %s关的  %s  确认的构建=%s" % (
                ",".join(rec.get("holders") or []), "本工具" if rec.get("by_us") else "冻结前就",
                D._ago(rec.get("ts")), ("%s commit=%s" % (b.get("hid"), (b.get("commit") or "")[:12])) if b else "未确认"))
            if rec.get("rebuild_pending"):
                print("  ⚠ 自动触发已恢复,但冻结期间被拦的构建还没补上:%s 重试"
                      % " / ".join(_thaw_cmd(x) for x in rec.get("holders") or []))
        else:
            print("\n冻结记录:无")
            if wf.get("activeStatus") != ACTIVE_ON:
                print("  ⚠ 自动触发关着,本机却没有冻结记录 —— 疑似泄漏:某轮部署 / 热更没恢复,或有人在 kadmin 手动关了")
                print("    冻结记录只存在发起者本机仓库根:别的机器 / worktree 正在部署或热更时,这里同样显示无记录。")
                print("    build thaw 在无记录时什么都不做;先在群里确认没人正依赖这次关闭,再到 kadmin 工作流「%s」"
                      "手动打开,并补触发一次 %s 构建" % (wf.get("name"), tag))
        return

    if args.action == "thaw":
        rec = frozen_for(env)
        if not rec:
            print("%s 没有冻结记录,无需解冻(kadmin 上的开关以 build status 为准)" % env)
            return
        if not args.apply:
            others = [e for e in rec["holders"] if e != _me(env)]
            print("[dry-run] 加 --apply 才会:" + (
                "只撤销 %s 的依赖(%s 仍在用)" % (_me(env), ",".join(others)) if others else
                "打开 %s 的自动触发,并补触发冻结期间被拦的构建" % rec.get("wf_name") if rec.get("by_us") else "删除冻结记录(开关原本就是关的,不动它)"))
            return
        if release(env) in ("failed", "rebuild_failed"):  # 手工步骤已打印
            sys.exit(2)
        return

    # freeze
    def fresh_rec():
        rec_ = _rec()
        if rec_.get("rebuild_pending"):
            D.gate_die("上次冻结的补构建还没完成", ["冻结期间被拦的构建还没补上,新冻结会覆盖那次的 HEAD 快照"],
                       ["先补完:%s(或 kadmin 手工执行后再跑它清记录)" % " / ".join(
                           _thaw_cmd(x) for x in rec_.get("holders") or [])],
                       forceable=False)
        return rec_

    fresh_rec()  # 补构建没完成的先拦在这里,不白等导表
    wf, pending, latest = snapshot(tag)
    _print_snapshot(wf, pending, latest)
    if not args.apply:
        _print_exports(tag)
        print("\n[dry-run] 加 --apply 才会:等 %s 导表结束 → 关闭自动触发 → 等在途构建结束 → 判最后一个 %s 构建是否成功;"
              "恢复时补触发冻结期间被拦的构建" % (tag, tag))
        print("          自动触发一关,全组的 master / master_bugfix 推送都不再自动出镜像,%s完成后才恢复" % JOB)
        return
    if wf.get("activeStatus") == ACTIVE_ON:
        _wait_exports(tag, args)  # 可达几十分钟,不占锁
    # 读记录 → 合并 holders → 落盘 → 关开关 在锁内一气呵成(_locked 说明为什么)。记录与开关都在锁内重读:
    # 进锁前(尤其等导表期间)别的工具 / env 可能已冻结(登记 holder、关开关、取快照)或已解冻
    with _locked():
        rec, wf = fresh_rec(), workflow(tag)
        is_on = wf.get("activeStatus") == ACTIVE_ON
        if not is_on and not rec.get("build"):
            try:
                pend = exports(tag)
            except (SystemExit, RuntimeError):
                pend = []
            if pend:
                print("\n⚠ 自动触发已经是关的,%s 导表(%s)还在:%s" % (tag, EXPORT_JOB, ", ".join(pend)))
                print("   它推回 %s 的配置产物会被拦,本次确认的构建不含它;要带上就 build thaw,等导表结束后重新 freeze" % tag)
        # HEAD 快照必须在关之前取:关之后才取,关到取之间被拦的推送就漏了。重跑 / 第二个 env 加入沿用首次的快照
        heads = rec["heads"] if "heads" in rec else (remote_heads() if is_on else None)
        if is_on and not heads:
            print("\n⚠ 拿不到 %s 的远端 HEAD(git ls-remote %s 失败):恢复后将无条件补触发一次 %s 构建"
                  % ("/".join(WATCH_BRANCHES), X3_REPO_URL, tag))
        # by_us = 恢复归本次冻结负责。先落盘再动手:关失败、人按提示手工关掉后重跑,仍由本次冻结负责打开
        rec = {"wf_id": wf["id"], "wf_name": wf["name"], "tag": tag, "by_us": is_on or bool(rec.get("by_us")),
               "ts": rec.get("ts") or int(time.time()), "holders": sorted(set(rec.get("holders") or []) | {_me(env)}),
               "build": rec.get("build"), "heads": heads}
        _rec_put(rec)
        if is_on:
            why = token_problem() or set_active(tag, False)
            if why:
                manual(env, tag, False, why)
                sys.exit(D.GATE_EXIT)
            print("\n✔ 已关闭构建自动触发")
        else:
            print("\nℹ 自动触发已经是关的" + ("(本次冻结负责%s完成后打开)" % JOB if rec["by_us"]
                                              else "(不是本工具关的,%s完也不会替你打开)" % JOB))

    latest = _wait(tag, args.wait_timeout)  # 可达半小时,不占锁
    if not latest or latest["status"] != "success":
        print("\n" + "=" * 64)
        print("⛔ %s,%s中断" % ("最后一个 %s 构建没有成功" % tag if latest else
                               "最近 %d 条构建里没有 %s 分支的%s构建" % (
                                   HISTORY_LIMIT, tag, "已结束" if LATEST_MUST_SUCCEED else "成功"), JOB))
        print("=" * 64)
        if latest:
            print("   " + _fmt(latest))
            print("   ✗ %s tag 仍指向更早的成功构建,不是这次要发的内容;此时%s等于发旧版本" % (tag, JOB))
        print("   ▶ 修好后让新提交出一次成功构建,再重跑 build freeze --apply")
        release(env)  # 不发了:恢复自动触发,修复提交才能自动出镜像
        sys.exit(2)
    if not LATEST_MUST_SUCCEED:
        newer = [b for b in history(rec["wf_id"]) if b["branch"] == tag and b["status"] not in PENDING
                 and (b["hid"] or 0) > (latest["hid"] or 0)]
        if newer:
            print("\n⚠ 构建 %s 之后还有 %d 个 %s 构建没成功,它们的提交不在 tag %s 里:" % (
                latest["hid"], len(newer), tag, tag))
            for b in newer[:5]:
                print("   ✗ " + _fmt(b))
            print("   ▶ 本次只能发构建 %s 的内容。要的改动若在失败的提交里,先修好构建再重跑 freeze" % latest["hid"])
    # 等在途构建期间别的 env / 工具可能已加入或已解冻:锁内重读再写。记录里已没有本 env(被 thaw 清掉)时
    # 不能退回等待前的旧记录写回去 —— 开关此刻多半已打开,写回去就成了「记录说冻结着」
    with _locked():
        cur = _rec()
        if _me(env) not in (cur.get("holders") or []):
            D.die("等在途构建期间冻结记录被清掉了(有人 thaw 了?):开关实况看 build status,再重跑 build freeze --apply")
        cur["build"] = {k: latest[k] for k in ("hid", "commit", "updated")}
        _rec_put(cur)
    print("\n✔ 构建已冻结:%s = 构建 %s,commit %s(完成于 %s)" % (
        tag, latest["hid"], latest["commit"], _t(latest["updated"])))
    for line in AFTER_FREEZE:
        print("   " + line.format(env=env))


# ---------------- run / recover 提交前门禁 ----------------


def problems(env, tag):
    """None = 该 tag 不受构建门禁管;[] = 通过;否则为拦截原因。"""
    if tag not in BUILD_WORKFLOW:
        return None
    rec = frozen_for(env)
    if not rec or not rec.get("build") or rec.get("tag") != tag:
        return ["%s 没有确认过的 %s 构建(没跑 build freeze --apply,或上次没成功收尾)" % (env, tag)]
    wf, pending, latest = snapshot(tag)
    out = []
    if wf.get("activeStatus") == ACTIVE_ON:
        out.append("构建自动触发被重新打开了")
    if pending:
        out.append("冻结后又有构建在跑 / 排队:" + ", ".join("%s(%s %s)" % (b["hid"], b["branch"], b["status"]) for b in pending))
    want = rec["build"]
    if not latest or latest["hid"] != want["hid"]:
        out.append("%s 已不是冻结时确认的构建 %s(commit %s),现在是 %s" % (
            tag, want["hid"], (want.get("commit") or "")[:12], _fmt(latest) if latest else "无"))
    return out


def enforce(args, what):
    """提交前门禁:--apply 硬拦(可 --force);dry-run 只告警,kadmin 不通也不挡预览。"""
    apply_ = getattr(args, "apply", False)
    try:
        probs = problems(args.env, args.tag)
    except (SystemExit, RuntimeError) as e:
        if apply_:
            raise
        print("  ⚠ 构建门禁查不了(kadmin 不通?%s);--apply 时会再查,查不通就拒绝" % e)
        return
    if probs is None:
        return
    if not probs:
        b = frozen_for(args.env)["build"]
        print("  ✔ 构建门禁:%s = 构建 %s commit %s,自动触发已关、无在途构建" % (args.tag, b["hid"], b["commit"][:12]))
        return
    if not apply_:
        print("  ⚠ 构建门禁未满足(加 --apply 时会拒绝):")
        for x in probs:
            print("     ✗ " + x)
        return
    if D._force_ok(args, "%s 构建门禁" % what):
        return
    D.gate_die("构建门禁:%s 镜像未冻结或冻结后变了" % args.tag, probs,
               ["build freeze --env %s --tag %s --apply(关自动触发 → 等在途构建 → 确认最后一个成功)" % (args.env, args.tag),
                "看现状:build status --env %s --tag %s" % (args.env, args.tag)])


def drift_check(env, tag, seen=None):
    """盯盘 / 续跑时复核冻结(提交那一刻的门禁管不到之后:1924 是 full 进行中 master 被覆盖)。
    有问题大声告警、不中断(中断有窗口约束,由人决定);同样的问题只报一次。返回本次问题列表供下次去重。"""
    if tag not in BUILD_WORKFLOW:
        return None
    try:
        probs = problems(env, tag)
    except (SystemExit, RuntimeError) as e:
        probs = ["复核失败(kadmin 不通?):%s" % e]
    if probs and probs != seen:
        print("\n  " + "!" * 60)
        print("  ⚠⚠ 构建冻结复核不通过:后续批次拉到的 %s 镜像可能和已部署的不一样" % tag)
        for x in probs:
            print("     ✗ " + x)
        print("     ▶ 盯盘不中断。立刻核对:build status --env %s;新构建若有问题,在停服前 / 启服成功后的窗口"
              " interrupt 止损" % env)
        print("  " + "!" * 60 + "\n")
    elif not probs and seen:
        print("  ✔ 构建冻结复核恢复正常")
    return probs


def register(sub, add):
    q = add("build", "镜像构建冻结:status / freeze(等导表 + 关自动触发 + 等在途构建 + 确认成功)/ thaw",
            apply_=True, force=True)
    q.add_argument("action", choices=("status", "freeze", "thaw"))
    q.add_argument("--tag", default="master", help="镜像 tag(当前只有 master 接入)")
    q.add_argument("--wait-timeout", type=int, default=WAIT_TIMEOUT, help="freeze 等在途构建的最长秒数")
    q.add_argument("--export-wait", choices=("yes", "no"),
                   help="freeze 遇到 master 导表在跑:yes 等它结束 / no 不等(不给:终端里问 %d 秒,默认等;后台没人答也按等)" % ASK_TIMEOUT)
    return q


COMMANDS = {"build": cmd_build}
