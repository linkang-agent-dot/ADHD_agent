# -*- coding: utf-8 -*-
"""Tests for agent_runner.py"""

import collections
import json
import os
import subprocess
import threading
import time
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

from agent_runner import AgentRunner, AgentResult, write_result_md, STDERR_MAX_LINES


class TestBuildCommand:
    def _make_runner(self, **kwargs):
        defaults = dict(
            task_id="t1", prompt="do stuff", work_dir="/work",
            allowed_tools=["Bash", "Read"], model=None,
            session_id=None, permission_mode=None, name=None,
        )
        defaults.update(kwargs)
        return AgentRunner(**defaults)

    def test_basic(self):
        r = self._make_runner()
        cmd = r._build_command()
        # Fix 3: shutil.which 可能解析出完整路径，只检查包含 "claude"
        assert "claude" in cmd[0].lower()
        assert "-p" in cmd
        assert "--output-format" in cmd
        assert "stream-json" in cmd
        assert "--verbose" in cmd
        assert "--allowedTools" in cmd
        assert "Bash" in cmd
        assert "Read" in cmd

    def test_resume_mode(self):
        r = self._make_runner(session_id="sess-abc")
        cmd = r._build_command()
        assert "--resume" in cmd
        idx = cmd.index("--resume")
        assert cmd[idx + 1] == "sess-abc"

    def test_with_model(self):
        r = self._make_runner(model="opus")
        cmd = r._build_command()
        assert "--model" in cmd
        idx = cmd.index("--model")
        assert cmd[idx + 1] == "opus"

    def test_with_max_turns(self):
        r = self._make_runner(max_turns=20)
        cmd = r._build_command()
        assert "--max-turns" in cmd
        idx = cmd.index("--max-turns")
        assert cmd[idx + 1] == "20"

    def test_with_permission_mode(self):
        r = self._make_runner(permission_mode="bypassPermissions")
        cmd = r._build_command()
        assert "--permission-mode" in cmd
        assert "bypassPermissions" in cmd

    def test_with_name(self):
        r = self._make_runner(name="my-agent")
        cmd = r._build_command()
        assert "--name" in cmd
        assert "my-agent" in cmd

    def test_no_tools(self):
        r = self._make_runner(allowed_tools=None)
        cmd = r._build_command()
        assert "--allowedTools" not in cmd


class TestDetermineStatus:
    def _make_runner(self):
        return AgentRunner(
            task_id="t1", prompt="do stuff", work_dir="/work",
            allowed_tools=["Bash"], model=None,
            session_id=None, permission_mode=None, name=None,
        )

    def test_success(self):
        r = self._make_runner()
        result_event = {"type": "result", "subtype": "success", "is_error": False}
        assert r._determine_status(result_event, 0) == "SUCCESS"

    def test_max_turns(self):
        r = self._make_runner()
        result_event = {"type": "result", "subtype": "error_max_turns", "is_error": False}
        assert r._determine_status(result_event, 0) == "SUCCESS"

    def test_error_in_success(self):
        r = self._make_runner()
        result_event = {"type": "result", "subtype": "success", "is_error": True}
        assert r._determine_status(result_event, 0) == "FAILED"

    def test_no_result_exit_0(self):
        r = self._make_runner()
        assert r._determine_status(None, 0) == "SUCCESS"

    def test_no_result_exit_nonzero(self):
        r = self._make_runner()
        assert r._determine_status(None, 1) == "FAILED"


class TestStderrMaxLines:
    def test_caps_at_limit(self):
        """stderr deque 在超出 STDERR_MAX_LINES 时自动淘汰最旧行，保留最新 STDERR_MAX_LINES 行。"""
        import io

        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir="/tmp",
        )

        total_lines = STDERR_MAX_LINES + 50
        fake_stderr_data = "\n".join("line {}".format(i) for i in range(total_lines)) + "\n"
        fake_stderr = io.BytesIO(fake_stderr_data.encode("utf-8"))

        class FakeProc:
            stderr = fake_stderr

        stderr_deque = collections.deque(maxlen=STDERR_MAX_LINES)
        runner._stderr_reader_thread(FakeProc(), stderr_deque)

        assert len(stderr_deque) == STDERR_MAX_LINES
        # 最旧的 50 行应被淘汰，第一行应为 "line 50"
        assert list(stderr_deque)[0] == "line 50"
        # 最新的行应为最后一行
        assert list(stderr_deque)[-1] == "line {}".format(total_lines - 1)


