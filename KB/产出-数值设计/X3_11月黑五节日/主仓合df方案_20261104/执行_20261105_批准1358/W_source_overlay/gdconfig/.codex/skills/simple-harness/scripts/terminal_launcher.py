#!/usr/bin/env python3
"""
跨平台终端窗口/tab 启动器。

支持:
  - Windows Terminal (wt.exe): 命名窗口 + tab 管理
  - macOS Terminal.app: AppleScript 驱动的窗口 + tab 管理
  - macOS iTerm2 (如可用): 更可靠的 AppleScript API

用法:
  launcher = TerminalLauncher.detect()
  if launcher:
      launcher.create_window("my-app", "Monitor", ["python", "monitor.py"])
      time.sleep(1.5)
      launcher.add_tab("Agent 1", ["python", "agent.py", "--id", "1"])
"""

import os
import shlex
import shutil
import subprocess
import sys
import time
from typing import List, Optional


def _applescript_escape(s):
    """AppleScript 双引号字符串字面量转义: 反斜杠先行，再双引号。"""
    return s.replace("\\", "\\\\").replace('"', '\\"')


def _popen_with_winerror_retry(cmd, max_attempts=3, **kwargs):
    """Win11 wt/ConPTY 偶发 0x800700E8 (winerror 232, ERROR_NO_DATA)，重试可恢复。

    Why: wt.exe new-tab 启动 python.exe 时 ConPTY 管道偶发断裂；首次 Popen
    抛 OSError(winerror=232)。指数回退重试通常能成功。其他错误立即抛。
    """
    last_exc = None
    for attempt in range(max_attempts):
        try:
            return subprocess.Popen(cmd, **kwargs)
        except OSError as e:
            last_exc = e
            if getattr(e, "winerror", 0) == 232 and attempt + 1 < max_attempts:
                time.sleep(0.5 * (attempt + 1))
                continue
            raise
    raise last_exc  # pragma: no cover


class TerminalLauncher:
    """跨平台终端窗口/tab 管理基类。"""

    @staticmethod
    def detect(silent_mode=False):
        """检测当前平台最佳 launcher。silent_mode 时返回 None（不开 tab 窗口）。"""
        if silent_mode:
            return None
        if sys.platform == "win32":
            wt_path = shutil.which("wt")
            if wt_path:
                return WtLauncher(wt_path)
        elif sys.platform == "darwin":
            if _mac_app_exists("iTerm"):
                return ITermLauncher()
            return MacTerminalLauncher()
        return None

    def create_window(self, name, title, cmd, cwd=None):
        """创建命名窗口，第一个 tab 执行 cmd。返回 launcher 进程。

        cwd: 可选，新 tab 的工作目录。wt 默认用 profile 的 startingDirectory（家目录），
        会让相对路径 --mission-dir .simple-harness 解析到错误位置。显式传 cwd 可避免。
        """
        raise NotImplementedError

    def add_tab(self, title, cmd, cwd=None):
        """在已有窗口中添加 tab 执行 cmd。返回 launcher 进程。

        cwd: 可选，新 tab 的工作目录。同 create_window 的说明。
        """
        raise NotImplementedError

    @property
    def is_fire_and_forget(self):
        """launcher 进程是否 fire-and-forget（wt/osascript 均如此）。"""
        return True

    @property
    def platform_name(self):
        raise NotImplementedError


class WtLauncher(TerminalLauncher):
    """Windows Terminal (wt.exe) launcher。"""

    def __init__(self, wt_path):
        self._wt_path = wt_path
        self._window_name = None

    def create_window(self, name, title, cmd, cwd=None):
        self._window_name = name
        wt_cmd = [self._wt_path, "-w", name]
        if cwd:
            wt_cmd += ["-d", cwd]
        wt_cmd += ["--title", title, "--"] + cmd
        return _popen_with_winerror_retry(wt_cmd)

    def add_tab(self, title, cmd, cwd=None):
        if not self._window_name:
            raise RuntimeError("create_window() must be called first")
        wt_cmd = [self._wt_path, "-w", self._window_name, "new-tab"]
        if cwd:
            wt_cmd += ["-d", cwd]
        wt_cmd += ["--title", title, "--"] + cmd
        return _popen_with_winerror_retry(wt_cmd)

    @property
    def platform_name(self):
        return "wt"


