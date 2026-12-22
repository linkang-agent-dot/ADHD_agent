# coding=utf-8
"""门禁逻辑单元测试:直接调判定函数,不发任何 GM / 不提交任何工作流。

用 2026-08-14 gold 实测事故的真实时间线做回归:
  轮次3:release(假设ok) → 试水 2480 @10:43:24 → 全服 @10:48:15(间隔 4分51秒)
  期望:全服门禁必须拒绝。
"""
import json, tempfile, time, os, argparse
from pathlib import Path
import hotfix_cli as h

TMP = Path(tempfile.gettempdir()) / "_x3_gate_test_state.json"
h.STATE_FILE = TMP

# 全服门禁新增降级确认检查(_degraded_ack_reasons),读 live env + wss 探测:
# 测试把 live 固定为"齐备",使旧用例不受本机真实 env 影响;降级语义由用例 16 覆盖。
_SAVED_ENV = {k: os.environ.get(k) for k in ("X3_OOPS_COOKIE", "X3_KADMIN_WEB_TOKEN")}
_SAVED_WSS, _SAVED_CURL, _SAVED_HEADERS = h._find_wss_curl, h.curl_json, h.igame_headers
os.environ["X3_OOPS_COOKIE"] = "test-cookie"
os.environ["X3_KADMIN_WEB_TOKEN"] = "test-token"
h._find_wss_curl = lambda: "stub-wss-curl"

def setstate(d):
    TMP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

def show(title, reasons, expect_block):
    ok = bool(reasons) == expect_block
    print(("  [PASS] " if ok else "  [FAIL] ") + title +
          ("  → 拒绝(%d 条)" % len(reasons) if reasons else "  → 放行"))
    for r in reasons:
        print("         ✗ " + r[:150])
    return ok

now = int(time.time())
allok = True
print("=== 1) 空状态:什么都没做就想全服 ===")
setstate({})
allok &= show("空 state", h._all_server_reasons("gold", "abc123"), True)

print("\n=== 2) 只 plan+release,没试水就想全服 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["DungeonCGStarCondition.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
}})
allok &= show("无试水记录", h._all_server_reasons("gold", "abc123"), True)

print("\n=== 3) 复刻 2026-08-14 轮次3:试水后仅 4分51秒就全服 ===")
epoch = now - 291   # 4 分 51 秒前
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": [], "hotfix_changed": True, "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2480", "md5": "5461fa1296c4fc32aa1165be4fc3c8a2"},
    "verify": {"ts": epoch + 30, "server": "2480", "reload_epoch": epoch, "result": "PASS",
               "tables": 0, "effect": "OK", "missing_tables": []},
}})
_r3 = h._all_server_reasons("gold", "5461fa1296c4fc32aa1165be4fc3c8a2")
allok &= show("观察期不足 + observe 未跑", _r3, True)
allok &= show("观察期不足的拒绝理由直接给出还需等待秒数与可重试时刻(2026-11-03 9m48s 被拦后自己算)",
              [] if any("还需等待 309 秒" in r and "后可重试" in r for r in _r3) else ["缺等待提示"], False)

print("\n=== 4) 观察期够了但 observe-gate 没跑 ===")
epoch = now - 1200
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": [], "hotfix_changed": True, "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2480", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2480", "reload_epoch": epoch, "result": "PASS",
               "tables": 0, "effect": "OK", "missing_tables": []},
}})
allok &= show("无 observe 记录", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 5) 全部满足 → 应放行 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["DungeonCGStarCondition.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": [], "recap_ok_ts": now - 2900},
    "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
               "tables": 1, "effect": "OK", "missing_tables": []},
    "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                "result": "PASS", "max_checkpoint": 10},
}})
allok &= show("前置齐备", h._all_server_reasons("gold", "md5aaa"), False)