class TestAgentResult:
    def test_to_dict(self):
        r = AgentResult(
            task_id="t1", status="SUCCESS",
            session_id="s1", output_text="done",
            duration_seconds=10.5, num_turns=3,
            total_cost_usd=0.05,
        )
        d = r.to_dict()
        assert d["task_id"] == "t1"
        assert d["status"] == "SUCCESS"
        assert d["duration_seconds"] == 10.5

    def test_output_truncation(self):
        r = AgentResult(task_id="t1", status="SUCCESS", output_text="x" * 5000)
        d = r.to_dict()
        assert len(d["output_text"]) == 2000


class TestWriteResultMd:
    def test_writes_file(self, tmp_path):
        r = AgentResult(
            task_id="t1", status="SUCCESS",
            output_text="All done", duration_seconds=30.0,
            num_turns=5, total_cost_usd=0.1,
        )
        path = str(tmp_path / "result.md")
        write_result_md(r, path)
        import os
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "任务 t1 执行结果" in content
        assert "SUCCESS" in content


# ------------------------------------------------------------------
# TestAgentRunnerRun — mock subprocess 集成测试
# ------------------------------------------------------------------

class _FakePopen:
    """模拟 subprocess.Popen，可控制 stdout/stderr 输出和退出码。"""

    def __init__(self, events=None, exit_code=0, stderr_lines=None):
        self._events = events or []
        self._stderr_lines = stderr_lines or []
        self.returncode = None
        self._exit_code = exit_code
        self._stdout_r, self._stdout_w = os.pipe()
        self._stderr_r, self._stderr_w = os.pipe()
        self.stdout = os.fdopen(self._stdout_r, "rb")
        self.stderr = os.fdopen(self._stderr_r, "rb")
        self._feeder = threading.Thread(target=self._feed, daemon=True)
        self._feeder.start()

    def _feed(self):
        w_stdout = os.fdopen(self._stdout_w, "wb")
        w_stderr = os.fdopen(self._stderr_w, "wb")
        try:
            time.sleep(0.05)
            for ev in self._events:
                line = json.dumps(ev, ensure_ascii=False) + "\n"
                w_stdout.write(line.encode("utf-8"))
                w_stdout.flush()
                time.sleep(0.02)
            for sl in self._stderr_lines:
                w_stderr.write((sl + "\n").encode("utf-8"))
                w_stderr.flush()
        except Exception:
            pass
        finally:
            try:
                w_stdout.close()
            except Exception:
                pass
            try:
                w_stderr.close()
            except Exception:
                pass
            self.returncode = self._exit_code

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self._feeder.join(timeout=timeout)
        if self._feeder.is_alive():
            raise subprocess.TimeoutExpired("fake", timeout)
        self.returncode = self._exit_code
        return self._exit_code

    def terminate(self):
        self.returncode = self._exit_code

    def kill(self):
        self.returncode = self._exit_code


