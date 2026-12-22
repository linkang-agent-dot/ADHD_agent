# -*- coding: utf-8 -*-
"""Tests for monitor.py"""

import json
import os

import pytest

from monitor import (
    read_heartbeat,
    read_sentinel,
    read_transcript_tail,
    read_mission_state,
    format_elapsed,
    truncate,
    render_table,
)


class TestFormatElapsed:
    def test_seconds(self):
        assert format_elapsed(45) == "45s"

    def test_minutes(self):
        assert format_elapsed(125) == "2m5s"

    def test_hours(self):
        assert format_elapsed(3700) == "1h1m"

    def test_zero(self):
        assert format_elapsed(0) == "0s"


class TestTruncate:
    def test_short(self):
        assert truncate("hello", 10) == "hello"

    def test_exact(self):
        assert truncate("hello", 5) == "hello"

    def test_long(self):
        assert truncate("hello world", 8) == "hello..."


class TestReadHeartbeat:
    def test_valid(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        hb = {"task_id": "task-001", "turn": 5, "elapsed_sec": 30.0}
        (task_dir / "heartbeat.json").write_text(
            json.dumps(hb), encoding="utf-8")

        result = read_heartbeat(str(task_dir))
        assert result is not None
        assert result["turn"] == 5

    def test_missing(self, tmp_path):
        assert read_heartbeat(str(tmp_path)) is None

    def test_invalid_json(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        (task_dir / "heartbeat.json").write_text("not json", encoding="utf-8")
        assert read_heartbeat(str(task_dir)) is None


class TestReadTranscriptTail:
    def test_extracts_text(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        events = [
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Analyzing code..."}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Found issue in main.cs"}]}},
        ]
        lines = "\n".join(json.dumps(e) for e in events) + "\n"
        (task_dir / "transcript.ndjson").write_text(lines, encoding="utf-8")

        texts = read_transcript_tail(str(task_dir), max_lines=2)
        assert len(texts) == 2
        assert "Analyzing" in texts[0]
        assert "Found issue" in texts[1]

    def test_missing_file(self, tmp_path):
        assert read_transcript_tail(str(tmp_path)) == []

    def test_max_lines_limit(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        events = [
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Line {}".format(i)}]}}
            for i in range(10)
        ]
        lines = "\n".join(json.dumps(e) for e in events) + "\n"
        (task_dir / "transcript.ndjson").write_text(lines, encoding="utf-8")

        texts = read_transcript_tail(str(task_dir), max_lines=2)
        assert len(texts) == 2


class TestReadMissionState:
    def test_valid(self, tmp_path):
        state = {"phase": "EXECUTING", "tasks": []}
        (tmp_path / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")
        result = read_mission_state(str(tmp_path))
        assert result["phase"] == "EXECUTING"

    def test_missing(self, tmp_path):
        assert read_mission_state(str(tmp_path / "nonexistent")) is None


class TestRenderTable:
    def test_renders_with_tasks(self, tmp_path):
        md = tmp_path / ".simple-harness"
        md.mkdir()
        tasks_dir = md / "tasks" / "t1"
        tasks_dir.mkdir(parents=True)

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "Task 1", "status": "RUNNING"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")

        # Write heartbeat
        hb = {"turn": 3, "elapsed_sec": 45.0, "last_tool": "Read(main.cs)"}
        (tasks_dir / "heartbeat.json").write_text(
            json.dumps(hb), encoding="utf-8")

        result = render_table(str(md))
        assert isinstance(result, tuple)
        table_str, all_done = result
        assert "EXECUTING" in table_str
        assert "t1" in table_str
        assert not all_done

    def test_all_done(self, tmp_path):
        md = tmp_path / ".simple-harness"
        md.mkdir()
        (md / "tasks").mkdir()

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "T1", "status": "AUDIT_PASS"},
                {"id": "t2", "name": "T2", "status": "FAILED"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")

        result = render_table(str(md))
        table_str, all_done = result
        assert all_done

    def test_no_mission(self, tmp_path):
        result = render_table(str(tmp_path / "nonexistent"))
        table_str, all_done = result
        assert "未找到" in table_str


# ------------------------------------------------------------------
# TestVerboseMode
# ------------------------------------------------------------------

class TestVerboseMode:
    """测试 verbose 模式显示更多 transcript 行。"""

    def test_verbose_shows_more_lines(self, tmp_path):
        """verbose=True 时输出包含更多 transcript 文本行。"""
        md = tmp_path / ".simple-harness"
        md.mkdir()
        tasks_dir = md / "tasks" / "t1"
        tasks_dir.mkdir(parents=True)

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "Task 1", "status": "RUNNING"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")

        # 写心跳
        hb = {"turn": 5, "elapsed_sec": 60.0, "last_tool": "Read(file.cs)"}
        (tasks_dir / "heartbeat.json").write_text(
            json.dumps(hb), encoding="utf-8")

        # 写 10 行 transcript
        events = [
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "Transcript line {}".format(i)}]}}
            for i in range(10)
        ]
        lines = "\n".join(json.dumps(e) for e in events) + "\n"
        (tasks_dir / "transcript.ndjson").write_text(lines, encoding="utf-8")

        # 非 verbose 模式
        result_normal = render_table(str(md), verbose=False)
        table_normal = result_normal[0] if isinstance(result_normal, tuple) else result_normal

        # verbose 模式
        result_verbose = render_table(str(md), verbose=True)
        table_verbose = result_verbose[0] if isinstance(result_verbose, tuple) else result_verbose

        # verbose 模式应该有更多 transcript 文本行
        normal_transcript_lines = [l for l in table_normal.split("\n")
                                   if "Transcript line" in l]
        verbose_transcript_lines = [l for l in table_verbose.split("\n")
                                    if "Transcript line" in l]
        assert len(verbose_transcript_lines) > len(normal_transcript_lines)


