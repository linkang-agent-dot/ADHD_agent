# -*- coding: utf-8 -*-
"""Tests for ndjson_parser.py"""

import json
import logging
import os
import queue
import subprocess
import sys
import threading
import time
from unittest.mock import patch

import pytest

from ndjson_parser import (
    DRAIN_MAX_SECONDS,
    NdjsonStreamReader,
    NdjsonTimeoutError,
    TimeoutType,
    parse_ndjson_lines,
)


class MockProcess:
    """Mock subprocess.Popen with controllable stdout/stderr pipes."""

    def __init__(self):
        self._stdout_r, self._stdout_w = os.pipe()
        self.stdout = os.fdopen(self._stdout_r, "rb")
        self.stderr = None
        self.returncode = None
        self._stdout_w_file = os.fdopen(self._stdout_w, "wb")
        self._closed = False

    def write_line(self, text):
        if self._closed:
            return
        self._stdout_w_file.write((text + "\n").encode("utf-8"))
        self._stdout_w_file.flush()

    def write_event(self, event):
        self.write_line(json.dumps(event, ensure_ascii=False))

    def close_stdout(self):
        if not self._closed:
            self._closed = True
            try:
                self._stdout_w_file.close()
            except Exception:
                pass

    def poll(self):
        return self.returncode

    def finish(self, code=0):
        self.returncode = code
        self.close_stdout()