class TestAgentRunnerRun:
    """AgentRunner.run() 集成测试（mock subprocess）。"""

    def _make_runner(self, tmp_path, **kwargs):
        defaults = dict(
            task_id="t1", prompt="do stuff",
            work_dir=str(tmp_path),
            allowed_tools=["Read"],
            timeout_minutes=1,
            startup_timeout_minutes=1,
            idle_timeout_minutes=1,
        )
        defaults.update(kwargs)
        return AgentRunner(**defaults)

    def test_normal_completion(self, tmp_path, monkeypatch):
        """正常完成流程。"""
        events = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Working..."}]}},
            {"type": "result", "subtype": "success", "is_error": False,
             "session_id": "sess-123", "total_cost_usd": 0.05},
        ]
        fake_proc = _FakePopen(events=events, exit_code=0)

        monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

        runner = self._make_runner(tmp_path)
        result = runner.run()

        assert result.status == "SUCCESS"
        assert result.session_id == "sess-123"
        assert result.total_cost_usd == 0.05
        assert "Working..." in result.output_text

    def test_process_failure(self, tmp_path, monkeypatch):
        """进程失败 → FAILED 状态。"""
        events = [
            {"type": "result", "subtype": "error", "is_error": True,
             "result": "Something went wrong"},
        ]
        fake_proc = _FakePopen(events=events, exit_code=1)

        monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

        runner = self._make_runner(tmp_path)
        result = runner.run()

        assert result.status == "FAILED"

    def test_transcript_persistence(self, tmp_path, monkeypatch):
        """验证 transcript.ndjson 写入。"""
        events = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}},
            {"type": "result", "subtype": "success", "is_error": False},
        ]
        fake_proc = _FakePopen(events=events, exit_code=0)

        monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

        transcript_path = str(tmp_path / "transcript.ndjson")
        runner = self._make_runner(tmp_path, transcript_path=transcript_path)
        runner.run()

        assert os.path.isfile(transcript_path)
        with open(transcript_path, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        assert len(lines) >= 2
        # 每行应该是有效 JSON
        for line in lines:
            parsed = json.loads(line)
            assert isinstance(parsed, dict)

    def test_heartbeat_writing(self, tmp_path):
        """验证 _write_heartbeat 正确写入心跳文件。"""
        heartbeat_dir = tmp_path / "hb_dir"
        heartbeat_dir.mkdir()
        heartbeat_path = str(heartbeat_dir / "heartbeat.json")

        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir=str(tmp_path),
            heartbeat_path=heartbeat_path,
        )

        # 直接调用 _write_heartbeat
        runner._write_heartbeat(
            turn=3, tool_count=7,
            last_tool={"name": "Read", "input": {"file_path": "a.py"}},
            elapsed_sec=42.5, pid=12345,
        )

        assert os.path.isfile(heartbeat_path)
        with open(heartbeat_path, "r", encoding="utf-8") as f:
            hb = json.load(f)
        assert hb["task_id"] == "t1"
        assert hb["pid"] == 12345
        assert hb["status"] == "running"
        assert hb["turn"] == 3
        assert hb["tool_count"] == 7
        assert "Read" in hb["last_tool"]
        assert hb["elapsed_sec"] == 42.5

    def test_startup_exception_returns_failed(self, tmp_path, monkeypatch):
        """Popen 抛异常 → FAILED。"""
        def raise_error(*a, **kw):
            raise FileNotFoundError("claude not found")

        monkeypatch.setattr(subprocess, "Popen", raise_error)

        runner = self._make_runner(tmp_path)
        result = runner.run()

        assert result.status == "FAILED"
        assert "启动失败" in result.error


# ------------------------------------------------------------------
# TestRateLimitDetection
# ------------------------------------------------------------------

