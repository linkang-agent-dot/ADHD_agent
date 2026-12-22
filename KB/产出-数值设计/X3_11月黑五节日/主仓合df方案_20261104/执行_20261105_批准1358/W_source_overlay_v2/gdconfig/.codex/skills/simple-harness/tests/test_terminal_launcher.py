# -*- coding: utf-8 -*-
"""Tests for terminal_launcher.py — 跨平台终端窗口/tab 启动器。"""

import subprocess
import sys

import pytest

from terminal_launcher import (
    TerminalLauncher,
    WtLauncher,
    MacTerminalLauncher,
    ITermLauncher,
    _applescript_escape,
)


class TestApplescriptEscape:
    def test_plain(self):
        assert _applescript_escape("hello world") == "hello world"

    def test_quotes(self):
        assert _applescript_escape('say "hi"') == 'say \\"hi\\"'

    def test_backslash(self):
        assert _applescript_escape("a\\b") == "a\\\\b"

    def test_both(self):
        assert _applescript_escape('a\\b "c"') == 'a\\\\b \\"c\\"'


class TestDetect:
    def test_silent_mode_returns_none(self):
        assert TerminalLauncher.detect(silent_mode=True) is None

    def test_win32_with_wt(self, monkeypatch):
        import terminal_launcher as tl_mod
        monkeypatch.setattr(tl_mod.sys, "platform", "win32")
        monkeypatch.setattr(tl_mod.shutil, "which", lambda _: "C:/wt.exe")
        launcher = TerminalLauncher.detect()
        assert isinstance(launcher, WtLauncher)
        assert launcher.platform_name == "wt"

    def test_win32_no_wt(self, monkeypatch):
        import terminal_launcher as tl_mod
        monkeypatch.setattr(tl_mod.sys, "platform", "win32")
        monkeypatch.setattr(tl_mod.shutil, "which", lambda _: None)
        assert TerminalLauncher.detect() is None

    def test_darwin_no_iterm(self, monkeypatch):
        import terminal_launcher as tl_mod
        monkeypatch.setattr(tl_mod.sys, "platform", "darwin")
        monkeypatch.setattr(tl_mod, "_mac_app_exists", lambda _: False)
        launcher = TerminalLauncher.detect()
        assert isinstance(launcher, MacTerminalLauncher)
        assert launcher.platform_name == "terminal.app"

    def test_darwin_with_iterm(self, monkeypatch):
        import terminal_launcher as tl_mod
        monkeypatch.setattr(tl_mod.sys, "platform", "darwin")
        monkeypatch.setattr(tl_mod, "_mac_app_exists", lambda name: name == "iTerm")
        launcher = TerminalLauncher.detect()
        assert isinstance(launcher, ITermLauncher)
        assert launcher.platform_name == "iterm2"

    def test_linux_returns_none(self, monkeypatch):
        import terminal_launcher as tl_mod
        monkeypatch.setattr(tl_mod.sys, "platform", "linux")
        assert TerminalLauncher.detect() is None