class MacTerminalLauncher(TerminalLauncher):
    """macOS Terminal.app launcher (AppleScript)。"""

    def __init__(self):
        self._window_id = None

    def create_window(self, name, title, cmd, cwd=None):
        shell_cmd = " ".join(shlex.quote(c) for c in cmd)
        if cwd:
            shell_cmd = "cd {} && {}".format(shlex.quote(cwd), shell_cmd)
        as_cmd = _applescript_escape(shell_cmd)
        as_title = _applescript_escape(title)

        script = (
            'tell application "Terminal"\n'
            '    activate\n'
            '    do script "{cmd}"\n'
            '    delay 0.3\n'
            '    set theWindow to front window\n'
            '    set custom title of front tab of theWindow to "{title}"\n'
            '    return id of theWindow as text\n'
            'end tell'
        ).format(cmd=as_cmd, title=as_title)

        proc = subprocess.Popen(
            ["osascript", "-e", script],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            stdout, _ = proc.communicate(timeout=10)
            wid = stdout.decode().strip()
            if wid:
                self._window_id = wid
        except subprocess.TimeoutExpired:
            # R3 P-WORK-3.6: osascript 超时（多见于 macOS 权限弹窗等待用户确认）
            # 旧实现 `except Exception: pass` 静默吞掉，self._window_id=None，
            # 之后 add_tab 走无 window_id 分支的 keystroke 路径同样失败，
            # orchestrator 仍以为窗口已创建。这里显式 WARN + 设置失败标志，
            # 让上层调用方可以决定 fallback（如降级 piped 模式）。
            import sys as _sys
            _sys.stderr.write(
                "[terminal_launcher] WARNING: macOS Terminal create_window osascript "
                "超时 10s（可能因权限弹窗）；建议授予 Terminal 自动化权限或降级 piped 模式\n")
            _sys.stderr.flush()
            self._create_failed = True
            try:
                proc.kill()
            except Exception:
                pass
        except Exception:
            pass
        return proc

    def add_tab(self, title, cmd, cwd=None):
        # P-WORK-2.2: create_window 超时/失败后不允许继续（会静默失败）
        if getattr(self, "_create_failed", False):
            raise RuntimeError(
                "MacTerminalLauncher.create_window 已失败（超时/权限），"
                "无法 add_tab；请降级为 piped 模式或授予 Terminal 自动化权限")
        shell_cmd = " ".join(shlex.quote(c) for c in cmd)
        if cwd:
            shell_cmd = "cd {} && {}".format(shlex.quote(cwd), shell_cmd)
        as_cmd = _applescript_escape(shell_cmd)
        as_title = _applescript_escape(title)

        # R3 P-WORK-3.5: 用 `do script` 不传 `in window` 让 Terminal 自动新 tab，
        # 移除 `keystroke "t" using command down` 模拟按键（headless / 多显示器 /
        # Terminal.app 未聚焦时不可靠，按键发到错误 app）。
        # 仅在 window_id 已存在时尝试激活已有窗口；fallback 由 do script 自带。
        if self._window_id:
            script = (
                'tell application "Terminal"\n'
                '    activate\n'
                '    set index of window id {wid} to 1\n'
                '    do script "{cmd}"\n'
                '    set custom title of front tab of front window to "{title}"\n'
                'end tell'
            ).format(wid=self._window_id, cmd=as_cmd, title=as_title)
        else:
            script = (
                'tell application "Terminal"\n'
                '    activate\n'
                '    do script "{cmd}"\n'
                '    set custom title of front tab of front window to "{title}"\n'
                'end tell'
            ).format(cmd=as_cmd, title=as_title)

        return subprocess.Popen(
            ["osascript", "-e", script],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    @property
    def platform_name(self):
        return "terminal.app"


class ITermLauncher(TerminalLauncher):
    """macOS iTerm2 launcher (AppleScript)。比 Terminal.app 更可靠的 tab API。"""

    def __init__(self):
        self._created = False

    def create_window(self, name, title, cmd, cwd=None):
        shell_cmd = " ".join(shlex.quote(c) for c in cmd)
        if cwd:
            shell_cmd = "cd {} && {}".format(shlex.quote(cwd), shell_cmd)
        as_cmd = _applescript_escape(shell_cmd)
        as_title = _applescript_escape(title)

        script = (
            'tell application "iTerm2"\n'
            '    activate\n'
            '    create window with default profile\n'
            '    tell current session of current window\n'
            '        write text "{cmd}"\n'
            '        set name to "{title}"\n'
            '    end tell\n'
            'end tell'
        ).format(cmd=as_cmd, title=as_title)

        proc = subprocess.Popen(
            ["osascript", "-e", script],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            proc.wait(timeout=10)
        except Exception:
            pass
        self._created = True
        return proc

    def add_tab(self, title, cmd, cwd=None):
        shell_cmd = " ".join(shlex.quote(c) for c in cmd)
        if cwd:
            shell_cmd = "cd {} && {}".format(shlex.quote(cwd), shell_cmd)
        as_cmd = _applescript_escape(shell_cmd)
        as_title = _applescript_escape(title)

        script = (
            'tell application "iTerm2"\n'
            '    activate\n'
            '    tell current window\n'
            '        create tab with default profile\n'
            '        tell current session\n'
            '            write text "{cmd}"\n'
            '            set name to "{title}"\n'
            '        end tell\n'
            '    end tell\n'
            'end tell'
        ).format(cmd=as_cmd, title=as_title)

        return subprocess.Popen(
            ["osascript", "-e", script],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    @property
    def platform_name(self):
        return "iterm2"


def _mac_app_exists(app_name):
    """检查 macOS 应用是否已安装。"""
    if sys.platform != "darwin":
        return False
    try:
        result = subprocess.run(
            ["osascript", "-e",
             'tell application "System Events" to (name of processes) contains "{}"'.format(app_name)],
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode == 0 and "true" in result.stdout.lower():
            return True
        common_paths = [
            "/Applications/{}.app".format(app_name),
            "/Applications/{0}/{0}.app".format(app_name),
            os.path.expanduser("~/Applications/{}.app".format(app_name)),
        ]
        return any(os.path.isdir(p) for p in common_paths)
    except Exception:
        return False
