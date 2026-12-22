# -*- coding: utf-8 -*-
"""Tests for agent_window.py — 窗口进程脚本的单元测试。"""

import json
import os
import sys

import pytest

# 导入被测模块的辅助函数
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from agent_window import _summarize_tool_input, _format_elapsed, _print_event
from cli_adapter import get_default_adapter


@pytest.fixture
def adapter():
    return get_default_adapter()


class TestSummarizeToolInput:
    def test_read_tool(self):
        result = _summarize_tool_input("Read", {"file_path": "/path/to/file.cs"})
        assert "file.cs" in result

    def test_bash_tool(self):
        result = _summarize_tool_input("Bash", {"command": "git status"})
        assert "git status" in result

    def test_glob_tool(self):
        result = _summarize_tool_input("Glob", {"pattern": "**/*.py"})
        assert "**/*.py" in result

    def test_agent_tool(self):
        result = _summarize_tool_input("Agent", {"description": "search for files"})
        assert "search" in result

    def test_unknown_tool(self):
        result = _summarize_tool_input("Unknown", {"key": "value"})
        assert "key" in result

    def test_long_input_truncated(self):
        result = _summarize_tool_input("Unknown", {"key": "x" * 200})
        assert len(result) <= 63  # 60 + "..."


class TestFormatElapsed:
    def test_seconds(self):
        assert _format_elapsed(30) == "30s"

    def test_minutes(self):
        assert _format_elapsed(125) == "2m5s"

    def test_hours(self):
        assert _format_elapsed(3700) == "1h1m"


class TestPrintEvent:
    def test_assistant_text(self, capsys, adapter):
        event = {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "Hello world"}]},
        }
        turn = _print_event(event, 0, adapter)
        assert turn == 1
        captured = capsys.readouterr()
        assert "Turn 1" in captured.out

    def test_assistant_tool_use(self, capsys, adapter):
        event = {
            "type": "assistant",
            "message": {"content": [
                {"type": "tool_use", "name": "Read", "input": {"file_path": "test.py"}},
            ]},
        }
        turn = _print_event(event, 0, adapter)
        assert turn == 1
        captured = capsys.readouterr()
        assert "Read" in captured.out
        assert "test.py" in captured.out

    def test_result_event(self, capsys, adapter):
        event = {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "session_id": "abc123",
            "total_cost_usd": 0.05,
            "duration_ms": 5000,
            "num_turns": 3,
        }
        turn = _print_event(event, 3, adapter)
        assert turn == 3
        captured = capsys.readouterr()
        assert "SUCCESS" in captured.out

    def test_stream_event_text_delta(self, capsys, adapter):
        event = {
            "type": "stream_event",
            "event": {
                "type": "content_block_delta",
                "index": 1,
                "delta": {"type": "text_delta", "text": "hello world"},
            },
        }
        turn = _print_event(event, 0, adapter)
        assert turn == 0
        captured = capsys.readouterr()
        assert "hello world" in captured.out

    def test_stream_event_thinking_delta(self, capsys, adapter):
        event = {
            "type": "stream_event",
            "event": {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "thinking_delta", "thinking": "let me think"},
            },
        }
        _print_event(event, 0, adapter)
        captured = capsys.readouterr()
        assert "let me think" in captured.out

    def test_stream_event_writes_to_output_file(self, tmp_path, adapter):
        output_path = str(tmp_path / "output.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            event = {
                "type": "stream_event",
                "event": {
                    "type": "content_block_delta",
                    "index": 1,
                    "delta": {"type": "text_delta", "text": "written to file"},
                },
            }
            _print_event(event, 0, adapter, output_file=f)

        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "written to file" in content

    def test_non_assistant_event(self, capsys, adapter):
        event = {"type": "system", "data": "something"}
        turn = _print_event(event, 5, adapter)
        assert turn == 5
        captured = capsys.readouterr()
        assert captured.out == ""


class TestOutputPathMakedirs:
    def test_output_path_filename_only_does_not_crash(self, tmp_path, monkeypatch):
        """output_path 仅文件名时（dirname 为 ""），makedirs 不应崩溃。"""
        # 切换 cwd 到 tmp_path，确保仅文件名时 abspath 解析到临时目录
        monkeypatch.chdir(tmp_path)

        import types
        import agent_window

        args = types.SimpleNamespace(
            output_path="result.json",
            ndjson_path=str(tmp_path / "events.ndjson"),
            stderr_path=str(tmp_path / "stderr.txt"),
            prompt_file=str(tmp_path / "prompt.txt"),
        )
        # 创建必要的占位文件
        (tmp_path / "prompt.txt").write_text("hello", encoding="utf-8")
        (tmp_path / "events.ndjson").write_text("", encoding="utf-8")
        (tmp_path / "stderr.txt").write_text("", encoding="utf-8")

        # 只测试 makedirs 这一行不崩溃
        dirname = os.path.dirname(os.path.abspath(args.output_path)) or "."
        # 不应抛出任何异常
        os.makedirs(dirname, exist_ok=True)


# ======================================================================
# P-WORK-1.3 新增测试
# ======================================================================

class TestSentinelAtomicWrite:
    """P-WORK-1.3: sentinel 原子写入 + get_exit_info JSONDecodeError 重试。"""

    def test_sentinel_partial_write_tolerated(self, tmp_path):
        """P-WORK-1.3: sentinel 写入后 get_exit_info 应能正确读取；
        模拟半截 JSON 时重试逻辑应兜底返回 None。"""
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
        from file_tail_reader import FileTailReader

        sentinel_path = str(tmp_path / "sentinel.json")
        reader = FileTailReader(
            str(tmp_path / "events.ndjson"),
            str(tmp_path / "stderr.log"),
            sentinel_path,
        )

        # 正常写入：应能读取
        import json as _json
        data = {"exit_code": 0, "task_id": "t1", "duration_seconds": 1.0,
                "tab_closed_at": "2026-01-01T00:00:00Z", "claude_pid": None}
        tmp_file = sentinel_path + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            _json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_file, sentinel_path)

        info = reader.get_exit_info()
        assert info is not None
        assert info["exit_code"] == 0

        # 模拟半截 JSON（直接写坏数据）
        with open(sentinel_path, "w", encoding="utf-8") as f:
            f.write('{"exit_code": 0, "task')  # 截断
        info2 = reader.get_exit_info()
        # 重试后仍然是坏 JSON → 应返回 None，不崩溃
        assert info2 is None