class TestWtLauncher:
    def test_create_window(self, monkeypatch):
        popen_calls = []
        original_popen = subprocess.Popen

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 12345

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = WtLauncher("C:/wt.exe")
        launcher.create_window("test-win", "Title", ["python", "monitor.py"])
        assert len(popen_calls) == 1
        cmd = popen_calls[0]
        assert cmd[0] == "C:/wt.exe"
        assert "-w" in cmd
        assert "test-win" in cmd
        assert "--title" in cmd
        assert "--" in cmd
        assert launcher._window_name == "test-win"

    def test_add_tab_requires_window(self):
        launcher = WtLauncher("C:/wt.exe")
        with pytest.raises(RuntimeError, match="create_window"):
            launcher.add_tab("Tab", ["echo", "hi"])

    def test_add_tab(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 12345

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = WtLauncher("C:/wt.exe")
        launcher._window_name = "my-win"
        launcher.add_tab("Agent 1", ["python", "agent.py"])
        assert len(popen_calls) == 1
        cmd = popen_calls[0]
        assert "new-tab" in cmd
        assert "my-win" in cmd
        assert "--" in cmd

    def test_is_fire_and_forget(self):
        assert WtLauncher("wt").is_fire_and_forget is True

    def test_create_window_with_cwd_injects_dash_d(self, monkeypatch):
        """cwd 参数应该被翻译成 wt 的 -d <cwd>，让新 tab 启动到正确目录。"""
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 1
        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = WtLauncher("C:/wt.exe")
        launcher.create_window("win", "T", ["python", "x.py"], cwd="G:/work/proj")
        cmd = popen_calls[0]
        assert "-d" in cmd
        d_idx = cmd.index("-d")
        assert cmd[d_idx + 1] == "G:/work/proj"
        # -d 必须在 -- 之前，否则会被当成 cmd 的参数
        assert d_idx < cmd.index("--")

    def test_add_tab_with_cwd_injects_dash_d(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 1
        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = WtLauncher("C:/wt.exe")
        launcher._window_name = "win"
        launcher.add_tab("Tab", ["python", "x.py"], cwd="G:/work/proj")
        cmd = popen_calls[0]
        assert "-d" in cmd
        d_idx = cmd.index("-d")
        assert cmd[d_idx + 1] == "G:/work/proj"
        # -d 必须在 -- 之前
        assert d_idx < cmd.index("--")
        # new-tab 子命令仍然存在
        assert "new-tab" in cmd

    def test_create_window_without_cwd_omits_dash_d(self, monkeypatch):
        """不传 cwd 时不应该出现 -d，保持向后兼容。"""
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 1
        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = WtLauncher("C:/wt.exe")
        launcher.create_window("win", "T", ["python", "x.py"])
        cmd = popen_calls[0]
        assert "-d" not in cmd


class TestMacTerminalLauncher:
    def test_create_window_builds_osascript(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append((cmd, kw))
                self.pid = 100
                self.returncode = 0
            def communicate(self, timeout=None):
                return (b"42\n", b"")
            def wait(self, timeout=None):
                pass

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = MacTerminalLauncher()
        launcher.create_window("harness", "Monitor", ["python", "monitor.py", "--follow"])
        assert len(popen_calls) == 1
        cmd = popen_calls[0][0]
        assert cmd[0] == "osascript"
        assert "Terminal" in cmd[-1]
        assert "do script" in cmd[-1]
        assert launcher._window_id == "42"

    def test_create_window_with_cwd_prepends_cd(self, monkeypatch):
        """Mac/iTerm 用 do script，cwd 通过 cd <path> && cmd 实现等价语义。"""
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append((cmd, kw))
                self.pid = 100
                self.returncode = 0
            def communicate(self, timeout=None):
                return (b"42\n", b"")
            def wait(self, timeout=None):
                pass

        monkeypatch.setattr(subprocess, "Popen", FakePopen)
        launcher = MacTerminalLauncher()
        launcher.create_window("harness", "M", ["python", "x.py"], cwd="/Users/me/proj")
        script = popen_calls[0][0][-1]
        # AppleScript 字符串里应该出现 cd /Users/me/proj &&
        assert "cd /Users/me/proj" in script or "cd '/Users/me/proj'" in script
        assert "&&" in script

    def test_add_tab_with_window_id(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 101

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = MacTerminalLauncher()
        launcher._window_id = "42"
        launcher.add_tab("Agent", ["python", "agent.py"])
        cmd = popen_calls[0]
        assert "osascript" in cmd[0]
        script = cmd[-1]
        assert "window id 42" in script
        # R3 P-WORK-3.5: 改用 `do script`，不再依赖 keystroke 模拟按键
        assert "do script" in script
        assert 'keystroke "t"' not in script

    def test_add_tab_without_window_id(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 102

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = MacTerminalLauncher()
        launcher.add_tab("Agent", ["python", "agent.py"])
        cmd = popen_calls[0]
        script = cmd[-1]
        # R3 P-WORK-3.5: 不再用 keystroke；do script 让 Terminal 自动新 tab
        assert "do script" in script
        assert 'keystroke "t"' not in script
        assert "window id" not in script

    def test_is_fire_and_forget(self):
        assert MacTerminalLauncher().is_fire_and_forget is True


class TestITermLauncher:
    def test_create_window(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 200
                self.returncode = 0
            def wait(self, timeout=None):
                pass

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = ITermLauncher()
        launcher.create_window("harness", "Monitor", ["python", "mon.py"])
        cmd = popen_calls[0]
        script = cmd[-1]
        assert "iTerm2" in script
        assert "create window" in script
        assert "write text" in script
        assert launcher._created is True

    def test_add_tab(self, monkeypatch):
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 201

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = ITermLauncher()
        launcher.add_tab("Agent", ["python", "agent.py"])
        script = popen_calls[0][-1]
        assert "create tab" in script
        assert "write text" in script

    def test_is_fire_and_forget(self):
        assert ITermLauncher().is_fire_and_forget is True


class TestAgentWindowSignalHandler:
    """3.2: agent_window.py 信号处理器修复验证。"""

    def test_agent_window_signal_handler_kills_child(self, monkeypatch):
        """_setup_signal_handlers 应注册 SIGTERM 处理器，收到信号时 kill _claude_process。"""
        import agent_window as aw_mod
        import signal as _signal

        registered = {}

        def fake_signal(sig, handler):
            registered[sig] = handler

        monkeypatch.setattr(aw_mod.signal, "signal", fake_signal)

        aw_mod._setup_signal_handlers()

        # SIGTERM 应被注册
        assert _signal.SIGTERM in registered, "SIGTERM 信号处理器未注册"

        # 模拟 _claude_process 存在
        terminated = []
        killed = []

        class FakeProc:
            def poll(self): return None
            def terminate(self): terminated.append(1)
            def wait(self, timeout=None): pass
            def kill(self): killed.append(1)

        aw_mod._claude_process = FakeProc()
        try:
            # 触发 SIGTERM handler
            registered[_signal.SIGTERM](int(_signal.SIGTERM), None)
            assert len(terminated) == 1, "SIGTERM handler 应调用 terminate()"
        finally:
            aw_mod._claude_process = None

    def test_terminate_claude_process_noop_when_none(self):
        """_terminate_claude_process 在 _claude_process 为 None 时不应抛异常。"""
        import agent_window as aw_mod
        aw_mod._claude_process = None
        aw_mod._terminate_claude_process()  # Should not raise

    def test_terminate_claude_process_kills_if_alive(self):
        """_terminate_claude_process 应先 terminate，再确保进程退出。"""
        import agent_window as aw_mod

        terminated = []
        killed = []

        class FakeProc:
            _poll_count = 0
            def poll(self):
                # 返回 None 模拟进程存活
                return None
            def terminate(self):
                terminated.append(1)
            def wait(self, timeout=None):
                # 模拟 5s 超时
                raise subprocess.TimeoutExpired("fake", timeout)
            def kill(self):
                killed.append(1)

        aw_mod._claude_process = FakeProc()
        try:
            aw_mod._terminate_claude_process()
            assert len(terminated) == 1
            assert len(killed) == 1
        finally:
            aw_mod._claude_process = None

    def test_sentinel_includes_claude_pid(self, tmp_path, monkeypatch):
        """agent_window sentinel 文件应包含 claude_pid 字段（用于 orchestrator 直接 kill）。"""
        import agent_window as aw_mod

        # 验证 agent_window.py 源码中 sentinel_data 同时包含通用 cli_pid
        # 与向后兼容 claude_pid。
        import inspect
        source = inspect.getsource(aw_mod)
        assert "cli_pid" in source, (
            "sentinel_data 必须包含通用 cli_pid 字段，避免 Codex/Gemini 等非 Claude CLI 被误标"
        )
        assert "claude_pid" in source, (
            "sentinel_data 必须包含 claude_pid 字段，让 orchestrator 直接 kill CLI 进程"
        )


class TestBackwardCompat:
    """wt_window_name backward compat → 自动创建 WtLauncher。"""

    def test_wt_window_name_creates_launcher(self, monkeypatch):
        import agent_runner as ar_mod
        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: "C:/wt.exe")

        runner = ar_mod.AgentRunner(
            task_id="t1", prompt="test", work_dir="C:/tmp",
            windowed=True,
            wt_window_name="my-window",
        )
        assert runner._terminal_launcher is not None
        assert isinstance(runner._terminal_launcher, WtLauncher)
        assert runner._terminal_launcher._window_name == "my-window"

    def test_terminal_launcher_takes_priority(self, monkeypatch):
        import agent_runner as ar_mod
        monkeypatch.setattr(ar_mod.sys, "platform", "win32")
        monkeypatch.setattr(ar_mod.shutil, "which", lambda _: "C:/wt.exe")

        custom_launcher = WtLauncher("C:/wt.exe")
        custom_launcher._window_name = "custom"

        runner = ar_mod.AgentRunner(
            task_id="t1", prompt="test", work_dir="C:/tmp",
            windowed=True,
            wt_window_name="old-window",
            terminal_launcher=custom_launcher,
        )
        assert runner._terminal_launcher is custom_launcher


# ======================================================================
# P-WORK-2.2 新增测试
# ======================================================================

class TestMacTerminalLauncherCreateFailed:
    """P-WORK-2.2: create_window 失败后 add_tab 应抛 RuntimeError。"""

    def test_create_window_timeout_add_tab_raises(self):
        """P-WORK-2.2: _create_failed=True 时 add_tab 应 raise RuntimeError。"""
        launcher = MacTerminalLauncher()
        launcher._create_failed = True
        with pytest.raises(RuntimeError, match="无法 add_tab"):
            launcher.add_tab("title", ["python", "script.py"])

    def test_create_window_not_failed_add_tab_works(self, monkeypatch):
        """_create_failed 未设置时 add_tab 正常执行。"""
        popen_calls = []

        class FakePopen:
            def __init__(self, cmd, **kw):
                popen_calls.append(cmd)
                self.pid = 200

        monkeypatch.setattr(subprocess, "Popen", FakePopen)

        launcher = MacTerminalLauncher()
        # _create_failed 未设置（默认），add_tab 应正常执行
        launcher.add_tab("title", ["python", "script.py"])
        assert len(popen_calls) == 1
