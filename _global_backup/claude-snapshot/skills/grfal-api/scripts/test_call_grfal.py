# call_grfal._follow_task / _unwrap_terminal 单测：单信封化（2026-06）后 POST /api/tasks
# 返回 {success, task_id, status, result?, long_running?}，非终态转轮询 GET /api/tasks/{id}。
# 覆盖「终态/受理错误透传 / 轮询到完成直取 result / 失败态 / 瞬时失败容忍 / 超阈值放弃 /
# 越预算冒泡 / result 缺失兜底」。
# 运行：pytest scripts/test_call_grfal.py -q
import importlib.util
import io
import json
import os

import pytest

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("call_grfal", os.path.join(_HERE, "call_grfal.py"))
cg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cg)


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    # 别真睡 POLL_INTERVAL
    monkeypatch.setattr(cg.time, "sleep", lambda *a, **k: None)


def test_terminal_envelope_passthrough():
    """终态信封（completed，非 pending/running）→ 原样交回调用方，绝不轮询。"""
    env = {"success": True, "task_id": "t0", "status": "completed",
           "result": {"success": True, "result": ["x.png"]}}
    assert cg._follow_task(env, "http://h", 60) is env


def test_feedback_cli_uses_grfal_auth_and_reports_receipt(monkeypatch, tmp_path, capsys):
    report = {"observed": "示例枚举已失效"}
    report_file = tmp_path / "feedback with spaces.json"
    report_file.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8-sig")
    receipt = {"success": True, "issue_number": 42, "issue_url": "https://example.test/issues/42"}

    def open_feedback(request, **kwargs):
        assert request.full_url == "https://grfal.example.test/api/feedback"
        assert request.get_method() == "POST"
        assert request.headers["Authorization"] == "Bearer dummy-token"
        assert json.loads(request.data) == report
        return io.BytesIO(json.dumps(receipt).encode())

    monkeypatch.setenv("GRFAL_BEARER_TOKEN", "dummy-token")
    monkeypatch.setattr(cg.urllib.request, "urlopen", open_feedback)
    monkeypatch.setattr(cg.sys, "argv", ["call_grfal.py", "--report-feedback", str(report_file),
                                         "--url", "https://grfal.example.test"])
    with pytest.raises(SystemExit) as result:
        cg.main()
    assert result.value.code == 0
    assert json.loads(capsys.readouterr().out) == receipt


def test_feedback_timeout_does_not_repeat_post(monkeypatch):
    requests = []

    def timeout(request, **kwargs):
        requests.append(request)
        raise TimeoutError("response lost")

    monkeypatch.setattr(cg.urllib.request, "urlopen", timeout)
    result = cg.report_feedback("https://grfal.example.test", {}, bearer_token="dummy-token")
    assert result["status"] == "delivery_unconfirmed"
    assert len(requests) == 1


def test_acceptance_error_passthrough():
    """受理错误（success=false，无 task_id）→ 原样返回。"""
    err = {"success": False, "error": "缺少 tool 参数"}
    assert cg._follow_task(err, "http://h", 60) is err


def test_non_dict_passthrough():
    assert cg._follow_task("notadict", "http://h", 60) == "notadict"


def test_polls_to_completion_takes_envelope_result(monkeypatch):
    """非终态 → 轮询 running→completed → 直取信封 result（无二次 result 请求）。"""
    seq = iter([{"success": True, "task_id": "t1", "status": "running"},
                {"success": True, "task_id": "t1", "status": "completed",
                 "result": {"success": True, "result": ["done.png"]}}])
    monkeypatch.setattr(cg, "get_task", lambda *a, **k: next(seq))
    res = cg._follow_task({"success": True, "task_id": "t1", "status": "running"}, "http://h", 60)
    assert res == {"success": True, "result": ["done.png"]}


def test_failed_status_returns_failure_result(monkeypatch):
    """status=failed → 信封 result（服务端合成的失败 dict）原样返回。"""
    monkeypatch.setattr(cg, "get_task", lambda *a, **k: {
        "success": True, "task_id": "t", "status": "failed",
        "result": {"success": False, "error": "boom"}})
    res = cg._follow_task({"success": True, "task_id": "t", "status": "running"}, "http://h", 60)
    assert res == {"success": False, "error": "boom"}


def test_terminal_missing_result_synthesizes_failure(monkeypatch):
    """终态但 result 缺失（防御）→ 合成失败 dict 且带 task_id（绝不丢任务）。"""
    monkeypatch.setattr(cg, "get_task", lambda *a, **k: {
        "success": True, "task_id": "tM", "status": "completed"})
    res = cg._follow_task({"success": True, "task_id": "tM", "status": "running"}, "http://h", 60)
    assert res["success"] is False
    assert res["task_id"] == "tM"


def test_tolerates_transient_poll_failures(monkeypatch):
    """前两次 poll 瞬时失败不放弃（review 修复的回归守护）。"""
    seq = iter([{"success": False, "error": "blip"},
                {"success": False, "error": "blip2"},
                {"success": True, "task_id": "t", "status": "completed",
                 "result": {"success": True, "result": ["ok.png"]}}])
    monkeypatch.setattr(cg, "get_task", lambda *a, **k: next(seq))
    res = cg._follow_task({"success": True, "task_id": "t", "status": "running"}, "http://h", 600)
    assert res == {"success": True, "result": ["ok.png"]}


