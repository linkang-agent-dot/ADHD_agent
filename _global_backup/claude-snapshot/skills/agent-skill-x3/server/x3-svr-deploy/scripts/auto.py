#!/usr/bin/env python3
"""x3-svr-deploy 的六步自动推进(auto):启动时一次选定全部参数,之后无异常即自行推进到收尾。

启动(只此一次需要人):
  不加 --apply:只读,打印全部选项(默认值 / 命令行指定值)与六步计划,不写任何东西;agent 据此一次问齐人。
  --apply:终端里汇总表读秒 CHOICE_TIMEOUT 秒,可输入「编号=值」修改,回车 / 超时按当前值开始;
           非终端(agent 后台跑)直接用命令行参数与默认值,不等。
之后自动:冻结构建 → 改动分析 → 开轮次 → kvkmap-1 → kvkmap-2 → center → canary
        → 等满 5 分钟 + 验证服报错基线对比(无新增 / 激增即放行)→ full
        → 切导量(iGame 把次导量服权重抬到最高)→ 沉降 30 分钟 → flow → 恢复导量权重
        → 收尾(记线上版本、完成通知、部署后监控、Sheets)。
任何异常(门禁拒绝、起服失败、验证服有新增报错、导量状态与预期不符、接口失败)即停,发钉钉说明停在哪、怎么续;
处理完重跑同一条 `auto --env <env> --apply`,从断点续跑并沿用启动时的选择。

切导量的依据(2026-10-29 查 gate 源码与 iGame 导量日志):gate `/ark/recommend` 只把新用户给权重最高、
且不在维护中的「导量中」服;运营每次发版在 full 之后把次新服的 serverRate 抬到最高(10-22 3000→9710、
10-26 3020→9910、10-29 3030→9010),约 35 分钟后部署导量服,部署完改回原值。iGame 接口:
GET /flow/servers、GET /flow/server/{记录id}、PUT /flow/server/{记录id}/serverRate {"serverRate": N}。
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import time


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import analyze as A
import build_gate as B
import notice as N
import observe as O
import record as REC
import rounds as R
import watchdog as WD

CHOICE_TIMEOUT = 30
FLOW_ACTIVE = 5  # iGame 导量状态:5 = 导量中,6 = 停止导量(2026-10-29 gold 实测:107 条里 24 条 5、83 条 6)
RATE_MAX = 9999  # 运营手调用过的最大值(09-10 / 09-23 姚元超)
RATE_STEP = 1000
FLOW_PAGE = "/flow/servers?pageIndex=1&pageSize=1000"
R_SERVER_RATE = "/flow/server/{id}/serverRate"
SLEEP = time.sleep  # 单测替换

# (键, 说明, 类型)。类型决定终端里「编号=值」怎么解析
CHOICES = [
    ("canary", "验证服", "str"),
    ("flow", "导量服(最后部署)", "str"),
    ("switch_target", "切导量:新用户导向哪个服", "str"),
    ("switch_rate", "切导量:把它的权重抬到", "int"),
    ("stop_in", "每张单提交后几分钟开始停服", "int"),
    ("maintain_min", "每批维护时长(分钟,到点放开登录)", "int"),
    ("interval", "批次间隔(分钟)", "int"),
    ("countdown", "停服前倒计时档位(分钟,如 5,3,1;空=不开)", "str"),
    ("batch_limit", "每批 service 上限(空=平台默认)", "str"),
    ("force_update", "强更(所有批次最后统一放服)", "bool"),
    ("wait_export", "冻结构建前等在跑的 master 导表结束", "bool"),
    ("base", "改动分析的线上版本 base(空=取上次全服部署记录)", "str"),
    ("allow_non_stop", "改动分析结论不是「需停服」时仍继续", "bool"),
    ("notify", "钉钉发布群通知 auto/on/off", "str"),
    ("record", "Google Sheets 登记 auto/on/off", "str"),
    ("warmup", "提交前镜像预热 auto/on/off(auto = dev 关)", "str"),
    ("observe", "部署后监控检查点(分钟,0=不监控)", "str"),
    ("watchdog_task", "注册失联检查计划任务(Windows,结束即删)", "bool"),
    ("operator", "操作人", "str"),
]
CHOICE_KEYS = [c[0] for c in CHOICES]


class Pause(Exception):
    """自动推进遇到异常:停下,交给人。消息 = 什么问题(群里也看);todo = 大概怎么处理(给群里的人看的判据,不写命令行,
    命令只打在终端)。"""

    def __init__(self, msg, todo=None):
        super().__init__(msg)
        self.todo = todo


# ---------------- 导量(iGame flow) ----------------


def flow_servers(env):
    """{gameServerId: {"id": 记录id, "rate": 权重, "status": 状态}}。取不全就报错(按 total 核对)。"""
    resp = D.ark(env, FLOW_PAGE, method="GET")
    rows = resp.get("data") or []
    if not D.ok(resp) or (resp.get("total") is not None and len(rows) < int(resp["total"])):
        raise Pause("iGame 导量列表取不全(success=%s,%d/%s 条)" % (resp.get("success"), len(rows), resp.get("total")),
                    "iGame 导量接口恢复后续跑;操作人可先在 iGame 导量管理页确认导量现状")
    return {str(x.get("gameServerId")): {"id": x.get("id"), "rate": int(x.get("flowRate") or 0),
                                         "status": x.get("status")} for x in rows}


def active(fl):
    return {sid: v for sid, v in fl.items() if v["status"] == FLOW_ACTIVE}


def top_of(act):
    return max(act, key=lambda s: act[s]["rate"]) if act else None


def default_switch(fl, flow):
    """次导量服 = 导量中、除导量服外服号最大的(次新服);权重 = 导量中最高权重 + RATE_STEP(封顶 RATE_MAX)。"""
    act = active(fl)
    cand = sorted((s for s in act if s != str(flow) and s.isdigit() and s not in R.SPECIAL_SERVER_BASES), key=int)
    top_rate = max((v["rate"] for v in act.values()), default=0)
    return (cand[-1] if cand else ""), min(RATE_MAX, top_rate + RATE_STEP)


def switch_problems(fl, flow, target, rate):
    act = active(fl)
    out = []
    if str(flow) not in act:
        out.append("导量服 %s 不在「导量中」状态" % flow)
    if str(target) not in act:
        out.append("次导量服 %s 不在「导量中」状态" % target)
    if out:
        return out
    top = top_of(act)
    if top != str(flow):
        out.append("当前权重最高的导量中服是 %s(%d),不是导量服 %s(%d):导量现状与计划不符"
                   % (top, act[top]["rate"], flow, act[str(flow)]["rate"]))
    others = max((v["rate"] for s, v in act.items() if s != str(target)), default=0)
    if not others < int(rate) <= RATE_MAX:
        out.append("目标权重 %s 必须高于其余导量中服的最高权重 %d 且不超过 %d" % (rate, others, RATE_MAX))
    return out


def _set_rate(env, sid, rid, rate):
    resp = D.ark(env, R_SERVER_RATE, body={"serverRate": int(rate)}, method="PUT", path_args={"id": rid})
    if not D.ok(resp):
        raise Pause("iGame 改 %s 导量权重失败:%s" % (sid, resp.get("message") or resp),
                    "操作人到 iGame 导量管理确认 %s 的权重(没改成就手动改到 %s,或排除接口问题后续跑)" % (sid, rate))
    now = active(flow_servers(env)).get(str(sid), {}).get("rate")
    if now != int(rate):
        raise Pause("iGame 回读 %s 导量权重是 %s,不是刚设的 %s" % (sid, now, rate),
                    "操作人到 iGame 导量管理确认 %s 的实际权重(可能有人同时在改),核对一致后续跑" % sid)


# ---------------- 计划与选择 ----------------


def defaults(env, args, by_type, biz, fl):
    """命令行指定的取命令行,其余取默认。"""
    n = len(biz)
    canary = biz[min(int(n * 2 / 3), n - 1)]["base"] if n else ""
    flow = biz[-1]["base"] if n else ""
    given = {k: getattr(args, k, None) for k in CHOICE_KEYS}
    flow = given["flow"] or flow
    target, rate = default_switch(fl, flow)
    base = {
        "canary": canary, "flow": flow, "switch_target": target, "switch_rate": rate,
        "stop_in": 4, "maintain_min": 2, "interval": 0, "countdown": "", "batch_limit": "",
        "force_update": False, "wait_export": True, "base": "", "allow_non_stop": False,
        "notify": "auto", "record": "auto", "warmup": "auto", "observe": O.DEFAULT_CHECKPOINTS, "watchdog_task": True, "operator": N._operator(args),
    }
    return {k: (given[k] if given[k] not in (None, "") else base[k]) for k in CHOICE_KEYS}


def problems(env, choices, by_type, biz, fl):
    out = []
    phases = R.plan_phases(by_type, biz, choices["canary"], choices["flow"])
    if len(phases["kvkmap-1"]) < 1 or len(phases["kvkmap-2"]) < 1:
        out.append("KvkMapService 不足两个,分不了两批")
    if not phases["center"]:
        out.append("服列表里没有 CenterService")
    bases = {g["base"] for g in biz}
    for k in ("canary", "flow", "switch_target"):
        if str(choices[k]) not in bases:
            out.append("%s %s 不是业务服" % (k, choices[k]))
    if choices["canary"] == choices["flow"]:
        out.append("验证服与导量服不能是同一个")
    if choices["switch_target"] == choices["flow"]:
        out.append("切导量目标不能是导量服本身")
    out += switch_problems(fl, choices["flow"], choices["switch_target"], choices["switch_rate"])
    return out, phases


def show(choices, phases, analysis):
    print("\n=== 启动选项(只此一次;之后无异常自动推进)===")
    for i, (k, label, _) in enumerate(CHOICES, 1):
        print("  %2d. %-38s %s" % (i, label, choices[k]))
    print("\n=== 六步计划 ===")
    for k in R.PHASE_KEYS:
        ids = phases[k]
        show_ids = ",".join(ids) if len(ids) <= 8 else "%s … %s" % (",".join(ids[:4]), ",".join(ids[-3:]))
        print("  %-9s %-10s %3d 个  %s" % (k, R.PHASE_NAME[k][:10], len(ids), show_ids))
    print("  切导量:full 完成后把 %s 的权重抬到 %s → 沉降 %d 分钟 → 部署 %s → 恢复 %s 原权重"
          % (choices["switch_target"], choices["switch_rate"], R.FLOW_DRAIN_SECONDS // 60,
             choices["flow"], choices["switch_target"]))
    if analysis:
        print("  改动分析(已有):%s %s" % (A.NAME[analysis["verdict"]], ";".join(analysis.get("stop_reasons") or [])))


def _parse(kind, raw):
    raw = raw.strip()
    if kind == "int":
        return int(raw)
    if kind == "bool":
        return raw.lower() in ("1", "y", "yes", "true", "是", "开")
    return raw


def _readline(stdin, timeout):
    got = []
    t = threading.Thread(target=lambda: got.append(stdin.readline()), daemon=True)
    t.start()
    t.join(timeout)
    return got[0] if got else None


def confirm(choices, stdin=None, timeout=CHOICE_TIMEOUT):
    """终端里读秒改选项;非终端原样返回。输入「编号=值」(可多项空格分隔),回车 / 超时开始。"""
    stdin = sys.stdin if stdin is None else stdin
    if not stdin or not stdin.isatty():
        return choices
    while True:
        print("\n输入「编号=值」修改(多项空格分隔),回车开始;%d 秒不输入按上表开始:" % timeout, flush=True)
        line = _readline(stdin, timeout)
        if not line or not line.strip():
            return choices
        for item in line.split():
            num, _, val = item.partition("=")
            try:
                key, label, kind = CHOICES[int(num) - 1]
                choices[key] = _parse(kind, val)
                print("  ✔ %s = %s" % (label, choices[key]))
            except (ValueError, IndexError):
                print("  ✗ 看不懂「%s」,格式是 编号=值" % item)


# ---------------- 推进 ----------------


def _run_args(env, tag, choices, servers=None, resume=None, after_verified=None):
    argv = ["run", "--env", env, "--apply", "--stop-in", str(choices["stop_in"]),
            "--maintain-min", str(choices["maintain_min"]), "--interval", str(choices["interval"]),
            "--notify", choices["notify"], "--record", choices["record"], "--observe", str(choices["observe"]),
            "--operator", choices["operator"], "--warmup", choices.get("warmup") or "auto"]
    argv += ["--resume", str(resume)] if resume else ["--tag", tag, "--servers", ",".join(servers)]
    if choices["countdown"]:
        argv += ["--countdown", choices["countdown"]]
    if str(choices["batch_limit"]).strip():
        argv += ["--batch-limit", str(choices["batch_limit"])]
    if choices["force_update"]:
        argv.append("--force-update")
    a = D.build_parser().parse_args(argv)
    a.quiet_pre = True  # auto 开始时已发过一条总的部署前通知,各阶段不再逐张发
    a.after_verified = after_verified
    return a


def _sleep_until(ts, what):
    wait = int(ts - time.time())
    if wait > 0:
        print("\n⏳ %s:等 %d 分 %d 秒(到 %s)" % (what, wait // 60, wait % 60, time.strftime("%H:%M:%S", time.localtime(ts))),
              flush=True)
        SLEEP(wait)


def canary_gate(env, r):
    """full 之前:验证服放服满 5 分钟,报错与停服前基线对比无新增 / 激增 → 自动标记放行。"""
    if r.get("canary_log_ok_ts"):
        return
    mid, end, c_end = R._phase_state(env, r, "canary")
    if not end or not c_end:
        raise Pause("验证服维护单 %s 还没全部完成(或缺放服时间)" % mid,
                    "操作人在 iGame 维护页确认验证服那张单的进度,完成后续跑")
    _sleep_until(c_end + R.CANARY_OBSERVE_SECONDS, "验证服观察窗")
    o = R._order_detail(env, mid)
    recs, stop = R.recs_from_order(o), (R.order_stop_ms(o) or c_end * 1000) / 1000
    now = int(time.time())
    try:
        base, _, _ = O.collect(env, recs, stop - O.BASELINE_SECONDS, stop)
        obs, n, trunc = O.collect(env, recs, c_end, now)
    except RuntimeError as e:
        raise Pause("验证服报错检查查不了 Loki:%s" % e,
                    "Loki 恢复后续跑;等不及的话操作人人工看验证服放服后的日志,确认没有新报错再放行")
    probs = O.diagnose(base, obs, O.BASELINE_SECONDS, max(now - c_end, 60))
    if trunc:
        probs.append({"kind": "truncated", "cnt": n, "nsvc": 0, "sample": ""})
    if probs:
        for p in probs[:10]:
            print("    ✗ " + N._problem_line(p))
        print("   ▶ 看过确认与本次改动无关:verify --env %s --mark-ok --accept-errors,再重跑 auto" % env)
        raise Pause("验证服放服后出现 %d 项新增 / 激增的报错,如:%s" % (len(probs), N._problem_line(probs[0])),
                    "相关负责人判断是否本次改动引起:无关 → 操作人标记放行后续跑;有关 → 先热更修复或放弃本轮,"
                    "全量服暂不部署")
    r = R._active(env)
    r["canary_log_ok_ts"] = now
    r["canary_log_note"] = "auto:验证服 %s 放服后 %d 分钟,error 与停服前 %d 分钟基线对比无新增 / 激增(%d 条 %d 类)" % (
        ",".join(sorted({R._base_of(x) for x in recs})), (now - c_end) // 60, O.BASELINE_SECONDS // 60, n, len(obs))
    R._save(env, r)
    print("\n✔ " + r["canary_log_note"])


def switch_flow(env, r):
    """full 之后:把次导量服权重抬到最高。已切过(含切了没来得及记)则跳过。"""
    plan = r["auto"]
    if plan.get("switched"):
        return
    ch = plan["choices"]
    target, rate, flow = str(ch["switch_target"]), int(ch["switch_rate"]), str(ch["flow"])
    fl = flow_servers(env)
    act = active(fl)
    if act.get(target, {}).get("rate") == rate and top_of(act) == target:
        old = plan.get("switch_old_rate")
        print("  ℹ %s 权重已是 %d 且最高:按已切导量处理" % (target, rate))
    else:
        probs = switch_problems(fl, flow, target, rate)
        if probs:
            raise Pause("切导量前核对不通过:" + ";".join(probs),
                        "可能有人在 iGame 导量管理手动调过权重:操作人核对导量现状,与计划一致后续跑,否则放弃本轮")
        old = act[target]["rate"]
        plan["switch_old_rate"] = old  # 先记原值再改:改完崩了也能恢复(R.pending_restore 把这个窗口算作「可能切过」)
        R._save(env, r)
        _set_rate(env, target, act[target]["id"], rate)
    now = int(time.time())
    plan["switched"] = {"ts": now, "target": target, "id": act[target]["id"], "old_rate": old, "new_rate": rate}
    r["flow_switched_ts"] = now
    R._save(env, r)
    print("\n✔ 已切导量:新用户导向 %s(权重 %s → %d),%d 分钟后部署导量服 %s"
          % (target, old, rate, R.FLOW_DRAIN_SECONDS // 60, flow))
    if N.enabled(env, ch["notify"]):
        N.send(env, "switch", *N.message(env, "已切导量,准备部署导量服", [
            ("导量", ["新用户临时导向 %s(权重 %s → %d)" % (target, old, rate),
                    "导量服 %s 在 %s 后部署,部署完恢复原权重"
                    % (flow, time.strftime("%H:%M", time.localtime(now + R.FLOW_DRAIN_SECONDS)))]),
        ], R.latest_mid(r)))


def _last_auto_round(env):
    return next((x for x in reversed(R._rounds(env)) if x.get("auto")), None)


def restore_flow(env):
    """flow 验活通过后:把次导量服权重改回原值。返回是否已恢复(或无需恢复)。
    失败只大声告警 + 通知 + 记 restore_error(部署本身已完成);此时轮次已 done,补恢复走 auto --restore-flow --apply。
    401(die → SystemExit)、curl 失败(RuntimeError)同样不能穿出去:穿出去就既不告警也没人知道导量没恢复。"""
    r = _last_auto_round(env)
    sw = R.pending_restore(r)
    if not sw:
        return True
    plan = r["auto"]
    on = N.enabled(env, plan["choices"]["notify"])
    try:
        if sw.get("old_rate") is None:
            raise Pause("没记下 %s 切导量前的权重" % sw["target"])
        cur = active(flow_servers(env)).get(str(sw["target"]))
        if not cur:
            raise Pause("%s 不在「导量中」状态,核对 iGame 导量管理" % sw["target"])
        changed = cur["rate"] != int(sw["old_rate"])
        if changed:
            _set_rate(env, sw["target"], cur["id"], sw["old_rate"])
    except (Exception, SystemExit) as e:  # noqa: BLE001 —— 见 docstring
        reason = str(e)[:160] if isinstance(e, Pause) else "%s:%s" % (type(e).__name__, str(e)[:160] or getattr(e, "code", ""))
        plan["restore_error"] = reason
        R._save(env, r)
        print("\n⚠⚠ 导量权重没恢复:%s" % reason)
        print("   ▶ 到 iGame 导量管理把 %s 的权重改回 %s(新用户现在仍导向它);或排除原因后 auto --env %s --restore-flow --apply"
              % (sw["target"], sw.get("old_rate"), env))
        if on:
            N.send(env, "restore", *N.message(env, "导量权重未恢复,请人工处理", [
                ("发生了什么", ["%s 当前权重 %s,应改回 %s" % (sw["target"], sw.get("new_rate"), sw.get("old_rate")),
                           "原因:" + reason]),
                ("影响", ["新用户仍导向 %s,导量服 %s 收不到新用户" % (sw["target"], plan["choices"]["flow"])]),
                ("谁来处理", ["操作人到 iGame 导量管理把 %s 的权重改回 %s" % (sw["target"], sw.get("old_rate"))]),
            ], R.latest_mid(r)))
        return False
    plan["restored_ts"] = int(time.time())
    plan.pop("restore_error", None)
    R._save(env, r)
    if not changed:
        print("\n  ℹ %s 权重在 iGame 上已是原值 %s,无需改(%s)" % (
            sw["target"], sw["old_rate"], "当时没切成" if sw.get("maybe") else "已有人改回"))
        return True
    print("\n✔ 已恢复导量:%s 权重 %s → %s" % (sw["target"], sw.get("new_rate"), sw["old_rate"]))
    if on:
        N.send(env, "restore", *N.message(env, "导量已恢复", [
            ("导量", ["%s 权重 %s → %s,新用户回到导量服 %s" % (sw["target"], sw.get("new_rate"), sw["old_rate"],
                                                     plan["choices"]["flow"])]),
        ], R.latest_mid(r)))
    return True


def _pause(env, where, reason, code, todo=None):
    r = R._active(env)
    print("\n" + "=" * 64)
    print("⏸ 自动推进已暂停:%s —— %s" % (where, reason))
    if todo:
        print("   ▶ " + todo)
    print("   ▶ 处理完重跑:deploy_cli.py auto --env %s --apply(从断点续跑,沿用启动时的选择)" % env)
    print("   ▶ 放弃本轮:round abort --env %s --reason '<为什么>'" % env)
    print("=" * 64)
    plan = (r or {}).get("auto") or {}
    ch = plan.get("choices") or {}
    if ch and N.enabled(env, ch["notify"]) and not N.HALT_SENT:
        N.send(env, "pause", *N.message(env, "停服部署自动推进已暂停,需人工处理", [
            ("发生了什么", ["停在:%s" % where, "原因:%s" % reason]),
            ("影响", ["已部署的服不受影响,后面的阶段暂不推进"]),
            ("谁来处理", [todo or "操作人排查原因后从断点续跑(已完成的阶段不会重做)"]),
        ], R.latest_mid(r)))
    if r:
        REC.on_event(env, None, "执行中", "暂停@%s %s:%s" % (where, time.strftime("%m-%d %H:%M"), reason))
    sys.exit(code)


def _step(env, where, fn, *a):
    try:
        return fn(*a)
    except Pause as e:
        _pause(env, where, str(e), D.GATE_EXIT, e.todo)
    except SystemExit as e:
        if e.code:
            _pause(env, where, "这一步异常退出(退出码 %s),具体原因见执行机终端" % e.code, e.code,
                   "操作人在执行机终端看上方输出,处理后从断点续跑")
        raise


def _start(env, args, tag, choices, phases):
    """一次性前置:冻结构建 → 改动分析 → 开轮次登记计划 → 开始通知与 Sheets 执行中。"""
    if tag in B.BUILD_WORKFLOW and not B.frozen_for(env).get("build"):
        B.cmd_build(argparse.Namespace(env=env, action="freeze", tag=tag, apply=True, force=False,
                                       force_reason="", wait_timeout=B.WAIT_TIMEOUT,
                                       export_wait="yes" if choices["wait_export"] else "no"))  # 启动时已选,不读 stdin
    if A.problems(env, tag):
        A.cmd_analyze(argparse.Namespace(env=env, repo=getattr(args, "repo", None), base=choices["base"] or None,
                                         head=None, live=getattr(args, "live", None), no_fetch=False))
    an = D.state_get(env, "analysis")
    if an and an["verdict"] != A.STOP and not choices["allow_non_stop"]:
        raise Pause("改动分析没有发现必须停服的改动(结论:%s)" % A.NAME[an["verdict"]],
                    "停服对玩家有代价:建议改走热更;确认仍要停服部署的,操作人把启动选项「%s」选是后重新启动"
                    % next(c[1] for c in CHOICES if c[0] == "allow_non_stop"))
    R.cmd_round(argparse.Namespace(env=env, action="start", tag=tag, note="auto"))
    r = R._active(env)
    r.update(canary_server=str(choices["canary"]), flow_server=str(choices["flow"]))
    r["auto"] = {"choices": choices, "phases": phases, "build": B.frozen_for(env).get("build")}
    R._save(env, r)
    D.state_put(env, "notice_pref", choices["notify"])
    D.state_put(env, "record_pref", choices["record"])
    sheet = REC.on_event(env, None, "执行中", "未执行")  # 先登记:开始通知的「完整清单」指向登记行
    if N.enabled(env, choices["notify"]):
        N.send(env, "pre", *start_message(env, r, sheet), mid=None)


def start_message(env, r, sheet=None):
    """群里的 QA / 运营 / 策划要的是:什么时候停、停哪些、为什么停、改了哪些功能(2026-11-05 复盘)。
    轮次号、切导量目标这类操作细节不进开始通知(切导量另有「已切导量」通知)。"""
    plan, ch = r["auto"], r["auto"]["choices"]
    an = D.state_get(env, "analysis")
    b = plan.get("build") or {}
    ph = plan["phases"]
    lines = [
        "时间:%s 起分批停服,每批维护 %s 分钟,到点放开登录" % (
            time.strftime("%m-%d %H:%M", time.localtime(time.time() + int(ch["stop_in"]) * 60)), ch["maintain_min"]),
        "范围:跨服 %d + 中心服%s + 游戏服 %d 服(验证服 %s → 全量 → 导量服 %s)" % (
            len(ph["kvkmap-1"]) + len(ph["kvkmap-2"]), " %d" % len(ph["center"]) if len(ph["center"]) > 1 else "",
            len(ph["full"]) + 2, ch["canary"], ch["flow"]),
    ]
    build = "(%s 构建 #%s)" % (r["tag"], b.get("hid")) if b else ""
    if an:
        lines.append("版本:%s → %s%s" % (an["base"][:7], an["head"][:7], build))
    elif b:
        lines.append("版本:%s%s" % ((b.get("commit") or "")[:7], build))
    lines.append("操作人:%s" % ch["operator"])
    return (N._title(env, "服务器停服部署开始"),) + N.sectioned(lines, an, bool(ch.get("force_update")), sheet)


def advance(env):
    """按轮次记录从断点推进到收尾。每一步都可重入。"""
    r = R._active(env)
    plan = r["auto"]
    ch, tag = plan["choices"], r["tag"]
    for k in R.PHASE_KEYS:
        r = R._active(env)
        if not r:
            break
        mid, _, _ = R._phase_state(env, r, k)
        if mid and R._verified(r, k):
            continue
        if k == "full":
            WD.step("验证服观察窗与报错检查")
            _step(env, "验证服放行", canary_gate, env, r)
        if k == "flow":
            WD.step("切导量")
            _step(env, "切导量", switch_flow, env, R._active(env))
            until = R._active(env)["flow_switched_ts"] + R.FLOW_DRAIN_SECONDS
            WD.step("切导量后沉降(到 %s)" % time.strftime("%H:%M", time.localtime(until)))
            _sleep_until(until, "切导量后沉降")
        hook = (lambda: restore_flow(env)) if k == "flow" else None
        WD.step("阶段 %s(%s)发单 / 盯盘 / 验活" % (k, R.PHASE_NAME[k]))
        print("\n" + "#" * 64 + "\n# 阶段 %s(%s)\n" % (k, R.PHASE_NAME[k]) + "#" * 64, flush=True)
        a = _run_args(env, tag, ch, servers=plan["phases"][k], resume=mid, after_verified=hook)
        _step(env, "阶段 %s" % k, D.pipeline.cmd_run, a)
    WD.step("收尾")
    restore_flow(env)  # 会话断在 flow 收尾与恢复之间时补上


# ---------------- 启动前自检 ----------------

AUTO_BUDGET_SECONDS = 4 * 3600  # 一轮最长按 4 小时算:token 要撑过这么久


def _probe_igame(env):
    tok, _ = D.load_igame_cred(env)
    exp = B._jwt_exp(tok)
    if exp and exp - time.time() < AUTO_BUDGET_SECONDS:
        return "iGame token %s 到期,撑不过一轮(%d 小时);重新登录取 ark_token" % (
            time.strftime("%m-%d %H:%M", time.localtime(exp)), AUTO_BUDGET_SECONDS // 3600)
    resp = D.ark(env, D.R_CURRENT, method="GET")
    if D.is_unauthorized(resp):
        return "iGame 返回 401(会话已失效,token 与 clientId 须同一浏览器会话)"
    return None


def _probe_loki(env):
    now = int(time.time())
    D.verify.loki_query(env, '{env="%s", type="app/v1"}' % D.verify.LOKI[env]["env_label"], now - 300, now, limit=1)


def _probe_node():
    script = D.REPO_ROOT and (D.REPO_ROOT / "qa/x3-dlc-update/scripts/notify-dlc.js")
    if not script or not script.exists():
        return "找不到 qa/x3-dlc-update/scripts/notify-dlc.js"
    if not D._shell_ok(["node", "--version"]):
        return "没有 node"
    return None


def _probe_sheets():
    REC._module().Sheets().properties()


def _probe_jolt(tag):
    B.exports(tag)  # 有导表在跑不算失败(freeze 会等),只看 jolt 通不通


def _probe_repo(args):
    repo = getattr(args, "repo", None) or os.environ.get("X3_PROJECT_PATH")
    if not repo or not (os.path.isdir(os.path.join(repo, ".git")) or os.path.isfile(os.path.join(repo, ".git"))):
        return "改动分析要用 x3-project 工程:--repo <路径> 或 .env 的 X3_PROJECT_PATH(当前:%s)" % (repo or "未设")
    return None


def preflight(env, tag, choices, args, resume=False):
    """返回 [(项, 结论或 None, 是否通道类)]。结论非 None 即不通过;通道类可把对应开关设 off 绕开。"""
    out = []

    def run(name, fn, *a, channel=False):
        try:
            why = fn(*a)
        except (Exception, SystemExit) as e:  # noqa: BLE001 —— 任何探测失败都要报成结论,不能把 auto 带崩
            why = "%s:%s" % (type(e).__name__, str(e)[:160] or "退出码 %s" % getattr(e, "code", ""))
        out.append((name, why, channel))

    run("iGame 凭据(过期时间 + 实调)", _probe_igame, env)
    run("Loki", _probe_loki, env)
    if tag in B.BUILD_WORKFLOW:
        run("kadmin token(冻结 / 恢复构建)", B.token_problem)
        if not resume and not B.frozen_for(env).get("build"):
            run("jolt(冻结前查 master 导表)", _probe_jolt, tag)
    if not resume and A.problems(env, tag):
        run("x3-project 工程(改动分析)", _probe_repo, args)
    if N.enabled(env, choices["notify"]):
        run("钉钉通知通道", _probe_node, channel=True)
    if REC.enabled(env, choices["record"]):
        run("Google Sheets 登记(只读探测)", _probe_sheets, channel=True)
    return out


def show_preflight(checks):
    print("\n=== 启动前自检(一轮约 1.5~3 小时,中途不再查)===")
    for name, why, channel in checks:
        print("  %s %-28s %s" % ("✔" if not why else "✗", name, why or ""))
    bad = [c for c in checks if c[1]]
    if any(c[2] for c in bad):
        print("  ▶ 通道类不通过:修好,或启动选项把对应开关设 off(钉钉 --notify off / Sheets --record off)")
    return bad


def enforce_preflight(env, tag, choices, args, resume=False):
    bad = show_preflight(preflight(env, tag, choices, args, resume))
    if bad and not D._force_ok(args, "auto 启动前自检"):
        D.gate_die("启动前自检不通过:跑到一半才失败会把轮次卡在中途", ["%s:%s" % (n, w) for n, w, _ in bad],
                   ["按每项提示修好后重跑同一条命令"])


# ---------------- 失联兜底 ----------------


def _crash(env, e):
    """未预期的异常:先通知再退出(进程内兜底,对应 DLC 的「失败时触发」)。"""
    r = R._active(env) or {}
    ch = (r.get("auto") or {}).get("choices") or {}
    reason = "%s:%s" % (type(e).__name__, str(e)[:200])
    print("\n⛔ 自动推进异常退出:%s" % reason)
    if ch and N.enabled(env, ch["notify"]):
        N.send(env, "crash", *N.message(env, "停服部署自动推进异常退出,需人工处理", [
            ("发生了什么", ["停在:%s" % (WD._beat["step"] or "启动"), "原因:%s" % reason]),
            ("影响", ["已部署的服不受影响;进行中的维护单仍由 iGame 按时刻表推进,工具不再盯"]),
            ("谁来处理", ["工具自身出错(不是部署失败):操作人在 iGame 确认各服实际状态,排除原因后从断点续跑(已完成的阶段不会重做)"]),
        ], R.latest_mid(r)))
    if r:
        REC.on_event(env, None, "执行中", "暂停@异常退出 %s:%s" % (time.strftime("%m-%d %H:%M"), reason))


def _drive(env, task, fn, *a):
    """auto 写操作段:心跳(总是写)+ 失联检查计划任务(启动选项 watchdog_task 为真才注册:它在执行机上建持久化任务,
    要人在启动时点头);结束(完成 / 暂停 / 异常)时写状态并删计划任务。"""
    if task:
        WD.install(env)
    else:
        print("  ℹ 没注册失联检查计划任务(启动选项关);心跳照写,可另行 watchdog install --env %s 或手动 watchdog --env %s"
              % (env, env))
    WD.start(env)

    def done(status):
        WD.finish(env, status)
        if task:
            WD.uninstall(env)

    try:
        fn(*a)
    except SystemExit as e:
        done("paused" if e.code else "done")
        raise
    except KeyboardInterrupt:
        done("paused")  # Ctrl-C:不留计划任务、心跳不停在 running
        raise
    except Exception as e:
        done("crashed")
        _crash(env, e)
        raise
    done("done")


def _launch(env, args, tag, choices, phases):
    try:
        _start(env, args, tag, choices, phases)
    except Pause as e:
        print("\n⛔ 启动前置没通过:%s" % e)
        sys.exit(D.GATE_EXIT)
    advance(env)


def cmd_auto(args):
    env, tag = args.env, args.tag
    if getattr(args, "restore_flow", False):
        last = _last_auto_round(env)
        sw = R.pending_restore(last)
        if not sw:
            print("%s 没有待恢复的导量" % env)
            return
        print("轮次 %s:%s 权重 %s → 改回 %s%s" % (last["id"], sw["target"], sw.get("new_rate"), sw.get("old_rate"),
                                          "(可能切过)" if sw.get("maybe") else ""))
        if not getattr(args, "apply", False):
            print("[dry-run] 加 --apply 才改 iGame 导量权重")
            return
        sys.exit(0 if restore_flow(env) else 2)
    r = R._active(env)
    if R.legacy(r) or (r and not r.get("auto")):
        D.gate_die("%s 已有进行中的手动轮次 %s" % (env, r.get("id")), ["auto 只接管自己开的轮次"],
                   ["按原方式 run 逐步推进完,或 round abort --env %s --reason '<为什么>' 后再 auto" % env],
                   forceable=False)
    if r:
        print("=== 续跑自动轮次 %s(沿用启动时的选择)===" % r["id"])
        show(r["auto"]["choices"], r["auto"]["phases"], D.state_get(env, "analysis"))
        if not getattr(args, "apply", False):
            show_preflight(preflight(env, r["tag"], r["auto"]["choices"], args, resume=True))
            print("\n[dry-run] 加 --apply 从断点续跑")
            return
        D.gold_write_guard(env, "auto 续跑")
        enforce_preflight(env, r["tag"], r["auto"]["choices"], args, resume=True)
        return _drive(env, r["auto"]["choices"].get("watchdog_task", True), advance, env)

    sw = R.pending_restore(_last_auto_round(env))
    if sw and not D._force_ok(args, "上一轮导量未恢复仍开新轮次"):
        D.gate_die("上一轮切过导量还没恢复(新用户仍导向 %s)" % sw["target"],
                   ["%s 权重应改回 %s" % (sw["target"], sw.get("old_rate"))],
                   ["auto --env %s --restore-flow --apply,或在 iGame 导量管理改回后同一条命令" % env])
    D.pipeline._no_running_order(sys.modules["deploy_cli"], env)
    by_type, biz, _ = R._server_ids(env)
    try:
        fl = flow_servers(env)
    except Pause as e:
        D.die(str(e))
    choices = defaults(env, args, by_type, biz, fl)
    probs, phases = problems(env, choices, by_type, biz, fl)
    show(choices, phases, D.state_get(env, "analysis"))
    if probs:
        print("\n⚠ 计划核对不通过(--apply 时拒绝):")
        for p in probs:
            print("   ✗ " + p)
    if not getattr(args, "apply", False):
        show_preflight(preflight(env, tag, choices, args))
        print("\n[dry-run] 未加 --apply,没有任何写操作。确认后原样加 --apply 启动(建议后台运行,全程约 1.5~3 小时);"
              "要改的项用对应参数指定(--canary / --flow-server / --switch-target / --switch-rate / --maintain-min …)")
        return
    D.gold_write_guard(env, "auto 启动六步部署")
    choices = confirm(choices)
    probs, phases = problems(env, choices, by_type, biz, fl)
    if probs and not D._force_ok(args, "auto 计划核对"):
        D.gate_die("计划核对不通过", probs, ["按提示改启动选项后重跑;导量现状以 iGame 导量管理为准"])
    enforce_preflight(env, tag, choices, args)
    return _drive(env, choices["watchdog_task"], _launch, env, args, tag, choices, phases)


def register(sub, add):
    q = add("auto", "六步自动推进:启动时一次选定参数(终端读秒),之后无异常自行推进到收尾,含切导量 / 恢复导量",
            apply_=True, force=True)
    q.add_argument("--tag", default="master", help="镜像 tag(默认 master)")
    q.add_argument("--restore-flow", action="store_true",
                   help="只做一件事:把上一轮 auto 切过、还没恢复的导量权重改回原值(轮次已 done 时的补恢复入口)")
    q.add_argument("--canary", help="验证服(默认游戏服数量 2/3 处)")
    q.add_argument("--flow", "--flow-server", dest="flow", help="导量服(默认最大服号,须是 iGame 权重最高的导量中服)")
    q.add_argument("--switch-target", help="切导量目标(默认导量中、除导量服外服号最大的)")
    q.add_argument("--switch-rate", type=int, help="切导量目标权重(默认导量中最高权重 + %d,封顶 %d)" % (RATE_STEP, RATE_MAX))
    q.add_argument("--stop-in", type=int, help="每张单提交后几分钟开始停服(默认 4)")
    q.add_argument("--maintain-min", type=int, help="每批维护时长(默认 2)")
    q.add_argument("--interval", type=int, help="批次间隔(默认 0)")
    q.add_argument("--countdown", help="停服前倒计时档位,如 5,3,1")
    q.add_argument("--batch-limit", help="每批 service 上限(默认平台值)")
    q.add_argument("--force-update", action="store_true", default=None, help="强更")
    q.add_argument("--wait-export", type=lambda s: s.lower() in ("1", "y", "yes", "true"), help="冻结前等 master 导表(默认 y)")
    q.add_argument("--base", help="改动分析的线上版本(默认上次全服部署记录)")
    q.add_argument("--live", help="改动分析的已热更上线提交(C_prev)")
    q.add_argument("--repo", help="x3-project 工程目录(默认 .env 的 X3_PROJECT_PATH)")
    q.add_argument("--allow-non-stop", action="store_true", default=None, help="改动分析结论不是需停服时仍继续")
    q.add_argument("--notify", choices=("auto", "on", "off"), help="钉钉通知(默认 auto = 只 gold)")
    q.add_argument("--record", choices=("auto", "on", "off"), help="Sheets 登记(默认 auto = 只 gold)")
    q.add_argument("--warmup", choices=("auto", "on", "off"), help="提交前镜像预热(默认 auto = dev 关、beta/gold 开)")
    q.add_argument("--observe", help="部署后监控检查点(默认 5,15,30;0 = 不监控)")
    q.add_argument("--operator", help="操作人(默认 git config user.name)")
    q.add_argument("--watchdog-task", type=lambda s: s.lower() in ("1", "y", "yes", "true", "on"),
                   help="注册 Windows 计划任务做失联检查(默认 y;它在执行机上建持久化任务,结束即删)")


COMMANDS = {"auto": cmd_auto}