print("\n=== 6) 复刻 13:22 全服后 13:28 又全服(重复) ===")
st = json.loads(TMP.read_text(encoding="utf-8"))
st["gold"]["allserver"] = {"ts": now - 360, "md5": "md5aaa", "gm_id": 999}
setstate(st)
allok &= show("6 分钟前刚全服过同一 md5", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 7) 试水生效校验失败(effect=MISSING)也必须拦 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["DungeonCGStarCondition.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
               "tables": 0, "effect": "MISSING", "missing_tables": ["DungeonCGStarCondition.bytes"]},
    "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                "result": "PASS", "max_checkpoint": 10},
}})
allok &= show("改动没实际生效", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 8) 纯 Hotfix + C_prev 未知(effect=UNKNOWN)也必须拦 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": [], "hotfix_changed": True, "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
               "tables": 0, "effect": "UNKNOWN", "missing_tables": []},
    "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                "result": "PASS", "max_checkpoint": 10},
}})
allok &= show("无生效证据", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 9) release 早于 plan(用了上一轮的旧释放)===")
setstate({"gold": {
    "plan": {"ts": now - 600, "tables": ["A.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
}})
allok &= show("旧释放", h._check_release_ready("gold", need_all=False, server="2300"), True)

print("\n=== 10) release 只覆盖部分主机就想全服(隐患#24)===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "1910", "type": "PlayService",
                "host_n": 1, "host_m": 34, "server_ids": ["1910"]},
}})
allok &= show("部分主机释放", h._check_release_ready("gold", need_all=True), True)

print("\n=== 11) release 还在 pending 就想试水 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 60, "status": "pending", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
}})
allok &= show("释放未 success", h._check_release_ready("gold", need_all=False, server="2300"), True)

print("\n=== 12) 端到端:cmd_reload 必须在**发出任何 HTTP 请求之前**就被门禁拦下 ===")
# 把 curl_json / igame_headers 换成会炸的桩:一旦门禁漏放行,这里会 RuntimeError 而不是真发 GM
def _boom(*a, **k):
    raise RuntimeError("门禁失效!已经开始发 HTTP 请求了")
h.curl_json = _boom
h.igame_headers = _boom
setstate({})   # 空状态 = 什么前置都没有
try:
    for scope in ("all", "canary"):
        ns = argparse.Namespace(env="gold", md5="deadbeef", wait=1, remark="test",
                                force=False, force_reason=None,
                                all_server=(scope == "all"),
                                servers=None if scope == "all" else "2300")
        try:
            h.cmd_reload(ns)
            print("  [FAIL] %s:竟然跑完了(应被门禁拒绝)" % scope); allok = False
        except SystemExit as e:
            ok = (e.code == h.GATE_EXIT)
            print("  [%s] %s:exit %s%s" % ("PASS" if ok else "FAIL", scope, e.code,
                                           "" if ok else "(期望 %d)" % h.GATE_EXIT))
            allok &= ok
        except RuntimeError as e:
            print("  [FAIL] %s:%s" % (scope, e)); allok = False
finally:
    h.curl_json, h.igame_headers = _SAVED_CURL, _SAVED_HEADERS

print("\n=== 13) plan --base UNKNOWN(大小写/空格变体)必须 die ===")
for variant in ("UNKNOWN", "unknown", " Unknown "):
    ns = argparse.Namespace(env="gold", base=variant, head="abc123", repo=None,
                            tables=None, hotfix_changed=False, degraded_ack="",
                            type="PlayService", note="test")
    try:
        h.cmd_plan(ns)
        print("  [FAIL] base=%r:竟然登记成功(应 die)" % variant); allok = False
    except SystemExit as e:
        ok = (e.code == 1)
        print("  [%s] base=%r:exit %s%s" % ("PASS" if ok else "FAIL", variant, e.code,
                                            "" if ok else "(期望 1)"))
        allok &= ok

print("\n=== 14) 显式登记:纯 Hotfix 必须 --tables \"\" + --hotfix-changed 才置位 ===")
ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                        tables="", hotfix_changed=True, degraded_ack="",
                        type="PlayService", note="t")
h.cmd_plan(ns)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["plan"]
ok = (st["tables"] == [] and st["hotfix_changed"] is True)
print("  [%s] 置位成功:tables=%r hotfix_changed=%r%s" % ("PASS" if ok else "FAIL",
      st["tables"], st["hotfix_changed"], "" if ok else "(期望 [] / True)"))
allok &= ok
ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                        tables="", hotfix_changed=False, degraded_ack="",
                        type="PlayService", note="t")
h.cmd_plan(ns)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["plan"]
ok = (st["hotfix_changed"] is False)
print("  [%s] 不传即 False:hotfix_changed=%r%s" % ("PASS" if ok else "FAIL",
      st["hotfix_changed"], "" if ok else "(期望 False)"))
allok &= ok

