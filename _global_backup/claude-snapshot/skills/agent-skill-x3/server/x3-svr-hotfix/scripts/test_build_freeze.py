# coding=utf-8
"""热更期间冻结 master 镜像构建(复用 x3-svr-deploy/scripts/build_gate.py):全部离线 stub。

Feature: 热更从 tag=master 释放产物,释放前后 master 被覆盖就会发出 Step 1 没确认过的内容
  F1 Given 未冻结            When release --apply --image-tag master  Then exit 4,零提交
  F2 Given 未冻结            When release dry-run                     Then 只告警
  F3 Given image-tag 非 master                                         Then 不查 kadmin
  F4 Given 已冻结且构建 = plan.head  When release --apply              Then 正常提交
  F5 Given 已冻结            When verify-all PASS                      Then 恢复自动触发、清记录
  F6 Given 已冻结            When verify-all CHECK_REQUIRED            Then 保持关闭、提醒 thaw
  F7 Given deploy:gold 也持有  When 热更收尾                           Then 开关保持关闭,deploy 仍持有
  F8 Given 定向热更(release 非 all) When observe-gate PASS            Then 恢复;标准流程 observe PASS 不恢复
  F9 When observe-gate ABORT                                           Then 保持关闭、提醒 thaw
  F10 Given plan.head ≠ 冻结确认的构建  When build freeze --apply       Then 告警要补确认;上一轮遗留(已 release)的 plan 不比
  F11 build 子命令可解析;state 显示冻结记录
  F12 Given 最新 master 构建失败     When build freeze --apply        Then 认更早的成功构建并告警,不中断;冻结后的失败构建不算漂移
  F13 Given beta 未冻结             When release --apply             Then 不强制冻结;beta 主动冻结了则照样核对
  F14 Given jolt 不通(查不了 master 导表) When build freeze --apply   Then exit 4 不动开关;--force --force-reason 可越过
"""
import argparse, contextlib, io, json, os, subprocess, sys, tempfile, time
from pathlib import Path
import hotfix_cli as h

BG = h.BG
TMP = Path(tempfile.gettempdir()) / "_x3_hotfix_freeze_test_state.json"
h.STATE_FILE = TMP
BG.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_hotfix_freeze_test_freeze.json"
_SAVED = {k: getattr(h, k) for k in ("query_apps", "_build_history", "ka_post", "loki_query",
                                      "_collect_errors", "_diagnose")}
_SAVED_SLEEP = time.sleep
time.sleep = lambda s: None
BG.WAIT_POLL = BG.REPLAY_WAIT = 0
BG.remote_heads = lambda: {"master": "m0", "master_bugfix": "b0"}
_SAVED_TOK = os.environ.get("X3_KADMIN_WEB_TOKEN")
os.environ["X3_KADMIN_WEB_TOKEN"] = "not-a-jwt"  # 非 JWT:跳过到期预检

now = int(time.time())
HEAD = "c00000000500"
allok = True

KA = {}


def kb(hid, status="success", branch="master"):
    return {"workflowExecuteHistoryId": hid, "status": status, "sign": branch, "commitId": "c%011d" % hid,
            "tasks": [{"createdAt": 1, "updatedAt": 2}]}


def ka_reset(active=1, hist=None):
    KA.clear()
    KA.update(active=active, hist=hist or [kb(500)], puts=[], calls=0)


def fake_ka(path, body):
    KA["calls"] += 1
    if path.endswith("/query"):
        return {"success": True, "info": {"list": [{"id": 1345, "name": BG.BUILD_WORKFLOW["master"],
                                                     "activeStatus": KA["active"]}]}}
    if path.endswith("/execute"):
        return {"success": True, "info": {"nameStatus": [{"status": True, "workflowExecuteHistoryId": 900}]}}
    return {"success": True, "info": {"list": KA["hist"]}}


def fake_web_put(path, form):
    KA["puts"].append(form["activeStatus"])
    KA["active"] = form["activeStatus"]
    return {"success": True}


def no_kadmin(*a, **k):
    raise AssertionError("未 mock 的 kadmin 请求")


_REAL_WEB_PUT = BG._web_put
BG._ka, BG._web_put = fake_ka, fake_web_put
JOLT = {"fail": None}