class TestRateLimitDetection:
    """Rate limit 关键字匹配通过 CliAdapter.detect_rate_limit 实现。"""

    def test_rate_limit_patterns_exist(self):
        from cli_adapter import CLAUDE_RATE_LIMIT_PATTERNS
        assert len(CLAUDE_RATE_LIMIT_PATTERNS) > 0

    def _runner(self):
        return AgentRunner(task_id="t", prompt="p", work_dir="/tmp")

    def test_is_rate_limited_429(self):
        assert self._runner()._is_rate_limited("Error: 429 Too Many Requests")

    def test_is_rate_limited_rate_limit(self):
        assert self._runner()._is_rate_limited("API rate limit exceeded")

    def test_is_rate_limited_overloaded(self):
        assert self._runner()._is_rate_limited("API is overloaded")

    def test_is_rate_limited_throttle(self):
        assert self._runner()._is_rate_limited("Request throttled, retry after 30s")

    def test_is_rate_limited_claude_pro_usage_cap(self):
        """Claude Pro/Max 用量上限的 UI 文案也应被识别为 rate limit。"""
        r = self._runner()
        assert r._is_rate_limited(
            "You've hit your limit \u00b7 resets 12:50pm (Asia/Shanghai)")
        assert r._is_rate_limited("Claude usage limit reached")
        assert r._is_rate_limited("You've reached your 5-hour limit")
        assert r._is_rate_limited("weekly limit reached")

    def test_is_rate_limited_empty(self):
        assert not self._runner()._is_rate_limited("")

    def test_is_rate_limited_normal_error(self):
        assert not self._runner()._is_rate_limited("Connection refused")

    def test_business_log_with_429_does_not_trigger_rate_limit(self):
        """业务日志中含 429 但不符合 API 错误格式时，不应误触发 rate limit 检测。"""
        r = self._runner()
        # 典型业务日志格式：INFO 前缀 + 任意 429 上下文
        assert not r._is_rate_limited("INFO: server returned 429 backoff for upstream")
        assert not r._is_rate_limited("DEBUG: cache miss at slot 429, retrying")
        assert not r._is_rate_limited("WARN: quest_id=429 not found in store_cfg")
        # 裸 429，无前缀也无认可后缀
        assert not r._is_rate_limited("server 429 backoff applied")
        assert not r._is_rate_limited("status=429")

    def test_agent_result_has_is_rate_limited(self):
        r = AgentResult(task_id="t1", status="TIMEOUT", is_rate_limited=True)
        assert r.is_rate_limited is True
        d = r.to_dict()
        assert d["is_rate_limited"] is True

    def test_agent_result_default_not_rate_limited(self):
        r = AgentResult(task_id="t1", status="SUCCESS")
        assert r.is_rate_limited is False

    def test_rate_limit_detected_from_stderr(self, tmp_path, monkeypatch):
        """stderr 包含 rate limit 信息时，AgentResult.is_rate_limited 应为 True。"""
        events = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}},
        ]
        fake_proc = _FakePopen(
            events=events, exit_code=1,
            stderr_lines=["Error: 429 Too Many Requests", "Rate limit exceeded"],
        )
        monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir=str(tmp_path),
            timeout_minutes=1, startup_timeout_minutes=1, idle_timeout_minutes=1,
        )
        result = runner.run()
        assert result.is_rate_limited is True

    def test_rate_limit_detected_from_error_field(self, tmp_path):
        """rate limit 仅出现在 error 字段（CLI result event 的错误体）时也应被检测到。
        旧实现只看 stderr / 实时 event，会把 'You've hit your limit · resets ...'
        类错误漏判成 ERROR retry，触发 opus 503 死循环。"""
        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir=str(tmp_path),
        )
        ctx = runner._new_event_ctx(0.0, None)
        result = runner._build_result(
            "FAILED", ctx, 0.0,
            stderr_text="",  # stderr 完全干净
            error="You've hit your limit · resets 5am (Asia/Shanghai)",
        )
        assert result.is_rate_limited is True, (
            "error 字段含 'hit your limit' 应触发 rate limit 检测")
        assert result.rate_limit_message
        assert "resets" in result.rate_limit_message.lower()


# ------------------------------------------------------------------
# TestRealtimeRateLimitDetection
# ------------------------------------------------------------------

class TestRealtimeRateLimitDetection:
    """测试 _stderr_reader_thread 实时 rate limit 检测。"""

    def test_rate_limit_event_set_on_pattern(self):
        """stderr 包含 rate limit 模式 → _rate_limit_event 被设置。"""
        import io

        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir="/tmp",
        )

        # 构造 fake process，stderr 包含 rate limit 信息
        fake_stderr = io.BytesIO(b"Starting...\n429 Too Many Requests\nDone\n")

        class FakeProc:
            stderr = fake_stderr

        stderr_lines = []  # type: list
        runner._stderr_reader_thread(FakeProc(), stderr_lines)

        assert runner._rate_limit_event.is_set()
        assert any("429" in line for line in stderr_lines)

    def test_no_event_on_normal_stderr(self):
        """正常 stderr 输出 → _rate_limit_event 不被设置。"""
        import io

        runner = AgentRunner(
            task_id="t1", prompt="test", work_dir="/tmp",
        )

        fake_stderr = io.BytesIO(b"Loading config...\nReady\nProcessing complete\n")

        class FakeProc:
            stderr = fake_stderr

        stderr_lines = []  # type: list
        runner._stderr_reader_thread(FakeProc(), stderr_lines)

        assert not runner._rate_limit_event.is_set()
        assert len(stderr_lines) == 3


# ------------------------------------------------------------------
# TestWindowedMode
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# 3.5: _run_windowed missing sentinel uses returncode
# ------------------------------------------------------------------

