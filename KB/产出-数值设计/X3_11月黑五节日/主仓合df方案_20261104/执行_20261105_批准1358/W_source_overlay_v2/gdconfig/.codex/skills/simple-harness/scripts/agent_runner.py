#!/usr/bin/env python3
"""
Agent Runner — 单个 CLI 子进程的启动、监控和结果收集。

支持两种模式:
  - pipe 模式: 通过当前 CliAdapter 构建命令并从 stdout 读取事件
  - resume 模式: 通过当前 CliAdapter 恢复超时的 session

分层超时检测:
  - startup_timeout: 启动后首个事件的等待上限 (默认 3 分钟)
  - idle_timeout: 两个事件之间的最大间隔 (默认 10 分钟)
  - total_timeout: 单次执行的总时间上限 (默认 60 分钟)

stderr 监控: 后台线程实时读取 stderr，捕获认证/网络/rate-limit 等错误信息。
"""

import collections
import json
import logging
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Deque, Dict, List, Optional

# 同目录导入
from cli_adapter import CliAdapter, ResolvedParam, get_default_adapter
from io_utils import write_json_atomic
from ndjson_parser import NdjsonStreamReader, NdjsonTimeoutError, TimeoutType
from result_collector import ResultCollector

_LAUNCH_LOGGER = logging.getLogger("simple_harness.agent_runner")

# 延迟导入 FileTailReader（避免循环依赖，仅窗口模式使用）
_FileTailReader = None


def _get_file_tail_reader():
    global _FileTailReader
    if _FileTailReader is None:
        from file_tail_reader import FileTailReader
        _FileTailReader = FileTailReader
    return _FileTailReader


STDERR_MAX_LINES = 200


def _diagnose_launch_failure(err: BaseException, cli_path: str,
                             stderr_text: str) -> str:
    """把 subprocess 启动失败转成可操作的诊断建议。
    特别关注 macOS Gatekeeper / quarantine（com.apple.quarantine 扩展属性导致
    `claude` 二进制被阻止执行），以及跨平台的路径/权限问题。返回值会被拼接进
    AgentResult.error，供使用者直接看到该怎么修复。"""
    msg = str(err)
    lower = (msg + "\n" + (stderr_text or "")).lower()

    hints: List[str] = []
    if isinstance(err, FileNotFoundError):
        hints.append(
            "CLI 二进制找不到: {}。检查 cli_path 配置或环境变量 "
            "SIMPLE_HARNESS_CLI_PATH / CLAUDE_CLI_PATH 是否指向真实可执行文件。"
            .format(cli_path))
    if isinstance(err, PermissionError) or "permission denied" in lower:
        hints.append(
            "无执行权限。Unix 下尝试 `chmod +x {}`；macOS 若是从浏览器或压缩包"
            "下载的二进制，需额外执行 `xattr -d com.apple.quarantine {}` 解除"
            "Gatekeeper 隔离。".format(cli_path, cli_path))
    if sys.platform == "darwin" and (
            "killed: 9" in lower
            or "cannot be opened because the developer cannot be verified" in lower
            or "operation not permitted" in lower):
        hints.append(
            "macOS Gatekeeper 拦截。执行 "
            "`xattr -d com.apple.quarantine {}` 解除隔离，或在系统设置 → 隐私与安全性"
            "中允许该二进制运行。".format(cli_path))
    if not hints:
        return "启动失败: {}".format(msg)
    return "启动失败: {}\n诊断建议:\n  - {}".format(msg, "\n  - ".join(hints))


def _kill_process_tree(proc: subprocess.Popen, graceful_timeout: float = 3.0) -> None:
    """跨平台终止进程树。
    - Windows: 用 taskkill /F /T 杀整棵进程树，避免只杀 cmd.exe 壳而留下实际子进程。
    - Unix/Mac: 先发 SIGTERM 给进程组让子进程有机会清理（如 node.js LSP），
      等待 graceful_timeout 秒后若仍存活再发 SIGKILL（Fix 21）。
      需配合 start_new_session=True 确保进程组隔离。
    """
    if proc is None or proc.poll() is not None:
        return
    if sys.platform == "win32":
        killed = False
        try:
            result = subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True, timeout=10,
            )
            killed = result.returncode == 0
        except Exception:
            pass
        if not killed:
            # P-WORK-1.1: tasklist 替代 wmic（Win11 24H2 已移除 wmic）
            # 优先级：tasklist /FI → PowerShell Get-CimInstance → psutil
            _MAX_DESC_DEPTH = 20

            def _collect_descendants_tasklist(parent_pid: int, depth: int = 0) -> list:
                """用 tasklist /FI "ParentProcessId eq <PID>" 枚举直接子进程，递归收集。"""
                if depth >= _MAX_DESC_DEPTH:
                    sys.stderr.write(
                        "[agent_runner] WARNING: _collect_descendants 触及深度上限 "
                        "{}，停止下钻 parent_pid={}\n".format(_MAX_DESC_DEPTH, parent_pid))
                    sys.stderr.flush()
                    return []
                result = []
                try:
                    r = subprocess.run(
                        ["tasklist",
                         "/FI", "ParentProcessId eq {}".format(parent_pid),
                         "/FO", "CSV", "/NH"],
                        capture_output=True, timeout=10, text=True,
                    )
                    if r.returncode == 0:
                        import csv, io as _io
                        for row in csv.reader(_io.StringIO(r.stdout)):
                            if len(row) >= 2:
                                try:
                                    child = int(row[1].strip('"'))
                                    if child != parent_pid:
                                        result.append(child)
                                        result.extend(
                                            _collect_descendants_tasklist(child, depth + 1))
                                except (ValueError, IndexError):
                                    pass
                except FileNotFoundError:
                    sys.stderr.write(
                        "[agent_runner] WARNING: tasklist 不可用，尝试 PowerShell\n")
                    sys.stderr.flush()
                    raise
                except Exception as _e:
                    sys.stderr.write(
                        "[agent_runner] WARNING: tasklist 枚举 parent_pid={} 失败: {}\n".format(
                            parent_pid, _e))
                    sys.stderr.flush()
                return result

            def _collect_descendants_powershell(parent_pid: int) -> list:
                """PowerShell Get-CimInstance fallback（tasklist 不可用时）。"""
                try:
                    ps_cmd = (
                        "Get-CimInstance Win32_Process | "
                        "Where-Object {{ $_.ParentProcessId -eq {pid} }} | "
                        "Select-Object -ExpandProperty ProcessId"
                    ).format(pid=parent_pid)
                    r = subprocess.run(
                        ["powershell", "-NoProfile", "-NonInteractive",
                         "-Command", ps_cmd],
                        capture_output=True, timeout=15, text=True,
                    )
                    result = []
                    if r.returncode == 0:
                        for ln in r.stdout.splitlines():
                            ln = ln.strip()
                            if ln.isdigit():
                                child = int(ln)
                                result.append(child)
                                result.extend(_collect_descendants_powershell(child))
                    return result
                except Exception as _e:
                    sys.stderr.write(
                        "[agent_runner] WARNING: PowerShell 枚举 parent_pid={} 失败: {}\n".format(
                            parent_pid, _e))
                    sys.stderr.flush()
                    return []

            def _collect_descendants_psutil(parent_pid: int) -> list:
                """psutil 兜底（若已安装）。"""
                try:
                    import psutil
                    p = psutil.Process(parent_pid)
                    return [c.pid for c in p.children(recursive=True)]
                except Exception:
                    return []

            try:
                # P-WORK-2.4: all_pids 包含根 PID 自身
                try:
                    all_pids = _collect_descendants_tasklist(proc.pid)
                except FileNotFoundError:
                    all_pids = _collect_descendants_powershell(proc.pid)
                    if not all_pids:
                        all_pids = _collect_descendants_psutil(proc.pid)
                # 末尾追加根 PID，reversed 先杀叶子再杀根
                all_pids.append(proc.pid)
                for child_pid in reversed(all_pids):
                    try:
                        subprocess.run(
                            ["taskkill", "/F", "/PID", str(child_pid)],
                            capture_output=True, timeout=5,
                        )
                    except Exception as _ek:
                        sys.stderr.write(
                            "[agent_runner] WARNING: taskkill PID={} 失败: {}\n".format(
                                child_pid, _ek))
                        sys.stderr.flush()
            except Exception:
                pass
    else:
        # Fix 21: 先 SIGTERM 优雅停止，给子进程（node 等）清理机会
        try:
            pgid = os.getpgid(proc.pid)
            os.killpg(pgid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError, OSError):
            pass
        # 等待 graceful_timeout 秒
        try:
            proc.wait(timeout=graceful_timeout)
        except subprocess.TimeoutExpired:
            # 超时仍存活，SIGKILL 强制终止
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError, OSError):
                pass
    # 兜底：直接 kill 进程本身（Windows taskkill 失败时也会走到这里）
    # P-WORK-2.4: kill/terminate 失败记 WARNING 而不是 pass
    try:
        proc.kill()
    except OSError as _e_kill:
        sys.stderr.write(
            "[agent_runner] WARNING: proc.kill() PID={} 失败: {}\n".format(proc.pid, _e_kill))
        sys.stderr.flush()

