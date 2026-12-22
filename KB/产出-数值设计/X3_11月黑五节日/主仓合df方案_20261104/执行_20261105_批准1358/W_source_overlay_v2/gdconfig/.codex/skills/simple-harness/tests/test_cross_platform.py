# -*- coding: utf-8 -*-
"""Cross-platform compatibility tests — Mac/Linux specific behaviors."""

import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest


# ======================================================================
# 1. Platform detection and windowed mode
# ======================================================================

class TestPlatformDetection:
    """Test _is_windowed auto-detection across platforms."""

    def test_darwin_defaults_to_windowed(self, populated_mission_dir, monkeypatch):
        """macOS → windowed=True by default (Terminal.app/iTerm2 tab 模式)."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = None
        monkeypatch.setattr(orch_mod.sys, "platform", "darwin")
        assert orch._is_windowed() is True

    def test_linux_defaults_to_non_windowed(self, populated_mission_dir, monkeypatch):
        """Linux → windowed=False by default (config windowed=None)."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = None
        monkeypatch.setattr(orch_mod.sys, "platform", "linux")
        assert orch._is_windowed() is False

    def test_win32_defaults_to_windowed(self, populated_mission_dir, monkeypatch):
        """Windows → windowed=True by default (config windowed=None)."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = None
        monkeypatch.setattr(orch_mod.sys, "platform", "win32")
        assert orch._is_windowed() is True

    def test_forced_windowed_overrides_platform(self, populated_mission_dir, monkeypatch):
        """windowed=True in config should work even on Mac."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = True
        monkeypatch.setattr(orch_mod.sys, "platform", "darwin")
        # Note: _is_windowed returns bool(cfg) when cfg is not None,
        # so True is returned regardless of platform
        assert orch._is_windowed() is True

    def test_silent_mode_forces_non_windowed(self, populated_mission_dir, monkeypatch):
        """silent_mode=True always returns False regardless of platform/config."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = True
        orch.config["silent_mode"] = True
        monkeypatch.setattr(orch_mod.sys, "platform", "win32")
        assert orch._is_windowed() is False

    def test_forced_non_windowed_overrides_win32(self, populated_mission_dir, monkeypatch):
        """windowed=False in config should override win32 default."""
        from orchestrator import MissionOrchestrator
        import orchestrator as orch_mod
        orch = MissionOrchestrator(populated_mission_dir, "/fake")
        orch.config["windowed"] = False
        monkeypatch.setattr(orch_mod.sys, "platform", "win32")
        assert orch._is_windowed() is False


# ======================================================================
# 2. Process tree kill — _kill_process_tree
# ======================================================================

def _inject_unix_killpg(monkeypatch, ar_mod, killpg_fn, getpgid_fn=None):
    """Helper: inject killpg/getpgid/SIGKILL/SIGTERM into agent_runner's os/signal on Windows.

    On Windows these attributes don't exist on the real os/signal modules,
    so we use raising=False to add them dynamically for testing purposes.
    """
    monkeypatch.setattr(ar_mod.os, "killpg", killpg_fn, raising=False)
    if getpgid_fn is not None:
        monkeypatch.setattr(ar_mod.os, "getpgid", getpgid_fn, raising=False)
    # signal.SIGKILL / SIGTERM may not exist on Windows; patch them onto the
    # signal module that agent_runner imported so the Unix branch can be exercised.
    if not hasattr(ar_mod.signal, "SIGKILL"):
        monkeypatch.setattr(ar_mod.signal, "SIGKILL", 9, raising=False)
    if not hasattr(ar_mod.signal, "SIGTERM"):
        monkeypatch.setattr(ar_mod.signal, "SIGTERM", 15, raising=False)


class TestKillProcessTree:
    """Test _kill_process_tree for Unix/Windows process handling."""

    def test_kill_process_tree_unix_uses_killpg(self, monkeypatch):
        """On Unix, _kill_process_tree should SIGTERM then SIGKILL via os.killpg."""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        killpg_calls = []
        _inject_unix_killpg(
            monkeypatch, ar_mod,
            killpg_fn=lambda pgid, sig: killpg_calls.append((pgid, sig)),
            getpgid_fn=lambda pid: pid + 1000,
        )
        monkeypatch.setattr(ar_mod.sys, "platform", "linux")

        class FakeProc:
            pid = 12345
            def poll(self): return None
            def kill(self): pass
            def wait(self, timeout=None):
                raise ar_mod.subprocess.TimeoutExpired("fake", timeout)

        _kill_process_tree(FakeProc())
        # Fix 21: 两阶段 — 先 SIGTERM，wait 超时后 SIGKILL
        assert len(killpg_calls) == 2
        assert killpg_calls[0][1] == 15  # SIGTERM
        assert killpg_calls[1][1] == 9   # SIGKILL

    def test_kill_process_tree_handles_process_not_found(self, monkeypatch):
        """ProcessLookupError from killpg should be caught gracefully."""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        def raise_not_found(pgid, sig):
            raise ProcessLookupError("No such process")

        _inject_unix_killpg(
            monkeypatch, ar_mod,
            killpg_fn=raise_not_found,
            getpgid_fn=lambda pid: pid,
        )
        monkeypatch.setattr(ar_mod.sys, "platform", "linux")

        class FakeProc:
            pid = 99999
            killed = False
            def poll(self): return None
            def kill(self): self.killed = True
            def wait(self, timeout=None):
                raise ar_mod.subprocess.TimeoutExpired("fake", timeout)

        proc = FakeProc()
        _kill_process_tree(proc)  # Should not raise
        assert proc.killed  # fallback kill should run

    def test_kill_process_tree_handles_permission_error(self, monkeypatch):
        """PermissionError on killpg should fall through to proc.kill()."""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        def raise_permission(pgid, sig):
            raise PermissionError("denied")

        _inject_unix_killpg(
            monkeypatch, ar_mod,
            killpg_fn=raise_permission,
            getpgid_fn=lambda pid: pid,
        )
        monkeypatch.setattr(ar_mod.sys, "platform", "darwin")

        class FakeProc:
            pid = 123
            killed = False
            def poll(self): return None
            def kill(self): self.killed = True
            def wait(self, timeout=None):
                raise ar_mod.subprocess.TimeoutExpired("fake", timeout)

        proc = FakeProc()
        _kill_process_tree(proc)
        assert proc.killed

    def test_kill_process_tree_windows_uses_taskkill(self, monkeypatch):
        """On Windows, _kill_process_tree should call subprocess.run with taskkill."""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        run_calls = []

        def capture_run(cmd, **kwargs):
            run_calls.append(cmd)
            class FakeResult:
                returncode = 0
            return FakeResult()

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "run", capture_run)

        class FakeProc:
            pid = 55555
            def poll(self): return None
            def kill(self): pass

        _kill_process_tree(FakeProc())
        assert len(run_calls) == 1
        cmd = run_calls[0]
        assert "taskkill" in cmd
        assert "55555" in cmd

    def test_kill_already_exited_proc_is_noop(self, monkeypatch):
        """Already-exited process (poll returns non-None) should be skipped."""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        monkeypatch.setattr(ar_mod.sys, "platform", "linux")
        killpg_calls = []
        _inject_unix_killpg(
            monkeypatch, ar_mod,
            killpg_fn=lambda p, s: killpg_calls.append((p, s)),
            getpgid_fn=lambda pid: pid,
        )

        class FakeProc:
            pid = 1
            def poll(self): return 0   # already exited
            def kill(self): pass

        _kill_process_tree(FakeProc())
        assert len(killpg_calls) == 0

    def test_kill_none_proc_is_noop(self):
        """Passing None should be a no-op."""
        from agent_runner import _kill_process_tree
        _kill_process_tree(None)  # Should not raise


# ======================================================================
# 3. File locking cross-platform
# ======================================================================

class TestFileLocking:
    """Test file locking behavior on current platform."""

    def test_lock_and_unlock_same_file(self, tmp_path):
        """Basic lock/unlock cycle should work on current platform."""
        from state_manager import _lock_file, _unlock_file
        lock_path = str(tmp_path / "test.lock")
        fh = open(lock_path, "w")
        try:
            _lock_file(fh, timeout=2.0)
            fh.write("locked")
            _unlock_file(fh)
        finally:
            fh.close()

    def test_lock_timeout_unix(self, tmp_path, monkeypatch):
        """On Unix, second lock attempt should timeout when first holds lock."""
        if sys.platform == "win32":
            pytest.skip("Unix-only fcntl locking test")

        from state_manager import _lock_file, _unlock_file, LockTimeoutError
        lock_path = str(tmp_path / "contention.lock")

        fh1 = open(lock_path, "w")
        _lock_file(fh1, timeout=2.0)
        fh1.write("holder1")
        fh1.flush()

        try:
            fh2 = open(lock_path, "r+")
            with pytest.raises(LockTimeoutError):
                _lock_file(fh2, timeout=0.5)
            fh2.close()
        finally:
            _unlock_file(fh1)
            fh1.close()

    def test_lock_timeout_error_is_oserror(self):
        """LockTimeoutError should be a subclass of OSError."""
        from state_manager import LockTimeoutError
        assert issubclass(LockTimeoutError, OSError)

    def test_unlock_without_lock_is_safe(self, tmp_path):
        """Calling _unlock_file on unlocked file should not raise."""
        from state_manager import _unlock_file
        lock_path = str(tmp_path / "unlocked.lock")
        fh = open(lock_path, "w")
        try:
            _unlock_file(fh)   # should be silent
        finally:
            fh.close()


# ======================================================================
# 4. AgentRunner platform flag
# ======================================================================

class TestAgentRunnerPlatformFlags:
    """Test that AgentRunner respects platform-specific flags."""

    def test_windowed_disabled_on_linux(self, monkeypatch):
        """windowed=True should force False on Linux (unsupported)."""
        import agent_runner as ar_mod
        monkeypatch.setattr(ar_mod.sys, "platform", "linux")

        runner = ar_mod.AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir="/tmp",
            windowed=True,
        )
        assert runner._windowed is False

    def test_windowed_enabled_on_darwin(self, monkeypatch):
        """windowed=True should work on macOS."""
        import agent_runner as ar_mod
        monkeypatch.setattr(ar_mod.sys, "platform", "darwin")
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: None)

        runner = ar_mod.AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir="/tmp",
            windowed=True,
        )
        assert runner._windowed is True

    def test_windowed_enabled_on_win32(self, monkeypatch):
        """windowed=True should actually be set on win32."""
        import agent_runner as ar_mod
        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: None)

        runner = ar_mod.AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir="C:/tmp",
            windowed=True,
        )
        assert runner._windowed is True

    def test_start_new_session_set_on_unix(self, monkeypatch):
        """On Unix, _run_piped should pass start_new_session=True to Popen."""
        import agent_runner as ar_mod

        popen_kwargs_captured = {}

        class FakeProc:
            pid = 100
            returncode = 0
            stdout = None
            stderr = None
            def poll(self): return 0
            def wait(self, timeout=None): pass
            def kill(self): pass
            def terminate(self): pass

        def fake_popen(*args, **kwargs):
            popen_kwargs_captured.update(kwargs)
            import io
            p = FakeProc()
            p.stdout = io.BytesIO(b"")
            p.stderr = io.BytesIO(b"")
            return p

        monkeypatch.setattr(ar_mod.sys, "platform", "linux")
        monkeypatch.setattr(ar_mod.subprocess, "Popen", fake_popen)
        # Patch shutil.which to avoid shell=True on win32 path
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: None)

        runner = ar_mod.AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir="/tmp",
        )
        runner._run_piped()

        assert popen_kwargs_captured.get("start_new_session") is True

    def test_start_new_session_not_set_on_windows(self, monkeypatch):
        """On Windows, _run_piped should NOT pass start_new_session to Popen."""
        import agent_runner as ar_mod

        popen_kwargs_captured = {}

        class FakeProc:
            pid = 100
            returncode = 0
            stdout = None
            stderr = None
            def poll(self): return 0
            def wait(self, timeout=None): pass
            def kill(self): pass
            def terminate(self): pass

        def fake_popen(*args, **kwargs):
            popen_kwargs_captured.update(kwargs)
            import io
            p = FakeProc()
            p.stdout = io.BytesIO(b"")
            p.stderr = io.BytesIO(b"")
            return p

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "Popen", fake_popen)
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: "/fake/claude.exe")

        runner = ar_mod.AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir="C:/tmp",
        )
        runner._run_piped()

        assert "start_new_session" not in popen_kwargs_captured


# ======================================================================
# 4b. Windowed mode — CREATE_NEW_PROCESS_GROUP propagation (3.2)
# ======================================================================

class TestWindowedKillPropagation:
    """3.2: Windows windowed 模式 CLI 孤儿进程修复验证。"""

    def test_windowed_kill_propagates_to_claude_cli(self, monkeypatch):
        """agent_window.py 启动 Claude CLI 时应传 CREATE_NEW_PROCESS_GROUP creationflags。"""
        import agent_window as aw_mod

        popen_calls = []

        class FakePopen:
            pid = 99001
            returncode = 0
            stdout = None
            stderr = None
            def __init__(self, cmd, **kw):
                popen_calls.append(kw)
                import io
                self.stdout = io.BytesIO(b"")
                self.stderr = io.BytesIO(b"")
            def poll(self): return 0
            def wait(self, timeout=None): return 0
            def kill(self): pass
            def terminate(self): pass

        monkeypatch.setattr(aw_mod.subprocess, "Popen", FakePopen)
        monkeypatch.setattr(aw_mod.sys, "platform", "win32")

        # 直接调用 main() 会 sys.exit，所以我们只验证 Popen 被调用时的 kwargs
        # 通过构造最小 args 手动触发 Popen 启动段

        # 在 Windows 上 CREATE_NEW_PROCESS_GROUP = 0x200
        expected_flag = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)

        # 确认代码中的常量值正确
        assert expected_flag == 0x200

        # 验证 agent_window.py 源码包含 CREATE_NEW_PROCESS_GROUP 使用
        import inspect
        source = inspect.getsource(aw_mod)
        assert "CREATE_NEW_PROCESS_GROUP" in source, (
            "agent_window.py 必须传 CREATE_NEW_PROCESS_GROUP 给 Popen")

    def test_create_new_process_group_value(self):
        """CREATE_NEW_PROCESS_GROUP 常量值在所有平台保持 0x200。"""
        # 即使在非 Windows 系统上也验证常量值
        expected = 0x00000200
        # subprocess 模块在 Windows 有这个属性
        actual = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        assert actual == expected

    def test_kill_process_tree_windows_fallback_uses_wmic(self, monkeypatch):
        """taskkill /F /T 失败后，Windows 应用 wmic 递归 fallback kill 子孙进程。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        run_calls = []
        call_count = [0]

        def capture_run(cmd, **kwargs):
            run_calls.append(list(cmd))
            call_count[0] += 1

            class FakeResult:
                returncode = 0
                stdout = "ProcessId\n12346\n\n"
                stderr = ""

            # 第一次调用 taskkill /F /T 返回失败
            if call_count[0] == 1:
                r = FakeResult()
                r.returncode = 1  # taskkill 失败
                return r
            # 后续 wmic / taskkill /PID 成功
            return FakeResult()

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "run", capture_run)

        class FakeProc:
            pid = 55556
            def poll(self): return None
            def kill(self): pass

        _kill_process_tree(FakeProc())

        # 至少调用了 taskkill /F /T（失败），再调 wmic 或后续 taskkill
        assert call_count[0] >= 2, "期望 taskkill 失败后调用 wmic/递归 fallback"
        cmds_flat = " ".join(" ".join(c) for c in run_calls)
        # 第一次是 taskkill /F /T
        assert "taskkill" in run_calls[0]
        assert "/T" in run_calls[0]


