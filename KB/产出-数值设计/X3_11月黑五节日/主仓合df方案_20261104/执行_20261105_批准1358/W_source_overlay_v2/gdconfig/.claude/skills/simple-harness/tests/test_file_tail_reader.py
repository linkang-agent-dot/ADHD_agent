# -*- coding: utf-8 -*-
"""Tests for file_tail_reader.py"""

import json
import os
import threading
import time

import pytest

from file_tail_reader import FileTailReader
from ndjson_parser import NdjsonTimeoutError, TimeoutType


class TestFileTailReaderBasic:
    """基本事件读取测试。"""

    def test_reads_existing_events(self, tmp_path):
        """读取已存在的 NDJSON 文件中的事件。"""
        ndjson = tmp_path / "events.jsonl"
        stderr = tmp_path / "stderr.log"
        sentinel = tmp_path / "exit.json"

        # 预写入事件
        events = [
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}},
            {"type": "result", "subtype": "success", "is_error": False, "session_id": "s1"},
        ]
        with open(str(ndjson), "w", encoding="utf-8") as f:
            for ev in events:
                f.write(json.dumps(ev) + "\n")

        # 写 sentinel 表示进程已结束
        with open(str(sentinel), "w", encoding="utf-8") as f:
            json.dump({"exit_code": 0}, f)

        reader = FileTailReader(str(ndjson), str(stderr), str(sentinel))
        collected = list(reader.iter_events(startup_timeout=5, idle_timeout=5, total_timeout=10))

        assert len(collected) == 2
        assert collected[0]["type"] == "assistant"
        assert collected[1]["type"] == "result"

    def test_tails_new_events(self, tmp_path):
        """后台写入事件，reader 能实时读取。"""
        ndjson = tmp_path / "events.jsonl"
        stderr = tmp_path / "stderr.log"
        sentinel = tmp_path / "exit.json"

        # 创建空文件
        ndjson.write_text("", encoding="utf-8")

        def writer():
            time.sleep(0.5)
            with open(str(ndjson), "a", encoding="utf-8") as f:
                f.write(json.dumps({"type": "assistant", "message": {"content": []}}) + "\n")
                f.flush()
            time.sleep(0.5)
            with open(str(ndjson), "a", encoding="utf-8") as f:
                f.write(json.dumps({"type": "result", "subtype": "success", "is_error": False}) + "\n")
                f.flush()
            time.sleep(0.3)
            with open(str(sentinel), "w", encoding="utf-8") as f:
                json.dump({"exit_code": 0}, f)

        t = threading.Thread(target=writer, daemon=True)
        t.start()

        reader = FileTailReader(str(ndjson), str(stderr), str(sentinel))
        collected = list(reader.iter_events(startup_timeout=5, idle_timeout=5, total_timeout=10))
        t.join(timeout=5)

        assert len(collected) == 2

    def test_skips_invalid_json(self, tmp_path):
        """跳过无效 JSON 行。"""
        ndjson = tmp_path / "events.jsonl"
        stderr = tmp_path / "stderr.log"
        sentinel = tmp_path / "exit.json"

        with open(str(ndjson), "w", encoding="utf-8") as f:
            f.write("not json\n")
            f.write(json.dumps({"type": "assistant", "message": {"content": []}}) + "\n")
            f.write("also not json\n")

        with open(str(sentinel), "w", encoding="utf-8") as f:
            json.dump({"exit_code": 0}, f)

        reader = FileTailReader(str(ndjson), str(stderr), str(sentinel))
        collected = list(reader.iter_events(startup_timeout=5, idle_timeout=5, total_timeout=10))

        assert len(collected) == 1


