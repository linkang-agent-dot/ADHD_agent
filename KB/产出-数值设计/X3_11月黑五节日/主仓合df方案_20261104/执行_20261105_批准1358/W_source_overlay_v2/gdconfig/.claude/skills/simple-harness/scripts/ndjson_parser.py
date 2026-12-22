# -*- coding: utf-8 -*-
"""NDJSON stream parser.

Parse NDJSON event stream from Claude CLI subprocess stdout in real-time.
Uses background thread + Queue pattern for Windows compatibility
(select.select does not support pipe fd on Windows).

支持分层超时检测:
  - startup_timeout: 启动后首个事件的等待上限
  - idle_timeout: 两个事件之间的最大间隔
  - total_timeout: 单次执行的总时间上限

Dependencies: stdlib only, Python 3.8+.
"""

import json
import logging
import queue
import subprocess
import threading
import time
from typing import Dict, Iterator, List, Optional

logger = logging.getLogger(__name__)

# drain 阶段最大允许总耗时（秒）。进程退出后从 queue 中读取残留行时，
# 若累计耗时超过此值则截断，避免数万行积压导致阻塞。
# P-WORK-2.3: 从 30 降到 5，join 超时后向 queue 压 None sentinel 提前终止 drain
DRAIN_MAX_SECONDS = 5


class TimeoutType:
    """超时类型常量。"""
    STARTUP = "startup"
    IDLE = "idle"
    TOTAL = "total"


class NdjsonTimeoutError(TimeoutError):
    """带超时类型信息的 TimeoutError。"""

    def __init__(self, message: str, timeout_type: str) -> None:
        super().__init__(message)
        self.timeout_type = timeout_type