print("\n=== 15) 混配显式登记 + verify 表优先语义锁定 ===")
ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                        tables="A.bytes,B.bytes", hotfix_changed=True,
                        degraded_ack="OOPS_COOKIE, wss",
                        type="PlayService", note="t")
h.cmd_plan(ns)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["plan"]
ok = (sorted(st["tables"]) == ["A.bytes", "B.bytes"] and st["hotfix_changed"] is True
      and sorted(st.get("degraded_ack") or []) == ["X3_OOPS_COOKIE", "wss"])
print("  [%s] 表+hotfix+缺席确认共存(别名归一为规范形):tables=%r hotfix_changed=%r degraded_ack=%r" % (
    "PASS" if ok else "FAIL", st["tables"], st["hotfix_changed"], st.get("degraded_ack")))
allok &= ok
ns_ack = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                            tables="A.bytes,B.bytes", hotfix_changed=True,
                            degraded_ack="X3_KADMIN_WEB_TOKEN", type="PlayService", note="t")
h.cmd_plan(ns_ack)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["plan"]
ok = sorted(st.get("degraded_ack") or []) == ["X3_KADMIN_WEB_TOKEN", "X3_OOPS_COOKIE", "wss"]
print(f"  [{'PASS' if ok else 'FAIL'}] 同范围重跑只补一项 ack → 与已有 ack 合并,不覆盖:{st.get('degraded_ack')!r}")
allok &= ok
# verify 混配语义:tables 非空时只看表优先,混配(表全+无 dll)按代码未生效 FAIL。
# 行为级锁定见用例 17(真实 cmd_verify),此处不做源码文本断言(重构即碎)。

print("\n=== 16) 降级缺席未覆盖 ack 时全服必须拦;未知 ack key 直接 die ===")
os.environ.pop("X3_OOPS_COOKIE", None)
os.environ.pop("X3_KADMIN_WEB_TOKEN", None)
h._find_wss_curl = lambda: None   # 本机三项全缺席
try:
    setstate({"gold": {
        "plan": {"ts": now - 3600, "tables": ["DungeonCGStarCondition.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 34, "host_m": 34, "server_ids": []},
        "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
        "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
                   "tables": 1, "effect": "OK", "missing_tables": []},
        "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                    "result": "PASS", "max_checkpoint": 10},
    }})
    allok &= show("三项缺席但 plan 无 ack", h._all_server_reasons("gold", "md5aaa"), True)
    st = json.loads(TMP.read_text(encoding="utf-8"))
    st["gold"]["plan"]["degraded_ack"] = ["X3_KADMIN_WEB_TOKEN", "X3_OOPS_COOKIE", "wss"]
    setstate(st)
    allok &= show("三项缺席且 ack 全覆盖", h._all_server_reasons("gold", "md5aaa"), False)
    ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                            tables="", hotfix_changed=False, degraded_ack="BOGUS_KEY",
                            type="PlayService", note="t")
    try:
        h.cmd_plan(ns)
        print("  [FAIL] 未知 ack key 竟然登记成功(应 die)"); allok = False
    except SystemExit as e:
        ok = (e.code == 1)
        print("  [%s] 未知 ack key:exit %s%s" % ("PASS" if ok else "FAIL", e.code,
                                                "" if ok else "(期望 1)"))
        allok &= ok
finally:
    # 恢复全局桩:后续用例依赖"本机齐备"假设。用 try/finally 防止中途异常污染后续用例。
    os.environ["X3_OOPS_COOKIE"] = "test-cookie"
    os.environ["X3_KADMIN_WEB_TOKEN"] = "test-token"
    h._find_wss_curl = lambda: "stub-wss-curl"