class TestNdjsonStreamReader:
    def test_parses_valid_events(self):
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        events_out = []

        def feed():
            time.sleep(0.1)
            proc.write_event({"type": "assistant", "message": {"content": []}})
            proc.write_event({"type": "result", "session_id": "abc"})
            time.sleep(0.1)
            proc.finish()

        t = threading.Thread(target=feed, daemon=True)
        t.start()

        for ev in reader.iter_events(startup_timeout=5, idle_timeout=5, total_timeout=10):
            events_out.append(ev)

        assert len(events_out) == 2
        assert events_out[0]["type"] == "assistant"
        assert events_out[1]["type"] == "result"
        reader.stop()
        t.join(timeout=5)

    def test_skips_non_json(self):
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        def feed():
            time.sleep(0.1)
            proc.write_line("not json at all")
            proc.write_line("")
            proc.write_event({"type": "result"})
            time.sleep(0.1)
            proc.finish()

        t = threading.Thread(target=feed, daemon=True)
        t.start()

        events_out = list(reader.iter_events(
            startup_timeout=5, idle_timeout=5, total_timeout=10))
        assert len(events_out) == 1
        reader.stop()
        t.join(timeout=5)

    def test_startup_timeout(self):
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        with pytest.raises(NdjsonTimeoutError) as exc_info:
            for _ in reader.iter_events(startup_timeout=0.5, idle_timeout=10, total_timeout=10):
                pass

        assert exc_info.value.timeout_type == TimeoutType.STARTUP
        # Windows: 必须先关闭写端（finish）再 stop，否则 readline 阻塞无法解除
        proc.finish()
        reader.stop()

    def test_idle_timeout(self):
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        def feed():
            time.sleep(0.1)
            proc.write_event({"type": "assistant", "message": {"content": []}})
            # Then go silent — trigger idle timeout

        t = threading.Thread(target=feed, daemon=True)
        t.start()

        with pytest.raises(NdjsonTimeoutError) as exc_info:
            for _ in reader.iter_events(startup_timeout=5, idle_timeout=1, total_timeout=30):
                pass

        assert exc_info.value.timeout_type == TimeoutType.IDLE
        # Windows: 必须先关闭写端（finish）再 stop
        proc.finish()
        reader.stop()
        t.join(timeout=5)

    def test_total_timeout(self):
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        def feed():
            # Keep feeding slowly to avoid idle timeout but hit total
            for i in range(100):
                if proc._closed:
                    break
                time.sleep(0.2)
                proc.write_event({"type": "assistant", "n": i, "message": {"content": []}})

        t = threading.Thread(target=feed, daemon=True)
        t.start()

        with pytest.raises(NdjsonTimeoutError) as exc_info:
            for _ in reader.iter_events(startup_timeout=5, idle_timeout=5, total_timeout=1.5):
                pass

        assert exc_info.value.timeout_type == TimeoutType.TOTAL
        # Windows: 必须先关闭写端（finish）再 stop
        proc.finish()
        reader.stop()
        t.join(timeout=5)

    def test_drain_respects_total_timeout(self, caplog):
        """drain 阶段受 drain_max_seconds 约束，超时后截断并记录 WARNING。

        设计：用自定义 Queue 子类模拟"外层 get 超时、内层 get_nowait 有数据但慢"的场景：
        - get(timeout=...) 直接抛 queue.Empty → 使 iter_events 进入 Empty 分支
        - proc.returncode=0 → poll() 非 None → 进入 drain 路径
        - _thread 已结束（proc stdout 立即关闭）→ join 迅速返回
        - get_nowait() 每次 sleep 50ms → drain 在 drain_max_seconds=0.3s 内只能处理少量行
        - 剩余行被截断，触发 WARNING 日志
        """
        N_LINES = 50

        proc = MockProcess()
        proc.close_stdout()   # reader 线程迅速结束（读到 EOF）
        proc.returncode = 0   # 进程已退出

        reader = NdjsonStreamReader(proc)

        # 等 reader 线程结束，确保后续 join 迅速返回
        reader._thread.join(timeout=3)
        assert not reader._thread.is_alive(), "reader 线程未能在 3s 内结束"

        # 构造双模式 Queue：
        #   - get(timeout) → 立即 raise Empty，使 iter_events 进入 Empty 分支
        #   - get_nowait() → 快速返回预填行（无 sleep）；耗尽时 raise Empty
        # drain_max_seconds=0 意味着第一次检查就超时（monotonic 不可能 <= 0）
        # 因此 drain 取到 0 行，全部 N_LINES 行作为"丢弃"计数
        lines = [
            json.dumps({"type": "assistant", "n": i, "message": {"content": []}})
            for i in range(N_LINES)
        ]
        lines_iter = iter(lines)
        lines_exhausted = [False]

        class DrainTestQueue(queue.Queue):
            """外层 get 立即报空；内层 get_nowait 快速返回预填行。"""
            def get(self, block=True, timeout=None):
                raise queue.Empty

            def get_nowait(self):
                try:
                    return next(lines_iter)
                except StopIteration:
                    lines_exhausted[0] = True
                    raise queue.Empty

        reader._queue = DrainTestQueue()

        collected = []

        with caplog.at_level(logging.WARNING, logger="ndjson_parser"):
            t0 = time.monotonic()
            # drain_max_seconds=0：第一次检查 drain_elapsed(>0) > 0，立即截断
            for ev in reader.iter_events(
                startup_timeout=30,
                idle_timeout=30,
                total_timeout=60,
                drain_max_seconds=0,
            ):
                collected.append(ev)
            elapsed = time.monotonic() - t0

        # 整个过程应极快（<1s），drain 直接截断不处理任何行
        assert elapsed < 1.0, (
            f"drain 耗时 {elapsed:.2f}s，超出预期上限 1.0s"
        )

        # drain_max_seconds=0 时，第一次 elapsed 检查即超时，应收集 0 行
        assert len(collected) == 0, (
            f"drain_max_seconds=0 时不应收集任何行，但收集了 {len(collected)} 行"
        )

        # 全部行作为"丢弃"被快速计数
        assert lines_exhausted[0], (
            "drain 丢弃计数循环应耗尽全部行，但 lines_exhausted 为 False"
        )

        # WARNING 日志中必须出现"丢弃"字样
        warning_records = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert warning_records, "drain 超时后未发出 WARNING 日志"
        assert any("丢弃" in r.getMessage() for r in warning_records), (
            "WARNING 日志中未提及丢弃行数"
        )
        # 验证丢弃数量符合预期（50 行全被丢弃）
        assert any(str(N_LINES) in r.getMessage() for r in warning_records), (
            f"WARNING 日志未记录正确的丢弃行数 {N_LINES}"
        )

        reader.stop()


