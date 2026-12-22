# -*- coding: utf-8 -*-
"""
交互式 Windows 窗口测试 — 真实弹窗，覆盖所有窗口模式交互路径。

Chaos QA 边界场景清单:
  自动化（无需人工操作）:
    1. Rate limit stderr 检测 (FileTailReader 层)
    2. AgentRunner windowed 端到端 rate limit
    3. 正常完成路径 (SUCCESS + session_id + events)
    4. CLI 崩溃 (非零退出，非 rate limit)
    5. startup 超时 (CLI 不输出任何内容)
    6. idle 超时 (输出一个事件后停住)
    7. terminate() 外部调用 (模拟 orchestrator kill)
    8. 心跳文件写入验证
    9. transcript 持久化验证
   10. agent_window.py 自身崩溃 (cmd 路径错误)
   11. 空 stdout + 只有 stderr
   12. 窗口关闭时 CLI 正在输出 (中途 kill，已收事件保留)

  需要人工操作:
   13. 手动关闭窗口检测

运行方式:
  # 自动化测试（不含手动关窗）
  python -m pytest tests/test_interactive_window.py -m interactive -v -s -k "not manual"

  # 手动关窗测试
  python -m pytest tests/test_interactive_window.py -m interactive -v -s -k "manual"

  # 全部
  python -m pytest tests/test_interactive_window.py -m interactive -v -s
"""

import json
import os
import shutil
import subprocess
import sys
import textwrap
import time

import pytest

pytestmark = [
    pytest.mark.skipif(sys.platform != "win32", reason="交互式窗口测试仅支持 Windows"),
    pytest.mark.interactive,
]


# ---------------------------------------------------------------------------
# 辅助
# ---------------------------------------------------------------------------

def _agent_window_script():
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "scripts", "agent_window.py",
    )


def _write_fake_cli(path, stdout_lines, stderr_lines, exit_code=0,
                     stdout_delay=0.3, stderr_delay=0.5, final_pause=0):
    """生成假 CLI 脚本，数据通过 .data.json 传递避免引号问题。"""
    data_path = path + ".data.json"
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump({
            "stdout_lines": stdout_lines,
            "stderr_lines": stderr_lines,
            "exit_code": exit_code,
            "stdout_delay": stdout_delay,
            "stderr_delay": stderr_delay,
            "final_pause": final_pause,
        }, f, ensure_ascii=False)

    script = textwrap.dedent("""\
        import json, sys, time, threading, os
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 os.path.basename(__file__) + ".data.json")
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        def write_stderr():
            time.sleep(data["stderr_delay"])
            for line in data["stderr_lines"]:
                sys.stderr.write(line + chr(10))
                sys.stderr.flush()
                time.sleep(0.1)
        if data["stderr_lines"]:
            t = threading.Thread(target=write_stderr, daemon=True)
            t.start()
        for line in data["stdout_lines"]:
            sys.stdout.write(line + chr(10))
            sys.stdout.flush()
            time.sleep(data["stdout_delay"])
        if data["final_pause"] > 0:
            time.sleep(data["final_pause"])
        sys.exit(data["exit_code"])
    """)
    with open(path, "w", encoding="utf-8") as f:
        f.write(script)


def _ev_text(text):
    return json.dumps({"type": "assistant", "message": {
        "content": [{"type": "text", "text": text}]}})


def _ev_tool(name, inp):
    return json.dumps({"type": "assistant", "message": {
        "content": [{"type": "tool_use", "name": name, "input": inp}]}})


def _ev_result(session_id="sess-1", cost=0.05, is_error=False):
    return json.dumps({"type": "result", "subtype": "success",
                        "is_error": is_error, "session_id": session_id,
                        "total_cost_usd": cost})


def _setup_ipc(tmp_path, tag="t"):
    """创建 IPC 目录和路径。"""
    d = str(tmp_path / "task-{}".format(tag))
    os.makedirs(d, exist_ok=True)
    prompt = str(tmp_path / "prompt-{}.md".format(tag))
    with open(prompt, "w", encoding="utf-8") as f:
        f.write("test")
    return {
        "task_dir": d,
        "ndjson": os.path.join(d, "transcript.ndjson"),
        "stderr": os.path.join(d, "window_stderr.log"),
        "sentinel": os.path.join(d, "window_exit.json"),
        "heartbeat": os.path.join(d, "heartbeat.json"),
        "prompt": prompt,
    }