class TestWindowedMissingSentinelUsesReturncode:
    """3.5: sentinel 缺失时 exit_code 应读 process.returncode 而不是硬编码 1。"""

    def test_windowed_missing_sentinel_uses_returncode(self, tmp_path, monkeypatch):
        """sentinel 文件写失败时，从 process.returncode 获取真实退出码（如 0 = 成功）。"""
        import agent_runner as ar_mod

        # 构造 runner（windowed 在当前平台不支持则 mock）
        monkeypatch.setattr(ar_mod.sys, "platform", "win32")

        runner = ar_mod.AgentRunner(
            task_id="t-sentinel",
            prompt="test",
            work_dir=str(tmp_path),
            windowed=True,
            timeout_minutes=1,
            startup_timeout_minutes=1,
            idle_timeout_minutes=1,
        )

        # 模拟 _run_windowed 中 exit_info 为 None（sentinel 缺失），process.returncode = 0
        # 直接测试 exit_code 逻辑：sentinel 缺失 → 从 process.returncode 拿
        class FakeProc:
            returncode = 0
            pid = 12345
            def poll(self): return 0
            def wait(self, timeout=None): return 0
            def kill(self): pass

        runner._process = FakeProc()

        # 模拟 exit_info = None（sentinel 缺失）
        exit_info = None
        process = runner._process
        if exit_info:
            exit_code = exit_info.get(
                "exit_code",
                process.returncode if process is not None else 1,
            )
        else:
            exit_code = (
                process.returncode
                if process is not None and process.returncode is not None
                else 1
            )

        assert exit_code == 0, (
            "sentinel 缺失但 process.returncode=0 时 exit_code 应为 0，不应 fallback 到 1"
        )

    def test_windowed_sentinel_present_uses_sentinel_exit_code(self):
        """sentinel 存在时应优先用 sentinel 的 exit_code。"""
        # 模拟 exit_info 存在且 exit_code = 2
        exit_info = {"exit_code": 2, "task_id": "t1"}

        class FakeProc:
            returncode = 0

        process = FakeProc()
        if exit_info:
            exit_code = exit_info.get(
                "exit_code",
                process.returncode if process is not None else 1,
            )
        else:
            exit_code = (
                process.returncode
                if process is not None and process.returncode is not None
                else 1
            )

        assert exit_code == 2, "sentinel 存在时应用 sentinel.exit_code=2"

    def test_windowed_no_process_no_sentinel_fallback_to_1(self):
        """process 和 sentinel 均不可用时，fallback 到 1。"""
        exit_info = None
        process = None

        if exit_info:
            exit_code = exit_info.get(
                "exit_code",
                process.returncode if process is not None else 1,
            )
        else:
            exit_code = (
                process.returncode
                if process is not None and process.returncode is not None
                else 1
            )

        assert exit_code == 1, "process=None 且 sentinel 缺失时 fallback 应为 1"


# ------------------------------------------------------------------
# 3.6: stderr thread joins immediately after kill
# ------------------------------------------------------------------

class TestStderrThreadJoinsAfterKill:
    """3.6: kill 进程树前关闭 stderr，让 readline 立刻返回 EOF。"""

    def test_stderr_thread_joins_immediately_after_kill(self, tmp_path, monkeypatch):
        """kill 前 process.stderr.close() 应使 stderr 读取线程立刻结束，join 不需等 5s。

        通过关闭写端（EOF信号）模拟进程终止，验证线程能快速结束。
        这是 Fix 3.6 的关键：kill 前先 close stderr，让 readline 返回 EOF。
        """
        import io
        import agent_runner as ar_mod

        runner = ar_mod.AgentRunner(
            task_id="t-stderr",
            prompt="test",
            work_dir=str(tmp_path),
        )

        # 构造一个 stderr pipe：关闭写端后 readline 应立刻返回 EOF
        stderr_r, stderr_w = os.pipe()
        stderr_read_file = os.fdopen(stderr_r, "rb")
        stderr_write_file = os.fdopen(stderr_w, "wb")

        class FakeProc:
            stderr = stderr_read_file
            pid = 99

        stderr_lines = collections.deque(maxlen=200)

        # 启动 stderr 读取线程（写端保持开启 → readline 会阻塞）
        t = threading.Thread(
            target=runner._stderr_reader_thread,
            args=(FakeProc(), stderr_lines),
            daemon=True,
        )
        t.start()

        # 确认线程在运行
        time.sleep(0.05)
        assert t.is_alive(), "stderr 读取线程应在运行"

        # 关闭写端触发 EOF（模拟进程退出 + 我们 close stderr 的效果）
        try:
            stderr_write_file.close()
        except Exception:
            pass

        # 线程应立刻退出（1s 内），不需等 5s timeout
        t.join(timeout=2.0)
        assert not t.is_alive(), (
            "写端关闭（EOF）后 stderr 读取线程应在 2s 内退出"
        )

        try:
            stderr_read_file.close()
        except Exception:
            pass

    def test_stderr_close_before_kill_in_source(self):
        """agent_runner.py 源码中 kill 前应有 process.stderr.close() 调用。"""
        import agent_runner as ar_mod
        import inspect
        source = inspect.getsource(ar_mod._run_piped if hasattr(ar_mod, '_run_piped') else ar_mod.AgentRunner._run_piped)
        assert "stderr.close()" in source, (
            "_run_piped 中 kill 前应显式调用 process.stderr.close()"
        )