class NdjsonStreamReader:
    """Read and parse NDJSON events from a subprocess.Popen stdout stream.

    A background daemon thread performs blocking readline() calls,
    while the main thread consumes events via a Queue.
    Supports layered inactivity timeout detection. Windows compatible.
    """

    def __init__(self, process: subprocess.Popen):
        """Initialize the stream reader.

        Args:
            process: A started subprocess whose stdout is PIPE (binary mode).

        Raises:
            ValueError: If process.stdout is None.
        """
        if process.stdout is None:
            raise ValueError("process.stdout must be PIPE")

        self._process = process
        self._queue: queue.Queue[Optional[str]] = queue.Queue()
        self._stopped = False
        self._last_activity_time = time.monotonic()
        self._start_time = time.monotonic()

        self._thread = threading.Thread(target=self._reader_thread, daemon=True)
        self._thread.start()

    def _reader_thread(self) -> None:
        """Background thread: blocking readline from process.stdout into queue."""
        try:
            for line in iter(self._process.stdout.readline, b""):
                if self._stopped:
                    break
                decoded = line.decode("utf-8", errors="replace").rstrip("\n\r")
                if decoded.strip():
                    self._queue.put(decoded)
        except Exception:
            pass
        finally:
            self._queue.put(None)  # sentinel

    def iter_events(
        self,
        startup_timeout=180.0,
        idle_timeout=600.0,
        total_timeout=3600.0,
        # 向后兼容: 旧调用方传 timeout_seconds 时映射到 idle_timeout
        timeout_seconds=None,
        drain_max_seconds=DRAIN_MAX_SECONDS,
    ) -> Iterator[dict]:
        """Iterate over all NDJSON events from the stream.

        Fetches lines from the internal queue, parses each as JSON.
        Skips blank lines and non-JSON lines (e.g. stderr leakage).

        Args:
            startup_timeout: Max seconds to wait for the first event after start.
                             Defaults to 180 (3 minutes).
            idle_timeout: Max seconds between consecutive events.
                          Defaults to 600 (10 minutes).
            total_timeout: Max total seconds for the entire iteration.
                           Defaults to 3600 (60 minutes).
            timeout_seconds: Legacy parameter. If provided, overrides idle_timeout
                             for backward compatibility.

        Yields:
            Parsed JSON event dicts.

        Raises:
            NdjsonTimeoutError: With timeout_type indicating which limit was hit.
        """
        # 向后兼容
        if timeout_seconds is not None:
            idle_timeout = float(timeout_seconds)
            startup_timeout = float(timeout_seconds)

        check_interval = 2.0
        # 确保 check_interval 不大于任何超时值，否则超时检查会延迟
        check_interval = min(check_interval, startup_timeout, idle_timeout)
        first_event_received = False

        while True:
            # 总超时检查
            total_elapsed = time.monotonic() - self._start_time
            if total_elapsed >= total_timeout:
                raise NdjsonTimeoutError(
                    "总执行时间超过 {:.0f} 秒上限".format(total_timeout),
                    TimeoutType.TOTAL,
                )

            try:
                line = self._queue.get(timeout=check_interval)
            except queue.Empty:
                idle_elapsed = time.monotonic() - self._last_activity_time

                if not first_event_received:
                    # 启动阶段超时检查
                    if idle_elapsed >= startup_timeout:
                        rc = self._process.poll()
                        extra = ""
                        if rc is not None:
                            extra = " (进程已退出, exit code: {})".format(rc)
                        raise NdjsonTimeoutError(
                            "启动后 {:.0f} 秒未收到任何事件{}".format(
                                idle_elapsed, extra),
                            TimeoutType.STARTUP,
                        )
                else:
                    # 活动阶段空闲超时检查
                    if idle_elapsed >= idle_timeout:
                        raise NdjsonTimeoutError(
                            "已 {:.0f} 秒无新事件输出".format(idle_elapsed),
                            TimeoutType.IDLE,
                        )

                if self._process.poll() is not None:
                    # Fix 6: 进程已退出，等待 reader 线程结束后 drain queue 中所有剩余事件
                    # Fix 5.1: queue.Empty 时若 reader 线程仍存活,小睡 50ms 重试,
                    # 直到收到 None sentinel 或线程结束。旧实现 Empty 即 break 会丢失
                    # reader 线程在 join 超时后写入的最后若干行(含 result 事件),
                    # 导致 status 误判为 FAILED(无 result_event 兜底为 exit_code)。
                    self._thread.join(timeout=5)
                    # P-WORK-2.3: join 超时后线程仍存活时，压 None sentinel 确保 drain 可退出
                    if self._thread.is_alive():
                        self._queue.put(None)
                    drain_start = time.monotonic()
                    discarded = 0
                    while True:
                        drain_elapsed = time.monotonic() - drain_start
                        if drain_elapsed >= drain_max_seconds:
                            # drain 超时，丢弃剩余行
                            try:
                                while True:
                                    self._queue.get_nowait()
                                    discarded += 1
                            except queue.Empty:
                                pass
                            logger.warning(
                                "drain queue 超时（%.1f s > %.1f s），丢弃 %d 行",
                                drain_elapsed,
                                drain_max_seconds,
                                discarded,
                            )
                            break
                        try:
                            remaining = self._queue.get_nowait()
                        except queue.Empty:
                            # Fix 5.1: 队列空但线程可能还在写;只在 sentinel 到达
                            # 或线程已死且队列空时退出。
                            if not self._thread.is_alive():
                                break
                            time.sleep(0.05)
                            continue
                        if remaining is None:
                            break
                        try:
                            evt = json.loads(remaining)
                        except (json.JSONDecodeError, ValueError):
                            continue
                        if isinstance(evt, dict):
                            first_event_received = True
                            yield evt
                    return
                continue

            if line is None:
                return

            self._last_activity_time = time.monotonic()

            try:
                event = json.loads(line)
            except (json.JSONDecodeError, ValueError):
                continue

            if isinstance(event, dict):
                first_event_received = True
                yield event

    def get_last_activity_time(self) -> float:
        """Return the monotonic timestamp of the last received event."""
        return self._last_activity_time

    @staticmethod
    def extract_text(event: dict) -> Optional[str]:
        """Extract concatenated text from an assistant event.

        Args:
            event: A parsed NDJSON event dict.

        Returns:
            Joined text string, or None if no text blocks found.
        """
        message = event.get("message")
        if not isinstance(message, dict):
            return None

        content = message.get("content")
        if not isinstance(content, list):
            return None

        parts: List[str] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                text = block.get("text", "")
                if text:
                    parts.append(text)

        return "\n".join(parts) if parts else None

    @staticmethod
    def extract_tool_uses(event: dict) -> List[dict]:
        """Extract tool-use blocks from an assistant event.

        Args:
            event: A parsed NDJSON event dict.

        Returns:
            List of dicts with name and input keys.
        """
        message = event.get("message")
        if not isinstance(message, dict):
            return []

        content = message.get("content")
        if not isinstance(content, list):
            return []

        tools: List[dict] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                tools.append({
                    "name": block.get("name", ""),
                    "input": block.get("input", {}),
                })

        return tools

    @staticmethod
    def is_result_event(event: dict) -> bool:
        """Check whether the event is a final result event."""
        return event.get("type") == "result"

    @staticmethod
    def extract_session_id(event: dict) -> Optional[str]:
        """Extract session_id from a result event."""
        if not NdjsonStreamReader.is_result_event(event):
            return None
        sid = event.get("session_id")
        return str(sid) if sid is not None else None

    def stop(self) -> None:
        """Signal the background reader thread to stop and wait for it.

        Attempts to close process.stdout to unblock the readline() call
        in the background thread. If stdout is already closed or the close
        fails, the thread will exit naturally when the process terminates.
        """
        self._stopped = True
        # Close stdout to unblock the blocking readline() in _reader_thread.
        # Without this, the thread stays blocked until the process exits or
        # produces another line of output.
        close_failed = False
        try:
            if self._process.stdout and not self._process.stdout.closed:
                self._process.stdout.close()
        except Exception:
            # R3 P-WORK-3.7: 旧实现把 close 失败静默吞掉,readline 仍阻塞,
            # _thread.join(10) 超时返回后线程僵死,drain 依赖 is_alive() 等到
            # drain_max_seconds=30 超时才退出,高并发下叠加阻塞。
            # 修正:close 失败时主动向 queue 压一个 None sentinel,确保 drain 能感知退出。
            close_failed = True
        if close_failed:
            try:
                self._queue.put_nowait(None)
            except Exception:
                pass
        if self._thread.is_alive():
            self._thread.join(timeout=10)


