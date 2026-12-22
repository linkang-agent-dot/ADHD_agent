# -*- coding: utf-8 -*-
"""Tests for result_collector.py"""

import json
import os
import pytest

from result_collector import ResultCollector


def _assistant_event(content_blocks):
    return {"type": "assistant", "message": {"content": content_blocks}}


def _user_event(content_blocks):
    return {"type": "user", "message": {"content": content_blocks}}


def _thinking_block(text):
    return {"type": "thinking", "thinking": text, "signature": "sig"}


def _text_block(text):
    return {"type": "text", "text": text}


def _tool_use_block(tool_id, name, input_dict):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": input_dict}


def _tool_result_block(tool_use_id, content):
    return {"type": "tool_result", "tool_use_id": tool_use_id, "content": content}


class TestProcessEvent:
    def test_thinking_starts_new_turn(self):
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("reasoning here")]))
        assert c.turn_count == 1

    def test_text_without_thinking_creates_turn(self):
        c = ResultCollector()
        c.process_event(_assistant_event([_text_block("hello")]))
        assert c.turn_count == 1

    def test_multiple_thinking_blocks_create_multiple_turns(self):
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("first")]))
        c.process_event(_assistant_event([_thinking_block("second")]))
        assert c.turn_count == 2

    def test_tool_use_and_result_matched(self):
        c = ResultCollector()
        c.process_event(_assistant_event([
            _thinking_block("let me read"),
            _tool_use_block("t1", "Read", {"file_path": "/foo/bar.py"}),
        ]))
        c.process_event(_user_event([
            _tool_result_block("t1", "file content here"),
        ]))
        assert c.turn_count == 1
        # Check internal state directly
        turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        assert len(turns[0].tools) == 1
        assert turns[0].tools[0]["name"] == "Read"
        assert "file content here" in turns[0].tools[0]["result"]

    def test_tool_result_truncation(self):
        c = ResultCollector(tool_result_max_chars=20)
        c.process_event(_assistant_event([
            _thinking_block("check"),
            _tool_use_block("t1", "Read", {"file_path": "x"}),
        ]))
        long_result = "A" * 100
        c.process_event(_user_event([
            _tool_result_block("t1", long_result),
        ]))
        turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        assert len(turns[0].tools[0]["result"]) <= 24  # 20 + "..."

    def test_tool_input_truncation(self):
        c = ResultCollector(tool_input_max_chars=30)
        c.process_event(_assistant_event([
            _thinking_block("check"),
            _tool_use_block("t1", "Read", {"file_path": "A" * 100}),
        ]))
        c.process_event(_user_event([
            _tool_result_block("t1", "ok"),
        ]))
        turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        assert len(turns[0].tools[0]["input"]) <= 34  # 30 + "..."

    def test_ignores_non_assistant_user_events(self):
        c = ResultCollector()
        c.process_event({"type": "system", "message": "init"})
        c.process_event({"type": "stream_event", "data": "delta"})
        c.process_event({"type": "result", "data": "done"})
        assert c.turn_count == 0

    def test_tool_result_list_content(self):
        """tool_result content 可能是 list 而非 string。"""
        c = ResultCollector()
        c.process_event(_assistant_event([
            _thinking_block("check"),
            _tool_use_block("t1", "Read", {"file_path": "x"}),
        ]))
        c.process_event(_user_event([{
            "type": "tool_result",
            "tool_use_id": "t1",
            "content": [{"type": "text", "text": "line1"}, {"type": "text", "text": "line2"}],
        }]))
        turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        assert "line1" in turns[0].tools[0]["result"]
        assert "line2" in turns[0].tools[0]["result"]

    def test_unmatched_tool_result_ignored(self):
        """tool_result 没有匹配的 tool_use 时不崩溃。"""
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("hi")]))
        c.process_event(_user_event([
            _tool_result_block("nonexistent", "data"),
        ]))
        turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        assert len(turns[0].tools) == 0