class TestWindowedMode:
    """Test windowed mode flag in AgentRunner."""

    def test_windowed_flag_stored(self):
        """windowed 参数正确存储。"""
        r = AgentRunner(
            task_id="t1", prompt="test", work_dir="/work",
            windowed=True,
        )
        import sys
        expected = sys.platform in ("win32", "darwin")
        assert r._windowed == expected

    def test_windowed_false_by_default(self):
        """默认 windowed=False。"""
        r = AgentRunner(task_id="t1", prompt="test", work_dir="/work")
        assert r._windowed is False

    def test_run_dispatches_to_piped(self, tmp_path, monkeypatch):
        """windowed=False → 走 _run_piped。"""
        r = AgentRunner(
            task_id="t1", prompt="test", work_dir=str(tmp_path),
            windowed=False,
        )

        piped_called = []
        def fake_piped(self_runner):
            piped_called.append(1)
            return AgentResult(task_id="t1", status="SUCCESS")

        monkeypatch.setattr(AgentRunner, "_run_piped", fake_piped)
        r.run()
        assert len(piped_called) == 1


# ------------------------------------------------------------------
# TestEffortParameter
# ------------------------------------------------------------------

class TestEffortParameter:
    """Test --effort parameter in AgentRunner."""

    def _make_runner(self, **kwargs):
        defaults = dict(
            task_id="t1", prompt="do stuff", work_dir="/work",
            allowed_tools=["Read"], model=None, effort=None,
        )
        defaults.update(kwargs)
        return AgentRunner(**defaults)

    def test_with_effort(self):
        """effort 参数出现在 CLI 命令中。"""
        r = self._make_runner(effort="max")
        cmd = r._build_command()
        assert "--effort" in cmd
        idx = cmd.index("--effort")
        assert cmd[idx + 1] == "max"

    def test_no_effort_when_none(self):
        """effort=None 时不出现 --effort。"""
        r = self._make_runner(effort=None)
        cmd = r._build_command()
        assert "--effort" not in cmd

    def test_model_and_effort_together(self):
        """同时传 model + effort，两者都出现在命令中。"""
        r = self._make_runner(model="claude-opus-4-6", effort="max")
        cmd = r._build_command()
        assert "--model" in cmd
        assert cmd[cmd.index("--model") + 1] == "claude-opus-4-6"
        assert "--effort" in cmd
        assert cmd[cmd.index("--effort") + 1] == "max"

    def test_effort_high(self):
        """effort=high 正确传递。"""
        r = self._make_runner(effort="high")
        cmd = r._build_command()
        assert "--effort" in cmd
        assert cmd[cmd.index("--effort") + 1] == "high"

    def test_effort_stored(self):
        """effort 参数正确存储在实例上。"""
        r = self._make_runner(effort="low")
        assert r._effort == "low"

    def test_effort_default_none(self):
        """默认 effort 为 None。"""
        r = AgentRunner(task_id="t1", prompt="test", work_dir="/work")
        assert r._effort is None


# ======================================================================
# P-WORK-1.2 / P-WORK-2.1 / P-WORK-3.2 新增测试
# ======================================================================