print("\n=== 17) 混配 verify:表全载入但未见 dll load → FAIL(行为级锁定) ===")
_MD5 = "cafef00dcafef00dcafef00dcafef00d"
_ROWS = [
    (now - 100, {}, "** Reload Start scriptMd5=%s reloadTest=False" % _MD5),
    (now - 99, {}, "** CopyFiles finished ok"),
    (now - 98, {}, "** ValidateHotfixAssembly finished ok"),
    (now - 97, {}, "** ReloadTable finished, 2 tables reloaded"),
    (now - 96, {}, "ReloadAllLoadedCfgByFilenames: A.bytes,B.bytes"),
    (now - 95, {}, "** Reload Finished, usedTime: 120ms"),
    (now - 94, {}, "reload[3] success"),
]
_SAVED_LOKI = h.loki_query
h.loki_query = lambda *a, **k: list(_ROWS)
try:
    for hotfix, expect_exit in ((True, 2), (False, None)):
        setstate({"gold": {"plan": {"ts": now - 3600, "tables": ["A.bytes", "B.bytes"],
                                    "hotfix_changed": hotfix, "service_type": "PlayService"}}})
        vns = argparse.Namespace(env="gold", server="2300", md5=_MD5, since=600,
                                 reload_epoch=0, expect_tables=False)
        try:
            h.cmd_verify(vns)
            exited = None
        except SystemExit as e:
            exited = e.code
        vst = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["verify"]
        _expect_effect = "PARTIAL" if hotfix else "OK"
        _expect_result = "FAIL" if hotfix else "PASS"
        ok = (exited == expect_exit and
              vst["result"] == _expect_result and
              vst["effect"] == _expect_effect)
        print("  [%s] hotfix_changed=%r:exit=%r result=%s effect=%s%s" % (
            "PASS" if ok else "FAIL", hotfix, exited, vst["result"], vst["effect"],
            "" if ok else "(混配%s应 %s)" % ("有改动无 dll" if hotfix else "无改动",
                                            "FAIL/exit 2" if hotfix else "PASS/不退出")))
        allok &= ok
finally:
    h.loki_query = _SAVED_LOKI

print("\n=== 18) plan 仅补 degraded_ack 时保留本轮进度;改动范围变了则清空 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "base": None, "head": "c_new", "tables": ["A.bytes"],
             "hotfix_changed": False, "service_type": "PlayService", "degraded_ack": [],
             "hotfix_files": [], "mainline_files": [], "note": ""},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
}})
ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                        tables="A.bytes", hotfix_changed=False,
                        degraded_ack="wss",
                        type="PlayService", note="t")
h.cmd_plan(ns)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]
ok = (st.get("release") is not None
      and st["plan"].get("ts") == now - 3600
      and st["plan"].get("degraded_ack") == ["wss"])
print("  [%s] 仅补 ack:release 保留且 plan.ts 不变%s" % ("PASS" if ok else "FAIL",
      "" if ok else " release=%r ts=%r" % (st.get("release"), st["plan"].get("ts"))))
allok &= ok
ns = argparse.Namespace(env="gold", base=None, head="c_new", repo=None,
                        tables="A.bytes,B.bytes", hotfix_changed=False,
                        degraded_ack="wss",
                        type="PlayService", note="t")
h.cmd_plan(ns)
st = json.loads(TMP.read_text(encoding="utf-8"))["gold"]
ok = (st.get("release") is None and sorted(st["plan"]["tables"]) == ["A.bytes", "B.bytes"])
print("  [%s] 改表后重 plan:旧 release 已清空%s" % ("PASS" if ok else "FAIL",
      "" if ok else " release=%r" % (st.get("release"),)))
allok &= ok

print("\n=== 19) PARTIAL 生效结论在全服门禁必须拦 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "FAIL",
               "tables": 1, "effect": "PARTIAL", "missing_tables": []},
    "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                "result": "PASS", "max_checkpoint": 10},
}})
allok &= show("混配表OK但dll未见(PARTIAL)", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 20) 纯 Hotfix 未见 dll load → verify 直接 FAIL/exit 2(与混配 PARTIAL 一致 fail-fast) ===")
_PURE_MD5 = "deadbeefdeadbeefdeadbeefdeadbeef"
_PURE_ROWS = [
    (now - 100, {}, "** Reload Start scriptMd5=%s reloadTest=False" % _PURE_MD5),
    (now - 99, {}, "** CopyFiles finished ok"),
    (now - 98, {}, "** ValidateHotfixAssembly finished ok"),
    (now - 97, {}, "** ReloadTable finished, 0 tables reloaded"),
    (now - 95, {}, "** Reload Finished, usedTime: 120ms"),
    (now - 94, {}, "reload[3] success"),
]
_SAVED_LOKI_20 = h.loki_query
h.loki_query = lambda *a, **k: list(_PURE_ROWS)
try:
    setstate({"gold": {"plan": {"ts": now - 3600, "tables": [],
                                "hotfix_changed": True, "service_type": "PlayService"}}})
    vns = argparse.Namespace(env="gold", server="2300", md5=_PURE_MD5, since=600,
                             reload_epoch=0, expect_tables=False)
    try:
        h.cmd_verify(vns)
        exited = None
    except SystemExit as e:
        exited = e.code
    vst = json.loads(TMP.read_text(encoding="utf-8"))["gold"]["verify"]
    ok = (exited == 2 and vst["result"] == "FAIL" and vst["effect"] == "UNKNOWN")
    print("  [%s] 纯 Hotfix 无 dll:exit=%r result=%s effect=%s%s" % (
        "PASS" if ok else "FAIL", exited, vst["result"], vst["effect"],
        "" if ok else "(期望 exit 2 / FAIL / UNKNOWN)"))
    allok &= ok