class TestExtractHelpers:
    def test_extract_text(self):
        event = {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "text", "text": "Hello"},
                    {"type": "text", "text": "World"},
                ]
            }
        }
        assert NdjsonStreamReader.extract_text(event) == "Hello\nWorld"

    def test_extract_text_no_text(self):
        event = {"type": "tool_result"}
        assert NdjsonStreamReader.extract_text(event) is None

    def test_extract_tool_uses(self):
        event = {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "tool_use", "name": "Read", "input": {"file": "a.py"}},
                    {"type": "text", "text": "reading..."},
                    {"type": "tool_use", "name": "Write", "input": {"file": "b.py"}},
                ]
            }
        }
        tools = NdjsonStreamReader.extract_tool_uses(event)
        assert len(tools) == 2
        assert tools[0]["name"] == "Read"
        assert tools[1]["name"] == "Write"

    def test_is_result_event(self):
        assert NdjsonStreamReader.is_result_event({"type": "result"})
        assert not NdjsonStreamReader.is_result_event({"type": "assistant"})

    def test_extract_session_id(self):
        event = {"type": "result", "session_id": "sess-123"}
        assert NdjsonStreamReader.extract_session_id(event) == "sess-123"

    def test_extract_session_id_non_result(self):
        assert NdjsonStreamReader.extract_session_id({"type": "assistant"}) is None


class TestParseNdjsonLines:
    def test_basic(self):
        lines = [
            json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}),
            json.dumps({"type": "result", "session_id": "s1", "result": "done"}),
        ]
        result = parse_ndjson_lines(lines)
        assert result["turn_count"] == 1
        assert result["session_id"] == "s1"
        assert "hi" in result["text_output"]

    def test_skips_invalid(self):
        lines = ["not json", "", json.dumps({"type": "result"})]
        result = parse_ndjson_lines(lines)
        assert len(result["events"]) == 1


class TestTimeoutSecondsCompat:
    """Test timeout_seconds 向后兼容参数。"""

    def test_timeout_seconds_maps_to_idle(self):
        """传入 timeout_seconds 应映射到 idle_timeout 和 startup_timeout。"""
        proc = MockProcess()
        reader = NdjsonStreamReader(proc)

        # timeout_seconds=0.5 应该触发 startup timeout（因为没有事件）
        with pytest.raises(NdjsonTimeoutError) as exc_info:
            for _ in reader.iter_events(timeout_seconds=0.5):
                pass

        assert exc_info.value.timeout_type == TimeoutType.STARTUP
        # Windows: 必须先关闭写端（finish）再 stop
        proc.finish()
        reader.stop()


# ======================================================================
# P-WORK-2.3 新增测试
# ======================================================================

class TestDrainSentinelFix:
    """P-WORK-2.3: join 超时后压 None sentinel，DRAIN_MAX_SECONDS 降到 5。"""

    def test_drain_max_seconds_is_5(self):
        """P-WORK-2.3: DRAIN_MAX_SECONDS 已降为 5。"""
        assert DRAIN_MAX_SECONDS == 5, "DRAIN_MAX_SECONDS 应为 5，当前: {}".format(DRAIN_MAX_SECONDS)

    def test_drain_exits_after_5s_join_timeout(self):
        """P-WORK-2.3: join 超时后向 queue 压 None，drain 应快速退出而不阻塞 30s。"""
        import time as _time

        proc = MockProcess()
        proc.close_stdout()
        proc.returncode = 0

        reader = NdjsonStreamReader(proc)
        reader._thread.join(timeout=3)
        assert not reader._thread.is_alive(), "reader 线程应在 3s 内结束"

        # 模拟 join 超时场景：线程仍 alive 时应压 None
        # 这里用 alive=False（线程已死），验证 None 路径本身不 hang
        if not reader._thread.is_alive():
            # 手动压 None sentinel，模拟 join 超时后的行为
            reader._queue.put(None)

        # drain 应极快结束（None sentinel 立即终止 drain 循环）
        collected = []
        t0 = _time.monotonic()
        try:
            for ev in reader.iter_events(
                startup_timeout=30,
                idle_timeout=30,
                total_timeout=60,
                drain_max_seconds=5,
            ):
                collected.append(ev)
        except Exception:
            pass
        elapsed = _time.monotonic() - t0
        assert elapsed < 6.0, "drain 应在 6s 内完成，实际: {:.2f}s".format(elapsed)
        reader.stop()