# ------------------------------------------------------------------
# TestReadSentinel
# ------------------------------------------------------------------

class TestReadSentinel:
    def test_valid_sentinel(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        sentinel = {
            "exit_code": 0,
            "duration_seconds": 30.5,
            "task_id": "task-001",
            "tab_closed_at": "2026-04-18T12:00:00+00:00",
        }
        (task_dir / "window_exit.json").write_text(
            json.dumps(sentinel), encoding="utf-8")
        result = read_sentinel(str(task_dir))
        assert result is not None
        assert result["tab_closed_at"] == "2026-04-18T12:00:00+00:00"

    def test_missing_sentinel(self, tmp_path):
        assert read_sentinel(str(tmp_path)) is None

    def test_invalid_json(self, tmp_path):
        task_dir = tmp_path / "task-001"
        task_dir.mkdir()
        (task_dir / "window_exit.json").write_text("bad", encoding="utf-8")
        assert read_sentinel(str(task_dir)) is None


# ------------------------------------------------------------------
# TestTabClosureTracking
# ------------------------------------------------------------------

class TestTabClosureTracking:
    """monitor 应通过 sentinel 中的 tab_closed_at 追踪窗口关闭状态。"""

    def test_closed_tab_shown_in_render(self, tmp_path):
        """已关闭的 tab 在 render_table 中显示 [closed] 标记。"""
        md = tmp_path / ".simple-harness"
        md.mkdir()
        tasks_dir = md / "tasks" / "t1"
        tasks_dir.mkdir(parents=True)

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")

        # 写 sentinel（含 tab_closed_at）
        sentinel = {
            "exit_code": 0,
            "duration_seconds": 10.0,
            "task_id": "t1",
            "tab_closed_at": "2026-04-18T12:00:00+00:00",
        }
        (tasks_dir / "window_exit.json").write_text(
            json.dumps(sentinel), encoding="utf-8")

        table_str, all_done = render_table(str(md))
        assert "[closed]" in table_str
        assert all_done

    def test_no_sentinel_no_closed_marker(self, tmp_path):
        """无 sentinel 时不显示 [closed] 标记。"""
        md = tmp_path / ".simple-harness"
        md.mkdir()
        tasks_dir = md / "tasks" / "t1"
        tasks_dir.mkdir(parents=True)

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "Task 1", "status": "RUNNING"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")
        hb = {"turn": 1, "elapsed_sec": 5.0, "last_tool": "Read"}
        (tasks_dir / "heartbeat.json").write_text(
            json.dumps(hb), encoding="utf-8")

        table_str, all_done = render_table(str(md))
        assert "[closed]" not in table_str
        assert ">> RUNNING <<" in table_str

    def test_running_with_closed_tab(self, tmp_path):
        """RUNNING 状态但 tab 已关闭（进程异常退出）应显示 [closed]。"""
        md = tmp_path / ".simple-harness"
        md.mkdir()
        tasks_dir = md / "tasks" / "t1"
        tasks_dir.mkdir(parents=True)

        state = {
            "phase": "EXECUTING",
            "tasks": [
                {"id": "t1", "name": "Task 1", "status": "RUNNING"},
            ],
        }
        (md / "mission.json").write_text(
            json.dumps(state), encoding="utf-8")

        sentinel = {
            "exit_code": 1,
            "duration_seconds": 5.0,
            "task_id": "t1",
            "tab_closed_at": "2026-04-18T12:00:00+00:00",
        }
        (tasks_dir / "window_exit.json").write_text(
            json.dumps(sentinel), encoding="utf-8")

        table_str, all_done = render_table(str(md))
        assert "[closed]" in table_str
        assert ">> RUNNING <<" not in table_str


# ===========================================================================
# Round 4 补充测试
# ===========================================================================


class TestResumeCountAtomicity:
    """P-ORCH-1.7: _increment_resume_count 先于 spawn，spawn 失败时 _decrement_resume_count 回退。"""

    def test_resume_count_atomicity(self, tmp_path):
        """P-ORCH-1.7: spawn 失败时 resume_count 回退到 pre-increment 值。"""
        import sys
        import os as _os
        sys.path.insert(0, str(tmp_path.parent.parent.parent / ".claude" / "skills" / "simple-harness" / "scripts"))

        from monitor import _increment_resume_count, _decrement_resume_count

        mission_dir = str(tmp_path)
        stop_path = tmp_path / "rate-limit-stop.json"
        stop_data = {"cooldown_until": 0, "resume_count": 0}
        stop_path.write_text(json.dumps(stop_data), encoding="utf-8")

        # 先递增
        _increment_resume_count(str(mission_dir), stop_data)

        after_incr = json.loads(stop_path.read_text(encoding="utf-8"))
        assert after_incr["resume_count"] == 1, (
            "increment 后 resume_count 应为 1，实际: {}".format(after_incr["resume_count"]))

        # spawn 失败，回退
        _decrement_resume_count(str(mission_dir))

        after_decr = json.loads(stop_path.read_text(encoding="utf-8"))
        assert after_decr["resume_count"] == 0, (
            "decrement 后 resume_count 应回到 0，实际: {}".format(after_decr["resume_count"]))

    def test_increment_before_spawn_prevents_double_resume(self, tmp_path):
        """P-ORCH-1.7: pre-increment 保证即使进程崩溃在 increment 后、spawn 前，
        下次 monitor 读到的 resume_count 已是最新值，不会绕过上限。"""
        from monitor import _increment_resume_count

        mission_dir = str(tmp_path)
        stop_path = tmp_path / "rate-limit-stop.json"
        stop_data = {"cooldown_until": 0, "resume_count": 2}
        stop_path.write_text(json.dumps(stop_data), encoding="utf-8")

        _increment_resume_count(str(mission_dir), stop_data)

        after = json.loads(stop_path.read_text(encoding="utf-8"))
        assert after["resume_count"] == 3, (
            "increment 后 resume_count 应为 3，实际: {}".format(after["resume_count"]))


class TestFollowExitsCleanlyOnMissingMission:
    """mission.json 持续缺失时 follow 主循环必须主动 return（exit 0），
    避免 wt tab 死循环刷屏 + 用户关不掉。"""

    def test_main_returns_when_mission_persistently_missing(self, tmp_path, monkeypatch, capsys):
        import sys as _sys
        import monitor as _monitor

        # 让 _enable_vt100_windows / clear_screen 等不做实际控制台操作
        monkeypatch.setattr(_monitor, "_enable_vt100_windows", lambda: False)
        monkeypatch.setattr(_monitor, "clear_screen", lambda: None)
        monkeypatch.setattr(_monitor, "home_and_clear", lambda: None)
        # sleep 不真睡，加速测试
        monkeypatch.setattr(_monitor.time, "sleep", lambda *a, **kw: None)

        # mission_dir 不存在 → render_table 返回 "未找到 mission.json" + False
        mission_dir = str(tmp_path / "ghost")
        argv = ["monitor.py", "--mission-dir", mission_dir, "--follow",
                "--no-auto-resume", "--interval", "0.5"]
        monkeypatch.setattr(_sys, "argv", argv)

        # 不应抛异常，应该自己 return（exit 0）
        _monitor.main()

        out = capsys.readouterr().out
        assert "mission.json 持续缺失" in out, (
            "monitor 应在 mission.json 持续缺失后打印退出说明")

    def test_main_does_not_exit_on_resume_exception(self, tmp_path, monkeypatch):
        """_maybe_auto_resume 抛异常时 monitor 不应崩溃 exit 1（避免 wt tab 残留）。"""
        import sys as _sys
        import monitor as _monitor

        monkeypatch.setattr(_monitor, "_enable_vt100_windows", lambda: False)
        monkeypatch.setattr(_monitor, "clear_screen", lambda: None)
        monkeypatch.setattr(_monitor, "home_and_clear", lambda: None)
        monkeypatch.setattr(_monitor.time, "sleep", lambda *a, **kw: None)

        # 让 _maybe_auto_resume 抛非键盘中断异常
        def boom(*a, **kw):
            raise OSError("simulated IO failure")
        monkeypatch.setattr(_monitor, "_maybe_auto_resume", boom)

        # mission.json 缺失 → 持续缺失退出路径会触发，main 干净 return
        mission_dir = str(tmp_path / "ghost")
        argv = ["monitor.py", "--mission-dir", mission_dir, "--follow",
                "--auto-resume", "--interval", "0.5"]
        monkeypatch.setattr(_sys, "argv", argv)

        # 关键断言：不抛异常（旧版本会 OSError 冒泡 → exit 1）
        _monitor.main()