def parse_ndjson_lines(lines: List[str], adapter=None) -> Dict:
    """Parse a list of NDJSON text lines into a structured summary.

    Pure function, no NdjsonStreamReader instance required.
    Skips blank lines and lines that fail JSON parsing.

    事件类型识别全部委托给 adapter，不再硬编码 "assistant" / "result" 字符串；
    默认使用 ClaudeCliAdapter，以保持既有调用方的向后兼容。

    Args:
        lines: Raw NDJSON text lines.
        adapter: CliAdapter 实例；None 时使用默认的 Claude 适配器。

    Returns:
        A dict with keys: events, result, turn_count, tool_calls, text_output, session_id
    """
    if adapter is None:
        # 延迟导入避免循环依赖（cli_adapter 依赖本模块）
        from cli_adapter import ClaudeCliAdapter
        adapter = ClaudeCliAdapter()

    events: List[dict] = []
    result_event: Optional[dict] = None
    turn_count = 0
    tool_calls: List[dict] = []
    text_parts: List[str] = []
    session_id: Optional[str] = None

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            event = json.loads(stripped)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(event, dict):
            continue

        events.append(event)

        if adapter.is_turn_event(event):
            turn_count += 1

        text = adapter.extract_text(event)
        if text:
            text_parts.append(text)

        tool_uses = adapter.extract_tool_uses(event)
        if tool_uses:
            tool_calls.extend(tool_uses)

        if adapter.is_result_event(event):
            result_event = event
            sid = adapter.extract_resume_hint(event)
            if sid:
                session_id = sid
            metadata = adapter.get_result_metadata(event)
            result_text = metadata.get("result_text", "")
            if result_text:
                text_parts.append(result_text)

    return {
        "events": events,
        "result": result_event,
        "turn_count": turn_count,
        "tool_calls": tool_calls,
        "text_output": "\n".join(text_parts),
        "session_id": session_id,
    }