class AgentResult:
    """Agent 执行结果。"""

    __slots__ = (
        "task_id", "status", "session_id", "output_text",
        "tool_uses", "events", "duration_seconds", "error",
        "num_turns", "total_cost_usd", "timeout_type", "stderr_output",
        "is_rate_limited", "rate_limit_message",
    )

    def __init__(
        self,
        task_id: str,
        status: str,           # SUCCESS, TIMEOUT, FAILED, KILLED
        session_id: Optional[str] = None,
        output_text: str = "",
        tool_uses: Optional[List[dict]] = None,
        events: Optional[List[dict]] = None,
        duration_seconds: float = 0.0,
        error: Optional[str] = None,
        num_turns: int = 0,
        total_cost_usd: float = 0.0,
        timeout_type: Optional[str] = None,  # "startup" / "idle" / "total" / None
        stderr_output: str = "",
        is_rate_limited: bool = False,
        rate_limit_message: Optional[str] = None,
    ):
        self.task_id = task_id
        self.status = status
        self.session_id = session_id
        self.output_text = output_text
        self.tool_uses = tool_uses or []
        self.events = events or []
        self.duration_seconds = duration_seconds
        self.error = error
        self.num_turns = num_turns
        self.total_cost_usd = total_cost_usd
        self.timeout_type = timeout_type
        self.stderr_output = stderr_output
        self.is_rate_limited = is_rate_limited
        # rate_limit_message：命中 rate-limit 检测时保留原始文案（单行，含 "resets ..." 字样），
        # orchestrator 可据此解析重置时刻；None 表示未命中或没拿到有意义的消息。
        self.rate_limit_message = rate_limit_message

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "session_id": self.session_id,
            "output_text": self.output_text[:2000],  # 截断避免过大
            "tool_use_count": len(self.tool_uses),
            "event_count": len(self.events),
            "duration_seconds": self.duration_seconds,
            "error": self.error,
            "num_turns": self.num_turns,
            "total_cost_usd": self.total_cost_usd,
            "timeout_type": self.timeout_type,
            "is_rate_limited": self.is_rate_limited,
            "rate_limit_message": self.rate_limit_message,
        }