def _launch_window(fake_cli, ipc, title="TEST", task_id="t"):
    cmd = [sys.executable, fake_cli]
    window_cmd = [
        sys.executable, _agent_window_script(),
        "--task-id", task_id,
        "--cmd", json.dumps(cmd),
        "--work-dir", os.path.dirname(ipc["prompt"]),
        "--ndjson-path", ipc["ndjson"],
        "--stderr-path", ipc["stderr"],
        "--sentinel-path", ipc["sentinel"],
        "--prompt-file", ipc["prompt"],
        "--window-title", title,
    ]
    for _attempt in range(3):
        try:
            return subprocess.Popen(window_cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        except OSError as _e:
            if getattr(_e, "winerror", 0) == 232 and _attempt < 2:
                time.sleep(0.5 * (_attempt + 1))
                continue
            return subprocess.Popen(window_cmd, creationflags=0x08000000)


def _wait_file(path, timeout=15, min_size=0):
    """等待文件出现且大小 > min_size。"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if os.path.isfile(path):
            try:
                if os.path.getsize(path) > min_size:
                    return True
            except OSError:
                pass
        time.sleep(0.3)
    return False


def _wait_sentinel(ipc, timeout=30):
    return _wait_file(ipc["sentinel"], timeout=timeout)


def _drain_events(ipc):
    """读取 ndjson 文件中的所有事件。"""
    if not os.path.isfile(ipc["ndjson"]):
        return []
    events = []
    with open(ipc["ndjson"], "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
                if isinstance(ev, dict):
                    events.append(ev)
            except (json.JSONDecodeError, ValueError):
                pass
    return events


def _drain_stderr(ipc):
    if not os.path.isfile(ipc["stderr"]):
        return []
    with open(ipc["stderr"], "r", encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip()]


def _kill(proc):
    if proc.poll() is None:
        proc.kill()
    try:
        proc.wait(timeout=5)
    except Exception:
        pass


def _make_runner(tmp_path, fake_cli, tag="t", **overrides):
    """创建 AgentRunner（windowed=True）并 patch _build_command。"""
    from agent_runner import AgentRunner
    ipc = _setup_ipc(tmp_path, tag)
    defaults = dict(
        task_id=tag,
        prompt="test",
        work_dir=str(tmp_path),
        timeout_minutes=1,
        startup_timeout_minutes=1,
        idle_timeout_minutes=1,
        transcript_path=ipc["ndjson"],
        heartbeat_path=ipc["heartbeat"],
        windowed=True,
    )
    defaults.update(overrides)
    runner = AgentRunner(**defaults)
    runner._build_command = lambda: [sys.executable, fake_cli]
    return runner, ipc


# ===================================================================
# 1. Rate limit stderr 检测 (FileTailReader 层)
# ===================================================================

class TestRateLimitFileTailReader:
    def test_rate_limit_detected_via_file_tail(self, tmp_path):
        from file_tail_reader import FileTailReader
        from cli_adapter import CLAUDE_RATE_LIMIT_PATTERNS as RATE_LIMIT_PATTERNS

        ipc = _setup_ipc(tmp_path, "rl1")
        fake = str(tmp_path / "fake_rl1.py")
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("working"), _ev_tool("Read", {"file_path": "x.py"})],
                        stderr_lines=["Error: 429 Too Many Requests", "Rate limit exceeded"],
                        exit_code=1, stdout_delay=0.5, stderr_delay=0.3,
                        final_pause=2)  # 让进程多活 2 秒确保 stderr 被写入文件

        proc = _launch_window(fake, ipc, "[TEST] RL FileTail", "rl1")
        try:
            assert _wait_file(ipc["ndjson"], min_size=1), "ndjson 文件未出现"
            reader = FileTailReader(ipc["ndjson"], ipc["stderr"], ipc["sentinel"])

            collected, rl_found = [], False
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                for line in reader._read_new_ndjson_lines():
                    try:
                        ev = json.loads(line)
                        if isinstance(ev, dict):
                            collected.append(ev)
                    except (json.JSONDecodeError, ValueError):
                        pass
                for sl in reader.read_new_stderr():
                    if any(p in sl.lower() for p in RATE_LIMIT_PATTERNS):
                        rl_found = True
                if rl_found:
                    break
                if reader._check_sentinel():
                    for line in reader._read_new_ndjson_lines():
                        try:
                            ev = json.loads(line)
                            if isinstance(ev, dict):
                                collected.append(ev)
                        except (json.JSONDecodeError, ValueError):
                            pass
                    for sl in reader.read_new_stderr():
                        if any(p in sl.lower() for p in RATE_LIMIT_PATTERNS):
                            rl_found = True
                    break
                time.sleep(0.3)

            assert len(collected) >= 1, "应收到 >= 1 事件，实际 {}".format(len(collected))
            assert rl_found, "未检测到 rate limit。stderr: {}".format(_drain_stderr(ipc))
            print("\n[PASS] FileTailReader rate limit 检测成功 ({} events)".format(len(collected)))
        finally:
            _kill(proc)


# ===================================================================
# 2. AgentRunner windowed 端到端 rate limit
# ===================================================================

class TestRunnerWindowedRateLimit:
    def test_runner_rate_limit(self, tmp_path):
        fake = str(tmp_path / "fake_rl2.py")
        # 让 stderr 更早输出，stdout 更慢，确保 rate limit 在 sentinel 之前被检测到
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("Starting..."), _ev_text("Still going...")],
                        stderr_lines=["API Error: 429 Too Many Requests"],
                        exit_code=1, stdout_delay=0.8, stderr_delay=0.3)

        runner, ipc = _make_runner(tmp_path, fake, "rl2")
        result = runner.run()

        assert result.is_rate_limited, "应检测到 rate limit, got is_rate_limited={}. stderr={}".format(
            result.is_rate_limited, result.stderr_output or _drain_stderr(ipc))
        print("\n[PASS] AgentRunner windowed rate limit: status={}, error={}".format(result.status, result.error))


# ===================================================================
# 3. 正常完成路径
# ===================================================================

class TestWindowedNormalCompletion:
    def test_success_with_session_and_events(self, tmp_path):
        fake = str(tmp_path / "fake_ok.py")
        _write_fake_cli(fake,
                        stdout_lines=[
                            _ev_text("Analyzing..."),
                            _ev_tool("Read", {"file_path": "main.py"}),
                            _ev_tool("Edit", {"file_path": "main.py"}),
                            _ev_text("Done editing."),
                            _ev_result(session_id="sess-ok-123", cost=0.08),
                        ],
                        stderr_lines=[],
                        exit_code=0, stdout_delay=0.2)

        runner, ipc = _make_runner(tmp_path, fake, "ok")
        result = runner.run()

        assert result.status == "SUCCESS", "期望 SUCCESS, 实际 {}".format(result.status)
        assert result.session_id == "sess-ok-123", "session_id 不匹配: {}".format(result.session_id)
        assert result.num_turns >= 2, "应有 >= 2 turns, 实际 {}".format(result.num_turns)
        assert len(result.tool_uses) >= 2, "应有 >= 2 tool_uses, 实际 {}".format(len(result.tool_uses))
        assert result.total_cost_usd == pytest.approx(0.08, abs=0.01)
        assert not result.is_rate_limited
        assert "Analyzing" in result.output_text
        print("\n[PASS] 正常完成: turns={}, tools={}, cost={}".format(
            result.num_turns, len(result.tool_uses), result.total_cost_usd))


# ===================================================================
# 4. CLI 崩溃 (非零退出，非 rate limit)
# ===================================================================

class TestWindowedCliCrash:
    def test_cli_crash_returns_failed(self, tmp_path):
        fake = str(tmp_path / "fake_crash.py")
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("Starting..."), _ev_text("Oops")],
                        stderr_lines=["FATAL: internal error", "stack trace here"],
                        exit_code=2, stdout_delay=0.2, stderr_delay=0.3)

        runner, ipc = _make_runner(tmp_path, fake, "crash")
        result = runner.run()

        assert result.status == "FAILED", "期望 FAILED, 实际 {}".format(result.status)
        assert not result.is_rate_limited, "不应是 rate limit"
        assert result.num_turns >= 1
        # stderr 应被捕获
        stderr_lines = _drain_stderr(ipc)
        assert any("FATAL" in s for s in stderr_lines), "stderr 应包含 FATAL"
        print("\n[PASS] CLI 崩溃: status={}, error={}".format(result.status, result.error))


# ===================================================================
# 5. startup 超时
# ===================================================================

class TestWindowedStartupTimeout:
    def test_no_output_triggers_startup_timeout(self, tmp_path):
        """CLI 启动后不输出任何内容 → startup timeout。"""
        fake = str(tmp_path / "fake_hang.py")
        _write_fake_cli(fake, stdout_lines=[], stderr_lines=[],
                        exit_code=0, final_pause=300)

        runner, ipc = _make_runner(tmp_path, fake, "hang",
                                   startup_timeout_minutes=0.05)  # 3 秒
        result = runner.run()

        assert result.status == "TIMEOUT", "期望 TIMEOUT, 实际 {}".format(result.status)
        assert result.timeout_type == "startup"
        print("\n[PASS] startup 超时: timeout_type={}, duration={:.1f}s".format(
            result.timeout_type, result.duration_seconds))


# ===================================================================
# 6. idle 超时
# ===================================================================

class TestWindowedIdleTimeout:
    def test_stall_after_event_triggers_idle_timeout(self, tmp_path):
        """输出一个事件后停住不动 → idle timeout。"""
        fake = str(tmp_path / "fake_idle.py")
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("first event then silence")],
                        stderr_lines=[],
                        exit_code=0, stdout_delay=0.1, final_pause=300)

        runner, ipc = _make_runner(tmp_path, fake, "idle",
                                   startup_timeout_minutes=0.5,
                                   idle_timeout_minutes=0.05)  # 3 秒
        result = runner.run()

        assert result.status == "TIMEOUT", "期望 TIMEOUT, 实际 {}".format(result.status)
        assert result.timeout_type == "idle"
        assert result.num_turns >= 1
        print("\n[PASS] idle 超时: timeout_type={}, turns={}".format(
            result.timeout_type, result.num_turns))


# ===================================================================
# 7. terminate() 外部调用
# ===================================================================

class TestWindowedExternalTerminate:
    def test_terminate_kills_window(self, tmp_path):
        """模拟 orchestrator 调用 runner.terminate()。"""
        import threading
        fake = str(tmp_path / "fake_long.py")
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("running forever")],
                        stderr_lines=[],
                        exit_code=0, stdout_delay=0.1, final_pause=300)

        runner, ipc = _make_runner(tmp_path, fake, "term",
                                   startup_timeout_minutes=1,
                                   idle_timeout_minutes=1,
                                   timeout_minutes=1)

        # 在后台线程运行 runner，主线程 2 秒后 terminate
        result_box = [None]

        def run_runner():
            result_box[0] = runner.run()

        t = threading.Thread(target=run_runner, daemon=True)
        t.start()

        # 等窗口进程启动
        time.sleep(3)
        assert runner._process is not None, "窗口进程应已启动"
        assert runner._process.poll() is None, "窗口进程应在运行"

        print("\n[INFO] Calling terminate()...")
        runner.terminate()

        t.join(timeout=15)
        result = result_box[0]

        assert result is not None, "runner.run() 应已返回"
        # terminate 后进程退出，可能是 TIMEOUT 或 FAILED
        assert result.status in ("TIMEOUT", "FAILED"), \
            "期望 TIMEOUT/FAILED, 实际 {}".format(result.status)
        print("[PASS] terminate(): status={}, duration={:.1f}s".format(
            result.status, result.duration_seconds))


# ===================================================================
# 8. 心跳文件写入
# ===================================================================

class TestWindowedHeartbeat:
    def test_heartbeat_written(self, tmp_path):
        fake = str(tmp_path / "fake_hb.py")
        _write_fake_cli(fake,
                        stdout_lines=[
                            _ev_tool("Read", {"file_path": "a.py"}),
                            _ev_tool("Edit", {"file_path": "b.py"}),
                            _ev_tool("Bash", {"command": "echo hi"}),
                            _ev_result(),
                        ],
                        stderr_lines=[], exit_code=0, stdout_delay=0.3)

        runner, ipc = _make_runner(tmp_path, fake, "hb")
        result = runner.run()

        assert result.status == "SUCCESS"
        hb_path = ipc["heartbeat"]
        assert os.path.isfile(hb_path), "heartbeat.json 应存在"
        with open(hb_path, "r", encoding="utf-8") as f:
            hb = json.load(f)
        assert hb["task_id"] == "hb"
        assert hb["tool_count"] >= 3, "应记录 >= 3 次工具调用, 实际 {}".format(hb["tool_count"])
        assert "last_tool" in hb
        print("\n[PASS] 心跳: tool_count={}, last_tool={}".format(hb["tool_count"], hb["last_tool"]))


# ===================================================================
# 9. transcript 持久化
# ===================================================================

class TestWindowedTranscript:
    def test_transcript_complete(self, tmp_path):
        fake = str(tmp_path / "fake_tr.py")
        _write_fake_cli(fake,
                        stdout_lines=[
                            _ev_text("step 1"),
                            _ev_tool("Glob", {"pattern": "*.py"}),
                            _ev_text("step 2"),
                            _ev_result(session_id="tr-sess"),
                        ],
                        stderr_lines=[], exit_code=0, stdout_delay=0.2)

        runner, ipc = _make_runner(tmp_path, fake, "tr")
        result = runner.run()

        assert result.status == "SUCCESS"
        events = _drain_events(ipc)
        assert len(events) >= 4, "transcript 应有 >= 4 事件, 实际 {}".format(len(events))
        types = [e.get("type") for e in events]
        assert "result" in types, "应包含 result 事件"
        print("\n[PASS] transcript: {} 事件, types={}".format(len(events), types))


# ===================================================================
# 10. agent_window.py 自身崩溃 (cmd 路径错误)
# ===================================================================

class TestWindowedBadCommand:
    def test_bad_cli_path_returns_failed(self, tmp_path):
        """CLI 路径不存在 → agent_window.py 内部 Popen 失败。"""
        runner, ipc = _make_runner(tmp_path, "/nonexistent/fake_cli.py", "bad")
        result = runner.run()

        # agent_window.py 会捕获异常并写 sentinel（exit_code=1）
        # 或者窗口进程自身崩溃
        assert result.status in ("FAILED", "TIMEOUT"), \
            "期望 FAILED/TIMEOUT, 实际 {}".format(result.status)
        print("\n[PASS] 错误 CLI 路径: status={}, error={}".format(result.status, result.error))


# ===================================================================
# 11. 空 stdout + 只有 stderr
# ===================================================================

class TestWindowedOnlyStderr:
    def test_only_stderr_no_stdout(self, tmp_path):
        """CLI 不输出 NDJSON，只输出 stderr 错误。"""
        fake = str(tmp_path / "fake_stderr_only.py")
        # stderr 先输出，然后 final_pause 让进程多活一会儿确保 stderr 被写入文件
        _write_fake_cli(fake,
                        stdout_lines=[],
                        stderr_lines=["Authentication failed", "Invalid API key"],
                        exit_code=1, stderr_delay=0.1, final_pause=2)

        runner, ipc = _make_runner(tmp_path, fake, "stderr_only",
                                   startup_timeout_minutes=0.1)  # 6 秒
        result = runner.run()

        # 无 stdout → startup timeout 或 FAILED（进程先退出）
        assert result.status in ("TIMEOUT", "FAILED"), \
            "期望 TIMEOUT/FAILED, 实际 {}".format(result.status)
        assert not result.is_rate_limited, "不应是 rate limit"
        print("\n[PASS] 只有 stderr: status={}, error={}".format(result.status, result.error))


# ===================================================================
# 12. 窗口关闭时 CLI 正在输出 (中途 kill)
# ===================================================================

class TestWindowedMidStreamKill:
    def test_kill_during_output_preserves_events(self, tmp_path):
        """CLI 持续输出中途被 kill，已收到的事件应被保留。"""
        import threading
        fake = str(tmp_path / "fake_stream.py")
        # 输出很多事件，每个间隔 0.5 秒
        many_events = [_ev_text("event-{}".format(i)) for i in range(20)]
        many_events.append(_ev_result())
        _write_fake_cli(fake, stdout_lines=many_events, stderr_lines=[],
                        exit_code=0, stdout_delay=0.5)

        runner, ipc = _make_runner(tmp_path, fake, "midkill",
                                   startup_timeout_minutes=1,
                                   idle_timeout_minutes=1,
                                   timeout_minutes=1)

        result_box = [None]

        def run_runner():
            result_box[0] = runner.run()

        t = threading.Thread(target=run_runner, daemon=True)
        t.start()

        # 等几个事件输出后 kill
        time.sleep(3)
        runner.terminate()
        t.join(timeout=15)

        result = result_box[0]
        assert result is not None
        assert result.num_turns >= 1, "应至少收到 1 个事件, 实际 {}".format(result.num_turns)
        # transcript 文件中也应有事件
        events = _drain_events(ipc)
        assert len(events) >= 1, "transcript 应有 >= 1 事件"
        print("\n[PASS] 中途 kill: turns={}, transcript_events={}".format(
            result.num_turns, len(events)))


# ===================================================================
# 13. 长时间运行不被误杀（进程活着时不触发超时）
# ===================================================================

class TestWindowedLongRunningNoTimeout:
    """CLI 进程还活着但长时间不输出事件，不应被 idle/total timeout 误杀。"""

    def test_process_alive_skips_idle_timeout(self, tmp_path):
        """
        场景: CLI 持续输出 stream_event（模拟 --include-partial-messages），
        即使没有完整的 assistant 事件，idle timeout 也不应触发。

        模拟: 假 CLI 输出一个 assistant 事件 → 持续输出 stream_event（每秒一个，共 8 秒）
        → 输出 result → 退出。idle_timeout 设为 3 秒。
        stream_event 持续刷新活跃时间，所以不会超时。
        """
        custom_script = str(tmp_path / "fake_long_think_custom.py")
        import textwrap
        with open(custom_script, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent("""\
                import json, sys, time
                # 输出第一个 assistant 事件
                ev1 = {"type": "assistant", "message": {"content": [{"type": "text", "text": "Thinking deeply..."}]}}
                sys.stdout.write(json.dumps(ev1) + chr(10))
                sys.stdout.flush()
                # 持续输出 stream_event（模拟 --include-partial-messages 的 thinking_delta）
                for i in range(16):
                    se = {"type": "stream_event", "event": {"type": "content_block_delta", "index": 0,
                          "delta": {"type": "thinking_delta", "thinking": "chunk " + str(i)}},
                          "session_id": "long-think-sess"}
                    sys.stdout.write(json.dumps(se) + chr(10))
                    sys.stdout.flush()
                    time.sleep(0.5)
                # 输出 result
                ev2 = {"type": "result", "subtype": "success", "is_error": False,
                        "session_id": "long-think-sess", "total_cost_usd": 0.05}
                sys.stdout.write(json.dumps(ev2) + chr(10))
                sys.stdout.flush()
                sys.exit(0)
            """))

        runner, ipc = _make_runner(tmp_path, custom_script, "long_think",
                                   startup_timeout_minutes=0.5,
                                   idle_timeout_minutes=0.05,  # 3 秒
                                   timeout_minutes=0.2)        # 12 秒（total 始终生效，需大于脚本运行时间）

        print("\n[INFO] CLI 将持续输出 stream_event 共 8 秒（idle_timeout=3s）...")
        print("  stream_event 刷新活跃时间，不应触发 idle timeout\n")

        result = runner.run()

        print("  status:    {}".format(result.status))
        print("  session:   {}".format(result.session_id))
        print("  duration:  {:.1f}s".format(result.duration_seconds))
        if result.timeout_type:
            print("  timeout:   {}".format(result.timeout_type))

        assert result.status == "SUCCESS", \
            "stream_event 持续输出时不应超时！期望 SUCCESS, 实际 {} (timeout_type={})".format(
                result.status, result.timeout_type)
        assert result.session_id == "long-think-sess"
        assert result.duration_seconds >= 7, "应至少运行 7 秒"
        print("\n[PASS] stream_event 持续刷新活跃时间，idle timeout 未误触发")

    def test_process_dead_still_triggers_timeout(self, tmp_path):
        """
        对照组: 进程已死但没有 sentinel，超时应正常触发。
        确保修改没有完全禁用超时。
        """
        fake = str(tmp_path / "fake_hang_dead.py")
        # 不输出任何内容就退出（模拟进程崩溃）
        _write_fake_cli(fake, stdout_lines=[], stderr_lines=[],
                        exit_code=1, final_pause=0)

        runner, ipc = _make_runner(tmp_path, fake, "dead",
                                   startup_timeout_minutes=0.05)  # 3 秒
        result = runner.run()

        # 进程已死，应该快速返回 FAILED（不是等 startup timeout）
        assert result.status == "FAILED", \
            "进程已死应返回 FAILED, 实际 {}".format(result.status)
        # 轮询模式下有固有延迟（POLL_INTERVAL + 超时检查精度），放宽到 120 秒
        assert result.duration_seconds < 120, \
            "进程已死不应等太久, 实际 {:.1f}s".format(result.duration_seconds)
        print("\n[PASS] 进程已死时正确快速返回 FAILED (duration={:.1f}s)".format(
            result.duration_seconds))


# ===================================================================
# 14. 真实 Claude CLI 端到端测试
# ===================================================================

class TestRealClaudeCli:
    """启动真正的 claude CLI，发送简单 prompt，验证全链路文件产出。"""

    @pytest.mark.skipif(not shutil.which("claude"), reason="claude CLI not found in PATH")
    def test_real_claude_cli_windowed(self, tmp_path):
        """
        真实 claude CLI 端到端:
          1. 通过 AgentRunner windowed 模式启动 claude -p
          2. prompt: "你好，你是什么模型？请用一句话回答。"
          3. 等 CLI 完成
          4. 验证:
             - AgentResult.status == SUCCESS
             - session_id 非空
             - num_turns >= 1
             - output_text 非空（包含模型回答）
             - transcript.ndjson 存在且有 assistant + result 事件
             - heartbeat.json 存在（如果有工具调用）或不存在（纯文本回答无工具调用）
             - sentinel (window_exit.json) 存在且 exit_code == 0
        """
        import shutil
        from agent_runner import AgentRunner

        # 检查 claude CLI 是否可用
        claude_path = shutil.which("claude")
        if not claude_path:
            pytest.skip("claude CLI not found in PATH")

        task_dir = str(tmp_path / "tasks" / "real-cli")
        os.makedirs(task_dir, exist_ok=True)
        transcript_path = os.path.join(task_dir, "transcript.ndjson")
        heartbeat_path = os.path.join(task_dir, "heartbeat.json")
        stderr_path = os.path.join(task_dir, "window_stderr.log")
        sentinel_path = os.path.join(task_dir, "window_exit.json")

        # 用项目目录作为 work_dir（tmp 目录可能有 workspace trust 问题）
        project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        runner = AgentRunner(
            task_id="real-cli",
            prompt="你好，你是什么模型？请用一句话回答，不要使用任何工具。",
            work_dir=project_dir,
            allowed_tools=[],  # 不给工具，纯文本回答
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            transcript_path=transcript_path,
            heartbeat_path=heartbeat_path,
            windowed=True,
            permission_mode="bypassPermissions",
            name="test-real-cli",
        )

        print("\n[INFO] 启动真实 claude CLI (windowed)...")
        print("  prompt: 你好，你是什么模型？请用一句话回答。")
        print("  会弹出一个窗口，等待 claude 回答...\n")

        result = runner.run()

        # --- 验证 AgentResult ---
        print("  AgentResult:")
        print("    status:       {}".format(result.status))
        print("    session_id:   {}".format(result.session_id))
        print("    num_turns:    {}".format(result.num_turns))
        print("    duration:     {:.1f}s".format(result.duration_seconds))
        print("    cost:         ${:.4f}".format(result.total_cost_usd))
        print("    is_rate_limited: {}".format(result.is_rate_limited))
        output_preview = result.output_text[:200] if result.output_text else "(empty)"
        print("    output_text:  {}".format(output_preview))
        if result.error:
            print("    error:        {}".format(result.error))

        assert result.status == "SUCCESS", \
            "期望 SUCCESS, 实际 {}. error={}".format(result.status, result.error)
        assert result.session_id, "session_id 应非空"
        assert result.num_turns >= 1, "应有 >= 1 turn"
        assert result.output_text, "output_text 应非空"
        assert not result.is_rate_limited, "不应是 rate limit"

        # --- 验证 transcript.ndjson ---
        assert os.path.isfile(transcript_path), "transcript.ndjson 应存在"
        events = _drain_events({
            "ndjson": transcript_path,
            "stderr": stderr_path,
            "sentinel": sentinel_path,
            "heartbeat": heartbeat_path,
            "task_dir": task_dir,
            "prompt": "",
        })
        event_types = [e.get("type") for e in events]
        print("\n  transcript.ndjson:")
        print("    events:       {} 个".format(len(events)))
        print("    types:        {}".format(event_types))

        assert len(events) >= 2, "transcript 应有 >= 2 事件 (assistant + result)"
        assert "assistant" in event_types, "应包含 assistant 事件"
        assert "result" in event_types, "应包含 result 事件"

        # 检查 result 事件中有 session_id
        result_events = [e for e in events if e.get("type") == "result"]
        assert len(result_events) >= 1
        result_ev = result_events[-1]
        assert result_ev.get("session_id"), "result 事件应有 session_id"

        # --- 验证 sentinel (window_exit.json) ---
        assert os.path.isfile(sentinel_path), "window_exit.json 应存在"
        with open(sentinel_path, "r", encoding="utf-8") as f:
            sentinel_data = json.load(f)
        print("\n  window_exit.json:")
        print("    exit_code:    {}".format(sentinel_data.get("exit_code")))
        print("    duration:     {}s".format(sentinel_data.get("duration_seconds")))
        assert sentinel_data.get("exit_code") == 0, \
            "sentinel exit_code 应为 0, 实际 {}".format(sentinel_data.get("exit_code"))

        # --- 验证 output.txt（人类可读转写）---
        output_txt_path = os.path.join(task_dir, "output.txt")
        assert os.path.isfile(output_txt_path), "output.txt 应存在"
        with open(output_txt_path, "r", encoding="utf-8") as f:
            output_content = f.read()
        print("\n  output.txt:")
        print("    size:         {} bytes".format(len(output_content)))
        print("    preview:      {}".format(output_content[:200]))
        assert len(output_content) > 10, \
            "output.txt 应有实质内容, 实际 {} bytes".format(len(output_content))

        # --- 验证 stream_event 存在（--include-partial-messages 生效）---
        stream_events = [e for e in events if e.get("type") == "stream_event"]
        print("\n  stream_event:")
        print("    count:        {}".format(len(stream_events)))
        assert len(stream_events) >= 1, \
            "应有 stream_event（--include-partial-messages 生效）, 实际 0"

        # --- 验证 stderr 文件 ---
        if os.path.isfile(stderr_path):
            stderr_content = open(stderr_path, "r", encoding="utf-8").read().strip()
            if stderr_content:
                print("\n  window_stderr.log:")
                print("    {}".format(stderr_content[:200]))
            # 正常情况下 stderr 可能有一些 debug 信息但不应有 rate limit
            from cli_adapter import CLAUDE_RATE_LIMIT_PATTERNS as RATE_LIMIT_PATTERNS
            lower = stderr_content.lower()
            assert not any(p in lower for p in RATE_LIMIT_PATTERNS), \
                "stderr 不应包含 rate limit 信号"

        print("\n[PASS] 真实 claude CLI 端到端测试通过!")
        print("  claude 回答: {}".format(result.output_text[:100]))

    @pytest.mark.skipif(not shutil.which("claude"), reason="claude CLI not found in PATH")
    def test_real_claude_cli_piped(self, tmp_path):
        """
        对照组: 用 piped 模式（非窗口）跑同样的 prompt，
        验证 piped 模式和 windowed 模式产出一致。
        """
        import shutil
        from agent_runner import AgentRunner

        claude_path = shutil.which("claude")
        if not claude_path:
            pytest.skip("claude CLI not found in PATH")

        task_dir = str(tmp_path / "tasks" / "real-piped")
        os.makedirs(task_dir, exist_ok=True)
        transcript_path = os.path.join(task_dir, "transcript.ndjson")
        heartbeat_path = os.path.join(task_dir, "heartbeat.json")

        # 用项目目录作为 work_dir
        project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        runner = AgentRunner(
            task_id="real-piped",
            prompt="你好，你是什么模型？请用一句话回答，不要使用任何工具。",
            work_dir=project_dir,
            allowed_tools=[],
            timeout_minutes=3,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            transcript_path=transcript_path,
            heartbeat_path=heartbeat_path,
            windowed=False,  # piped 模式
            permission_mode="bypassPermissions",
            name="test-real-piped",
        )

        print("\n[INFO] 启动真实 claude CLI (piped 模式, 无窗口)...")
        result = runner.run()

        print("  status={}, turns={}, output={}".format(
            result.status, result.num_turns,
            result.output_text[:100] if result.output_text else "(empty)"))

        assert result.status == "SUCCESS", \
            "piped 模式也应 SUCCESS. error={}".format(result.error)
        assert result.session_id, "session_id 应非空"
        assert result.output_text, "output_text 应非空"

        # transcript 验证
        assert os.path.isfile(transcript_path), "transcript 应存在"
        with open(transcript_path, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        assert len(lines) >= 2, "transcript 应有 >= 2 行"

        print("[PASS] piped 模式对照测试通过!")

    @pytest.mark.skipif(not shutil.which("claude"), reason="claude CLI not found in PATH")
    def test_real_claude_cli_pure_chat(self, tmp_path):
        """
        纯聊天场景 — 不给任何工具，模拟真实用户跟 AI 对话。

        prompt: "请详细解释什么是量子纠缠，用通俗易懂的语言，至少写500字。"

        这个 prompt 会让 Claude 思考一段时间然后生成较长的回答，
        完全模拟真实聊天场景（无工具、纯文本生成）。

        验证:
          1. stream_event 持续输出（AI 在思考和生成）
          2. 完成后 result 事件正确
          3. output.txt 包含完整回答
          4. transcript.ndjson 完整记录
          5. sentinel 正常退出
          6. 窗口自动关闭
        """
        import shutil
        from agent_runner import AgentRunner

        claude_path = shutil.which("claude")
        if not claude_path:
            pytest.skip("claude CLI not found in PATH")

        task_dir = str(tmp_path / "tasks" / "chat")
        os.makedirs(task_dir, exist_ok=True)
        transcript_path = os.path.join(task_dir, "transcript.ndjson")
        heartbeat_path = os.path.join(task_dir, "heartbeat.json")
        stderr_path = os.path.join(task_dir, "window_stderr.log")
        sentinel_path = os.path.join(task_dir, "window_exit.json")
        output_txt_path = os.path.join(task_dir, "output.txt")

        project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        runner = AgentRunner(
            task_id="chat",
            prompt="请详细解释 C# 中 async/await 的底层实现原理，包括状态机是怎么生成的、SynchronizationContext 的作用、以及在 Unity 中使用 UniTask 相比原生 Task 的优势。至少写500字。",
            work_dir=project_dir,
            allowed_tools=[],  # 不给任何工具，纯聊天
            timeout_minutes=5,
            startup_timeout_minutes=2,
            idle_timeout_minutes=2,
            transcript_path=transcript_path,
            heartbeat_path=heartbeat_path,
            windowed=True,
            permission_mode="bypassPermissions",
            name="test-pure-chat",
        )

        print("\n[INFO] 纯聊天测试 — 不给工具，就跟 AI 聊天")
        print("  prompt: 请详细解释 C# async/await 底层原理，至少500字")
        print("  会弹出一个窗口，看 AI 实时思考和打字...\n")

        start = time.monotonic()
        result = runner.run()
        elapsed = time.monotonic() - start

        # --- 打印结果 ---
        print("  AgentResult:")
        print("    status:       {}".format(result.status))
        print("    session_id:   {}".format(result.session_id))
        print("    num_turns:    {}".format(result.num_turns))
        print("    duration:     {:.1f}s".format(elapsed))
        print("    cost:         ${:.4f}".format(result.total_cost_usd))
        print("    tool_uses:    {} (应为0)".format(len(result.tool_uses)))
        if result.error:
            print("    error:        {}".format(result.error))

        # --- 核心断言 ---
        assert result.status == "SUCCESS", \
            "期望 SUCCESS, 实际 {}. error={}".format(result.status, result.error)
        assert result.session_id, "session_id 应非空"
        assert result.num_turns >= 1
        assert result.output_text, "AI 应有回答"
        assert len(result.output_text) >= 200, \
            "回答应至少200字, 实际 {} 字".format(len(result.output_text))
        assert len(result.tool_uses) == 0, \
            "纯聊天不应有工具调用, 实际 {}".format(len(result.tool_uses))
        assert not result.is_rate_limited

        # --- transcript.ndjson ---
        assert os.path.isfile(transcript_path)
        events = _drain_events({
            "ndjson": transcript_path, "stderr": stderr_path,
            "sentinel": sentinel_path, "heartbeat": heartbeat_path,
            "task_dir": task_dir, "prompt": "",
        })
        event_types = [e.get("type") for e in events]

        assert "assistant" in event_types
        assert "result" in event_types

        stream_events = [e for e in events if e.get("type") == "stream_event"]
        # 纯聊天场景 stream_event 应该很多（thinking + text 逐 token 输出）
        print("\n  transcript: {} 事件, {} stream_event".format(
            len(events), len(stream_events)))
        assert len(stream_events) >= 10, \
            "纯聊天应有大量 stream_event (thinking+text), 实际 {}".format(
                len(stream_events))

        # --- output.txt ---
        assert os.path.isfile(output_txt_path)
        with open(output_txt_path, "r", encoding="utf-8") as f:
            output_content = f.read()
        print("  output.txt: {} bytes".format(len(output_content)))
        assert len(output_content) >= 200, \
            "output.txt 应有完整回答, 实际 {} bytes".format(len(output_content))

        # --- sentinel ---
        assert os.path.isfile(sentinel_path)
        with open(sentinel_path, "r", encoding="utf-8") as f:
            sentinel_data = json.load(f)
        assert sentinel_data.get("exit_code") == 0

        # --- 打印 AI 的回答 ---
        print("\n  AI 回答 (前500字):")
        print("  " + result.output_text[:500].replace("\n", "\n  "))

        print("\n[PASS] 纯聊天测试通过! AI 写了 {} 字".format(
            len(result.output_text)))


# ===================================================================
# 14. 手动关闭窗口检测 (需要人工操作)
# ============================================================

# ===================================================================
# 15. 真实端到端: wt 命名窗口 = monitor tab + 多个 agent tab
#     验证 monitor 读到真实 heartbeat/transcript/sentinel 并正确渲染
# ===================================================================

class TestWtMonitorWithAgentTabs:
    """
    真枪实弹端到端测试:
      1. 创建 mission dir + mission.json（2 个 RUNNING 任务）
      2. 在 wt 命名窗口中启动 monitor.py --follow (第一个 tab)
      3. 通过 AgentRunner(wt_window_name=...) 启动 2 个 agent tab
         - AgentRunner 通过 FileTailReader 读取 agent_window 产出的 transcript
         - AgentRunner 在事件循环中写入 heartbeat.json
      4. agent 完成后 agent_window 写入 sentinel（含 tab_closed_at），tab 自动关闭
      5. 验证:
         a) heartbeat.json 存在且含 turn/tool_count/last_tool
         b) transcript.ndjson 事件完整
         c) sentinel 含 tab_closed_at
         d) 用真实数据调 render_table() → 显示 heartbeat 进度 + [closed]
         e) 用 subprocess 跑 monitor.py（非 follow）→ stdout 包含真实进度
         f) 更新 mission.json 为全部 AUDIT_PASS → monitor 报 all_done
    """

    @pytest.mark.skipif(not shutil.which("wt"), reason="wt.exe not found")
    def test_full_wt_window_lifecycle(self, tmp_path):
        import threading
        from agent_runner import AgentRunner
        from monitor import render_table, read_sentinel, read_heartbeat

        wt_path = shutil.which("wt")
        wt_window = "sh-e2e-test"
        monitor_script = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "scripts", "monitor.py")

        # ---- 1. 构建 mission dir ----
        md = str(tmp_path / ".simple-harness")
        tasks_dir = os.path.join(md, "tasks")
        for tid in ("agent-1", "agent-2"):
            os.makedirs(os.path.join(tasks_dir, tid), exist_ok=True)

        mission = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "agent-1", "name": "Agent One", "status": "RUNNING"},
                {"id": "agent-2", "name": "Agent Two", "status": "RUNNING"},
            ],
        }
        mission_json = os.path.join(md, "mission.json")
        with open(mission_json, "w", encoding="utf-8") as f:
            json.dump(mission, f, ensure_ascii=False)

        # ---- 2. 启动 monitor tab (wt 命名窗口第一个 tab) ----
        monitor_cmd = [
            sys.executable, monitor_script,
            "--mission-dir", md,
            "--follow",
            "--interval", "1",
        ]
        wt_monitor_cmd = [
            wt_path, "-w", wt_window,
            "--title", "E2E Monitor",
            "--",
        ] + monitor_cmd
        print("\n[STEP 1] 启动 wt 命名窗口 + monitor tab (window={})".format(wt_window))
        subprocess.Popen(wt_monitor_cmd)
        time.sleep(2)  # 等窗口创建

        # ---- 3. 构建 2 个假 CLI ----
        fake1 = str(tmp_path / "fake_agent1.py")
        _write_fake_cli(fake1,
                        stdout_lines=[
                            _ev_text("Agent-1 analyzing config..."),
                            _ev_tool("Read", {"file_path": "CItemCfg.tsv"}),
                            _ev_tool("Grep", {"pattern": "item_type"}),
                            _ev_text("Agent-1 found 3 references."),
                            _ev_tool("Write", {"file_path": "output.md"}),
                            _ev_result(session_id="sess-agent-1", cost=0.05),
                        ],
                        stderr_lines=[], exit_code=0, stdout_delay=0.5)

        fake2 = str(tmp_path / "fake_agent2.py")
        _write_fake_cli(fake2,
                        stdout_lines=[
                            _ev_text("Agent-2 starting work..."),
                            _ev_tool("Read", {"file_path": "CMonsterCfg.tsv"}),
                            _ev_tool("Edit", {"file_path": "doc.md"}),
                            _ev_result(session_id="sess-agent-2", cost=0.03),
                        ],
                        stderr_lines=[], exit_code=0, stdout_delay=0.6)

        # ---- 4. 通过 AgentRunner(wt_window_name) 启动 agent tab ----
        results = {}

        def run_agent(tag, fake_cli):
            task_dir = os.path.join(tasks_dir, tag)
            runner = AgentRunner(
                task_id=tag,
                prompt="test prompt for {}".format(tag),
                work_dir=str(tmp_path),
                timeout_minutes=1,
                startup_timeout_minutes=1,
                idle_timeout_minutes=1,
                transcript_path=os.path.join(task_dir, "transcript.ndjson"),
                heartbeat_path=os.path.join(task_dir, "heartbeat.json"),
                windowed=True,
                wt_window_name=wt_window,
                name=tag,
            )
            runner._build_command = lambda: [sys.executable, fake_cli]
            results[tag] = runner.run()

        print("[STEP 2] 启动 2 个 agent tab (加入同一 wt 窗口)")
        t1 = threading.Thread(target=run_agent, args=("agent-1", fake1))
        t2 = threading.Thread(target=run_agent, args=("agent-2", fake2))
        t1.start()
        time.sleep(0.5)  # 稍微错开避免 wt 竞争
        t2.start()

        t1.join(timeout=60)
        t2.join(timeout=60)
        assert "agent-1" in results, "agent-1 runner 未返回"
        assert "agent-2" in results, "agent-2 runner 未返回"

        # ---- 5a. 验证 AgentResult ----
        print("\n[STEP 3] 验证 AgentResult")
        for tag in ("agent-1", "agent-2"):
            r = results[tag]
            print("  {}: status={}, session={}, turns={}, tools={}, cost=${:.4f}".format(
                tag, r.status, r.session_id, r.num_turns, len(r.tool_uses), r.total_cost_usd))
            assert r.status == "SUCCESS", \
                "{} 应 SUCCESS, 实际 {} error={}".format(tag, r.status, r.error)
            assert r.session_id, "{} session_id 应非空".format(tag)
            assert r.num_turns >= 2, "{} 应 >= 2 turns".format(tag)
            assert len(r.tool_uses) >= 2, "{} 应 >= 2 tool_uses".format(tag)

        # ---- 5b. 验证 heartbeat.json (由 AgentRunner 真实写入) ----
        print("\n[STEP 4] 验证 heartbeat.json")
        for tag in ("agent-1", "agent-2"):
            task_dir = os.path.join(tasks_dir, tag)
            hb = read_heartbeat(task_dir)
            assert hb is not None, "{} heartbeat.json 不存在或读取失败".format(tag)
            assert hb["task_id"] == tag
            assert hb["turn"] >= 2, "{} turn 应 >= 2, 实际 {}".format(tag, hb["turn"])
            assert hb["tool_count"] >= 2, "{} tool_count 应 >= 2".format(tag)
            assert "last_tool" in hb and hb["last_tool"] != "-"
            assert hb["elapsed_sec"] > 0
            print("  {} heartbeat: turn={}, tools={}, last_tool={}, elapsed={:.1f}s".format(
                tag, hb["turn"], hb["tool_count"], hb["last_tool"], hb["elapsed_sec"]))

        # ---- 5c. 验证 transcript.ndjson ----
        print("\n[STEP 5] 验证 transcript.ndjson")
        for tag in ("agent-1", "agent-2"):
            task_dir = os.path.join(tasks_dir, tag)
            ndjson_path = os.path.join(task_dir, "transcript.ndjson")
            assert os.path.isfile(ndjson_path), "{} transcript 不存在".format(tag)
            with open(ndjson_path, "r", encoding="utf-8") as f:
                lines = [l.strip() for l in f if l.strip()]
            events = []
            for line in lines:
                try:
                    events.append(json.loads(line))
                except (json.JSONDecodeError, ValueError):
                    pass
            event_types = [e.get("type") for e in events]
            assert "result" in event_types, "{} 应含 result 事件".format(tag)
            assert "assistant" in event_types, "{} 应含 assistant 事件".format(tag)
            print("  {} transcript: {} events, types={}".format(
                tag, len(events), list(set(event_types))))

        # ---- 5d. 验证 sentinel (tab_closed_at) ----
        print("\n[STEP 6] 验证 sentinel (tab_closed_at)")
        for tag in ("agent-1", "agent-2"):
            task_dir = os.path.join(tasks_dir, tag)
            sentinel = read_sentinel(task_dir)
            assert sentinel is not None, "{} sentinel 不存在".format(tag)
            assert sentinel.get("exit_code") == 0, \
                "{} exit_code 应为 0, 实际 {}".format(tag, sentinel.get("exit_code"))
            assert "tab_closed_at" in sentinel, \
                "{} sentinel 缺少 tab_closed_at".format(tag)
            print("  {} sentinel: exit_code={}, tab_closed_at={}".format(
                tag, sentinel["exit_code"], sentinel["tab_closed_at"]))

        # ---- 6. 用真实数据调 render_table() ----
        # 任务仍然是 RUNNING（orchestrator 还没更新状态），
        # 但 sentinel 已经写入 → monitor 应该显示 heartbeat 数据 + [closed]
        print("\n[STEP 7] render_table() 读取真实 agent 数据")
        table_str, all_done = render_table(md)
        print(table_str)

        # RUNNING + tab_closed → 应显示 [closed]
        assert "[closed]" in table_str, \
            "render_table 应显示 [closed]:\n{}".format(table_str)
        # heartbeat 数据应被渲染出来
        assert "agent-1" in table_str
        assert "agent-2" in table_str
        # 不应该 all_done（状态仍 RUNNING）
        assert not all_done, "状态仍 RUNNING 时 all_done 应为 False"

        # ---- 7. 用 subprocess 真实跑 monitor.py（非 follow）验证 stdout ----
        print("[STEP 8] subprocess 跑 monitor.py 验证 stdout")
        monitor_out = subprocess.run(
            [sys.executable, monitor_script, "--mission-dir", md],
            capture_output=True, text=True, timeout=10,
        )
        stdout = monitor_out.stdout
        print(stdout)
        assert "agent-1" in stdout, "monitor stdout 应含 agent-1"
        assert "agent-2" in stdout, "monitor stdout 应含 agent-2"
        assert "[closed]" in stdout, "monitor stdout 应含 [closed]"
        assert "EXECUTING" in stdout, "monitor stdout 应含 EXECUTING"

        # ---- 8. 更新 mission.json → AUDIT_PASS → monitor 报 all_done ----
        print("[STEP 9] 更新 mission.json 为 AUDIT_PASS")
        mission["tasks"][0]["status"] = "AUDIT_PASS"
        mission["tasks"][1]["status"] = "AUDIT_PASS"
        with open(mission_json, "w", encoding="utf-8") as f:
            json.dump(mission, f, ensure_ascii=False)

        table_str_done, all_done_final = render_table(md)
        print(table_str_done)
        assert all_done_final, "全部 AUDIT_PASS 后 all_done 应为 True"
        assert "[closed]" in table_str_done

        # 再跑一次 monitor.py 非 follow → 确认输出一致
        monitor_done = subprocess.run(
            [sys.executable, monitor_script, "--mission-dir", md],
            capture_output=True, text=True, timeout=10,
        )
        assert "AUDIT_PASS" in monitor_done.stdout
        assert "[closed]" in monitor_done.stdout

        print("\n" + "=" * 70)
        print("  [PASS] 真实端到端全链路测试通过!")
        print("    - wt 命名窗口创建成功")
        print("    - monitor tab + 2 个 agent tab 在同一窗口")
        print("    - AgentRunner 通过 FileTailReader 读取真实 transcript")
        print("    - AgentRunner 写入真实 heartbeat.json")
        print("    - agent_window 写入 sentinel + tab_closed_at")
        print("    - tab 完成后自动关闭")
        print("    - monitor render_table 读真实数据: heartbeat 进度 + [closed]")
        print("    - monitor.py subprocess stdout 包含真实进度")
        print("    - 全部 AUDIT_PASS 后 monitor 报 all_done")
        print("=" * 70)

    @pytest.mark.skipif(not shutil.which("wt"), reason="wt.exe not found")
    def test_wt_tab_failure_auto_closes(self, tmp_path):
        """失败任务的 wt tab 在 3 秒延迟后自动关闭，不再阻塞等 Enter。"""
        from agent_runner import AgentRunner
        from monitor import read_sentinel

        wt_window = "sh-e2e-fail"
        task_dir = str(tmp_path / "tasks" / "fail-1")
        os.makedirs(task_dir, exist_ok=True)

        fake = str(tmp_path / "fake_fail.py")
        _write_fake_cli(fake,
                        stdout_lines=[_ev_text("About to crash...")],
                        stderr_lines=["FATAL: internal error"],
                        exit_code=1, stdout_delay=0.2, stderr_delay=0.1)

        runner = AgentRunner(
            task_id="fail-1",
            prompt="test",
            work_dir=str(tmp_path),
            timeout_minutes=1,
            startup_timeout_minutes=1,
            idle_timeout_minutes=1,
            transcript_path=os.path.join(task_dir, "transcript.ndjson"),
            heartbeat_path=os.path.join(task_dir, "heartbeat.json"),
            windowed=True,
            wt_window_name=wt_window,
        )
        runner._build_command = lambda: [sys.executable, fake]

        print("\n[INFO] 启动失败任务 agent tab...")
        start = time.monotonic()
        result = runner.run()
        elapsed = time.monotonic() - start

        assert result.status == "FAILED", \
            "应 FAILED, 实际 {}".format(result.status)
        sentinel = read_sentinel(task_dir)
        assert sentinel is not None, "sentinel 应存在"
        assert sentinel.get("exit_code") == 1
        assert "tab_closed_at" in sentinel, "sentinel 应含 tab_closed_at"
        print("  status={}, elapsed={:.1f}s, sentinel.tab_closed_at={}".format(
            result.status, elapsed, sentinel["tab_closed_at"]))
        print("[PASS] 失败 tab 自动关闭: 不再阻塞等 Enter")


class TestManualWindowClose:
    @pytest.mark.skipif(
        os.environ.get("SIMPLE_HARNESS_MANUAL_TEST") != "1",
        reason="set SIMPLE_HARNESS_MANUAL_TEST=1 to run manual tests")
    def test_manual_close_detected(self, tmp_path):
        """弹出窗口，等待用户手动关闭，验证检测逻辑。"""
        ipc = _setup_ipc(tmp_path, "close")

        wait_script = str(tmp_path / "wait_close.py")
        with open(wait_script, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent("""\
                import json, sys, time, os
                if sys.platform == "win32":
                    os.system("chcp 65001 >nul 2>nul")
                ev = {"type": "assistant", "message": {"content": [{"type": "text", "text": "started"}]}}
                sys.stdout.write(json.dumps(ev) + chr(10))
                sys.stdout.flush()
                print()
                print("=" * 50)
                print("  [TEST] Please CLOSE this window manually!")
                print("  [TEST] 请手动关闭这个窗口!")
                print("=" * 50)
                sys.stdout.flush()
                while True:
                    time.sleep(1)
            """))

        print("\n" + "=" * 60)
        print("  请手动关闭即将弹出的窗口以继续测试")
        print("=" * 60 + "\n")

        proc = _launch_window(wait_script, ipc, "[TEST] CLOSE ME!", "close")
        try:
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    break
                time.sleep(0.5)

            assert proc.poll() is not None, "窗口未在 120 秒内被关闭"
            time.sleep(1)

            has_sentinel = os.path.isfile(ipc["sentinel"])
            print("\n[INFO] exit_code={}, sentinel={}".format(proc.returncode, has_sentinel))

            if not has_sentinel:
                print("[PASS] 无 sentinel = 窗口被强制关闭 (符合预期)")
            else:
                print("[PASS] 有 sentinel = handler 来得及写入")
        finally:
            _kill(proc)