def fake_jolt(path, params):
    if JOLT["fail"]:
        raise RuntimeError(JOLT["fail"])
    return {"builds": []} if path == "/api/param_history" else {"instances": []}


BG._jolt = fake_jolt


def setstate(d, freeze=None):
    TMP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    BG.FREEZE_FILE.unlink(missing_ok=True)
    if freeze:
        BG._rec_put(freeze)


def frozen(holders=("hotfix:gold",), hid=500):
    return {"wf_id": 1345, "wf_name": "wf", "tag": "master", "by_us": True, "ts": 1,
            "holders": list(holders), "heads": {"master": "m0", "master_bugfix": "b0"},
            "build": {"hid": hid, "commit": "c%011d" % hid, "updated": 2}}


def check(title, ok, detail=""):
    global allok
    allok &= bool(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + title + ("" if ok else "  " + detail[-600:]))


def run(fn, ns):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf):
        try:
            fn(ns)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


try:
    print("=== F1-F4) release 提交前的构建门禁 ===")
    h.query_apps = lambda env: [{"server_id": "2690", "host": "h1", "type": "PlayService", "status": "Run",
                                 "name": "n"}]
    h._build_history = lambda limit=100: [{"hid": 500, "status": "success", "target": "master", "commit": HEAD,
                                            "created": now - 1000, "finished": now - 500}]
    submitted = []

    def _ka_post(env, path, body, retry_delays=()):
        if path.endswith("/execute"):
            submitted.append(body)
            return {"info": {"nameStatus": [{"status": True, "workflowExecuteHistoryId": 394067}]}}
        return {"info": {"list": [{"status": "success", "tasks": [{"executeResult": "ok"}]}]}}

    h.ka_post = _ka_post
    plan_only = {"gold": {"plan": {"ts": now - 3600, "head": HEAD, "tables": ["A.bytes"],
                                   "service_type": "PlayService"}}}

    def rns(**kw):
        a = dict(env="gold", type="PlayService", servers="all", image_tag="master", apply=True,
                 no_wait=False, timeout=60, force=False, force_reason=None)
        a.update(kw)
        return argparse.Namespace(**a)

    setstate(plan_only)
    ka_reset(active=1)
    code, out = run(h.cmd_release, rns())
    check("F1 未冻结 → release --apply exit 4,零提交", code == h.GATE_EXIT and not submitted, out)
    code, out = run(h.cmd_release, rns(apply=False))
    check("F2 未冻结 → dry-run 只告警", code is None and "构建门禁未满足" in out and not submitted, out)

    BG._ka = no_kadmin
    code, out = run(h.cmd_release, rns(image_tag="dev", apply=False))
    check("F3 image-tag=dev → 不查 kadmin", code is None and "构建门禁" not in out, out)
    BG._ka = fake_ka

    setstate(plan_only, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_release, rns())
    check("F4 已冻结且构建 = plan.head → 正常提交", code is None and len(submitted) == 1 and "✔ 构建门禁" in out, out)

    print("\n=== F5-F7) verify-all 收尾恢复自动触发 ===")
    va = {"gold": {"plan": {"ts": now - 3600, "tables": [], "service_type": "PlayService"},
                   "allserver": {"ts": now - 1200, "md5": "m" * 32, "gm_id": 1}}}
    h.query_apps = lambda env: [{"server_id": "1000", "host": "h1", "type": "PlayService", "status": "Run",
                                 "name": "default_PlayService_1000"}]
    fin = [(now - 900, {"serverid": "1000"}, "** Reload Finished, usedTime: 1000ms")]
    h.loki_query = lambda env, q, s, e, limit=500: list(fin) if "Reload Finished" in q else []
    vns = argparse.Namespace(env="gold", since=None, expect_tables=0, no_wait=True)

    setstate(va, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_verify_all, vns)
    check("F5 verify-all PASS → 恢复自动触发、清冻结记录",
          code is None and "result: PASS" in out and KA["puts"] == [1] and not BG._rec(), out)

    fin.clear()
    setstate(va, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_verify_all, vns)
    check("F6 verify-all CHECK_REQUIRED → 保持关闭并提醒 thaw",
          code == 2 and KA["puts"] == [] and BG.frozen_for("gold") and "build thaw --env gold" in out, out)

    fin.append((now - 900, {"serverid": "1000"}, "** Reload Finished, usedTime: 1000ms"))
    setstate(va, frozen(holders=("deploy:gold", "hotfix:gold")))
    ka_reset(active=0)
    code, out = run(h.cmd_verify_all, vns)
    check("F7 deploy:gold 仍持有 → 热更收尾不开开关,deploy 继续持有",
          code is None and KA["puts"] == [] and BG._rec().get("holders") == ["deploy:gold"], out)

    print("\n=== F8-F9) observe-gate:定向热更 PASS 即收尾;ABORT 提醒 ===")
    h._collect_errors = lambda *a, **k: ({}, 0, False)
    ons = argparse.Namespace(env="gold", server="2690", reload_epoch=now - 700, checkpoints="1,5,10",
                             baseline_mult=3)
    targeted = {"gold": {"release": {"ts": now - 900, "status": "success", "servers": "2690"}}}
    setstate(targeted, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_observe_gate, ons)
    check("F8 定向热更 observe PASS → 恢复自动触发",
          code is None and "result: PASS" in out and KA["puts"] == [1] and not BG._rec(), out)

    standard = {"gold": {"release": {"ts": now - 900, "status": "success", "servers": "all"}}}
    setstate(standard, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_observe_gate, ons)
    check("F8 标准流程 observe PASS → 不恢复(还要全服)", code is None and KA["puts"] == [] and BG.frozen_for("gold"), out)

    h._diagnose = lambda *a, **k: ([(3, "NullReferenceException", "new")], [], [])
    setstate(standard, frozen())
    ka_reset(active=0)
    code, out = run(h.cmd_observe_gate, ons)
    check("F9 observe ABORT → 保持关闭并提醒 thaw",
          code == 2 and KA["puts"] == [] and "build thaw --env gold" in out, out)
    h._diagnose = _SAVED["_diagnose"]

    print("\n=== F10-F11) freeze 与 plan 对账;CLI 接入 ===")
    bns = argparse.Namespace(env="gold", action="freeze", tag="master", wait_timeout=60, apply=True,
                             force=False, force_reason=None)
    setstate({"gold": {"plan": {"ts": now - 60, "head": "c00000000499", "tables": []}}})
    ka_reset(active=1, hist=[kb(500)])
    code, out = run(h.cmd_build, bns)
    check("F10 冻结确认的构建 ≠ plan.head → 告警补确认",
          code is None and KA["puts"] == [0] and "≠ plan 登记的 head" in out, out)
    setstate({"gold": {"plan": {"ts": now - 60, "head": HEAD, "tables": []}}})
    ka_reset(active=1, hist=[kb(500)])
    code, out = run(h.cmd_build, bns)
    check("F10 一致 → 不告警", code is None and "≠ plan 登记的 head" not in out, out)
    setstate({"gold": {"plan": {"ts": now - 600000, "head": "c00000000499", "tables": []},
                       "release": {"ts": now - 599000, "status": "success", "servers": "all"}}})
    ka_reset(active=1, hist=[kb(500)])
    code, out = run(h.cmd_build, bns)
    check("F10 上一轮遗留的 plan(已 release)→ 不比,不误报", code is None and "≠ plan 登记的 head" not in out, out)

    print("\n=== F13) 只对 gold 强制冻结 ===")
    beta_plan = {"beta": {"plan": {"ts": now - 3600, "head": HEAD, "tables": ["A.bytes"],
                                   "service_type": "PlayService"}}}
    submitted.clear()
    setstate(beta_plan)
    BG._ka = no_kadmin
    code, out = run(h.cmd_release, rns(env="beta"))
    check("F13 beta 未冻结 → 不查构建门禁,正常提交", code is None and len(submitted) == 1 and "构建门禁" not in out, out)
    BG._ka = fake_ka
    submitted.clear()
    setstate(beta_plan, frozen(holders=("hotfix:beta",)))
    ka_reset(active=1)
    code, out = run(h.cmd_release, rns(env="beta"))
    check("F13 beta 主动冻结后有人重新打开自动触发 → 照样拦",
          code == h.GATE_EXIT and not submitted and "重新打开" in out, out)

    print("\n=== F12) 最后一个 master 构建失败:热更认 tag 实际指向的最后一个成功构建,不中断 ===")
    setstate({})
    ka_reset(active=1, hist=[kb(501, "failure"), kb(500)])
    code, out = run(h.cmd_build, bns)
    check("F12 最新构建失败 → 确认更早的成功构建 500 并告警,开关保持关闭",
          code is None and BG.frozen_for("gold").get("build", {}).get("hid") == 500 and KA["puts"] == [0]
          and "501" in out and "不在" in out, out)
    KA["hist"] = [kb(502, "failure"), kb(501, "failure"), kb(500)]
    check("F12 冻结后又一个构建失败 → tag 没变,门禁仍通过", BG.problems("gold", "master") == [])
    KA["hist"] = [kb(503, "executing"), kb(501, "failure"), kb(500)]
    check("F12 冻结后有构建在跑 → 拦", any("在跑" in x for x in BG.problems("gold", "master")))
    ka_reset(active=1, hist=[kb(501, "failure")])
    setstate({})
    code, out = run(h.cmd_build, bns)
    check("F12 近期没有任何成功构建 → 中断并恢复开关", code not in (None, 0) and KA["active"] == 1 and not BG._rec(), out)

    setstate({"gold": {}}, frozen())
    code, out = run(h.cmd_state, argparse.Namespace(env="gold"))
    check("F11 state 显示冻结记录", "构建冻结" in out and "hotfix:gold" in out, out)
    seen_cmd, real_run, real_tls = [], BG.subprocess.run, h.CURL_TLS_OPTS
    h.CURL_TLS_OPTS = ["--ssl-revoke-best-effort"]
    BG.subprocess.run = lambda cmd, **kw: seen_cmd.append(cmd) or subprocess.CompletedProcess(cmd, 0, b'{"success": true}', b"")
    _REAL_WEB_PUT("/workflow/active", {"id": 1345, "activeStatus": 0})
    BG.subprocess.run, h.CURL_TLS_OPTS = real_run, real_tls
    check("F11 开关请求带宿主的 TLS 参数(Windows 吊销检查离线时不失败)",
          seen_cmd and "--ssl-revoke-best-effort" in seen_cmd[0], str(seen_cmd))
    r = subprocess.run([sys.executable, str(Path(h.__file__)), "build", "status", "--help"], capture_output=True)
    check("F11 build 子命令可解析", r.returncode == 0, r.stderr.decode(errors="replace"))

    print("\n=== F14) 冻结前的导表检查经宿主 gate_die / _force_ok ===")
    setstate({})
    ka_reset(active=1, hist=[kb(500)])
    JOLT["fail"] = "curl failed(7)"
    code, out = run(h.cmd_build, bns)
    check("F14 jolt 不通 → exit 4,开关没动", code == h.GATE_EXIT and KA["puts"] == [] and "导表" in out, out)
    code, out = run(h.cmd_build, argparse.Namespace(**dict(vars(bns), force=True, force_reason="人工看过 Jenkins")))
    check("F14 --force --force-reason 越过 → 照常冻结", code is None and KA["puts"] == [0] and BG.frozen_for("gold"), out)
    JOLT["fail"] = None
    r = subprocess.run([sys.executable, str(Path(h.__file__)), "build", "freeze", "--env", "gold", "--force",
                        "--force-reason", "x", "--help"], capture_output=True)
    check("F14 build freeze --force --force-reason 可解析", r.returncode == 0, r.stderr.decode(errors="replace"))
finally:
    time.sleep = _SAVED_SLEEP
    for k, v in _SAVED.items():
        setattr(h, k, v)
    if _SAVED_TOK is None:
        os.environ.pop("X3_KADMIN_WEB_TOKEN", None)
    else:
        os.environ["X3_KADMIN_WEB_TOKEN"] = _SAVED_TOK
    TMP.unlink(missing_ok=True)
    BG.FREEZE_FILE.unlink(missing_ok=True)
    BG.FREEZE_FILE.with_name(BG.FREEZE_FILE.name + ".lock").unlink(missing_ok=True)

print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