finally:
    h.loki_query = _SAVED_LOKI_20

print("\n=== 21) 防御性分支:PASS+PARTIAL 手工状态在全服门禁也必须拦 ===")
setstate({"gold": {
    "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
    "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                "host_n": 34, "host_m": 34, "server_ids": []},
    "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
    "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch, "result": "PASS",
               "tables": 1, "effect": "PARTIAL", "missing_tables": []},
    "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                "result": "PASS", "max_checkpoint": 10},
}})
allok &= show("手工 PASS+PARTIAL(防御分支)", h._all_server_reasons("gold", "md5aaa"), True)

print("\n=== 试水 PASS_WITH_WARNINGS:unload FAILED 拦,仅 usedTime 超标放行 ===")
def _warn_state(unload):
    return {"gold": {
        "plan": {"ts": now - 3600, "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 34, "host_m": 34, "server_ids": [], "recap_ok_ts": now - 2900},
        "canary_reload": {"epoch": epoch, "server": "2300", "md5": "md5aaa"},
        "verify": {"ts": epoch + 30, "server": "2300", "reload_epoch": epoch,
                   "result": "PASS_WITH_WARNINGS", "tables": 1, "effect": "OK",
                   "missing_tables": [], "unload": unload},
        "observe": {"ts": epoch + 620, "server": "2300", "reload_epoch": epoch,
                    "result": "PASS", "max_checkpoint": 10},
    }}
setstate(_warn_state("FAILED"))
allok &= show("试水卸载 FAILED(泄漏挂账)", h._all_server_reasons("gold", "md5aaa"), True)
setstate(_warn_state("success"))
allok &= show("仅 usedTime>3000 的 warning", h._all_server_reasons("gold", "md5aaa"), False)

print("\n=== 状态文件损坏 → 报错退出,不当空状态覆盖 ===")
TMP.write_text('{"gold": {"plan": ', encoding="utf-8")
try:
    h.state_put("gold", "x", 1)
    allok &= show("损坏状态文件", [], True)
except RuntimeError as e:
    allok &= show("损坏状态文件", [str(e)], True)
allok &= show("损坏内容未被覆盖", [] if TMP.read_text(encoding="utf-8") == '{"gold": {"plan": ' else ["被覆盖"], False)

for k, v in _SAVED_ENV.items():
    if v is None:
        os.environ.pop(k, None)
    else:
        os.environ[k] = v
print("\n=== 主机拉到上一轮产物:not match 的 B = _plan_history 里的旧 md5(gold 2026-11-17 #405717)===")
A, B = "ebe8118826f61b0a7e547d41406385f9", "dc07bf089c1a08df75ae8f3309779cae"
line = f"md5 校验失败:ValidateHotfixAssembly: script md5 not match {A} {B}"
setstate({"_plan_history": [{"env": "gold", "md5": B, "head": "663ce879aa", "allserver_ts": now - 7200}]})
hint = h._stale_host_hint("gold", [line])
ok = bool(hint) and "重新 release" in hint and "663ce879" in hint and "不要用 B 重发" in hint
print(("  [PASS] " if ok else "  [FAIL] ") + "B 是上一轮全服 md5 → 提示同构建重新 release")
allok &= ok
ok = h._stale_host_hint("beta", [line]) is None
print(("  [PASS] " if ok else "  [FAIL] ") + "别的 env 的历史 md5 不算")
allok &= ok
setstate({"_plan_history": []})
ok = h._stale_host_hint("gold", [line]) is None
print(("  [PASS] " if ok else "  [FAIL] ") + "B 不在历史里 → 不提示(走 troubleshooting #31 ①/②)")
allok &= ok

h._find_wss_curl, h.curl_json, h.igame_headers = _SAVED_WSS, _SAVED_CURL, _SAVED_HEADERS
TMP.unlink(missing_ok=True)
print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