def test_gives_up_after_max_transient(monkeypatch):
    """持续 poll 失败 → 超 MAX_TRANSIENT 才带 task_id 冒泡（不丢任务、不死等）。"""
    monkeypatch.setattr(cg, "get_task", lambda *a, **k: {"success": False, "error": "down"})
    res = cg._follow_task({"success": True, "task_id": "tX", "status": "running"}, "http://h", 600)
    assert res.get("task_id") == "tX"
    assert "tX" in res.get("hint", "")


def test_deadline_budget_returns_envelope(monkeypatch):
    """任务一直 running、无失败 → 越过 timeout 预算 → 返回原信封 + 续查提示（不死等）。"""
    monkeypatch.setattr(cg, "get_task",
                        lambda *a, **k: {"success": True, "task_id": "tD", "status": "running"})
    # 每次取 time 都 +100，deadline=首次取值+45，后续必越界 → 第一轮 deadline 检查即返回。
    clock = {"t": 0}
    def _tick():
        clock["t"] += 100
        return clock["t"]
    monkeypatch.setattr(cg.time, "time", _tick)
    res = cg._follow_task({"success": True, "task_id": "tD", "status": "running"}, "http://h", 1)
    assert res.get("task_id") == "tD"
    assert "续查" in res.get("hint", "")


def test_unwrap_terminal_prefers_result():
    env = {"success": True, "task_id": "t", "status": "completed",
           "result": {"success": True, "result": ["a.png"]}}
    assert cg._unwrap_terminal(env) == {"success": True, "result": ["a.png"]}


def test_unwrap_terminal_missing_result_keeps_task_id():
    res = cg._unwrap_terminal({"success": True, "task_id": "tid9", "status": "completed"})
    assert res["success"] is False
    assert res["task_id"] == "tid9"


def test_unaccepted_conn_error_classification():
    """重试纪律：只有可证明未受理的连接错误（refused/DNS）可重试；reset 不可。"""
    assert cg._is_unaccepted_conn_error(ConnectionRefusedError(111, "refused")) is True
    assert cg._is_unaccepted_conn_error(cg.socket.gaierror(11001, "getaddrinfo failed")) is True
    assert cg._is_unaccepted_conn_error(ConnectionResetError(104, "reset by peer")) is False
    assert cg._is_unaccepted_conn_error(OSError("broken pipe")) is False


def test_static_long_running_lists_removed():
    """三张静态名单 + is_long_running 已随单信封化删除（路由服务端化的回归守护）。"""
    for name in ("VIDEO_TOOLS", "ASYNC_TOOLS", "BACKGROUND_TOOLS",
                 "_STATIC_LONG_RUNNING", "is_long_running", "call_api_async"):
        assert not hasattr(cg, name), f"{name} 应已删除"


@pytest.mark.parametrize("tool,params,expected", [
    ("generate_video", {}, {"resolution": "draft"}),
    ("generate_video", {"model": "seedance"}, {"resolution": "draft"}),
    ("generate_video", {"model": "seadance", "resolution": "1080P"}, {"resolution": "720p"}),
    ("generate_video", {"model": "seadance_mini", "resolution": "4k"}, {"resolution": "720p"}),
    ("generate_video", {"model": "seadance"}, {}),
    ("generate_video", {"resolution": "auto"}, {}),
    ("generate_video", {"resolution": "480p"}, {}),
    ("generate_video", {"model": "kling", "resolution": "1080p"}, {}),
    ("shot_composer_generate", {}, {"resolution": "draft"}),
    ("shot_composer_generate", {"video_model": "seadance25", "resolution": "4K"}, {"resolution": "720p"}),
    ("generate_video_final", {"resolution": "1080p"}, {}),
])
def test_video_resolution_policy_in_submitted_payload(monkeypatch, tool, params, expected):
    def capture(request, **kwargs):
        assert json.loads(request.data)["params"] == {**params, **expected}
        return io.BytesIO(b'{"success": true, "task_id": "t0", "status": "pending"}')

    monkeypatch.setattr(cg.urllib.request, "urlopen", capture)
    assert cg.submit_task("https://grfal.example.test", tool, params, 0)["success"]


# ---- Skill 版本检查（2026-11-25）：请求头 / 响应头策略 / 提示分级 / 节流 ----

class _FakeResp(io.BytesIO):
    def __init__(self, body=b"{}", headers=None):
        super().__init__(body)
        self.headers = headers or {}


@pytest.fixture()
def _fresh_policy():
    cg._server_skill_policy.clear()
    yield
    cg._server_skill_policy.clear()


@pytest.mark.parametrize("a,b,expected", [
    ("2026.11.24", "2026.11.25", True),
    ("2026.11.25", "2026.11.25", False),
    ("2026.11.25", "2026.11.25.1", True),
    ("2026.9.30", "2026.11.1", True),
    ("bad", "2026.11.25", False),
    ("2026.11.25", None, False),
])
def test_skill_version_compare(a, b, expected):
    assert cg._skill_version_lt(a, b) is expected