class TestFlush:
    def test_flush_empty(self, tmp_path):
        c = ResultCollector()
        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()
        assert "无采集" in content

    def test_flush_single_turn(self, tmp_path):
        c = ResultCollector()
        c.process_event(_assistant_event([
            _thinking_block("I need to read the file"),
            _text_block("Let me check the config"),
            _tool_use_block("t1", "Read", {"file_path": "config.tsv"}),
        ]))
        c.process_event(_user_event([
            _tool_result_block("t1", "col1\tcol2\nval1\tval2"),
        ]))
        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()
        assert "## Turn 1" in content
        assert "### Thinking" in content
        assert "I need to read the file" in content
        assert "### Output" in content
        assert "Let me check the config" in content
        assert "### Tool: Read" in content
        assert "config.tsv" in content
        assert "col1" in content

    def test_flush_marks_tool_result_errors(self, tmp_path):
        c = ResultCollector()
        c.process_event(_assistant_event([
            _thinking_block("write file"),
            _tool_use_block("t1", "Write", {"file_path": "out.txt"}),
        ]))
        c.process_event(_user_event([{
            "type": "tool_result",
            "tool_use_id": "t1",
            "content": "permission denied",
            "is_error": True,
        }]))

        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()
        assert "### Tool: Write" in content
        assert "result: [ERROR] permission denied" in content

    def test_flush_multiple_turns(self, tmp_path):
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("turn 1")]))
        c.process_event(_assistant_event([_thinking_block("turn 2")]))
        c.process_event(_assistant_event([_thinking_block("turn 3")]))
        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()
        assert "## Turn 1" in content
        assert "## Turn 2" in content
        assert "## Turn 3" in content

    def test_flush_creates_parent_dirs(self, tmp_path):
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("hi")]))
        out = str(tmp_path / "deep" / "nested" / "result.md")
        c.flush(out)
        assert os.path.isfile(out)


class TestPendingToolUseOverflow:
    def test_pending_tool_use_overflow_evicts_oldest(self, tmp_path):
        """超过 max_pending_tool_uses 时，最旧条目被驱逐并以未匹配形式写入 result.md。"""
        max_pending = 3
        c = ResultCollector(max_pending_tool_uses=max_pending)

        # Push one thinking turn to establish a current_turn
        c.process_event(_assistant_event([_thinking_block("start")]))

        # Add max_pending tool_uses without any tool_result
        for i in range(max_pending):
            c.process_event(_assistant_event([
                _tool_use_block("t{}".format(i), "ToolA_{}".format(i), {"k": i}),
            ]))

        # _pending_tool_uses should be at capacity: exactly max_pending entries
        assert len(c._pending_tool_uses) == max_pending

        # Adding one more should evict the oldest (t0)
        c.process_event(_assistant_event([
            _tool_use_block("t_new", "ToolB", {"k": "new"}),
        ]))

        # Still at capacity; t0 must have been evicted
        assert len(c._pending_tool_uses) == max_pending
        assert "t0" not in c._pending_tool_uses
        assert "t_new" in c._pending_tool_uses

        # The evicted entry must appear as a tool record with the unmatched annotation
        all_turns = c._turns + ([c._current_turn] if c._current_turn and c._current_turn not in c._turns else [])
        all_tools = [t for turn in all_turns for t in turn.tools]
        evicted_results = [t for t in all_tools if "未匹配到 tool_result" in t["result"]]
        assert len(evicted_results) == 1
        assert evicted_results[0]["name"] == "ToolA_0"

        # evict_count counter incremented
        assert c._evict_count == 1

    def test_flush_writes_unmatched_tool_uses(self, tmp_path):
        """flush() 时残留在 _pending_tool_uses 中的条目全部以未匹配形式写入 result.md。"""
        c = ResultCollector()

        c.process_event(_assistant_event([
            _thinking_block("analyzing"),
            _tool_use_block("u1", "Read", {"file_path": "a.tsv"}),
            _tool_use_block("u2", "Grep", {"pattern": "foo"}),
        ]))
        # Intentionally do NOT send any tool_result for u1 or u2

        out = str(tmp_path / "result.md")
        c.flush(out)

        content = open(out, "r", encoding="utf-8").read()

        # Both unmatched tool_uses must appear
        assert "### Tool: Read" in content
        assert "### Tool: Grep" in content
        # Both must carry the unmatched annotation
        assert content.count("未匹配到 tool_result") == 2

        # _pending_tool_uses must be fully drained after flush
        assert len(c._pending_tool_uses) == 0