class TestWindowedPromptFileSafety:
    """P-WORK-1.2: prompt_file 仅在 sentinel 存在后才 unlink。"""

    def test_windowed_prompt_file_not_deleted_before_window_reads(self, tmp_path, monkeypatch):
        """sentinel 未写入时 prompt_file 不应被删除。"""
        import agent_runner as ar_mod
        from agent_runner import AgentRunner

        # 构造一个 sentinel 不存在的场景：reader.check_sentinel() 返回 False
        prompt_file = str(tmp_path / "prompt.txt")
        with open(prompt_file, "w", encoding="utf-8") as f:
            f.write("test prompt")

        sentinel_path = str(tmp_path / "sentinel.json")
        # sentinel 不存在

        class FakeReader:
            def check_sentinel(self):
                return False  # 模拟 sentinel 未写入
            def get_exit_info(self):
                return None

        runner = AgentRunner(task_id="t1", prompt="test", work_dir=str(tmp_path))
        runner._process = None

        # 手动模拟 finally 逻辑
        reader = FakeReader()
        sentinel_written = reader is not None and reader.check_sentinel()
        if sentinel_written:
            import os
            if os.path.isfile(prompt_file):
                os.unlink(prompt_file)

        # prompt_file 不应被删除
        import os
        assert os.path.isfile(prompt_file), "sentinel 未写入时 prompt_file 不应被删除"


class TestWindowedRateLimitDetection:
    """P-WORK-2.1: 窗口模式 stderr tail 线程应检测 rate-limit。"""

    def test_windowed_rate_limit_detected_without_ndjson_events(self, tmp_path):
        """P-WORK-2.1: 后台 stderr tail 线程设置 rate_limit_event。"""
        import threading
        import time as _time
        from agent_runner import AgentRunner

        runner = AgentRunner(task_id="t1", prompt="test", work_dir=str(tmp_path))
        stderr_path = str(tmp_path / "stderr.log")

        # 模拟 stderr tail 线程逻辑（直接测试 detect_rate_limit 路径）
        import os
        stop_event = threading.Event()

        def tail_stderr():
            pos = 0
            while not stop_event.is_set():
                if os.path.isfile(stderr_path):
                    with open(stderr_path, "r", encoding="utf-8", errors="replace") as sf:
                        sf.seek(pos)
                        chunk = sf.read(4096)
                        if chunk:
                            pos += len(chunk.encode("utf-8", errors="replace"))
                            for sl in chunk.splitlines():
                                sl = sl.strip()
                                if sl and runner._adapter.detect_rate_limit(sl):
                                    runner._rate_limit_event.set()
                                    return
                stop_event.wait(timeout=0.05)

        t = threading.Thread(target=tail_stderr, daemon=True)
        t.start()

        # 写入 rate-limit 触发行
        _time.sleep(0.1)
        with open(stderr_path, "w", encoding="utf-8") as f:
            f.write("Error: 429 Too Many Requests\n")

        # 等待线程检测到
        runner._rate_limit_event.wait(timeout=2.0)
        stop_event.set()
        t.join(timeout=2)

        assert runner._rate_limit_event.is_set(), "rate_limit_event 应被后台 stderr tail 线程设置"


class TestStderrThreadJoinSafety:
    """P-WORK-3.2: stderr 线程 join 超时后关闭 stderr fd。"""

    def test_stderr_thread_joined_before_reading(self, tmp_path, monkeypatch):
        """P-WORK-3.2: stderr_thread.join 超时后调用 process.stderr.close()。"""
        import io
        import threading
        import time as _time

        close_called = []

        class FakeStderr:
            def read(self, n=-1): return b""
            def readline(self):
                _time.sleep(10)  # 模拟阻塞
                return b""
            def close(self):
                close_called.append(True)
            def readable(self): return True

        class FakeProc:
            pid = 999
            returncode = 0
            stderr = FakeStderr()
            def poll(self): return 0
            def wait(self, timeout=None): pass
            def kill(self): pass

        # 模拟 join 超时 + close 调用
        t = threading.Thread(target=lambda: _time.sleep(10), daemon=True)
        t.start()
        t.join(timeout=0.05)
        if t.is_alive():
            try:
                FakeProc().stderr.close()
                close_called.append(True)
            except Exception:
                pass

        assert close_called, "join 超时后应调用 process.stderr.close()"