class AgentRunner:
    """启动单个 CLI 子进程，监控输出，处理超时。"""

    def __init__(
        self,
        task_id: str,
        prompt: str,
        work_dir: str,
        allowed_tools: Optional[List[str]] = None,
        model: Optional[str] = None,
        max_turns: Optional[int] = None,
        timeout_minutes: int = 60,          # 总超时
        startup_timeout_minutes: int = 3,   # 启动超时
        idle_timeout_minutes: int = 10,     # 空闲超时
        session_id: Optional[str] = None,   # 用于 resume
        fork_session: bool = False,         # True 时启动加 --fork-session（复制原 session 历史到新分支）
        permission_mode: Optional[str] = None,
        name: Optional[str] = None,
        transcript_path: Optional[str] = None,  # NDJSON transcript 持久化路径
        heartbeat_path: Optional[str] = None,   # 心跳文件路径
        windowed: bool = False,             # Windows 独立窗口模式
        cli_path: Optional[str] = None,     # CLI 路径（默认从适配器解析）
        effort: Optional[str] = None,       # 抽象 effort（low/medium/high/xhigh），由 adapter 翻译
        wt_window_name: Optional[str] = None,  # DEPRECATED: 用 terminal_launcher 代替
        terminal_launcher=None,  # TerminalLauncher 实例（跨平台 tab 模式）
        adapter: Optional[CliAdapter] = None,  # CLI 适配器（默认 ClaudeCliAdapter）
        tier: Optional[str] = None,         # 调用方 tier 名称，仅用于日志（worker/advanced/...）
        role: Optional[str] = None,         # 调用方角色，仅用于日志（worker/audit/summarize）
        loop_detection_threshold: int = 10,  # 同一工具+参数指纹重复 N 次即判死循环（0=禁用）
    ):
        self._task_id = task_id

        # Fix 5: task_id 白名单校验，防止 shell=True 下的命令注入
        if not re.match(r'^[a-zA-Z0-9_-]+$', task_id):
            raise ValueError(
                "非法 task_id: '{}' (只允许字母、数字、下划线、连字符)".format(task_id))

        self._prompt = prompt
        self._work_dir = work_dir
        self._allowed_tools = allowed_tools
        self._model = model
        self._max_turns = max_turns
        self._total_timeout = timeout_minutes * 60
        self._startup_timeout = startup_timeout_minutes * 60
        self._idle_timeout = idle_timeout_minutes * 60
        self._session_id = session_id
        self._fork_session = bool(fork_session) and session_id is not None
        self._permission_mode = permission_mode
        self._name = name
        self._is_resume = session_id is not None
        self._transcript_path = transcript_path
        self._heartbeat_path = heartbeat_path
        if windowed and sys.platform not in ("win32", "darwin"):
            import logging
            logging.getLogger(__name__).warning(
                "windowed=True 在 %s 上不可用，已降级为 piped 模式",
                sys.platform)
        self._windowed = windowed and (sys.platform in ("win32", "darwin"))
        # 适配器集中处理 CLI 路径解析（shutil.which + shell=True 兜底）与命令构造
        self._adapter = adapter or get_default_adapter()
        if cli_path:
            # 允许显式覆盖，同类型 adapter 重建以解析新路径
            self._adapter = type(self._adapter)(cli_path=cli_path)
        self._cli_path = self._adapter.resolved_path
        self._use_shell = self._adapter.use_shell_fallback and (sys.platform == "win32")
        self._effort = effort
        self._tier = tier
        self._role = role
        self._result_collector: Optional[ResultCollector] = None
        if role == "worker":
            self._result_collector = ResultCollector()
        self._wt_window_name = wt_window_name
        self._terminal_launcher = terminal_launcher
        if wt_window_name and not terminal_launcher:
            wt_path = shutil.which("wt")
            if wt_path:
                from terminal_launcher import WtLauncher
                _compat = WtLauncher(wt_path)
                _compat._window_name = wt_window_name
                self._terminal_launcher = _compat
        self._process: Optional[subprocess.Popen] = None  # 暴露给外部用于 kill
        self._rate_limit_event = threading.Event()  # 实时 stderr rate limit 检测
        # 死循环检测：worker 反复调用相同 (tool_name, input_fp) 时主动 kill。
        # 触发场景：sonnet 等模型在某些 prompt 上撞进 degenerate loop（如反复 wc -l 同一文件、
        # 反复发空 Write({})），idle_timeout 因为持续有事件不会触发，total_timeout 60min
        # 是唯一兜底——本机制把代价从 60min 降到几十秒。
        self._loop_detection_threshold = max(0, int(loop_detection_threshold or 0))
        self._file_access_loop_threshold = max(3, self._loop_detection_threshold // 2)
        self._loop_event = threading.Event()
        self._loop_signature: Optional[str] = None
        # 滑动窗口：只统计最近 N 次工具调用内的重复，避免长 session 中合法重复累积触发。
        # 窗口大小 = threshold * 4（确保真正的紧密循环在窗口内就能被检测到）。
        self._loop_window_size = max(200, self._loop_detection_threshold * 4)
        self._tool_call_history: list = []  # [(signature, index), ...]
        self._tool_call_counter: "collections.Counter[str]" = collections.Counter()
        self._tool_call_index: int = 0  # 全局递增索引

        # 启动前把抽象 model/effort 翻译成当前 CLI 能识别的值。
        # 失败（未映射）时 ResolvedParam.warning 非空，此处显式告警而不是静默
        # fallback 到 CLI 默认——避免"我指定了 xhigh 但 LLM 实际跑 medium"这类哑灾难。
        self._resolved_model: ResolvedParam = self._adapter.resolve_model(model)
        self._resolved_effort: ResolvedParam = self._adapter.resolve_effort_for_model(model, effort)
        self._log_launch_resolution()

    def terminate(self) -> None:
        """外部调用：优雅终止子进程树（用于 rate limit 全局中断）。
        复用 _kill_process_tree 的 SIGTERM→等待→SIGKILL 递进，避免遗留 node 等子进程
        （Fix 21 一致）。Windows 直接 taskkill /F /T。
        """
        proc = self._process
        if proc is None or proc.poll() is not None:
            return
        _kill_process_tree(proc)

    def run(self) -> "AgentResult":
        """启动当前适配器对应的 CLI 并监控直到完成或超时。"""
        # R3 P-WORK-3.1: 显式 clear rate-limit event。AgentRunner 设计上是一次性
        # 对象，但若调用方（或 FakeAgentRunner 测试桩）复用同一实例多次 run()，
        # 旧 event 状态会让第二次干净执行被误判 rate-limited。与 _new_event_ctx 中的
        # start_time 重置对称，保持 run() 入口的状态隔离。
        self._rate_limit_event.clear()
        if self._windowed:
            return self._run_windowed()
        return self._run_piped()

    # ------------------------------------------------------------------
    # 公共事件处理方法（_run_piped 和 _run_windowed 共用）
    # ------------------------------------------------------------------

    # Fix 26: events 列表最大保留条数，防止长时间任务内存膨胀
    _MAX_EVENTS = 5000

    def _process_event(self, event: dict, ctx: dict) -> None:
        """处理单个事件，更新 ctx 中的累积状态。事件解析全部走 adapter。

        ctx keys: events, tool_uses, text_parts, session_id, num_turns,
                  total_cost, result_event, tool_count, start_time
        """
        events = ctx["events"]
        events.append(event)
        # Fix 26: 超出上限时保留最近的事件，避免内存无限增长
        if len(events) > self._MAX_EVENTS:
            ctx["events"] = events[-self._MAX_EVENTS:]

        text = self._adapter.extract_text(event)
        if text:
            ctx["text_parts"].append(text)

        tools = self._adapter.extract_tool_uses(event)
        ctx["tool_uses"].extend(tools)
        ctx["tool_count"] += len(tools)

        # 死循环检测：累计相同 (tool_name, input_fp) 出现次数，超阈值即 set 事件
        # 上层事件循环会检查 _loop_event 并 kill 子进程，避免烧 60min token。
        # 滑动窗口：只统计最近 _loop_window_size 次调用内的重复。
        if self._loop_detection_threshold > 0 and tools and not self._loop_event.is_set():
            for tool in tools:
                sig = self._tool_signature(tool)
                if not sig:
                    continue
                self._tool_call_index += 1
                self._tool_call_counter[sig] += 1
                self._tool_call_history.append((sig, self._tool_call_index))
                # 滑动窗口淘汰：移除超出窗口的旧条目
                while len(self._tool_call_history) > self._loop_window_size:
                    old_sig, _ = self._tool_call_history.pop(0)
                    self._tool_call_counter[old_sig] -= 1
                    if self._tool_call_counter[old_sig] <= 0:
                        del self._tool_call_counter[old_sig]
                # 快速检测：Read 反复访问同一路径（文件不存在循环）
                # 注意：不对 Bash 应用低阈值，因为长命令前缀会导致不同参数被截断为相同签名
                tool_name = tool.get("name") or tool.get("tool_name") or ""
                if tool_name == "Read" and self._file_access_loop_threshold > 0:
                    if self._tool_call_counter[sig] >= self._file_access_loop_threshold:
                        self._loop_signature = sig
                        self._loop_event.set()
                        break
                if self._tool_call_counter[sig] >= self._loop_detection_threshold:
                    self._loop_signature = sig
                    self._loop_event.set()
                    break

        if self._adapter.is_turn_event(event):
            ctx["num_turns"] += 1

        if self._heartbeat_path and tools:
            self._write_heartbeat(
                ctx["num_turns"], ctx["tool_count"], tools[-1],
                time.monotonic() - ctx["start_time"],
                self._process.pid if self._process else 0,
            )

        if self._adapter.is_result_event(event):
            ctx["result_event"] = event
            sid = self._adapter.extract_resume_hint(event)
            if sid:
                ctx["session_id"] = sid
            metadata = self._adapter.get_result_metadata(event)
            ctx["total_cost"] = metadata.get("total_cost_usd", 0.0)
            # 若 adapter 提供 num_turns 权威值（来自 result 事件），则覆盖启发式计数
            if "num_turns" in metadata and metadata["num_turns"]:
                ctx["num_turns"] = metadata["num_turns"]

        if self._result_collector:
            self._result_collector.process_event(event)

    def _build_result(self, status: str, ctx: dict, start_time: float, stderr_text: str = "",
                      error: Optional[str] = None, timeout_type: Optional[str] = None) -> "AgentResult":
        """从累积的 ctx 构建 AgentResult。"""
        duration = time.monotonic() - start_time
        # rate limit 来源三选一：stderr / 实时事件 / CLI 结构化 error 字段
        # 旧实现只看前两者，CLI 把 "You've hit your limit · resets ..." 写进 result event
        # 的错误体（落到 error 字段）时会漏判，导致 orchestrator 走 ERROR retry 而非全局冷却。
        rate_limited = (
            self._is_rate_limited(stderr_text)
            or self._rate_limit_event.is_set()
            or bool(error and self._is_rate_limited(error))
        )
        rate_msg = self._extract_rate_limit_line(stderr_text) if rate_limited else None
        # 兜底：从 error 文本里抽 rate-limit 行（含 "resets" 字段的优先）
        if rate_limited and not rate_msg and error:
            rate_msg = (self._extract_rate_limit_line(error)
                        or (error.strip().splitlines()[0] if error.strip() else error))
        return AgentResult(
            task_id=self._task_id,
            status=status,
            session_id=ctx.get("session_id", self._session_id),
            output_text="\n".join(ctx.get("text_parts", [])),
            tool_uses=ctx.get("tool_uses", []),
            events=ctx.get("events", []),
            duration_seconds=duration,
            error=error,
            num_turns=ctx.get("num_turns", 0),
            total_cost_usd=ctx.get("total_cost", 0.0),
            timeout_type=timeout_type,
            stderr_output=stderr_text[:2000],
            is_rate_limited=rate_limited,
            rate_limit_message=rate_msg,
        )

    def _extract_rate_limit_line(self, stderr_text: str) -> Optional[str]:
        """从多行 stderr 中挑出第一条命中 rate-limit pattern 的行（含 "resets" 字段的优先）。"""
        if not stderr_text:
            return None
        best_line = None
        for raw in stderr_text.splitlines():
            line = raw.strip()
            if not line:
                continue
            if self._is_rate_limited(line):
                # 含 "resets" 的行优先，orchestrator 要用它解析重置时刻
                if "reset" in line.lower() or "retry" in line.lower() or "hour" in line.lower():
                    return line
                if best_line is None:
                    best_line = line
        return best_line

    # 工具调用指纹截断长度——取前 1024 char。
    # 需要足够长以区分管道命令（如 `run-one --table X 2>&1 | python -c "..."`），
    # 否则不同参数的命令被截断为相同签名而误触发死循环检测。
    _TOOL_SIG_INPUT_LIMIT = 1024

    def _format_loop_error(self, sig_short: str) -> str:
        """根据死循环签名生成可操作的错误消息。"""
        if not self._loop_signature:
            return "检测到工具调用死循环：{} 重复 ≥{} 次".format(
                sig_short, self._loop_detection_threshold)
        parts = self._loop_signature.split("|", 1)
        tool_name = parts[0] if parts else ""
        threshold = (self._file_access_loop_threshold
                     if tool_name == "Read"
                     else self._loop_detection_threshold)
        if tool_name == "Read":
            return (
                "检测到死循环：Read 工具反复访问同一文件 (≥{} 次)。"
                "该文件可能不在你的 CWD 中。请使用 prompt 中「工作目录说明」给出的绝对路径读取项目文件。"
            ).format(threshold)
        elif tool_name == "Bash":
            return (
                "检测到死循环：Bash 工具反复执行相同命令 (≥{} 次)。"
                "如果是因为找不到文件/脚本，请使用 prompt 中「工作目录说明」给出的绝对路径访问项目文件。"
            ).format(threshold)
        return "检测到工具调用死循环：{} 重复 ≥{} 次".format(
            sig_short, self._loop_detection_threshold)

    @staticmethod
    def _tool_signature(tool: dict) -> str:
        """生成 (tool_name, input_fingerprint) 稳定字符串，用于死循环检测。

        - tool 形态由各 CliAdapter 提供，常见键为 name/input 或 tool_name/tool_input。
        - input 用 sort_keys=True 序列化保证字段顺序无关；非 JSON-serializable 时退回 repr。
        - 截断到 _TOOL_SIG_INPUT_LIMIT 字符避免内存膨胀（同时让"前缀相同的超长命令"也能命中）。
        - 空 input（如 Write({})）也能产生稳定签名，正好命中"反复发空 Write"这类退化模式。
        """
        if not isinstance(tool, dict):
            return ""
        name = tool.get("name") or tool.get("tool_name") or ""
        raw = tool.get("input")
        if raw is None:
            raw = tool.get("tool_input", {})
        try:
            body = json.dumps(raw, sort_keys=True, ensure_ascii=False)
        except (TypeError, ValueError):
            body = repr(raw)
        if len(body) > AgentRunner._TOOL_SIG_INPUT_LIMIT:
            body = body[:AgentRunner._TOOL_SIG_INPUT_LIMIT]
        return "{}|{}".format(name, body)

    @staticmethod
    def _new_event_ctx(start_time: float, session_id: Optional[str] = None) -> dict:
        """创建事件处理上下文。"""
        return {
            "events": [],
            "tool_uses": [],
            "text_parts": [],
            "session_id": session_id,
            "num_turns": 0,
            "total_cost": 0.0,
            "result_event": None,
            "tool_count": 0,
            "start_time": start_time,
        }

    def _run_windowed(self) -> "AgentResult":
        """窗口模式：在独立 console 窗口中运行 CLI，通过文件 IPC 获取事件。"""
        from file_tail_reader import FileTailReader

        start_time = time.monotonic()
        prompt_file = None
        reader = None  # P-WORK-1.2: finally 中需要访问

        # IPC 文件路径
        task_dir = os.path.dirname(self._transcript_path) if self._transcript_path else None
        if not task_dir:
            task_dir = tempfile.mkdtemp(prefix="lm-window-{}-".format(self._task_id))

        ndjson_path = self._transcript_path or os.path.join(task_dir, "transcript.ndjson")
        stderr_path = os.path.join(task_dir, "window_stderr.log")
        sentinel_path = os.path.join(task_dir, "window_exit.json")
        output_path = os.path.join(task_dir, "output.txt")  # 人类可读转写

        # 清理上次残留的 sentinel
        for p in (sentinel_path,):
            if os.path.isfile(p):
                try:
                    os.remove(p)
                except OSError:
                    pass

        try:
            # 1. 写 prompt 到临时文件
            prompt_file = self._write_prompt_file()

            # 2. 构建当前 CLI 命令
            cmd = self._build_command()

            # 3. 将 cmd 列表写入文件（通过 --cmd-file 传递）。
            # 不用 --cmd 直接传 JSON，因为 wt.exe new-tab 的参数解析器不识别
            # Windows `\"` 转义，会把 JSON 字符串里的嵌套引号拆碎，导致
            # 错误 0x80070002（系统找不到指定的文件）。文件传递完全绕开命令
            # 行引用问题，同时兼容所有平台。
            cmd_file = os.path.join(task_dir, "window_cmd.json")
            os.makedirs(task_dir, exist_ok=True)
            with open(cmd_file, "w", encoding="utf-8") as f:
                json.dump(cmd, f, ensure_ascii=False)

            # 4. 构建 agent_window.py 命令
            window_script = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "agent_window.py"
            )
            window_cmd = [
                sys.executable, window_script,
                "--task-id", self._task_id,
                "--cmd-file", cmd_file,
                "--work-dir", self._work_dir,
                "--ndjson-path", ndjson_path,
                "--stderr-path", stderr_path,
                "--sentinel-path", sentinel_path,
                "--prompt-file", prompt_file,
                "--output-path", output_path,
                "--cli-type", self._adapter.name,
                "--window-title", "Simple-Harness: {} ({})".format(
                    self._task_id, self._name or "agent"),
            ]

            # 5. 启动窗口进程
            _new_console = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
            is_tab_mode = False
            tab_title = "SH: {} ({})".format(self._task_id, self._name or "agent")

            if self._terminal_launcher:
                try:
                    # 显式 cwd=self._work_dir：wt 默认用 profile 的 startingDirectory
                    # （家目录），相对路径会解析错位。agent_window.py 内部也会重新 cd
                    # 到 --work-dir，但显式传 cwd 提供第一道保险。
                    self._process = self._terminal_launcher.add_tab(
                        tab_title, window_cmd, cwd=self._work_dir)
                except RuntimeError as _rt_err:
                    # P-WORK-2.2: create_window 失败（如 macOS 权限弹窗），降级为有意义的 FAILED
                    duration = time.monotonic() - start_time
                    return AgentResult(
                        task_id=self._task_id,
                        status="FAILED",
                        duration_seconds=duration,
                        error="terminal_launcher.add_tab 失败，无法启动窗口: {}".format(_rt_err),
                    )
                is_tab_mode = self._terminal_launcher.is_fire_and_forget
            elif sys.platform == "darwin":
                import shlex as _shlex
                shell_cmd = " ".join(_shlex.quote(c) for c in window_cmd)
                safe = shell_cmd.replace("\\", "\\\\").replace('"', '\\"')
                self._process = subprocess.Popen(
                    ["osascript", "-e",
                     'tell application "Terminal" to do script "{}"'.format(safe)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                is_tab_mode = True
            else:
                # Win11 默认终端为 wt.exe 时，CREATE_NEW_CONSOLE 会走 ConPTY，
                # 偶发 0x800700E8 (ERROR_NO_DATA) 管道断裂。重试后降级到无窗口模式。
                _NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                for _attempt in range(3):
                    try:
                        self._process = subprocess.Popen(
                            window_cmd,
                            creationflags=_new_console,
                        )
                        break
                    except OSError as _e:
                        if getattr(_e, "winerror", 0) == 232 and _attempt < 2:
                            time.sleep(0.5 * (_attempt + 1))
                            continue
                        self._log("CREATE_NEW_CONSOLE 失败 (winerror={}), 降级无窗口模式".format(
                            getattr(_e, "winerror", "?")))
                        self._process = subprocess.Popen(
                            window_cmd,
                            creationflags=_NO_WINDOW,
                        )

            # 5. 创建 FileTailReader
            # Fix 20: wt tab 模式下不传进程句柄，改为纯 sentinel 驱动退出检测
            reader = FileTailReader(ndjson_path, stderr_path, sentinel_path,
                                    process=None if is_tab_mode else self._process)

            # 6. 事件循环
            ctx = self._new_event_ctx(start_time, self._session_id)
            stderr_lines = collections.deque(maxlen=STDERR_MAX_LINES)  # 线程安全的有界队列

            # P-WORK-2.1: 窗口模式专属 stderr tail 线程，持续检测 rate-limit
            # （piped 模式由 _stderr_reader_thread 承担，windowed 模式此前缺失）
            _windowed_stderr_stop = threading.Event()

            def _windowed_stderr_tail():
                """后台持续 tail stderr 文件，检测到 rate-limit 立即 set event。"""
                pos = 0
                while not _windowed_stderr_stop.is_set():
                    try:
                        if os.path.isfile(stderr_path):
                            with open(stderr_path, "r", encoding="utf-8", errors="replace") as _sf:
                                _sf.seek(pos)
                                chunk = _sf.read(4096)
                                if chunk:
                                    pos += len(chunk.encode("utf-8", errors="replace"))
                                    for _sl in chunk.splitlines():
                                        _sl = _sl.strip()
                                        if _sl:
                                            stderr_lines.append(_sl)
                                            if self._adapter.detect_rate_limit(_sl):
                                                self._rate_limit_event.set()
                                                return
                    except Exception:
                        pass
                    _windowed_stderr_stop.wait(timeout=1.0)

            _windowed_stderr_thread = threading.Thread(
                target=_windowed_stderr_tail, daemon=True)
            _windowed_stderr_thread.start()

            try:
                for event in reader.iter_events(
                    startup_timeout=self._startup_timeout,
                    idle_timeout=self._idle_timeout,
                    total_timeout=self._total_timeout,
                ):
                    self._process_event(event, ctx)

                    # 检查 stderr rate limit
                    new_stderr = reader.read_new_stderr()
                    if new_stderr:
                        stderr_lines.extend(new_stderr)
                        for sl in new_stderr:
                            if self._adapter.detect_rate_limit(sl):
                                self._rate_limit_event.set()
                                break

                    if self._rate_limit_event.is_set():
                        break

                    # 死循环检测命中 → kill 子进程，外层会返回 LOOP_DETECTED
                    if self._loop_event.is_set():
                        break

                    # 检查窗口进程是否被用户关闭
                    # Fix 19: 仅非零退出码时判定为"用户关闭"，exit_code=0 时
                    # sentinel 可能尚未写入，不应中断事件循环。
                    # Fix 20: wt tab 模式下跳过此检查——wt.exe 是 fire-and-forget
                    # 启动器，秒退是正常行为，不代表实际 worker 已退出。
                    if not is_tab_mode and self._process.poll() is not None and not reader.check_sentinel():
                        if self._process.returncode != 0:
                            # 窗口被关闭但没有 sentinel → 用户手动关闭
                            # 等一小段时间让 sentinel 有机会写入
                            time.sleep(0.5)
                            if not reader.check_sentinel():
                                break

            except NdjsonTimeoutError as te:
                # 超时：终止窗口进程
                _windowed_stderr_stop.set()
                self._terminate_window_process()
                stderr_text = "\n".join(list(stderr_lines))
                return self._build_result(
                    "TIMEOUT", ctx, start_time,
                    stderr_text=stderr_text,
                    error="超时({}): {}".format(te.timeout_type, str(te)),
                    timeout_type=te.timeout_type,
                )

            # 7. 检查 rate limit
            if self._rate_limit_event.is_set():
                _windowed_stderr_stop.set()
                self._terminate_window_process()
                stderr_text = "\n".join(list(stderr_lines))
                # R3 P-WORK-3.1（对称）: 与 _run_piped 路径（line 862）显式对齐，
                # 不依赖 _build_result 内部读 _rate_limit_event 的隐式行为，避免未来
                # 重构 _build_result 时该路径静默丢失 rate-limit 标志。
                _result = self._build_result(
                    "FAILED", ctx, start_time,
                    stderr_text=stderr_text,
                    error="实时检测到 rate limit (stderr)",
                )
                _result.is_rate_limited = True
                return _result

            # 7b. 死循环检测命中 → 立即返回 LOOP_DETECTED，由 orchestrator 判 FAILED
            if self._loop_event.is_set():
                _windowed_stderr_stop.set()
                self._terminate_window_process()
                stderr_text = "\n".join(list(stderr_lines))
                sig_short = (self._loop_signature or "")[:200]
                loop_error = self._format_loop_error(sig_short)
                return self._build_result(
                    "LOOP_DETECTED", ctx, start_time,
                    stderr_text=stderr_text,
                    error=loop_error,
                )

            # 8. 检查窗口是否被用户关闭（无 sentinel）
            # Fix 19: exit_code=0 时视为正常完成（sentinel 可能尚未写入），
            # 仅非零退出码才判定为"用户关闭窗口"。
            # Fix 20: wt tab 模式下跳过——wt.exe 秒退是正常行为。
            if not is_tab_mode and self._process.poll() is not None and not reader.check_sentinel():
                if self._process.returncode != 0:
                    stderr_text = "\n".join(list(stderr_lines))
                    return self._build_result(
                        "FAILED", ctx, start_time,
                        stderr_text=stderr_text,
                        error="用户关闭了窗口 (exit code: {})".format(
                            self._process.returncode),
                    )

            # P-WORK-2.1: 停止 stderr tail 线程
            _windowed_stderr_stop.set()
            _windowed_stderr_thread.join(timeout=2)

            # 9. 等待窗口进程退出（正常完成）
            try:
                self._process.wait(timeout=60)
            except subprocess.TimeoutExpired:
                self._process.kill()
                self._process.wait(timeout=10)

            stderr_text = "\n".join(list(stderr_lines))

            # 从 sentinel 获取退出信息
            # Fix 3.5: sentinel 缺失时读 process.returncode（已 wait 过，可拿到真值）
            exit_info = reader.get_exit_info()
            if exit_info:
                exit_code = exit_info.get(
                    "exit_code",
                    self._process.returncode if self._process is not None else 1,
                )
            else:
                exit_code = (
                    self._process.returncode
                    if self._process is not None and self._process.returncode is not None
                    else 1
                )

            status = self._determine_status(ctx["result_event"], exit_code)
            error = self._extract_error(ctx["result_event"], self._process, stderr_text)

            return self._build_result(
                status, ctx, start_time,
                stderr_text=stderr_text,
                error=error,
            )

        except Exception as e:
            duration = time.monotonic() - start_time
            return AgentResult(
                task_id=self._task_id,
                status="FAILED",
                duration_seconds=duration,
                error="窗口模式{}".format(
                    _diagnose_launch_failure(e, self._cli_path, "")),
            )

        finally:
            if self._process and self._process.poll() is None:
                self._terminate_window_process()
            # P-WORK-1.2: 仅当 sentinel 存在（agent_window.py 已读完 prompt 并退出）
            # 才 unlink prompt_file；Windows 上 unlink 后 open 会 FileNotFoundError。
            if prompt_file and os.path.isfile(prompt_file):
                sentinel_written = reader is not None and reader.check_sentinel()
                if sentinel_written:
                    try:
                        os.unlink(prompt_file)
                    except OSError:
                        pass

    def _terminate_window_process(self) -> None:
        """终止窗口进程。"""
        _kill_process_tree(self._process)

    def _run_piped(self) -> "AgentResult":
        """管道模式：原始实现，通过 PIPE 捕获 stdout/stderr。"""
        start_time = time.monotonic()
        prompt_file = None
        process = None
        reader = None
        stdin_file = None
        stderr_lines = collections.deque(maxlen=STDERR_MAX_LINES)  # 线程安全的有界队列
        stderr_thread: Optional[threading.Thread] = None

        try:
            # 1. 写 prompt 到临时文件
            prompt_file = self._write_prompt_file()

            # 2. 构建命令
            cmd = self._build_command()

            # 3. 准备环境变量（由 adapter 声明需要剥离的变量，例如 Claude 下的 CLAUDECODE）
            env = dict(os.environ)
            for var in self._adapter.get_excluded_env_vars():
                env.pop(var, None)

            # 3b. 规范化工作目录路径（防止特殊字符在 shell=True 下引发问题）
            safe_work_dir = os.path.normpath(os.path.abspath(self._work_dir))

            # 4. 准备 transcript 文件（NDJSON 持久化）
            transcript_file = None
            if self._transcript_path:
                os.makedirs(os.path.dirname(self._transcript_path), exist_ok=True)
                transcript_file = open(self._transcript_path, "a", encoding="utf-8")

            # 5. 启动子进程
            stdin_file = open(prompt_file, "r", encoding="utf-8")
            # Unix/Mac: start_new_session=True 让子进程成为新 session leader，
            # 从而可以通过 os.killpg() 杀掉整个进程组（含 node 等孙子进程）。
            extra_kwargs = {}
            if sys.platform != "win32":
                extra_kwargs["start_new_session"] = True
            self._process = process = subprocess.Popen(
                cmd,
                stdin=stdin_file,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=safe_work_dir,
                env=env,
                # Fix 3: 优先 shell=False（已通过 shutil.which 解析实际路径），
                # 仅在解析失败时 fallback 到 shell=True（Windows .cmd 脚本兼容）。
                shell=self._use_shell,
                **extra_kwargs,
            )

            # 5b. 启动 stderr 读取线程
            stderr_thread = threading.Thread(
                target=self._stderr_reader_thread,
                args=(process, stderr_lines),
                daemon=True,
            )
            stderr_thread.start()

            # 6. 流式读取：由 adapter 决定 reader 类型（Claude 下仍是 NDJSON）
            reader = self._adapter.create_reader(process)
            # Fix 11: 使用统一的事件上下文
            ctx = self._new_event_ctx(start_time, self._session_id)

            try:
                for event in reader.iter_events(
                    startup_timeout=self._startup_timeout,
                    idle_timeout=self._idle_timeout,
                    total_timeout=self._total_timeout,
                ):
                    # Fix 11: 统一使用 _process_event 处理事件（与 _run_windowed 一致）
                    self._process_event(event, ctx)

                    # 持久化 NDJSON 行（_process_event 不负责 transcript）
                    if transcript_file:
                        transcript_file.write(json.dumps(event, ensure_ascii=False) + "\n")
                        transcript_file.flush()

                    # 实时 rate limit 检测：stderr 线程发现 rate limit 信号
                    if self._rate_limit_event.is_set():
                        break

                    # 死循环检测命中 → 跳出循环，外层走 LOOP_DETECTED 返回
                    if self._loop_event.is_set():
                        break

            except NdjsonTimeoutError as te:
                # 分层超时处理：用 _kill_process_tree 杀进程树
                reader.stop()
                # Fix 3.6: kill 前先 close stderr，让 readline 立刻返回 EOF，
                # 避免 stderr_thread.join 等到 5s 超时才退出
                try:
                    if process and process.stderr:
                        process.stderr.close()
                except Exception:
                    pass
                _kill_process_tree(process)

                # 等待 stderr 线程结束
                if stderr_thread:
                    stderr_thread.join(timeout=5)

                duration = time.monotonic() - start_time
                stderr_text = "\n".join(list(stderr_lines))

                # 将 stderr 写入 transcript
                if transcript_file and stderr_text:
                    transcript_file.write(json.dumps({
                        "type": "_stderr",
                        "content": stderr_text[:2000],
                    }, ensure_ascii=False) + "\n")

                error_msg = "超时({}): {}".format(te.timeout_type, str(te))
                if stderr_text:
                    error_msg += " | stderr: {}".format(stderr_text[:500])

                return self._build_result(
                    "TIMEOUT", ctx, start_time,
                    stderr_text=stderr_text,
                    error=error_msg,
                    timeout_type=te.timeout_type,
                )

            except TimeoutError as te:
                # 向后兼容：旧版 TimeoutError（不带 timeout_type）
                reader.stop()
                # Fix 3.6: kill 前先 close stderr，让 readline 立刻返回 EOF
                try:
                    if process and process.stderr:
                        process.stderr.close()
                except Exception:
                    pass
                _kill_process_tree(process)

                if stderr_thread:
                    stderr_thread.join(timeout=5)

                duration = time.monotonic() - start_time
                stderr_text = "\n".join(list(stderr_lines))
                return self._build_result(
                    "TIMEOUT", ctx, start_time,
                    stderr_text=stderr_text,
                    error="超时: {}".format(str(te)),
                    timeout_type="idle",
                )

            # 7. 检查实时 rate limit 检测
            if self._rate_limit_event.is_set():
                reader.stop()
                # Fix 3.6: kill 前先 close stderr，让 readline 立刻返回 EOF
                try:
                    if process and process.stderr:
                        process.stderr.close()
                except Exception:
                    pass
                _kill_process_tree(process)
                if stderr_thread:
                    stderr_thread.join(timeout=5)
                duration = time.monotonic() - start_time
                stderr_text = "\n".join(list(stderr_lines))
                if transcript_file and stderr_text:
                    transcript_file.write(json.dumps({
                        "type": "_stderr",
                        "content": stderr_text[:2000],
                    }, ensure_ascii=False) + "\n")
                result = self._build_result(
                    "FAILED", ctx, start_time,
                    stderr_text=stderr_text,
                    error="实时检测到 rate limit (stderr)",
                )
                result.is_rate_limited = True
                return result

            # 7b. 死循环检测（与 _run_windowed 7b 对称）
            if self._loop_event.is_set():
                reader.stop()
                try:
                    if process and process.stderr:
                        process.stderr.close()
                except Exception:
                    pass
                _kill_process_tree(process)
                if stderr_thread:
                    stderr_thread.join(timeout=5)
                stderr_text = "\n".join(list(stderr_lines))
                if transcript_file and stderr_text:
                    transcript_file.write(json.dumps({
                        "type": "_stderr",
                        "content": stderr_text[:2000],
                    }, ensure_ascii=False) + "\n")
                sig_short = (self._loop_signature or "")[:200]
                loop_error = self._format_loop_error(sig_short)
                return self._build_result(
                    "LOOP_DETECTED", ctx, start_time,
                    stderr_text=stderr_text,
                    error=loop_error,
                )

            # 8. 等待进程退出
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)

            # 等待 stderr 线程结束
            # P-WORK-3.2: join 超时后关闭 stderr fd，确保 readline 返回，记 WARNING
            if stderr_thread:
                stderr_thread.join(timeout=5)
                if stderr_thread.is_alive():
                    sys.stderr.write(
                        "[agent_runner] WARNING: stderr 读取线程 join 超时(5s)，"
                        "强制关闭 process.stderr 确保线程退出\n")
                    sys.stderr.flush()
                    try:
                        process.stderr.close()
                    except Exception:
                        pass

            duration = time.monotonic() - start_time
            stderr_text = "\n".join(list(stderr_lines))

            # 将 stderr 写入 transcript（如果有内容）
            if transcript_file and stderr_text:
                transcript_file.write(json.dumps({
                    "type": "_stderr",
                    "content": stderr_text[:2000],
                }, ensure_ascii=False) + "\n")

            # 8. 判断退出原因
            status = self._determine_status(ctx.get("result_event"), process.returncode)
            error = self._extract_error(ctx.get("result_event"), process, stderr_text)

            return self._build_result(
                status, ctx, start_time,
                stderr_text=stderr_text,
                error=error,
            )

        except Exception as e:
            duration = time.monotonic() - start_time
            stderr_text = "\n".join(list(stderr_lines))
            rate_limited = self._is_rate_limited(stderr_text)
            return AgentResult(
                task_id=self._task_id,
                status="FAILED",
                duration_seconds=duration,
                error=_diagnose_launch_failure(e, self._cli_path, stderr_text),
                stderr_output=stderr_text[:2000],
                is_rate_limited=rate_limited,
                rate_limit_message=self._extract_rate_limit_line(stderr_text) if rate_limited else None,
            )

        finally:
            # 清理
            if transcript_file:
                try:
                    transcript_file.close()
                except Exception:
                    pass
            if stdin_file:
                try:
                    stdin_file.close()
                except Exception:
                    pass
            if reader:
                reader.stop()
            # Fix 5.4: 在 _kill_process_tree 之前先 close stderr,
            # 让 stderr_reader 的 readline 立即返回空、线程快速退出。
            # 旧实现 stderr 未 close 直接 kill,stderr_thread.join(5) 每次都等满 5 秒,
            # 高并发下退出阻塞调度器。
            if process and process.stderr:
                try:
                    process.stderr.close()
                except (OSError, AttributeError):
                    pass
            if process and process.poll() is None:
                _kill_process_tree(process)
            if stderr_thread and stderr_thread.is_alive():
                stderr_thread.join(timeout=5)
            if prompt_file:
                try:
                    os.unlink(prompt_file)
                except OSError:
                    pass

    def _build_command(self) -> List[str]:
        """通过 adapter 构建命令。上层传入的抽象 model/effort 已在 __init__ 解析，
        此处使用解析后的 CLI 原生值（解析失败时为 None，由 adapter 决定是否省略 flag）。"""
        resume_token = self._session_id if self._is_resume and self._session_id else None
        return self._adapter.build_command(
            resume_token=resume_token,
            fork_session=self._fork_session,
            allowed_tools=self._allowed_tools,
            model=self._resolved_model.value,
            effort=self._resolved_effort.value,
            max_turns=self._max_turns,
            permission_mode=self._permission_mode,
            name=self._name,
            role=self._role,
        )

    def _log_launch_resolution(self) -> None:
        """在子进程启动前，把 tier/role/model/effort 的最终解析结果落日志。

        - 正常路径: INFO 级别，一行打出 role/tier/model/effort/cli 五项；
        - 适配器发出映射警告时: WARNING 级别，附带 original → value 的差异和 adapter 提示；
        - resolved value 为空（映射失败 + 无透传）时: WARNING，提示将使用 CLI 默认。
        """
        def _fmt(param: ResolvedParam) -> str:
            if param.original is None and param.value is None:
                return "<none>"
            if param.value == param.original or param.original is None:
                return str(param.value)
            return "{} -> {}".format(param.original, param.value)

        header = "[agent-launch task={} role={} tier={} adapter={}] model={} effort={}".format(
            self._task_id,
            self._role or "?",
            self._tier or "?",
            self._adapter.name,
            _fmt(self._resolved_model),
            _fmt(self._resolved_effort),
        )
        warnings: List[str] = []
        if self._resolved_model.warning:
            warnings.append("model: " + self._resolved_model.warning)
        if self._resolved_effort.warning:
            warnings.append("effort: " + self._resolved_effort.warning)
        if self._model and self._resolved_model.value is None:
            warnings.append(
                "model '{}' 解析后为空，adapter 将省略 --model，CLI 会使用默认模型".format(
                    self._model))
        if self._effort and self._resolved_effort.value is None:
            warnings.append(
                "effort '{}' 解析后为空，adapter 将省略 --effort，CLI 会使用默认 effort".format(
                    self._effort))

        if warnings:
            _LAUNCH_LOGGER.warning("%s\n  - %s", header, "\n  - ".join(warnings))
        else:
            _LAUNCH_LOGGER.info(header)

    def _write_prompt_file(self) -> str:
        """写 prompt 到 mission_dir/tmp/ 下的临时文件，避免 OS temp 被系统清理工具误删。"""
        if self._transcript_path:
            mission_dir = os.path.dirname(os.path.dirname(os.path.dirname(self._transcript_path)))
        elif self._heartbeat_path:
            mission_dir = os.path.dirname(os.path.dirname(os.path.dirname(self._heartbeat_path)))
        else:
            mission_dir = None

        if mission_dir:
            tmp_dir = os.path.join(mission_dir, "tmp")
            os.makedirs(tmp_dir, exist_ok=True)
            # R3 P-WORK-3.4: 用 exclusive create 保证唯一性。
            # 旧实现仅用 monotonic 毫秒数，多 worker 同一 task_id 极快重试时
            # 文件名碰撞，finally 块对同一文件二次 unlink 在 Windows 上行为不一致；
            # 路径不唯一也让调试日志难以追踪。mkstemp 在目标 mission tmp
            # 目录内原子创建文件，同时保留 task/pid/tid 前缀便于排查。
            prefix = "prompt_{}_{}_{}_".format(
                self._task_id,
                os.getpid(),
                threading.get_ident(),
            )
            fd, path = tempfile.mkstemp(prefix=prefix, suffix=".txt", dir=tmp_dir, text=True)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(self._prompt)
            return path

        fd, path = tempfile.mkstemp(
            prefix="simple-harness-prompt-",
            suffix=".txt",
        )
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(self._prompt)
        return path

    def _write_heartbeat(self, turn: int, tool_count: int, last_tool: dict, elapsed_sec: float, pid: int) -> None:
        """原子写心跳文件，供外部监控。"""
        if not self._heartbeat_path:
            return
        try:
            import datetime as _dt
            data = {
                "task_id": self._task_id,
                "pid": pid,
                "status": "running",
                "turn": turn,
                "tool_count": tool_count,
                "last_tool": "{}({})".format(
                    last_tool.get("name", "?"),
                    json.dumps(last_tool.get("input", {}), ensure_ascii=False)[:60],
                ),
                "last_tool_at": _dt.datetime.now(_dt.timezone.utc).astimezone().isoformat(),
                "elapsed_sec": round(elapsed_sec, 1),
            }
            write_json_atomic(self._heartbeat_path, data)
        except Exception:
            pass  # 心跳写入失败不阻塞主流程

    def _stderr_reader_thread(self, process: subprocess.Popen, stderr_lines: "collections.deque[str]") -> None:
        """后台线程：读取 stderr 输出，捕获认证/网络/rate-limit 等错误信息。
        使用 deque(maxlen=STDERR_MAX_LINES) 自动淘汰旧元素，线程安全。
        实时 rate limit 检测委托给 adapter，匹配时设置 _rate_limit_event。"""
        try:
            if process.stderr is None:
                return
            for line in iter(process.stderr.readline, b""):
                decoded = line.decode("utf-8", errors="replace").rstrip("\n\r")
                if decoded.strip():
                    stderr_lines.append(decoded)
                    if self._adapter.detect_rate_limit(decoded):
                        self._rate_limit_event.set()
        except Exception:
            pass

    def _determine_status(self, result_event: Optional[dict], exit_code: Optional[int]) -> str:
        """根据 result 事件和退出码判断状态（委托给 adapter）。"""
        metadata = self._adapter.get_result_metadata(result_event) if result_event else {}
        return self._adapter.determine_status(metadata, exit_code)

    def _extract_error(self, result_event: Optional[dict], process: Optional[subprocess.Popen],
                       stderr_text: str = "") -> Optional[str]:
        """提取错误信息（委托给 adapter）。"""
        metadata = self._adapter.get_result_metadata(result_event) if result_event else {}
        exit_code = process.returncode if process is not None else None
        return self._adapter.extract_error(metadata, exit_code, stderr_text or "")

    def _is_rate_limited(self, stderr_text: str) -> bool:
        """检查 stderr 是否包含 rate limit 信号（委托给 adapter）。"""
        return self._adapter.detect_rate_limit(stderr_text or "")

# 向后兼容：write_result_md 已移至 result_writer.py，此处保留 re-export
from result_writer import write_result_md  # noqa: F401