class TestThinkingTruncation:
    def test_thinking_truncated_to_per_turn_limit(self, tmp_path):
        """超过阈值的 thinking 在 result.md 中被截断，并插入截断标记。"""
        limit = 100
        c = ResultCollector(result_thinking_per_turn_chars=limit)
        # Build a thinking block that is longer than the limit
        long_thinking = "A" * 60 + "B" * 60  # 120 chars, exceeds 100
        c.process_event(_assistant_event([_thinking_block(long_thinking)]))
        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()

        # Truncation marker must be present
        assert "thinking 截断" in content
        # The stored thinking in the turn must be shorter than the original
        turn = c._turns[0]
        assert len(turn.thinking) < len(long_thinking)
        # Must preserve head and tail
        half = max(1, (limit - 50) // 2)
        assert turn.thinking.startswith("A" * half)
        assert turn.thinking.endswith("B" * half)

    def test_thinking_full_written_separately(self, tmp_path):
        """超过阈值时完整 thinking 写入 thinking-full.md，且内容完整。"""
        limit = 100
        mission_dir = str(tmp_path / "missions")
        task_name = "task_01"
        c = ResultCollector(
            result_thinking_per_turn_chars=limit,
            mission_dir=mission_dir,
            task_name=task_name,
        )
        long_thinking = "X" * 200  # exceeds limit
        c.process_event(_assistant_event([_thinking_block(long_thinking)]))

        thinking_full_path = os.path.join(mission_dir, task_name, "thinking-full.md")
        assert os.path.isfile(thinking_full_path), "thinking-full.md should be created"

        full_content = open(thinking_full_path, "r", encoding="utf-8").read()
        # Full content must contain the entire original thinking text
        assert long_thinking in full_content
        # Must carry the Turn header
        assert "Turn 1 (full thinking)" in full_content

        # result.md must NOT contain the full thinking (it should be truncated)
        out = str(tmp_path / "result.md")
        c.flush(out)
        result_content = open(out, "r", encoding="utf-8").read()
        assert long_thinking not in result_content
        assert "thinking 截断" in result_content


class TestReset:
    def test_reset_clears_state(self):
        c = ResultCollector()
        c.process_event(_assistant_event([_thinking_block("data")]))
        assert c.turn_count == 1
        c.reset()
        assert c.turn_count == 0


class TestFullSequence:
    """模拟真实 NDJSON 事件序列。"""

    def test_realistic_sequence(self, tmp_path):
        c = ResultCollector(tool_result_max_chars=50, tool_input_max_chars=80)

        # Turn 1: thinking + text + tool_use
        c.process_event(_assistant_event([
            _thinking_block("Let me analyze the config table structure"),
            _text_block("I'll start by reading the config file."),
            _tool_use_block("t1", "Read", {"file_path": "fo/config/hero_cfg.tsv"}),
        ]))
        c.process_event(_user_event([
            _tool_result_block("t1", "id\tname\tlevel\n1\tWarrior\t10\n2\tMage\t15\n" + "x" * 200),
        ]))

        # Turn 2: thinking + tool_use (no text)
        c.process_event(_assistant_event([
            _thinking_block("Now I need to check the references"),
            _tool_use_block("t2", "Grep", {"pattern": "hero_cfg", "path": "src/"}),
        ]))
        c.process_event(_user_event([
            _tool_result_block("t2", "src/game/hero.go:15: loadConfig(hero_cfg)"),
        ]))

        # Turn 3: thinking + text (final output, no tools)
        c.process_event(_assistant_event([
            _thinking_block("Analysis complete"),
            _text_block("## Analysis Result\n\nhero_cfg has 3 fields..."),
        ]))

        out = str(tmp_path / "result.md")
        c.flush(out)
        content = open(out, "r", encoding="utf-8").read()

        assert "## Turn 1" in content
        assert "## Turn 2" in content
        assert "## Turn 3" in content
        assert "### Tool: Read" in content
        assert "### Tool: Grep" in content
        assert "hero_cfg.tsv" in content
        assert "Analysis complete" in content
        # tool_result 被截断
        assert "..." in content or len(content) < 5000