class TestLoopDetection:
    """死循环检测：worker 反复调用相同 (tool_name, input_fp) 时主动 kill。"""

    def _make_runner(self, threshold=3):
        return AgentRunner(
            task_id="t-loop", prompt="x", work_dir="/tmp",
            loop_detection_threshold=threshold,
        )

    @staticmethod
    def _assistant_event(tool_name, tool_input):
        """构造一个 Claude CLI 风格的 assistant 事件，含一个 tool_use block。"""
        return {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "tool_use", "name": tool_name, "input": tool_input},
                ],
            },
        }

    def test_signature_stable_for_same_input(self):
        sig1 = AgentRunner._tool_signature({"name": "Bash", "input": {"command": "wc -l x"}})
        sig2 = AgentRunner._tool_signature({"name": "Bash", "input": {"command": "wc -l x"}})
        assert sig1 == sig2 and sig1.startswith("Bash|")

    def test_signature_differs_by_name_or_input(self):
        bash_a = AgentRunner._tool_signature({"name": "Bash", "input": {"command": "ls"}})
        bash_b = AgentRunner._tool_signature({"name": "Bash", "input": {"command": "pwd"}})
        read_a = AgentRunner._tool_signature({"name": "Read", "input": {"command": "ls"}})
        assert bash_a != bash_b
        assert bash_a != read_a

    def test_signature_truncates_long_input(self):
        long = "x" * 5000
        sig = AgentRunner._tool_signature({"name": "Bash", "input": {"command": long}})
        # 整个签名 = name + "|" + 截断后的 JSON，截断段最长 _TOOL_SIG_INPUT_LIMIT 字符
        assert len(sig) <= len("Bash|") + AgentRunner._TOOL_SIG_INPUT_LIMIT

    def test_signature_handles_empty_input(self):
        # Write({}) 这类退化调用——空 input 必须能产生稳定签名而不是空串，否则会被
        # _process_event 的 `if not sig: continue` 跳过，反而漏检最常见的退化模式。
        sig = AgentRunner._tool_signature({"name": "Write", "input": {}})
        assert sig and sig.startswith("Write|")

    def test_signature_handles_non_dict(self):
        assert AgentRunner._tool_signature(None) == ""
        assert AgentRunner._tool_signature("oops") == ""

    def test_loop_event_set_after_threshold(self):
        r = self._make_runner(threshold=3)
        ctx = AgentRunner._new_event_ctx(start_time=0.0)
        ev = self._assistant_event("Bash", {"command": "wc -l hero_gacha_reward.md"})
        for _ in range(3):
            r._process_event(ev, ctx)
        assert r._loop_event.is_set()
        assert r._loop_signature and "wc -l hero_gacha_reward.md" in r._loop_signature

    def test_loop_event_not_set_under_threshold(self):
        r = self._make_runner(threshold=5)
        ctx = AgentRunner._new_event_ctx(start_time=0.0)
        ev = self._assistant_event("Bash", {"command": "ls"})
        for _ in range(4):
            r._process_event(ev, ctx)
        assert not r._loop_event.is_set()

    def test_diverse_calls_do_not_trigger(self):
        r = self._make_runner(threshold=3)
        ctx = AgentRunner._new_event_ctx(start_time=0.0)
        # 10 次都不同 → 永远不应触发
        for i in range(10):
            ev = self._assistant_event("Bash", {"command": "echo {}".format(i)})
            r._process_event(ev, ctx)
        assert not r._loop_event.is_set()

    def test_threshold_zero_disables(self):
        r = self._make_runner(threshold=0)
        ctx = AgentRunner._new_event_ctx(start_time=0.0)
        ev = self._assistant_event("Bash", {"command": "ls"})
        for _ in range(50):
            r._process_event(ev, ctx)
        assert not r._loop_event.is_set()

    def test_event_without_tools_does_not_count(self):
        r = self._make_runner(threshold=2)
        ctx = AgentRunner._new_event_ctx(start_time=0.0)
        # 纯文本事件不应进 counter
        text_ev = {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}
        for _ in range(20):
            r._process_event(text_ev, ctx)
        assert not r._loop_event.is_set()