class TestFileTailReaderTimeout:
    """超时测试。"""

    def test_startup_timeout(self, tmp_path):
        """无事件 → startup 超时。"""
        ndjson = tmp_path / "events.jsonl"
        stderr = tmp_path / "stderr.log"
        sentinel = tmp_path / "exit.json"
        ndjson.write_text("", encoding="utf-8")

        reader = FileTailReader(str(ndjson), str(stderr), str(sentinel))
        with pytest.raises(NdjsonTimeoutError) as exc_info:
            list(reader.iter_events(startup_timeout=1, idle_timeout=5, total_timeout=10))

        assert exc_info.value.timeout_type == TimeoutType.STARTUP

    def test_idle_timeout(self, tmp_path):
        """有事件后长时间无新事件 → idle 超时。"""
        ndjson = tmp_path / "events.jsonl"
        stderr = tmp_path / "stderr.log"
        sentinel = tmp_path / "exit.json"

        with open(str(ndjson), "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"content": []}}) + "\n")

        reader = FileTailReader(str(ndjson), str(stderr), str(sentinel))
        with pytest.raises(NdjsonTimeoutError) as exc_info:
            list(reader.iter_events(startup_timeout=5, idle_timeout=1, total_timeout=10))

        assert exc_info.value.timeout_type == TimeoutType.IDLE


class TestFileTailReaderStderr:
    """stderr 读取测试。"""

    def test_reads_new_stderr(self, tmp_path):
        """读取 stderr 文件新增内容。"""
        stderr = tmp_path / "stderr.log"
        stderr.write_text("line1\nline2\n", encoding="utf-8")

        reader = FileTailReader("/fake", str(stderr), "/fake")
        lines = reader.read_new_stderr()

        assert len(lines) == 2
        assert lines[0] == "line1"
        assert lines[1] == "line2"

    def test_incremental_stderr(self, tmp_path):
        """增量读取 stderr。"""
        stderr = tmp_path / "stderr.log"
        stderr.write_text("first\n", encoding="utf-8")

        reader = FileTailReader("/fake", str(stderr), "/fake")
        lines1 = reader.read_new_stderr()
        assert len(lines1) == 1

        # 追加更多内容
        with open(str(stderr), "a", encoding="utf-8") as f:
            f.write("second\nthird\n")

        lines2 = reader.read_new_stderr()
        assert len(lines2) == 2
        assert lines2[0] == "second"

    def test_no_stderr_file(self, tmp_path):
        """stderr 文件不存在 → 返回空列表。"""
        reader = FileTailReader("/fake", str(tmp_path / "nonexistent"), "/fake")
        assert reader.read_new_stderr() == []


class TestFileTailReaderSentinel:
    """sentinel 文件检测测试。"""

    def test_get_exit_info(self, tmp_path):
        """读取 sentinel 文件。"""
        sentinel = tmp_path / "exit.json"
        with open(str(sentinel), "w", encoding="utf-8") as f:
            json.dump({"exit_code": 0, "duration_seconds": 42.5}, f)

        reader = FileTailReader("/fake", "/fake", str(sentinel))
        info = reader.get_exit_info()

        assert info is not None
        assert info["exit_code"] == 0
        assert info["duration_seconds"] == 42.5

    def test_no_sentinel(self, tmp_path):
        """sentinel 不存在 → 返回 None。"""
        reader = FileTailReader("/fake", "/fake", str(tmp_path / "nonexistent"))
        assert reader.get_exit_info() is None

    def test_stop(self, tmp_path):
        """stop() 终止迭代。"""
        ndjson = tmp_path / "events.jsonl"
        ndjson.write_text("", encoding="utf-8")

        reader = FileTailReader(str(ndjson), "/fake", "/fake")

        def stopper():
            time.sleep(0.5)
            reader.stop()

        t = threading.Thread(target=stopper, daemon=True)
        t.start()

        collected = list(reader.iter_events(startup_timeout=10, idle_timeout=10, total_timeout=10))
        t.join(timeout=3)
        assert collected == []


class TestFileTailReaderStaticMethods:
    """静态方法委托测试。"""

    def test_extract_text(self):
        event = {"message": {"content": [{"type": "text", "text": "hello"}]}}
        assert FileTailReader.extract_text(event) == "hello"

    def test_is_result_event(self):
        assert FileTailReader.is_result_event({"type": "result"})
        assert not FileTailReader.is_result_event({"type": "assistant"})

    def test_extract_session_id(self):
        event = {"type": "result", "session_id": "abc"}
        assert FileTailReader.extract_session_id(event) == "abc"