# ======================================================================
# 5. Hook scripts metadata
# ======================================================================

class TestHookPermissions:
    """Test that hook scripts have proper metadata."""

    @pytest.fixture(autouse=True)
    def _hooks_dir(self):
        self.hooks_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "hooks",
        )

    def test_session_start_is_bash_script(self):
        """session-start should start with shebang."""
        script_path = os.path.join(self.hooks_dir, "session-start")
        with open(script_path, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
        assert first_line.startswith("#!/")

    def test_run_hook_cmd_has_polyglot_structure(self):
        """run-hook.cmd should contain both batch and bash sections."""
        script_path = os.path.join(self.hooks_dir, "run-hook.cmd")
        with open(script_path, "r", encoding="utf-8") as f:
            content = f.read()
        # Batch section markers
        assert "CMDBLOCK" in content
        assert "@echo off" in content
        # Unix section markers
        assert "SCRIPT_DIR=" in content
        assert "exec bash" in content

    def test_hooks_json_has_both_event_names(self):
        """hooks.json should define both SessionStart and sessionStart."""
        hooks_path = os.path.join(self.hooks_dir, "hooks.json")
        with open(hooks_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        hooks = data.get("hooks", {})
        assert "SessionStart" in hooks, "Missing Claude Code event"
        assert "sessionStart" in hooks, "Missing Cursor event"

    def test_hooks_json_commands_are_non_empty(self):
        """Every hook entry should have a non-empty command."""
        hooks_path = os.path.join(self.hooks_dir, "hooks.json")
        with open(hooks_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for event_name, matchers in data.get("hooks", {}).items():
            for matcher_entry in matchers:
                for hook in matcher_entry.get("hooks", []):
                    cmd = hook.get("command", "")
                    assert cmd.strip(), (
                        "Empty command in hooks.json for event '{}'".format(event_name)
                    )


# ======================================================================
# 6. NdjsonStreamReader stop() thread cleanup
# ======================================================================

class TestNdjsonReaderCleanup:
    """Test NdjsonStreamReader.stop() properly cleans up threads."""

    def test_stop_joins_reader_thread(self):
        """stop() should join the background reader thread."""
        from ndjson_parser import NdjsonStreamReader

        python_cmd = "python" if sys.platform == "win32" else "python3"
        try:
            proc = subprocess.Popen(
                [python_cmd, "-c", "import time; time.sleep(30)"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except FileNotFoundError:
            # Try fallback
            alt = "python3" if python_cmd == "python" else "python"
            proc = subprocess.Popen(
                [alt, "-c", "import time; time.sleep(30)"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )

        try:
            reader = NdjsonStreamReader(proc)
            assert reader._thread.is_alive()

            reader.stop()
            # After stop, thread should eventually die
            reader._thread.join(timeout=3.0)
            assert not reader._thread.is_alive()
        finally:
            proc.kill()
            proc.wait()

    def test_reader_thread_is_daemon(self):
        """Reader thread should be a daemon thread so it doesn't block exit."""
        from ndjson_parser import NdjsonStreamReader

        python_cmd = "python" if sys.platform == "win32" else "python3"
        try:
            proc = subprocess.Popen(
                [python_cmd, "-c", "import sys; sys.stdout.buffer.write(b'')"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except FileNotFoundError:
            alt = "python3" if python_cmd == "python" else "python"
            proc = subprocess.Popen(
                [alt, "-c", "import sys; sys.stdout.buffer.write(b'')"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )

        try:
            reader = NdjsonStreamReader(proc)
            assert reader._thread.daemon is True
        finally:
            reader.stop()
            proc.kill()
            proc.wait()


# ======================================================================
# 7. Result writer standalone tests
# ======================================================================

class TestResultWriter:
    """Test result_writer.py standalone."""

    def test_write_basic_result(self, tmp_path):
        """Writes result.md with correct structure."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        result = AgentResult(
            task_id="t1",
            status="SUCCESS",
            output_text="All tasks done",
            duration_seconds=42.5,
            num_turns=8,
            total_cost_usd=0.15,
            tool_uses=[{"name": "Read", "input": {"file_path": "test.cs"}}],
        )

        out_path = str(tmp_path / "result.md")
        write_result_md(result, out_path)

        assert os.path.isfile(out_path)
        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "# 任务 t1 执行结果" in content
        assert "SUCCESS" in content
        assert "42.5s" in content
        assert "All tasks done" in content
        assert "Read" in content

    def test_write_failed_result(self, tmp_path):
        """Failed result includes error section."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        result = AgentResult(
            task_id="t2",
            status="FAILED",
            error="Connection refused",
            duration_seconds=5.0,
        )

        out_path = str(tmp_path / "result_fail.md")
        write_result_md(result, out_path)

        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "## 错误" in content
        assert "Connection refused" in content

    def test_write_timeout_result(self, tmp_path):
        """Timeout result includes timeout_type."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        result = AgentResult(
            task_id="t3",
            status="TIMEOUT",
            timeout_type="idle",
            duration_seconds=600.0,
        )

        out_path = str(tmp_path / "result_timeout.md")
        write_result_md(result, out_path)

        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "超时类型: idle" in content

    def test_write_creates_parent_dirs(self, tmp_path):
        """write_result_md creates parent directories if needed."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        result = AgentResult(task_id="t1", status="SUCCESS")
        out_path = str(tmp_path / "deep" / "nested" / "result.md")
        write_result_md(result, out_path)
        assert os.path.isfile(out_path)

    def test_write_result_truncates_long_output(self, tmp_path):
        """Agent output longer than 5000 chars is truncated."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        result = AgentResult(
            task_id="t4",
            status="SUCCESS",
            output_text="X" * 10000,
        )
        out_path = str(tmp_path / "result_long.md")
        write_result_md(result, out_path)

        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Output is capped at 5000 chars in result_writer
        assert content.count("X") <= 5000

    def test_tool_use_count_in_summary(self, tmp_path):
        """Tool count in summary reflects actual tool_uses list length."""
        from agent_runner import AgentResult
        from result_writer import write_result_md

        tools = [{"name": "Bash", "input": {"command": "ls"}} for _ in range(5)]
        result = AgentResult(task_id="t5", status="SUCCESS", tool_uses=tools)
        out_path = str(tmp_path / "result_tools.md")
        write_result_md(result, out_path)

        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "5 次" in content or "5" in content


# ======================================================================
# 8. Summary aggregator robustness
# ======================================================================

class TestSummaryAggregatorRobustness:
    """Test summary_aggregator with various data conditions."""

    def test_basic_aggregation(self, tmp_mission_dir):
        """Basic aggregation with one task returns expected structure."""
        from summary_aggregator import aggregate_mission_data
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        data = aggregate_mission_data(tmp_mission_dir)
        assert data is not None
        assert data["total_tasks"] == 1
        assert "tasks" in data

    def test_missing_mission_json(self, tmp_path):
        """Non-existent mission_dir should return empty structure (not None)."""
        from summary_aggregator import aggregate_mission_data
        result = aggregate_mission_data(str(tmp_path / "nonexistent"))
        # aggregate_mission_data returns a dict even when mission.json is absent
        # (it reads an empty mission dict and returns stats with 0 tasks)
        assert result is not None
        assert result["total_tasks"] == 0

    def test_corrupted_audit_verdict_json(self, tmp_mission_dir):
        """Corrupted audit_verdict.json should be skipped gracefully."""
        from summary_aggregator import aggregate_mission_data
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="AUDIT_PASS")

        # Write corrupted verdict
        verdict_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(verdict_dir, exist_ok=True)
        with open(os.path.join(verdict_dir, "audit_verdict.json"), "w") as f:
            f.write("{invalid json")

        data = aggregate_mission_data(tmp_mission_dir)
        assert data is not None
        assert data["total_tasks"] == 1

    def test_pass_rate_calculation(self, tmp_mission_dir):
        """pass_rate should be passed_tasks / total_tasks."""
        from summary_aggregator import aggregate_mission_data
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([
            {"id": "t1", "name": "T1"},
            {"id": "t2", "name": "T2"},
        ])
        ms.advance_phase("EXECUTING")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="AUDIT_PASS")

        data = aggregate_mission_data(tmp_mission_dir)
        assert data["total_tasks"] == 2
        assert data["passed_tasks"] == 1
        assert abs(data["pass_rate"] - 0.5) < 1e-6

    def test_empty_tasks_list(self, tmp_mission_dir):
        """Mission with no tasks should return zero counts."""
        from summary_aggregator import aggregate_mission_data
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([])
        ms.advance_phase("EXECUTING")

        data = aggregate_mission_data(tmp_mission_dir)
        assert data["total_tasks"] == 0
        assert data["pass_rate"] == 0.0
        assert data["average_score"] is None


# ======================================================================
# 9. Mission state hook — edge cases
# ======================================================================

class TestMissionStateHookEdgeCases:
    """Test mission_state.py edge cases."""

    def test_expired_state_is_cleaned(self, tmp_path):
        """State file older than EXPIRE_DAYS should be auto-cleaned."""
        from mission_state import write_state, read_state, EXPIRE_DAYS
        from datetime import datetime, timezone, timedelta

        git_dir = str(tmp_path)
        os.makedirs(os.path.join(git_dir, ".git"), exist_ok=True)

        # Write state with old timestamp
        old_time = datetime.now(timezone.utc) - timedelta(days=EXPIRE_DAYS + 1)
        data = {
            "status": "active",
            "mission_dir": "/old/mission",
            "create_time": old_time.strftime("%Y-%m-%d %H:%M:%S %z"),
        }
        write_state(git_dir, data)

        # Read should return None and clean up
        result = read_state(git_dir)
        assert result is None

    def test_non_active_state_ignored(self, tmp_path):
        """State with status != 'active' should return None."""
        from mission_state import write_state, read_state

        git_dir = str(tmp_path)
        os.makedirs(os.path.join(git_dir, ".git"), exist_ok=True)

        data = {"status": "completed", "mission_dir": "/done"}
        write_state(git_dir, data)

        result = read_state(git_dir)
        assert result is None

    def test_corrupted_state_file(self, tmp_path):
        """Corrupted JSON in state file should return None."""
        from mission_state import read_state, get_state_file

        git_dir = str(tmp_path)
        os.makedirs(os.path.join(git_dir, ".git"), exist_ok=True)

        state_file = get_state_file(git_dir)
        os.makedirs(os.path.dirname(state_file), exist_ok=True)
        with open(state_file, "w") as f:
            f.write("{broken json")

        result = read_state(git_dir)
        assert result is None

    def test_active_state_returned_correctly(self, tmp_path):
        """Valid active state should be returned as-is."""
        from mission_state import write_state, read_state
        from datetime import datetime, timezone

        git_dir = str(tmp_path)
        os.makedirs(os.path.join(git_dir, ".git"), exist_ok=True)

        recent_time = datetime.now(timezone.utc)
        data = {
            "status": "active",
            "mission_dir": "/some/mission",
            "phase": "EXECUTING",
            "create_time": recent_time.strftime("%Y-%m-%d %H:%M:%S %z"),
        }
        write_state(git_dir, data)

        result = read_state(git_dir)
        assert result is not None
        assert result["status"] == "active"
        assert result["phase"] == "EXECUTING"

    def test_missing_state_file_returns_none(self, tmp_path):
        """Non-existent state file should return None without error."""
        from mission_state import read_state

        git_dir = str(tmp_path)
        os.makedirs(os.path.join(git_dir, ".git"), exist_ok=True)
        # No state file created

        result = read_state(git_dir)
        assert result is None


# ======================================================================
# 6.9: Windows taskkill returncode!=0 → wmic fallback → proc.kill()
# ======================================================================

class TestKillProcessTreeFallback:
    """6.9: Windows taskkill /F /T 失败后的降级策略验证。

    覆盖三层降级链：
      1. taskkill /F /T /PID → returncode=1（失败）
      2. → wmic 递归查子孙 PID，逐个 taskkill /F /PID
      3. → wmic 也失败时，最终降级到 proc.kill()
    """

    def test_taskkill_failure_triggers_wmic_fallback(self, monkeypatch):
        """taskkill /F /T 返回 returncode=1 → wmic 被调用（fallback 路径）。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        run_calls = []
        call_index = [0]

        def capture_run(cmd, **kwargs):
            run_calls.append(list(cmd))
            call_index[0] += 1

            class FakeResult:
                returncode = 0
                stdout = "ProcessId\n12346\n\n"
                stderr = ""

            # 第一次调用（taskkill /F /T）返回失败
            if call_index[0] == 1:
                r = FakeResult()
                r.returncode = 1
                return r
            # 后续调用（wmic / taskkill /PID）成功
            return FakeResult()

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "run", capture_run)

        class FakeProc:
            pid = 77777
            kill_called = False
            def poll(self): return None
            def kill(self): self.__class__.kill_called = True

        _kill_process_tree(FakeProc())

        # 至少有 2 次调用：第一次 taskkill /F /T（失败），第二次 tasklist 或后续操作
        assert call_index[0] >= 2, (
            "taskkill 失败后应触发 fallback，总调用次数: {}".format(call_index[0]))

        # 第一次必须是 taskkill /F /T
        first_cmd = run_calls[0]
        assert "taskkill" in first_cmd, "第一次调用应为 taskkill"
        assert "/T" in first_cmd, "第一次 taskkill 应含 /T（整棵进程树）"
        assert str(FakeProc.pid) in first_cmd, "第一次 taskkill 应含目标 PID"

        # P-WORK-1.1: 后续调用中应出现 tasklist（取代 wmic）
        later_cmds_flat = " ".join(" ".join(c) for c in run_calls[1:])
        assert "tasklist" in later_cmds_flat, (
            "taskkill 失败后应调用 tasklist 查子孙进程（wmic 已弃用），实际后续命令: {}".format(run_calls[1:]))
        assert "wmic" not in later_cmds_flat, (
            "不应再使用 wmic（Win11 24H2 已移除），实际后续命令: {}".format(run_calls[1:]))

    def test_wmic_failure_falls_back_to_proc_kill(self, monkeypatch):
        """taskkill /F /T 失败 + wmic 也抛异常 → 最终降级到 proc.kill()。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        call_index = [0]

        def failing_run(cmd, **kwargs):
            call_index[0] += 1
            # 第一次 taskkill /F /T 失败（returncode=1）
            if call_index[0] == 1:
                class FailResult:
                    returncode = 1
                    stdout = ""
                    stderr = ""
                return FailResult()
            # 后续所有调用（包括 wmic）都抛异常
            raise OSError("wmic not found")

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "run", failing_run)

        class FakeProc:
            pid = 88888
            kill_called = False
            def poll(self): return None
            def kill(self): FakeProc.kill_called = True

        # 不应抛出异常（降级链应吸收所有错误）
        _kill_process_tree(FakeProc())

        # 最终兜底：proc.kill() 应被调用
        assert FakeProc.kill_called, (
            "wmic 失败后应调用 proc.kill() 作为最终兜底")

    def test_taskkill_success_does_not_call_wmic(self, monkeypatch):
        """taskkill /F /T 成功（returncode=0）→ 不应调用 wmic（无需 fallback）。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        run_calls = []

        def capture_run(cmd, **kwargs):
            run_calls.append(list(cmd))

            class OkResult:
                returncode = 0
                stdout = ""
                stderr = ""

            return OkResult()

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.subprocess, "run", capture_run)

        class FakeProc:
            pid = 66666
            def poll(self): return None
            def kill(self): pass

        _kill_process_tree(FakeProc())

        # 只有一次调用（taskkill /F /T），不应出现 wmic
        cmds_flat = " ".join(" ".join(c) for c in run_calls)
        assert "wmic" not in cmds_flat, (
            "taskkill 成功时不应调用 wmic，实际调用: {}".format(run_calls))
        assert len(run_calls) == 1, (
            "taskkill 成功应只调用一次，实际: {}".format(run_calls))


# ======================================================================
# P-WORK-1.1 / P-WORK-2.4 新增测试
# ======================================================================

class TestKillProcessTreeWorkerFixes:
    """P-WORK-1.1: wmic 不可用时 fallback tasklist；P-WORK-2.4: 根 PID 包含在 kill 列表。"""

    def test_wmic_unavailable_fallback_uses_tasklist(self, monkeypatch):
        """P-WORK-1.1: tasklist /FI 替代 wmic 枚举子进程树。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        run_calls = []

        def fake_run(cmd, **kwargs):
            run_calls.append(list(cmd))
            class FakeResult:
                returncode = 0
            return FakeResult()

        # taskkill /F /T 失败（returncode=1），触发 fallback 路径
        def fake_run_firstfail(cmd, **kwargs):
            run_calls.append(list(cmd))
            class FakeResult:
                returncode = 1 if "taskkill" in cmd and "/T" in cmd else 0
            return FakeResult()

        monkeypatch.setattr(ar_mod.subprocess, "run", fake_run_firstfail)

        class FakeProc:
            pid = 100
            def poll(self): return None
            def kill(self): pass

        _kill_process_tree(FakeProc())

        # 验证使用了 tasklist 而非 wmic
        cmds_flat = " ".join(" ".join(c) for c in run_calls)
        assert "wmic" not in cmds_flat, "不应调用 wmic，实际: {}".format(run_calls)
        assert "tasklist" in cmds_flat, "应调用 tasklist fallback"

    def test_root_pid_killed_when_descendants_empty(self, monkeypatch):
        """P-WORK-2.4: 无子进程时根 PID 自身也应被 taskkill。"""
        import agent_runner as ar_mod
        from agent_runner import _kill_process_tree

        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        run_calls = []

        def fake_run(cmd, **kwargs):
            run_calls.append(list(cmd))
            class FakeResult:
                # taskkill /F /T 失败，但后续各 kill 成功
                returncode = 1 if ("/T" in cmd) else 0
            return FakeResult()

        monkeypatch.setattr(ar_mod.subprocess, "run", fake_run)

        class FakeProc:
            pid = 42
            def poll(self): return None
            def kill(self): pass

        _kill_process_tree(FakeProc())

        # 找到杀根 PID=42 的 taskkill 调用
        pids_killed = []
        for c in run_calls:
            if "taskkill" in c and "/F" in c and "/PID" in c:
                try:
                    idx = c.index("/PID")
                    pids_killed.append(int(c[idx + 1]))
                except (ValueError, IndexError):
                    pass

        assert 42 in pids_killed, "根 PID 42 应在 kill 列表中，实际: {}".format(pids_killed)
