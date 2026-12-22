# coding=utf-8
"""结果判读单元测试(2026-09-24 gold 全服复盘 P2~P6):全部离线 stub,不发 GM、不连 Loki/oops。

  R1 loki_query 空响应/非 JSON 重试,最终失败给可读 RuntimeError(P4)
  R2 main 捕获 RuntimeError → [FATAL] exit 5,不抛栈(P4)
  R3 reload:detail 无 executeTime 但 Loki 已见 Reload Start → 判已派发,不 exit 3(P3)
  R4 reload:detail 与 Loki 都无派发证据 → exit 3(P3);status=7 不算派发证据(R4b),5 算(R4c)
  R4d/R4e gold 标准流程试水服活跃度不达标 → 门禁 exit 4;定向热更(release 非 all)不拦;
      R4f 活跃度查询失败也走门禁 exit 4(可 --force),不 FATAL
  R5 verify-all:聚合查询少返回 → 单服复核 PASS;审核服/试水服按预期排除;不改写 state.verify(P5)
  R6 verify-all:单服复核仍缺表 → CHECK_REQUIRED(P5)
  R7 verify-all:全服未满 10 分钟 → 等 Reload Finished 数收敛再判(P5)
  R8 oops-recap:空 RECAP / 主机数不符 / 解压 TASK changed 不符 → 不许判 OK;全绿落 recap_ok_ts(P2)
  R9 全服门禁:release 没有 recap_ok_ts → 拦;plan 已 ack X3_OOPS_COOKIE → 豁免(P2)
  R10 过期 JWT 视为缺席(P6)
  R11 oops 证书吊销检查离线(CRYPT_E_REVOCATION_OFFLINE):curl 带 --ssl-revoke-best-effort;
      check-env 对 oops 做实际连通探测,cookie 在但连不上 → DEGRADED 而非 PASS
  R12 query_apps 遇 curl rc 6/7/28(kadmin DNS/超时抖动)自动重试,耗尽时注明可安全重试;提交类 ka_post 不重试
  R13 observe-gate 采集触顶对半拆窗口,拆到 30s 仍触顶标截断(隐患#40)
  R14 last-md5 以 Loki 生效证据为准,不信 igame status;R14b 畸形 gmCommand 跳过;
      R14c Reload Start 只认提交后 15 分钟内
  R11 另含:凭据走 curl -K - stdin,不出现在进程命令行
  2026-10-16 gold 复盘:
  R3b 单服 reload 自动登记 _reload_notes
  R15 verify-all 缺表服附「本轮 tables + 本轮之前最近一次 reload」;结果落 state.verify_all
  R16 verify-all --accept 证据化豁免:须带理由、只能豁免问题名单里的服、同轮沿用、新一轮作废
  R16b 辅助上下文 Loki 查询失败不吞掉 CHECK_REQUIRED;R16c 没做逐服复核时拒绝 --accept
  R17 observe-gate ABORT 把命中条目与分类(挂账类 / 业务类)落 state.observe,挂账类仍然 ABORT
  R17b 新 plan 清空本轮前把旧轮摘要存进 _round_history;R17c _reload_notes 按 env 截断
  R18 canary --exclude
  R19 canary 默认读 c-prev 落 state 的偏离名单(>10 台不被截断);名单过期 / 是别的服务类型时提示重跑 c-prev
  R19b 文档不再教人手工传 canary --exclude;#53 处置与新语义一致
  R20 state 各步耗时 + [7] verify-all 行(收尾复盘的输入);只有 plan 时不报错
  R21 「Thread[N:] maybe too busy」是 HOTFIX_NOISE(用户 2026-10-28 裁定):observe-gate 不因它新增 / 激增 ABORT;
      同量的业务 warn 照样 ABORT
  R25 新号建号覆盖(2026-11-17):canary/试水门禁要求新号、observe-gate 初始化异常硬检与新号覆盖、全服门禁、
      newplayer-check、verify-all 初始化异常
  R26 一新一老两个试水服:verify 逐服 + 合并记录、observe 合并查询、全服门禁对账
  R27 c-prev 偏离的导量服可当新服:表级对账只提示,dll/重载照样严格
"""
import argparse, base64, contextlib, io, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
import hotfix_cli as h

TMP = Path(tempfile.gettempdir()) / "_x3_readout_test_state.json"
h.STATE_FILE = TMP
h.BG.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_readout_test_freeze.json"  # 不读本机真实冻结记录
_SAVED = {
    "loki_query": h.loki_query, "curl_json": h.curl_json, "igame_headers": h.igame_headers,
    "query_apps": h.query_apps, "query_login_activity": h.query_login_activity, "_oops_call": h._oops_call, "_find_wss_curl": h._find_wss_curl,
    "query_register_activity": h.query_register_activity, "query_register_between": h.query_register_between,
    "_collect_init_errors": h._collect_init_errors,
}


# 默认桩:3140 是新服(正在进新号),其余为老服;没有玩家初始化异常。R22 专门测一新一老与新号覆盖
h.query_register_activity = lambda env, window="1h", at=None: {"3140": 50}
h.query_register_between = lambda env, start, end: {"2300": 50, "2480": 50, "2690": 50, "3140": 50}
h._collect_init_errors = lambda env, server, start, end: ({}, False)
_SAVED_RUN, _SAVED_SLEEP = subprocess.run, time.sleep
_SAVED_ENV = {k: os.environ.get(k) for k in ("X3_OOPS_COOKIE", "X3_KADMIN_WEB_TOKEN")}
os.environ["X3_OOPS_COOKIE"] = "test-cookie"
os.environ["X3_KADMIN_WEB_TOKEN"] = "test-token"
h._find_wss_curl = lambda: "stub-wss-curl"
time.sleep = lambda s: None

now = int(time.time())
MD5 = "658856fdf5eade0385e51d23e6541a17"
allok = True


def setstate(d):
    TMP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def getstate():
    return json.loads(TMP.read_text(encoding="utf-8"))


def check(title, ok, detail=""):
    global allok
    allok &= bool(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + title + ("" if ok else "  " + detail))


def run(fn, ns):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf):
        try:
            fn(ns)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


class _R:
    def __init__(self, rc, out):
        self.returncode, self.stdout, self.stderr = rc, out, b""


def _loki_ok(rows):
    return json.dumps({"status": "success", "data": {"result": [
        {"stream": {"serverid": sid}, "values": [[str(ts * 10**9), line]]} for ts, sid, line in rows
    ]}}).encode()