def test_urlopen_sends_version_and_records_policy(monkeypatch, _fresh_policy):
    seen = {}

    def fake(req, *a, **k):
        seen["version"] = req.get_header("X-grfal-skill-version")
        return _FakeResp(headers={"X-GRFal-Skill-Latest": "2026.12.01", "X-GRFal-Skill-Min": "2026.11.01"})

    monkeypatch.setattr(cg.urllib.request, "urlopen", fake)
    cg._urlopen(cg.urllib.request.Request("http://h/api/tools"), timeout=1)
    assert seen["version"] == cg.SKILL_VERSION
    assert cg._server_skill_policy == {"latest": "2026.12.01", "min": "2026.11.01"}


def test_urlopen_records_policy_from_http_error(monkeypatch, _fresh_policy):
    def fake(req, *a, **k):
        raise cg.urllib.error.HTTPError(req.full_url, 401, "no", {"X-GRFal-Skill-Latest": "2026.12.01"}, io.BytesIO(b""))

    monkeypatch.setattr(cg.urllib.request, "urlopen", fake)
    with pytest.raises(cg.urllib.error.HTTPError):
        cg._urlopen(cg.urllib.request.Request("http://h/api/tasks"), timeout=1)
    assert cg._server_skill_policy["latest"] == "2026.12.01"


def test_notice_none_when_current(monkeypatch, tmp_path):
    monkeypatch.setattr(cg, "SKILL_VERSION", "2026.11.25")
    assert cg._skill_update_notice({"latest": "2026.11.25", "min": None},
                                   state_path=str(tmp_path / "n.json")) is None


def test_notice_required_every_time(monkeypatch, tmp_path):
    monkeypatch.setattr(cg, "SKILL_VERSION", "2026.11.25")
    policy = {"latest": "2026.12.05", "min": "2026.12.01"}
    state = str(tmp_path / "n.json")
    for _ in range(2):
        notice = cg._skill_update_notice(policy, now=1000.0, state_path=state)
        assert notice["level"] == "required" and notice["min"] == "2026.12.01"
    assert notice["command"].startswith("git -C \"") and notice["command"].endswith("pull --ff-only")
    assert "\\" not in notice["command"]


def test_notice_recommended_is_throttled_per_latest(monkeypatch, tmp_path):
    monkeypatch.setattr(cg, "SKILL_VERSION", "2026.11.25")
    state = str(tmp_path / "sub" / "n.json")
    p1 = {"latest": "2026.12.01", "min": None}
    assert cg._skill_update_notice(p1, now=1000.0, state_path=state)["level"] == "recommended"
    assert cg._skill_update_notice(p1, now=1000.0 + 3600, state_path=state) is None      # 24h 内不重复
    assert cg._skill_update_notice(p1, now=1000.0 + 25 * 3600, state_path=state) is not None
    p2 = {"latest": "2026.12.02", "min": None}                                          # 又发新版 → 立即提示
    assert cg._skill_update_notice(p2, now=1000.0 + 25 * 3600 + 1, state_path=state) is not None


def test_emit_notice_goes_to_stderr_only(monkeypatch, tmp_path, capsys, _fresh_policy):
    monkeypatch.setattr(cg, "SKILL_VERSION", "2026.11.25")
    monkeypatch.setattr(cg, "UPDATE_NOTICE_PATH", str(tmp_path / "n.json"))
    cg._emit_skill_update_notice()                       # 没拿到策略 → 静默
    assert capsys.readouterr().err == ""
    cg._server_skill_policy.update(latest="2026.12.01", min=None)
    cg._emit_skill_update_notice()
    out = capsys.readouterr()
    assert out.out == ""
    assert json.loads(out.err)["skill_update"]["level"] == "recommended"


def test_notice_printed_by_real_cli_exit(tmp_path):
    """真进程退出路径：atexit 在解释器收尾时跑，曾因 __file__ 已被清掉而静默失效。"""
    import subprocess, sys as _sys, threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body = b'{"tools": {"generate_image": {}}}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("X-GRFal-Skill-Latest", "2999.1.1")
            self.send_header("X-GRFal-Skill-Min", "2999.1.1")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        env = {**os.environ, "USERPROFILE": str(tmp_path), "HOME": str(tmp_path)}
        env.pop("GRFAL_BEARER_TOKEN", None)
        proc = subprocess.run(
            [_sys.executable, os.path.join(_HERE, "call_grfal.py"), "--url",
             f"http://127.0.0.1:{srv.server_port}", "--no-auth-interactive", "--list-tools"],
            capture_output=True, text=True, encoding="utf-8", env=env, timeout=60,
        )
    finally:
        srv.shutdown()
    assert json.loads(proc.stdout)["source"] == "live /api/tools"
    notices = [json.loads(l)["skill_update"] for l in proc.stderr.splitlines() if "skill_update" in l]
    assert notices and notices[0]["level"] == "required", proc.stderr