try:
    print("=== R1) loki_query 重试 ===")
    seq = [_R(28, b""), _R(0, b"<html>502 Bad Gateway</html>"), _R(0, _loki_ok([(now, "2300", "x")]))]
    subprocess.run = lambda *a, **k: seq.pop(0)
    rows = h.loki_query("gold", "{}", now - 10, now)
    check("两次失败后第三次成功", len(rows) == 1 and not seq, f"rows={rows}")
    seq = [_R(0, b"[]"), _R(0, b"null"), _R(0, _loki_ok([(now, "2300", "x")]))]
    subprocess.run = lambda *a, **k: seq.pop(0)
    try:
        rows = h.loki_query("gold", "{}", now - 10, now)
        check("非 dict JSON([] / null)也按瞬时故障重试", len(rows) == 1)
    except Exception as e:
        check("非 dict JSON([] / null)也按瞬时故障重试", False, repr(e))
    subprocess.run = lambda *a, **k: _R(28, b"")
    try:
        h.loki_query("gold", "{}", now - 10, now)
        check("全部失败应抛 RuntimeError", False)
    except RuntimeError as e:
        check("全部失败抛可读 RuntimeError(含 exit=28)", "exit=28" in str(e), str(e))
    subprocess.run = _SAVED_RUN

    print("\n=== R2) main 统一 FATAL ===")
    setstate({})

    def _raise(*a, **k):
        raise RuntimeError("loki query failed after retries: exit=28")

    h.loki_query = _raise
    h.query_apps = lambda env: []
    saved_argv = sys.argv
    sys.argv = ["hotfix_cli.py", "verify-all", "--env", "gold", "--no-wait"]
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf):
        try:
            h.main()
        except SystemExit as e:
            code = e.code
    sys.argv = saved_argv
    check("RuntimeError → exit 5 + [FATAL]", code == 5 and "[FATAL]" in buf.getvalue(),
          f"code={code} out={buf.getvalue()[:200]}")

    print("\n=== R2b) 参数风格对齐:verify-all 收 --md5、oops-recent 收 --env,忽略并 note(2026-11-03 误用) ===")

    def _main(argv):
        saved, sys.argv = sys.argv, ["hotfix_cli.py"] + argv
        b, c = io.StringIO(), None
        with contextlib.redirect_stdout(b), contextlib.redirect_stderr(io.StringIO()):
            try:
                h.main()
            except SystemExit as e:
                c = e.code
        sys.argv = saved
        return c, b.getvalue()

    setstate({"gold": {"allserver": {"ts": now - 60, "md5": "bb" * 16}}})
    code, out = _main(["verify-all", "--env", "gold", "--no-wait", "--md5", "aa" * 16])
    check("R2b verify-all --md5 不再 argparse 拒绝,note 说明已忽略且与全服 md5 不一致",
          code == 5 and "[note]" in out and "--md5" in out and "不一致" in out, f"code={code} {out[:300]}")
    _saved_oops = h._oops_call
    h._oops_call = lambda route, body: {"docs": [], "total": 0}
    code, out = _main(["oops-recent", "--env", "gold"])
    h._oops_call = _saved_oops
    check("R2b oops-recent --env 不再 argparse 拒绝,note 说明不分环境", code is None and "[note]" in out
          and "--env" in out, f"code={code} {out[:300]}")

    print("\n=== R3/R4) reload 派发判定 ===")
    base_state = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 3, "host_m": 3, "server_ids": ["2690"]},
    }}
    h.igame_headers = lambda env: {}
    h.query_login_activity = lambda env, window="1h": {"2690": 120, "1910": 8, "3140": 90}

    def _igame(url, **k):
        if "gm-operate/add" in url:
            return {"success": True, "data": {"id": 5567}}
        return {"data": {"contents": [{"status": None, "executeTime": None, "returnInfo": None}]}}

    h.curl_json = _igame
    calls = {"n": 0}

    def _loki_started(env, q, start, end, limit=500):
        calls["n"] += 1
        if "Reload Start" in q and calls["n"] >= 2:
            return [(now, {"serverid": "2690"}, f"** Reload Start scriptMd5={MD5} reloadTest=False")]
        return []

    h.loki_query = _loki_started
    setstate(base_state)
    ns = argparse.Namespace(env="gold", md5=MD5, wait=30, remark="t", force=False, force_reason=None,
                            all_server=False, servers="2690,3140")
    code, out = run(h.cmd_reload, ns)
    check("R3 detail 空但 Loki 已见 Reload Start → 不 exit 3", code is None and "已派发" in out,
          f"code={code} out={out[-300:]}")
    _notes = getstate().get("_reload_notes") or []
    check("R3b 试水 reload 逐服自动登记 _reload_notes(c-prev 据此解释试水服的 md5)",
          [n["server"] for n in _notes[-2:]] == ["2690", "3140"] and _notes[-1]["md5"] == MD5, str(_notes))
    h.loki_query = lambda *a, **k: []
    setstate(base_state)
    code, out = run(h.cmd_reload, ns)
    check("R4 detail 与 Loki 都无证据 → exit 3", code == 3, f"code={code}")

    def _igame_status(status, exec_time=None):
        def _f(url, **k):
            if "gm-operate/add" in url:
                return {"success": True, "data": {"id": 5568}}
            return {"data": {"contents": [{"status": status, "executeTime": exec_time}]}}
        return _f

    h.curl_json = _igame_status(7)
    setstate(base_state)
    code, out = run(h.cmd_reload, ns)
    check("R4b status=7 无 executeTime、Loki 零 Reload Start → exit 3(挂审批不能被当成已派发)",
          code == 3, f"code={code} out={out[-300:]}")
    h.curl_json = _igame_status(5)
    setstate(base_state)
    code, out = run(h.cmd_reload, ns)
    check("R4c status=5(执行中)→ 判已派发", code is None, f"code={code} out={out[-300:]}")
    h.curl_json = _igame

    print("\n=== R4d/R4e) 试水服活跃度门禁 ===")
    ns_cold = argparse.Namespace(env="gold", md5=MD5, wait=30, remark="t", force=False, force_reason=None,
                                 all_server=False, servers="1910")
    setstate(base_state)
    code, out = run(h.cmd_reload, ns_cold)
    check("R4d 标准流程试水服登录 8 < 50 → 门禁 exit 4,不提交 GM", code == 4 and "gm_id" not in out,
          f"code={code} out={out[-300:]}")
    targeted = json.loads(json.dumps(base_state))
    targeted["gold"]["release"].update(servers="1910", host_n=1, server_ids=["1910"])
    setstate(targeted)
    h.loki_query = _loki_started
    calls["n"] = 0
    code, out = run(h.cmd_reload, ns_cold)
    check("R4e 定向热更(release 非 all)不按试水服及格线拦", code is None, f"code={code} out={out[-300:]}")
    h.loki_query = lambda *a, **k: []
    _act = h.query_login_activity
    h.query_login_activity = _raise
    setstate(base_state)
    try:
        code, out = run(h.cmd_reload, ns_cold)
    except RuntimeError as e:
        code, out = "RuntimeError", repr(e)
    check("R4f 活跃度查询 Loki 失败 → 门禁 exit 4(可 --force),不是 FATAL 卡死", code == 4 and "gm_id" not in out,
          f"code={code} out={out[-300:]}")
    h.query_login_activity = _act

    print("\n=== R5/R6) verify-all 逐服复核 + 预期排除 ===")
    apps = [{"server_id": s, "host": "h%d" % (i % 2), "type": "PlayService", "status": "Run",
             "name": "default_PlayService_" + s} for i, s in enumerate(
        ["1000", "1001", "1002", "1003", "1004", "2690", "9998"])]
    h.query_apps = lambda env: apps
    SENTINEL = {"ts": 1, "server": "2690", "reload_epoch": now - 2400, "result": "PASS",
                "effect": "OK", "md5": MD5}
    va_state = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes", "B.bytes"], "service_type": "PlayService"},
        "canary_reload": {"epoch": now - 2400, "server": "2690", "md5": MD5},
        "verify": SENTINEL,
        "effect_seen": {"2690": ["A.bytes", "B.bytes"]},
        "allserver": {"ts": now - 1200, "md5": MD5, "gm_id": 5567},
    }}

    def _full(sid, tables="A.bytes,B.bytes"):
        return [
            (now - 900, {"serverid": sid}, f"** Reload Start scriptMd5={MD5} reloadTest=False"),
            (now - 899, {"serverid": sid}, "** ReloadTable finished, 2 tables reloaded"),
            (now - 899, {"serverid": sid}, "ReloadAllLoadedCfgByFilenames: " + tables),
            (now - 898, {"serverid": sid}, "** Reload Finished, usedTime: 1050ms"),
        ]

    recheck_tables = {"1003": "A.bytes,B.bytes", "1004": "A.bytes,B.bytes"}
    rechecked = []

    def _loki_va(env, q, start, end, limit=500):
        if 'serverid="' in q:
            sid = q.split('serverid="', 1)[1].split('"', 1)[0]
            rechecked.append(sid)
            return _full(sid, recheck_tables.get(sid, "A.bytes,B.bytes"))
        if "Reload Finished" in q:
            return [(now - 898, {"serverid": s}, "** Reload Finished, usedTime: 1050ms")
                    for s in ("1000", "1001", "1002", "1004", "2690")]
        if "tables reloaded" in q:
            return [(now - 899, {"serverid": s}, "** ReloadTable finished, %d tables reloaded" % n)
                    for s, n in (("1000", 2), ("1001", 2), ("1002", 2), ("1004", 2), ("2690", 0))]
        if "ReloadAllLoadedCfgByFilenames" in q:
            return [(now - 899, {"serverid": s}, "ReloadAllLoadedCfgByFilenames: A.bytes,B.bytes")
                    for s in ("1000", "1001", "1002")]
        return []

    h.loki_query = _loki_va
    setstate(va_state)
    ns = argparse.Namespace(env="gold", since=None, expect_tables=2, no_wait=True)
    code, out = run(h.cmd_verify_all, ns)
    check("R5 聚合少返回 → 单服复核后 PASS", code is None and "result: PASS" in out, out[-600:])
    check("R5 只复核 1003/1004(不复核审核服 9998)", sorted(set(rechecked)) == ["1003", "1004"],
          f"rechecked={rechecked}")
    check("R5 试水服 2690(本轮 0 表)不计入 tables<预期", "tables reloaded < 预期" not in out, out[-600:])
    check("R5 输出预期缺席 9998", "9998" in out and "预期缺席" in out, out[-400:])
    check("R5 不改写 state.verify", getstate()["gold"]["verify"] == SENTINEL, str(getstate()["gold"]["verify"]))

    recheck_tables["1004"] = "A.bytes"
    rechecked.clear()
    setstate(va_state)
    code, out = run(h.cmd_verify_all, ns)
    check("R6 单服复核仍缺表 → CHECK_REQUIRED exit 2", code == 2 and "CHECK_REQUIRED" in out, out[-500:])
    recheck_tables["1004"] = "A.bytes,B.bytes"

    print("\n=== R7) verify-all 收敛等待 ===")
    fin_calls = {"n": 0}
    everyone = ["1000", "1001", "1002", "1003", "1004", "2690"]

    def _loki_grow(env, q, start, end, limit=500):
        if "Reload Finished" in q and 'serverid="' not in q:
            fin_calls["n"] += 1
            k = min(len(everyone), 2 * fin_calls["n"])
            return [(now - 50, {"serverid": s}, "** Reload Finished, usedTime: 1000ms") for s in everyone[:k]]
        return _loki_va(env, q, start, end, limit)

    h.loki_query = _loki_grow
    st = json.loads(json.dumps(va_state))
    st["gold"]["allserver"]["ts"] = now - 100
    setstate(st)
    code, out = run(h.cmd_verify_all, argparse.Namespace(env="gold", since=None, expect_tables=2, no_wait=False))
    check("R7 未满 10 分钟时轮询到 Finished 数连续两次不变", fin_calls["n"] >= 4 and "收敛" in out,
          f"fin_calls={fin_calls['n']} out={out[:400]}")

    print("\n=== R8) oops-recap ===")
    RECAP_HEAD = ["TASK [从镜像解压文件到 reload 目录] ****"]

    def _out(lines, pb_ts=None):
        # 除 wk.output 外还要按 playbook_id 找回所属 workflow 的创建时刻(与本次 release 绑定)
        pb_ts = now - 200 if pb_ts is None else pb_ts

        def call(route, body):
            if route.endswith("wk.output"):
                return {"total": len(lines), "lines": "\n".join(lines)}
            if route.endswith("workflows.list"):
                return {"docs": [{"_id": "wf-old"}, {"_id": "wf-pb"}], "total": 2}
            if body.get("_id") == "wf-pb":
                return {"context": {"playbook_id": "pb"}, "logs": [{"date": {"$date": pb_ts * 1000}}]}
            return {"context": {"playbook_id": "other"}, "logs": []}
        return call

    rel_state = {"gold": {"release": {"ts": now - 300, "status": "success", "servers": "all",
                                      "host_n": 3, "host_m": 3, "history_id": 394067}}}
    rns = argparse.Namespace(playbook_id="pb", raw=False, wait=0, expect_hosts=None, env="gold")
    setstate(rel_state)
    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]"])
    code, out = run(h.cmd_oops_recap, rns)
    check("空 RECAP → exit 3 且不打印 [OK]", code == 3 and "[OK]" not in out, f"code={code} {out[-200:]}")

    recap = ["PLAY RECAP ****",
             "h1 : ok=5 changed=2 unreachable=0 failed=0",
             "h2 : ok=5 changed=2 unreachable=0 failed=0"]
    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]", "changed: [h2]"] + recap)
    code, out = run(h.cmd_oops_recap, rns)
    check("RECAP 2 台 ≠ 预期 3 台 → exit 2", code == 2, f"code={code} {out[-200:]}")

    recap3 = recap + ["h3 : ok=5 changed=1 unreachable=0 failed=0"]
    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]", "changed: [h2]", "ok: [h3]"] + recap3)
    code, out = run(h.cmd_oops_recap, rns)
    check("解压 TASK changed=2 ≠ 3 → exit 2", code == 2, f"code={code} {out[-200:]}")

    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]", "changed: [h2]", "changed: [h3]"] + recap3)
    code, out = run(h.cmd_oops_recap, rns)
    rel = getstate()["gold"]["release"]
    check("全绿 → OK 并落 recap_ok_ts", code is None and rel.get("recap_ok_ts"), f"code={code} rel={rel}")
    check("recap 记录绑定 playbook_id", rel.get("recap_playbook_id") == "pb", str(rel))

    setstate(rel_state)
    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]", "changed: [h2]", "changed: [h3]"] + recap3, pb_ts=now - 3600)
    code, out = run(h.cmd_oops_recap, rns)
    rel = getstate()["gold"]["release"]
    check("上一轮旧 playbook(早于本次 release)→ exit 2 且不落 recap_ok_ts",
          code == 2 and not rel.get("recap_ok_ts"), f"code={code} rel={rel} {out[-200:]}")

    part = {"gold": {"release": {"ts": now - 300, "status": "success", "servers": "2690,2700",
                                 "host_n": 2, "host_m": 3, "history_id": 394068}}}
    setstate(part)
    h._oops_call = _out(RECAP_HEAD + ["changed: [h1]", "changed: [h2]"] + recap)
    code, out = run(h.cmd_oops_recap, rns)
    check("定向释放 host_n=2:解压 changed=2 → OK(预期取 host_n 不取 host_m)", code is None, f"code={code} {out[-300:]}")

    print("\n=== R9) 全服门禁要求 recap_ok_ts ===")
    epoch = now - 1200
    full = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 3, "host_m": 3, "server_ids": []},
        "canary_reload": {"epoch": epoch, "server": "2300", "md5": "m"},
        "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
                   "tables": 1, "effect": "OK", "missing_tables": []},
        "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch, "result": "PASS",
                    "max_checkpoint": 10},
    }}
    setstate(full)
    rs = h._all_server_reasons("gold", "m")
    check("无 recap_ok_ts → 拦", any("oops-recap" in r for r in rs), str(rs))
    full["gold"]["plan"]["degraded_ack"] = ["X3_OOPS_COOKIE"]
    setstate(full)
    rs = h._all_server_reasons("gold", "m")
    check("plan 已 ack X3_OOPS_COOKIE → 豁免", not rs, str(rs))

    print("\n=== R10) 过期 JWT 视为缺席 ===")

    def _jwt(exp):
        p = base64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=")
        return "eyJhbGciOiJIUzI1NiJ9." + p + ".sig"

    check("_jwt_exp 解析", h._jwt_exp(_jwt(1790000000)) == 1790000000)
    check("非 JWT 返回 None", h._jwt_exp("test-token") is None)
    os.environ["X3_KADMIN_WEB_TOKEN"] = _jwt(now - 60)
    check("过期 kadmin token → 缺席", "X3_KADMIN_WEB_TOKEN" in h._live_degraded_absent())
    os.environ["X3_KADMIN_WEB_TOKEN"] = _jwt(now + 86400 * 3)
    check("未过期 kadmin token → 在场", "X3_KADMIN_WEB_TOKEN" not in h._live_degraded_absent())

    print("\n=== R11) oops 吊销检查离线 ===")
    cmds = []

    def _cap(cmd, **kw):
        cmds.append(cmd)
        return _R(0, b"{}")

    subprocess.run = _cap
    _SAVED["curl_json"]("https://oops.tap4fun.com/api/gate")
    check("curl_json 在 Windows 带 --ssl-revoke-best-effort(非 -k / --ssl-no-revoke)",
          ("--ssl-revoke-best-effort" in cmds[-1]) == (sys.platform == "win32")
          and "-k" not in cmds[-1] and "--ssl-no-revoke" not in cmds[-1], str(cmds[-1]))

    inputs = []

    def _cap_in(cmd, **kw):
        cmds.append(cmd)
        inputs.append(kw.get("input") or b"")
        return _R(0, b"{}")

    subprocess.run = _cap_in
    _SAVED["curl_json"]("https://webgw-cn.tap4fun.com/ark/x", body={"accessKey": "AK-SECRET"},
                        headers={"Authorization": "Bearer TOKEN-SECRET"})
    argv = " ".join(cmds[-1])
    check("凭据走 stdin(-K -),不出现在 curl 命令行",
          "SECRET" not in argv and b"TOKEN-SECRET" in inputs[-1] and b"AK-SECRET" in inputs[-1], argv)
    cfg = h._curl_config(url="https://x/", header=['X-T: a\r\nurl = "http://evil/"'])
    check("值含换行不能注入新的 curl 配置指令(每个选项恰一行)", cfg.count(b"\n") == 2, repr(cfg))

    revoke_err = (b"curl: (35) schannel: next InitializeSecurityContext failed: "
                  b"CRYPT_E_REVOCATION_OFFLINE (0x80092013)")

    def _oops_down(cmd, **kw):
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, "curl 8.4.0", "")
        r = _R(35, b"000")
        r.stderr = revoke_err
        return r

    subprocess.run = _oops_down
    err = h._oops_probe()
    check("_oops_probe 连不上 → 返回原因(含 curl 报错)", err and "CRYPT_E_REVOCATION_OFFLINE" in err, str(err))
    subprocess.run = lambda cmd, **kw: _R(0, b"200")
    check("_oops_probe 200 → None", h._oops_probe() is None)

    _saved_probe = h._oops_probe
    _saved_igame = {k: os.environ.get(k) for k in h.IGAME_ENV_REQUIRED["gold"]}
    for k in h.IGAME_ENV_REQUIRED["gold"]:
        os.environ[k] = "igame-test-value"
    os.environ["X3_KADMIN_WEB_TOKEN"] = _jwt(now + 86400 * 3)
    subprocess.run = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "tool 1.0", "")
    try:
        h._oops_probe = lambda: "curl exit 35: CRYPT_E_REVOCATION_OFFLINE"
        code, out = run(h.cmd_check_env, argparse.Namespace(env="gold"))
        check("cookie 在但连不上 → result: DEGRADED,不报 PASS",
              "\nresult: DEGRADED" in out and "X3_OOPS_COOKIE" in out.split("result: DEGRADED")[1]
              and "result: PASS" not in out, out[-600:])
        check("提示里带连不上的原因", "CRYPT_E_REVOCATION_OFFLINE" in out)
        h._oops_probe = lambda: None
        code, out = run(h.cmd_check_env, argparse.Namespace(env="gold"))
        check("cookie 在且连得上 → result: PASS", "\nresult: PASS" in out, out[-600:])
        check("门禁口径不含连通性(recap_ok_ts 已证明可达,网络抖动不应翻转门禁)",
              "X3_OOPS_COOKIE" not in h._live_degraded_absent())
    finally:
        h._oops_probe = _saved_probe
        for k, v in _saved_igame.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    print("\n=== R12) kadmin 只读查询 DNS/超时抖动重试 ===")
    h.curl_json = _SAVED["curl_json"]
    apps_ok = json.dumps({"info": {"list": [
        {"Name": "default_PlayService_2690", "Status": "Run", "HostInst": {"Name": "h1"}}]}}).encode()
    seq = [_R(6, b""), _R(28, b""), _R(0, apps_ok)]
    subprocess.run = lambda *a, **k: seq.pop(0)
    apps = _SAVED["query_apps"]("gold")
    check("query_apps 遇 rc 6/28 重试后成功", len(apps) == 1 and not seq, f"apps={apps} left={len(seq)}")
    subprocess.run = lambda *a, **k: _R(6, b"")
    try:
        _SAVED["query_apps"]("gold")
        check("query_apps 重试耗尽应抛 RuntimeError", False)
    except RuntimeError as e:
        check("重试耗尽报错注明尚未提交、可安全重试", "curl failed(6)" in str(e) and "可安全重试" in str(e), str(e))
    posted = []

    def _post_timeout(cmd, **kw):
        posted.append(cmd)
        return _R(28, b"")

    subprocess.run = _post_timeout
    try:
        h.ka_post("gold", "/api/workflow-key/execute", {"x": 1})
    except RuntimeError:
        pass
    check("提交类 ka_post 默认不重试(超时可能已生效,重试会重复释放)", len(posted) == 1, f"calls={len(posted)}")
    subprocess.run = _SAVED_RUN

    print("\n=== R13) observe-gate 采集触顶 → 对半拆窗口;拆到 30s 仍触顶 → 标截断 ===")
    def _dense(env, q, start, end, limit=500):
        n = limit if end - start > 120 else 7
        return [(start, {"level": "warn"}, f"warn line {i}") for i in range(n)]
    h.loki_query = _dense
    rows, trunc = h._loki_rows_bisect("gold", "q", now - 600, now)
    check("R13 600s 窗口触顶 → 拆到 ≤120s 后全部取回,不标截断", not trunc and len(rows) == 7 * 8,
          f"trunc={trunc} rows={len(rows)}")
    h.loki_query = lambda env, q, start, end, limit=500: [(start, {}, "x")] * limit
    rows, trunc = h._loki_rows_bisect("gold", "q", now - 600, now)
    check("R13 最小窗口仍触顶 → truncated=True", trunc, f"trunc={trunc}")

    print("\n=== R14) last-md5:igame status 不可信,以 Loki 生效证据为准 ===")
    BAD, GOOD = "b" * 32, "a" * 32

    def _gm(md5, scope, status, gid, ts):
        c = {"cmd": "ReloadGameServer", "args": [md5], "playerIds": ""}
        c.update({"allServer": True} if scope == "all" else {"serverIds": scope})
        return {"id": gid, "gmCommand": json.dumps([json.dumps(c)]), "status": status,
                "createdAt": ts * 1000, "remark": "r"}

    page = [_gm(BAD, "all", 5, 3, now - 600), _gm(GOOD, "2300", 7, 2, now - 1200),
            _gm(GOOD, "all", 5, 1, now - 3600)]
    h.curl_json = lambda url, **k: {"success": True, "data": page}

    def _loki_lm(env, q, start, end, limit=500):
        if f"not match {BAD}" in q:
            return [(start, {"serverid": "1000"}, f"script md5 not match {BAD} {GOOD}")]
        if "Reload Start" in q and "not match" not in q:
            return [(start, {"serverid": "1000"}, "** Reload Start")]
        return []

    h.loki_query = _loki_lm
    code, out = run(h.cmd_last_md5, argparse.Namespace(env="gold"))
    last = out.strip().splitlines()[-1] if out.strip() else ""
    check("R14 跳过 not match 的全服(status=5)与未派发(status=7),取 Loki 确认生效的那条",
          code is None and last == GOOD, f"code={code} out={out[-400:]}")

    raw = {"id": 8, "gmCommand": [{"cmd": "ReloadGameServer", "args": [BAD]}], "status": 4,
           "createdAt": now * 1000}
    h.curl_json = lambda url, **k: {"success": True, "data": [raw] + page}
    code, out = run(h.cmd_last_md5, argparse.Namespace(env="gold"))
    last = out.strip().splitlines()[-1] if out.strip() else ""
    check("R14b gmCommand 已是解析好的结构 → 跳过该条,不抛 TypeError", code is None and last == GOOD,
          f"code={code} out={out[-400:]}")

    old_ts = now - 7200
    h.curl_json = lambda url, **k: {"success": True, "data": [_gm(GOOD, "all", 4, 7, old_ts)]}

    def _loki_late(env, q, start, end, limit=500):
        if "Reload Start" in q and end > old_ts + 1000:
            return [(now - 60, {"serverid": "1000"}, "** Reload Start")]
        return []

    h.loki_query = _loki_late
    code, out = run(h.cmd_last_md5, argparse.Namespace(env="gold"))
    check("R14c 15 分钟窗口外(后一次 reload)的 Reload Start 不算本条生效证据", code == 1,
          f"code={code} out={out[-400:]}")

    h.curl_json = lambda url, **k: {"success": True, "data": [_gm(GOOD, "2300", 6, 6, now - 300)]}
    h.loki_query = _loki_lm
    code, out = run(h.cmd_last_md5, argparse.Namespace(env="gold"))
    last = out.strip().splitlines()[-1] if out.strip() else ""
    check("R14d page status=6(已执行、部分子命令失败,现网 gm 5468)经 Loki 核实 → 采用",
          code is None and last == GOOD, f"code={code} out={out[-400:]}")

    print("\n=== R15/R16) verify-all 缺表服自证上下文 + 证据化豁免(2026-10-16 复盘)===")
    PREV = "c2cefdb8" + "0" * 24
    h.query_apps = lambda env: [{"server_id": s, "host": "h1", "type": "PlayService", "status": "Run",
                                 "name": "default_PlayService_" + s} for s in ("1000", "2770")]
    ast = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes", "B.bytes"], "service_type": "PlayService"},
        "canary_reload": {"epoch": now - 2400, "server": "1000", "md5": MD5},
        "allserver": {"ts": now - 1200, "md5": MD5, "gm_id": 5897},
    }}
    ns_ns = lambda s: s * 10**9

    def _loki_acc(env, q, start, end, limit=500):
        if 'serverid="2770"' in q:
            if "CopyFiles" in q:  # 逐服复核:本轮 reload 了但 0 表(上一轮已载过等价配置)
                return [(ns_ns(now - 900), {"serverid": "2770"}, f"** Reload Start scriptMd5={MD5} reloadTest=False"),
                        (ns_ns(now - 899), {"serverid": "2770"}, "** ReloadTable finished, 0 tables reloaded"),
                        (ns_ns(now - 898), {"serverid": "2770"}, "** Reload Finished, usedTime: 900ms")]
            if end <= now - 1200:  # 本轮之前的 reload
                return [(ns_ns(now - 9000), {"serverid": "2770"}, f"** Reload Start scriptMd5={PREV} reloadTest=False")]
            return []
        if "Reload Finished" in q:
            return [(ns_ns(now - 898), {"serverid": s}, "** Reload Finished, usedTime: 900ms") for s in ("1000", "2770")]
        if "tables reloaded" in q:
            return [(ns_ns(now - 899), {"serverid": s}, "** ReloadTable finished, %d tables reloaded" % n)
                    for s, n in (("1000", 2), ("2770", 0))]
        if "ReloadAllLoadedCfgByFilenames" in q:
            return [(ns_ns(now - 899), {"serverid": "1000"}, "ReloadAllLoadedCfgByFilenames: A.bytes,B.bytes")]
        return []

    h.loki_query = _loki_acc
    vns = lambda **kw: argparse.Namespace(**dict(dict(env="gold", since=None, expect_tables=0, no_wait=True,
                                                      accept=None, accept_reason=None), **kw))
    setstate(ast)
    code, out = run(h.cmd_verify_all, vns())
    check("R15 缺表服附「本轮 tables + 本轮之前最近一次 reload」", code == 2 and "本轮 tables=0" in out
          and "本轮之前最近一次 reload" in out and PREV[:12] in out and "未登记" in out, out[-900:])
    vrec = getstate()["gold"].get("verify_all") or {}
    check("R15 CHECK_REQUIRED 也落 state.verify_all(含问题服)", vrec.get("result") == "CHECK_REQUIRED"
          and "2770" in (vrec.get("flagged") or []), str(vrec))

    code, out = run(h.cmd_verify_all, vns(accept="2770"))
    check("R16 --accept 缺 --accept-reason → 拒绝", code not in (None, 0, 2), out[-300:])
    code, out = run(h.cmd_verify_all, vns(accept="1000", accept_reason="x"))
    check("R16 豁免不在问题名单里的服 → 拒绝(不许预先放行)", code not in (None, 0, 2), out[-300:])
    code, out = run(h.cmd_verify_all, vns(accept="2770", accept_reason="同主机 1000 载入 2 张;2770 上一轮已载等价配置"))
    g = getstate()["gold"]
    check("R16 豁免后 → result: PASS(accepted),豁免与理由落 state",
          code is None and "result: PASS" in out and "accepted" in out
          and (g.get("verify_all_accept") or {}).get("items", [{}])[-1].get("sids") == ["2770"]
          and (g.get("verify_all") or {}).get("result") == "PASS", out[-600:])
    code, out = run(h.cmd_verify_all, vns())
    check("R16 同一轮重跑不带 --accept → 沿用已登记豁免,仍 PASS", code is None and "result: PASS" in out, out[-400:])
    st_ = getstate()
    st_["gold"]["allserver"]["ts"] = now - 600
    setstate(st_)
    code, out = run(h.cmd_verify_all, vns())
    check("R16 新一轮全服(allserver.ts 变了)→ 旧豁免作废", code == 2, out[-400:])

    def _loki_prior_down(env, q, start, end, limit=500):
        if 'serverid="2770"' in q and "CopyFiles" not in q:
            raise RuntimeError("loki 503")
        return _loki_acc(env, q, start, end, limit)

    h.loki_query = _loki_prior_down
    setstate(ast)
    code, out = run(h.cmd_verify_all, vns())
    check("R16b 辅助上下文查询失败 → 仍出 CHECK_REQUIRED(不 FATAL)、落 state、注明查询失败",
          code == 2 and "CHECK_REQUIRED" in out and "查询失败" in out
          and (getstate()["gold"].get("verify_all") or {}).get("result") == "CHECK_REQUIRED", out[-500:])
    h.loki_query = _loki_acc
    st_ = json.loads(json.dumps(ast))
    del st_["gold"]["allserver"]["md5"], st_["gold"]["canary_reload"]["md5"]
    setstate(st_)
    code, out = run(h.cmd_verify_all, vns(accept="2770", accept_reason="x"))
    check("R16c 没做逐服复核(无 md5 / 缺失 >20 服)→ 拒绝 --accept", code not in (None, 0, 2) and
          not (getstate()["gold"].get("verify_all_accept") or {}).get("items"), out[-300:])

    print("\n=== R17) observe-gate ABORT 落原因,挂账类单独分类 ===")
    _saved_ce, _saved_dg = h._collect_errors, h._diagnose
    h._collect_errors = lambda *a, **k: ({}, 0, False)
    h._diagnose = lambda *a, **k: ([(3, "reload[1] FAILED: 旧热更程序集卸载超时", "error"),
                                    (2, "NullReferenceException at RouteMeta", "error")], [], [])
    setstate({"gold": {}})
    ons = argparse.Namespace(env="gold", server="2770", reload_epoch=now - 700, checkpoints="1,5,10", baseline_mult=3)
    code, out = run(h.cmd_observe_gate, ons)
    o = getstate()["gold"].get("observe") or {}
    check("R17 ABORT 把命中条目与分类写进 state.observe",
          code == 2 and len(o.get("hits") or []) == 2 and o.get("infra_n") == 1 and o.get("business_n") == 1
          and any(x.get("cat") == "infra" and "reload[1] FAILED" in x.get("sample", "") for x in o["hits"]), str(o))
    check("R17 挂账类仍然 ABORT(铁律:泄漏挂账必停),输出点名分类", "基础设施型" in out and "ABORT" in out, out[-500:])
    st_ = getstate()
    st_["gold"]["plan"] = {"ts": now - 3600, "head": "aaa", "tables": [], "service_type": "PlayService"}
    st_["gold"]["verify_all_accept"] = {"allserver_ts": 1, "items": [{"ts": 1, "sids": ["2770"], "reason": "r"}]}
    setstate(st_)
    pns = argparse.Namespace(env="gold", base=None, head="bbb", repo=None, tables="", hotfix_changed=True,
                             degraded_ack="", type="PlayService", note="新一轮", amend_tables=None, amend_reason=None)
    code, out = run(h.cmd_plan, pns)
    rh = [r for r in getstate().get("_round_history") or [] if r.get("env") == "gold"]
    check("R17b 新 plan 清空本轮前,把旧轮 ABORT 原因 / 豁免摘要存进 _round_history",
          code is None and rh and rh[-1].get("head") == "aaa"
          and (rh[-1].get("observe") or {}).get("infra_n") == 1
          and rh[-1].get("verify_all_accept", {}).get("items") and "observe" not in getstate()["gold"], str(rh)[-400:])

    st_ = getstate()
    st_["_reload_notes"] = [{"env": "gold", "server": "2770", "md5": "a" * 32}] + \
        [{"env": "dev", "server": str(i), "md5": "b" * 32} for i in range(60)]
    setstate(st_)
    st_ = getstate()
    h._add_reload_note(st_, "dev", "PlayService", "999", "c" * 32, "dev 试水")
    check("R17c _reload_notes 按 env 截断:dev 频繁试水不挤掉 gold 登记",
          any(n["env"] == "gold" for n in st_["_reload_notes"])
          and sum(n["env"] == "dev" for n in st_["_reload_notes"]) == h.RELOAD_NOTES_MAX, "")
    h._collect_errors, h._diagnose = _saved_ce, _saved_dg

    print("\n=== R18) canary --exclude ===")
    h.query_login_activity = lambda env, window="1h": {"2300": 200, "2540": 120, "2770": 90, "3140": 80}
    cns_ = lambda **kw: argparse.Namespace(**dict(dict(env="gold", threshold=50, window="1h", server=None,
                                                       list=False, exclude=None), **kw))
    code, out = run(h.cmd_canary, cns_(exclude="2300,2860"))
    check("R18 --exclude 排除默认优先服 → 推荐别的服", code is None and "推荐试水服: 2300" not in out
          and "推荐试水服:" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(server="2770", exclude="2770"))
    check("R18 --server 在排除名单里 → exit 2", code == 2, out[-300:])
    # 审核服不在 cprev_exclude 里,canary 自己排除(c-prev 不再把 9998 落进偏离名单)
    h.query_login_activity = lambda env, window="1h": {"9998": 500, "2300": 200, "2540": 120, "2770": 90, "3140": 80}
    code, out = run(h.cmd_canary, cns_(server="9998"))
    check("R18b --server 点名审核服 9998 → exit 2,理由是 GM 拒收 reload 而非版本不一致",
          code == 2 and "GM 拒收 reload" in out and "版本与主组不一致" not in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(list=True))
    check("R18b --list 不含审核服 9998", "9998:" not in out and "2300: 200" in out, out[-300:])
    h.query_login_activity = lambda env, window="1h": {"2300": 200, "2540": 120, "2770": 90, "3140": 80}

    print("\n=== R19) canary 默认读 c-prev 偏离名单(state.cprev_exclude) ===")
    # 2026-10-16 gold:偏离 44 台而 c-prev CHECK 只列 10 台,默认优先服 2300 在没列出的那些里
    DEV = ["2300", "2540"] + [str(2800 + i) for i in range(12)]  # 14 台,>CHECK 行能列下的 10 台
    st_ = getstate()
    st_["gold"] = {"cprev_exclude": {"ts": now - 60, "type": "PlayService", "c_prev": "08ddd421dc4e", "servers": DEV}}
    setstate(st_)
    code, out = run(h.cmd_canary, cns_())
    check("R19 自动排除 c-prev 偏离服(14 台全进排除,不是只前 10 个):推荐不落偏离组",
          code is None and "推荐试水服: 2300" not in out and "推荐试水服: 2770" in out
          and "已按 c-prev 排除 14 个偏离服" in out and "(共 14 个)" in out, out[-500:])
    code, out = run(h.cmd_canary, cns_(server="2300"))
    check("R19 点名选中的服在 c-prev 名单里 → exit 2(不靠人手传 --exclude)",
          code == 2 and "c-prev" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(list=True))
    check("R19 --list 也只列未被 c-prev 排除的合格服", "2300: 200" not in out and "2770: 90" in out, out[-300:])

    st_["gold"]["cprev_exclude"]["ts"] = now - h.CPREV_EXCLUDE_MAX_AGE - 60
    setstate(st_)
    code, out = run(h.cmd_canary, cns_())
    check("R19 名单过期 → 提示重跑 c-prev(不静默沿用),仍排除旧名单",
          code is None and "重跑 c-prev 刷新名单" in out and "推荐试水服: 2300" not in out, out[-500:])

    st_["gold"]["cprev_exclude"] = {"ts": now - 60, "type": "MapService", "servers": DEV}
    setstate(st_)
    code, out = run(h.cmd_canary, cns_())
    check("R19 名单是 MapService 的 → 不用于 Play 选服(提示重跑),2300 仍可推荐",
          code is None and "不用作 Play 试水服排除" in out and "推荐试水服: 2300" in out, out[-500:])

    print("\n=== R19b) 文档口径:不再教人手工传 canary --exclude(审查意见 2026-10-16) ===")
    sk = Path(__file__).resolve().parent.parent
    docs = {p.name: p.read_text(encoding="utf-8") for p in (sk / "references").glob("*.md")}
    docs["SKILL.md"] = (sk / "SKILL.md").read_text(encoding="utf-8")
    stale = sorted(n for n, t in docs.items() if "canary --exclude" in t)
    check("R19b 全部文档无「canary --exclude」这种照拄式指引(旧口径残留)", not stale, f"残留: {stale}")
    row53 = next((ln for ln in docs["troubleshooting.md"].splitlines() if ln.startswith("| 53 |")), "")
    check("R19b #53 处置写的是「canary 默认自动排除」,而非让读者手工 --exclude",
          "自动排除" in row53 and "cprev_exclude" in row53 and "canary --exclude" not in row53, row53[-200:])

    print("\n=== R20) state 各步耗时(收尾复盘的输入) ===")
    _saved_reasons = h._all_server_reasons
    h._all_server_reasons = lambda env, md5: []  # 门禁预演由其他用例覆盖,这里只看耗时渲染
    t0 = now - 3000
    setstate({"gold": {
        "plan": {"ts": t0, "base": "a", "head": "b", "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": t0 + 60, "success_ts": t0 + 360, "status": "success", "servers": "all",
                    "host_n": 34, "host_m": 34, "history_id": 394067},
        "canary_reload": {"epoch": t0 + 420, "server": "2300", "md5": MD5},
        "verify": {"ts": t0 + 480, "server": "2300", "reload_epoch": t0 + 420, "result": "PASS",
                   "tables": 3, "effect": "OK"},
        "observe": {"ts": t0 + 1080, "result": "PASS", "max_checkpoint": 10, "reload_epoch": t0 + 420},
        "allserver": {"ts": t0 + 1140, "md5": MD5, "gm_id": 5567},
        "verify_all": {"ts": t0 + 1500, "result": "PASS", "accepted": ["2770"], "allserver_ts": t0 + 1140},
    }})
    code, out = run(h.cmd_state, argparse.Namespace(env="gold"))
    check("R20 state 各步耗时:提交 1分0秒 / 执行 5分0秒 / 试水→verify 1分0秒 / 观察 11分0秒 / 总 25分0秒",
          code is None and "提交耗时 1分0秒 执行 5分0秒" in out and "试水→verify 1分0秒" in out
          and "观察时长 11分0秒" in out and "本轮总耗时 25分0秒" in out, out[-900:])
    check("R20 state 新增 [7] verify-all 行(含豁免),以前看不到这步",
          "[7] verify-all" in out and "全服→核验 6分0秒" in out and "豁免 2770" in out, out[-600:])

    setstate({"gold": {"plan": {"ts": now - 100, "head": "b", "tables": [], "hotfix_changed": True,
                             "service_type": "PlayService"}}})
    code, out = run(h.cmd_state, argparse.Namespace(env="gold"))
    check("R20 只有 plan 时也能跑(各步 '-'、无总耗时行,不报错)",
          code is None and "[2] release   ✗ 未释放" in out and "本轮总耗时" not in out, out[-500:])
    h._all_server_reasons = _saved_reasons

    print("\n=== R21) observe-gate 忽略 reload 的 tick 尖峰 warn(用户 2026-10-28 裁定) ===")
    ep = now - 700

    def _obs_loki(line, base_n, obs_n):
        def _q(env, q, start, end, limit=1000):
            n = base_n if end <= ep else obs_n
            return [((start + i) * 10**9, {"level": "warn", "serverid": "2300"}, line) for i in range(n)]
        return _q

    ons = argparse.Namespace(env="gold", server="2300", reload_epoch=ep, checkpoints="1,5,10", baseline_mult=3)
    busy = "Thread[1:] maybe too busy, cur tick usedTime: 208 ms"
    for title, base_n, obs_n in (("基线 0 → 观察 8 条(新增)", 0, 8), ("基线 1 → 观察 40 条(激增)", 1, 40)):
        setstate({"gold": {}})
        h.loki_query = _obs_loki(busy, base_n, obs_n)
        code, out = run(h.cmd_observe_gate, ons)
        check(f"R21 maybe too busy {title} → PASS", code is None and "result: PASS" in out, out[-500:])
    setstate({"gold": {}})
    h.loki_query = _obs_loki("RallyTroop NullReferenceException at RouteMeta", 0, 8)
    code, out = run(h.cmd_observe_gate, ons)
    check("R21 对照:同量业务 warn 新增 8 条 → 仍 ABORT", code == 2 and "ABORT" in out, out[-500:])

    print("\n=== R22) observe-gate 缺 --server / --reload-epoch → 取 state 里本轮试水(2026-11-03 SKILL.md 漏写 --server) ===")
    h.loki_query = _obs_loki(busy, 0, 0)
    setstate({"gold": {"canary_reload": {"epoch": ep, "server": "2300", "md5": "x"}}})
    code, out = run(h.cmd_observe_gate, argparse.Namespace(env="gold", server=None, reload_epoch=0,
                                                           checkpoints="1,5,10", baseline_mult=3))
    o = getstate()["gold"].get("observe") or {}
    check("R22 缺省取试水服与试水时刻,落盘的 observe 与 canary_reload 对得上(门禁据此放行)",
          code is None and o.get("server") == "2300" and o.get("reload_epoch") == ep and "取自 state" in out,
          f"{o} {out[-300:]}")
    setstate({"gold": {"canary_reload": {"epoch": ep, "server": "2300", "md5": "x"}}})
    code, out = run(h.cmd_observe_gate, argparse.Namespace(env="gold", server="2300", reload_epoch=0,
                                                           checkpoints="1,5,10", baseline_mult=3))
    check("R22 给了 --server 未给 --reload-epoch:同一试水服 → 用试水时刻,不用 now",
          (getstate()["gold"].get("observe") or {}).get("reload_epoch") == ep, out[-300:])
    setstate({"gold": {}})
    code, out = run(h.cmd_observe_gate, argparse.Namespace(env="gold", server=None, reload_epoch=0,
                                                           checkpoints="1,5,10", baseline_mult=3))
    check("R22 state 无试水记录又缺 --server → FATAL 拒绝,不落 observe",
          code == 1 and not getstate()["gold"].get("observe"), f"code={code}")

    print("\n=== R25) 新号建号覆盖(2026-11-17 gold:试水老服 0 新号全过,全服后导量服每个新号 NRE) ===")
    _ie = {"3140": {"n": 48, "metas": {"furniture/OnInit": 48}, "players": ["3049403"], "sample":
           "ServerPlayer - ID[3049403] ServerPlayer.InitFromData error, meta: furniture, phase: OnInit, error: NRE"}}
    _reg_saved, _ie_saved = h.query_register_activity, h._collect_init_errors
    h.query_login_activity = lambda env, window="1h": {"2300": 200, "2540": 120, "3140": 90, "2160": 60}
    h.query_register_activity = lambda env, window="1h", at=None: {"3140": 55, "2540": 12, "2300": 0, "2160": 0}
    setstate({"gold": {}})
    code, out = run(h.cmd_canary, cns_())
    check("R25a 一新一老:老服默认 2300 + 新号最多的新服 3140", code is None and "推荐试水服: 2300,3140" in out, out[-400:])
    code, out = run(h.cmd_canary, cns_(server="2160"))
    check("R25b 只点名老服 2160 → exit 2(缺新服)", code == 2 and "缺新服" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(server="3140,2540"))
    check("R25b2 只点名两个新服 → exit 2(缺老服)", code == 2 and "缺老服" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(server="2160,3140"))
    check("R25b3 点名 2160(老)+3140(新)→ 通过", code is None and "3140 新服" in out and "2160 老服" in out, out[-300:])
    h.query_register_activity = lambda env, window="1h", at=None: {"3140": 3}
    code, out = run(h.cmd_canary, cns_())
    check("R25c 合格服里没有正在进新号的 → 不自动推荐,FATAL 交用户定", code == 1 and "新号" in out, f"code={code} {out[-300:]}")

    h.query_register_activity = lambda env, window="1h", at=None: {"2690": 0}
    h.query_login_activity = lambda env, window="1h": {"2690": 120}
    h.curl_json = _igame
    h.loki_query = lambda *a, **k: []
    setstate(base_state)
    code, out = run(h.cmd_reload, argparse.Namespace(env="gold", md5=MD5, wait=30, remark="t", force=False,
                                                     force_reason=None, all_server=False, servers="2690"))
    check("R25d 试水 reload 门禁:只有老服 2690 → exit 4(缺新服),不提交 GM", code == 4 and "缺新服" in out and "gm_id" not in out,
          f"code={code} {out[-300:]}")
    h.query_register_activity = _reg_saved

    oep = now - 700
    ons2 = argparse.Namespace(env="gold", server="3140", reload_epoch=oep, checkpoints="1,5,10", baseline_mult=3)
    h._collect_init_errors = lambda env, server, start, end: (_ie, False)
    setstate({"gold": {}})
    code, out = run(h.cmd_observe_gate, ons2)
    check("R25e observe-gate:InitFromData error 不看基线 → ABORT", code == 2 and "ABORT" in out and "InitFromData" in out,
          f"code={code} {out[-400:]}")
    h._collect_init_errors = _ie_saved
    h.query_register_between = lambda env, start, end: {"3140": 50, "2160": 0}
    ons_old = argparse.Namespace(env="gold", server="2160", reload_epoch=oep, checkpoints="1,5,10", baseline_mult=3)
    setstate({"gold": {}})
    code, out = run(h.cmd_observe_gate, ons_old)
    np_ = (getstate()["gold"].get("observe") or {}).get("newplayer") or {}
    check("R25f observe-gate:报错层 PASS 但观察期新号 0 → 落 newplayer=NONE,不说「可全服」",
          code is None and np_.get("status") == "NONE" and "可全服" not in out, f"np={np_} {out[-300:]}")

    gate_state = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 34, "host_m": 34, "server_ids": [], "recap_ok_ts": now - 2900},
        "canary_reload": {"epoch": oep, "server": "2160", "md5": "m"},
        "verify": {"ts": oep + 30, "server": "2160", "reload_epoch": oep, "result": "PASS",
                   "tables": 1, "effect": "OK", "missing_tables": []},
        "observe": {"ts": oep + 620, "server": "2160", "reload_epoch": oep, "result": "PASS",
                    "max_checkpoint": 10, "newplayer": {"status": "NONE", "reg": 0}},
    }}
    setstate(gate_state)
    rs = h._all_server_reasons("gold", "m")
    check("R25g 全服门禁:观察期新号未覆盖 → 拦", any("新号" in r for r in rs), str(rs))
    gate_state["gold"]["observe"]["newplayer"] = {"status": "OK", "reg": 18}
    setstate(gate_state)
    rs = h._all_server_reasons("gold", "m")
    check("R25h 全服门禁:观察期新号 18 → 这条不拦", not any("新号" in r for r in rs), str(rs))
    del gate_state["gold"]["observe"]["newplayer"]
    setstate(gate_state)
    rs = h._all_server_reasons("gold", "m")
    check("R25i 旧版工具写的 observe 记录(无 newplayer 字段)不追溯", not any("新号" in r for r in rs), str(rs))

    npns = lambda **kw: argparse.Namespace(**dict(dict(env="gold", server="3140", reload_epoch=oep, minutes=15, min_reg=3), **kw))
    h._collect_init_errors = lambda env, server, start, end: (_ie, False)
    code, out = run(h.cmd_newplayer_check, npns())
    check("R25j newplayer-check 有初始化异常 → FAIL exit 2", code == 2 and "FAIL" in out and "furniture/OnInit" in out, out[-300:])
    h._collect_init_errors = _ie_saved
    code, out = run(h.cmd_newplayer_check, npns(server="2160"))
    check("R25k newplayer-check 点名服窗口内新号 0 → INCONCLUSIVE exit 3", code == 3, f"code={code} {out[-300:]}")
    code, out = run(h.cmd_newplayer_check, npns())
    check("R25l newplayer-check 新号 50、异常 0 → PASS", code is None and "result: PASS" in out, out[-300:])

    h.query_apps = lambda env: apps
    h.loki_query = _loki_va
    recheck_tables.update({"1003": "A.bytes,B.bytes", "1004": "A.bytes,B.bytes"})
    h._collect_init_errors = lambda env, server, start, end: ({"1000": dict(_ie["3140"])}, False)
    setstate(va_state)
    code, out = run(h.cmd_verify_all, argparse.Namespace(env="gold", since=None, expect_tables=2, no_wait=True,
                                                         accept=None, accept_reason=None))
    check("R25m verify-all:Reload 全 PASS 但有玩家初始化异常 → CHECK_REQUIRED", code == 2 and "初始化异常" in out,
          f"code={code} {out[-500:]}")
    h._collect_init_errors = _ie_saved

    print("\n=== R26) 一新一老两个试水服:verify 逐服核 + 合并记录,observe 合并查询,全服门禁对账 ===")
    pair, pep = "2300,3140", now - 900
    _miss = {"3140": False}

    def _loki_pair(env, q, start, end, limit=500):
        sid = q.split('serverid="', 1)[1].split('"', 1)[0] if 'serverid="' in q else None
        if not sid:
            return []
        files = "A.bytes" if (sid == "3140" and _miss["3140"]) else "A.bytes,B.bytes"
        return [(pep, {"serverid": sid}, f"** Reload Start: copyFiles=True, scriptMd5={MD5}, reloadTest=False"),
                (pep + 1, {"serverid": sid}, "** ValidateHotfixAssembly finished, usedTime: 300ms"),
                (pep + 2, {"serverid": sid}, "** ReloadTable finished, 2 tables reloaded"),
                (pep + 2, {"serverid": sid}, "ReloadAllLoadedCfgByFilenames: " + files),
                (pep + 3, {"serverid": sid}, "** Reload Finished, usedTime: 1100ms"),
                (pep + 30, {"serverid": sid}, "reload[1] success")]
    h.loki_query = _loki_pair
    pst = {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes", "B.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 34, "host_m": 34, "server_ids": [], "recap_ok_ts": now - 2900},
        "canary_reload": {"epoch": pep, "server": pair, "md5": MD5}}}
    setstate(pst)
    vns2 = argparse.Namespace(env="gold", server=pair, md5=MD5, since=300, reload_epoch=None, expect_tables=False)
    code, out = run(h.cmd_verify, vns2)
    v = getstate()["gold"]["verify"]
    check("R26a 两服都载全 → 合并 PASS,server 与 canary_reload 同串,锚定试水时刻",
          code is None and v["server"] == pair and v["result"] == "PASS" and v["effect"] == "OK"
          and v["reload_epoch"] == pep and v["per_server"] == {"2300": "PASS", "3140": "PASS"}, f"code={code} {v}")
    _miss["3140"] = True
    setstate(pst)
    code, out = run(h.cmd_verify, vns2)
    v = getstate()["gold"]["verify"]
    check("R26b 新服 3140 缺表 → 合并 FAIL / MISSING,exit 2", code == 2 and v["result"] == "FAIL"
          and v["effect"] == "MISSING" and v["missing_tables"] == ["B.bytes"], f"code={code} {v}")
    _miss["3140"] = False
    seen = []
    _ce = h._collect_errors
    h._collect_errors = lambda env, server, start, end, module=None: (seen.append(server), ({}, 0, False))[1]
    setstate(pst)
    code, out = run(h.cmd_observe_gate, argparse.Namespace(env="gold", server=pair, reload_epoch=pep,
                                                          checkpoints="1,5,10", baseline_mult=3))
    h._collect_errors = _ce
    check("R26c observe-gate 两服合并成 serverid 正则 2300|3140 查报错,并落同串 observe 记录",
          code is None and seen and all(x == "2300|3140" for x in seen)
          and getstate()["gold"]["observe"]["server"] == pair, f"seen={seen} code={code}")
    st_ = getstate()
    st_["gold"]["verify"] = {"ts": pep + 30, "server": pair, "reload_epoch": pep, "result": "PASS", "effect": "OK",
                             "missing_tables": [], "unload": "success"}
    st_["gold"]["observe"]["ts"] = pep + 620
    setstate(st_)
    rs = h._all_server_reasons("gold", MD5)
    check("R26d 全服门禁:两服试水 + 合并 verify + 合并 observe → 放行", rs == [], str(rs))
    st_["gold"]["verify"]["unload"] = "FAILED"
    setstate(st_)
    rs = h._all_server_reasons("gold", MD5)
    check("R26e 合并记录里任一服卸载 FAILED → 门禁照样拦", any("FAILED" in r or "挂账" in r or "泄漏" in r for r in rs), str(rs))
    print()
    print("=== R27) c-prev 偏离的导量服可当新服(用户 2026-11-17 定):表级对账只提示,其余严格 ===")
    h.query_login_activity = lambda env, window="1h": {"2300": 200, "2540": 120, "3140": 90, "3130": 70}
    h.query_register_activity = lambda env, window="1h", at=None: {"3140": 55, "3130": 20}
    dev_st = {"gold": {"cprev_exclude": {"ts": now - 60, "type": "PlayService", "c_prev": "x", "servers": ["3130", "3140", "2540"]}}}
    setstate(dev_st)
    code, out = run(h.cmd_canary, cns_())
    check("R27a 导量服 3140 在偏离名单里 → 仍推荐它当新服(2300,3140),并提示表级对账只提示",
          code is None and "推荐试水服: 2300,3140" in out and "偏离" in out, out[-400:])
    code, out = run(h.cmd_canary, cns_(server="2540,3140"))
    check("R27b 偏离服 2540(不进新号)当老服 → exit 2", code == 2 and "只能当新服" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(server="2300,3130"))
    check("R27c 点名 2300 + 偏离导量服 3130 → 通过", code is None and "3130 新服" in out, out[-300:])
    code, out = run(h.cmd_canary, cns_(server="2300,3140", exclude="3140"))
    check("R27d --exclude 的服仍一律不能当试水服", code == 2 and "--exclude" in out, out[-300:])

    h.loki_query = _loki_pair
    _miss["3140"] = True
    dst = json.loads(json.dumps(pst))
    dst["gold"]["cprev_exclude"] = {"ts": now - 60, "type": "PlayService", "servers": ["3140"]}
    setstate(dst)
    code, out = run(h.cmd_verify, vns2)
    v = getstate()["gold"]["verify"]
    check("R27e 偏离新服 3140 缺表 → 只提示,合并 PASS / 生效以老服为准 OK",
          code is None and v["result"] == "PASS" and v["effect"] == "OK" and "偏离服,仅提示" in out, f"code={code} {v}")
    dst["gold"]["plan"]["hotfix_changed"] = True
    setstate(dst)
    code, out = run(h.cmd_verify, vns2)
    v = getstate()["gold"]["verify"]
    check("R27f 偏离新服缺表且未见 dll load success → 照样 FAIL(代码生效严格)",
          code == 2 and v["result"] == "FAIL" and v["per_server"]["3140"] == "FAIL", f"code={code} {v}")
    dst["gold"]["plan"]["hotfix_changed"] = False
    dst["gold"]["cprev_exclude"]["servers"] = []
    setstate(dst)
    code, out = run(h.cmd_verify, vns2)
    check("R27g 同样缺表但 3140 不在偏离名单 → 照旧 FAIL / MISSING", code == 2 and getstate()["gold"]["verify"]["effect"] == "MISSING", f"code={code}")
    _miss["3140"] = False

    print("\n=== R28 dll 载入日志改名(c44b9555b12:TryLoadHotfixAssembly → LoadHotfixAssembly)===")
    M28 = "90ea6f26ba2726957a589178319ea2cc"
    for title, dll_line in (
        ("R28a 新日志 LoadHotfixAssembly: load success → dll_loaded", "LoadHotfixAssembly: load success, usedTime: 29ms"),
        ("R28b 旧日志 TryLoadHotfixAssembly: load success 仍认", "TryLoadHotfixAssembly: load success, usedTime: 31ms"),
    ):
        seq28, _, _, _ = h._parse_reload_rows([
            (1, {}, f"** Reload Start: copyFiles=True, scriptMd5={M28}, reloadTest=False, force=False"),
            (2, {}, dll_line),
            (3, {}, "** Reload Finished, usedTime: 1562ms"),
        ], M28)
        check(title, seq28.get("dll_loaded") is True, str(seq28))
    check("R28c Loki 查询选择器能捞到新日志行", re.search(h._verify_query("prod", "2660").split('|~ "', 1)[1].rstrip('"').replace("\\\\", "\\"),
                                               "LoadHotfixAssembly: load success, usedTime: 29ms") is not None)
finally:
    subprocess.run, time.sleep = _SAVED_RUN, _SAVED_SLEEP
    for k, v in _SAVED.items():
        setattr(h, k, v)
    for k, v in _SAVED_ENV.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    TMP.unlink(missing_ok=True)

print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
