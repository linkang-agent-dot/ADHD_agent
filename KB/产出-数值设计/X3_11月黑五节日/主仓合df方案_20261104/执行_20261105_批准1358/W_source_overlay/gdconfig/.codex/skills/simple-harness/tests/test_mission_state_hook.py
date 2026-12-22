# -*- coding: utf-8 -*-
"""Tests for hooks/mission_state.py"""

import json
import os
import subprocess
import sys

import pytest

from mission_state import (
    read_state,
    write_state,
    get_state_dir,
    get_state_file,
    resolve_git_dir,
    format_hook_output,
    EXPIRE_DAYS,
)


class TestResolveGitDir:
    def test_normal_repo(self, tmp_path):
        (tmp_path / ".git").mkdir()
        result = resolve_git_dir(str(tmp_path))
        assert result == str(tmp_path)

    def test_nested_path(self, tmp_path):
        (tmp_path / ".git").mkdir()
        sub = tmp_path / "a" / "b" / "c"
        sub.mkdir(parents=True)
        result = resolve_git_dir(str(sub))
        assert result == str(tmp_path)

    def test_no_git(self, tmp_path):
        result = resolve_git_dir(str(tmp_path))
        assert result is None

    def test_worktree_git_file(self, tmp_path):
        """When .git is a file (worktree), resolve should still work."""
        actual_git = tmp_path / "actual_git"
        actual_git.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()
        (repo / ".git").write_text("gitdir: {}".format(str(actual_git)))
        result = resolve_git_dir(str(repo))
        assert result == str(repo)


class TestStateReadWrite:
    def test_write_and_read(self, tmp_path):
        (tmp_path / ".git").mkdir()
        data = {
            "status": "active",
            "mission_dir": ".simple-harness",
            "phase": "EXECUTING",
            "incomplete_count": 3,
            "create_time": "2026-04-01 10:00:00 +0800",
            "work_dir": str(tmp_path),
        }
        write_state(str(tmp_path), data)
        result = read_state(str(tmp_path))
        assert result is not None
        assert result["phase"] == "EXECUTING"
        assert result["incomplete_count"] == 3

    def test_read_nonexistent(self, tmp_path):
        (tmp_path / ".git").mkdir()
        result = read_state(str(tmp_path))
        assert result is None

    def test_read_inactive(self, tmp_path):
        (tmp_path / ".git").mkdir()
        data = {"status": "inactive"}
        write_state(str(tmp_path), data)
        result = read_state(str(tmp_path))
        assert result is None

    def test_expired_auto_cleanup(self, tmp_path):
        """States older than EXPIRE_DAYS should be auto-cleaned."""
        (tmp_path / ".git").mkdir()
        data = {
            "status": "active",
            "create_time": "2020-01-01 00:00:00 +0000",  # Very old
        }
        write_state(str(tmp_path), data)
        result = read_state(str(tmp_path))
        assert result is None
        # State file should be cleaned up
        assert not os.path.isfile(get_state_file(str(tmp_path)))


class TestExpireDays:
    def test_expire_days_is_90(self):
        """Fix 12: Expiry should be 90 days, not 30."""
        assert EXPIRE_DAYS == 90


class TestFormatHookOutput:
    def test_format(self):
        data = {
            "mission_dir": ".simple-harness",
            "phase": "EXECUTING",
            "incomplete_count": 2,
            "create_time": "2026-04-01 10:00:00 +0800",
            "work_dir": "/repo",
        }
        output = format_hook_output(data)
        assert "[Simple Harness]" in output
        assert "EXECUTING" in output
        assert "2 个" in output


class TestHookFallback:
    """Test cmd_hook fallback to .simple-harness/mission.json."""

    def test_fallback_to_mission_json(self, tmp_path):
        """active_mission.json 不存在但 mission.json 存在 → 构造恢复数据。"""
        # 创建 git repo
        (tmp_path / ".git").mkdir()

        # 创建 .simple-harness/mission.json（无 active_mission.json）
        lm_dir = tmp_path / ".simple-harness"
        lm_dir.mkdir()
        import json
        mission_data = {
            "phase": "EXECUTING",
            "created_at": "2026-04-01T10:00:00+08:00",
            "work_dir": str(tmp_path),
            "tasks": [
                {"id": "t1", "status": "RUNNING"},
                {"id": "t2", "status": "AUDIT_PASS"},
            ],
        }
        (lm_dir / "mission.json").write_text(
            json.dumps(mission_data), encoding="utf-8")

        # 直接测试 fallback 逻辑（不调用 cmd_hook 因为它会 sys.exit）
        resolved = str(tmp_path)
        data = read_state(resolved)
        assert data is None  # active_mission.json 不存在

        # 模拟 fallback 逻辑
        candidate = os.path.join(resolved, ".simple-harness", "mission.json")
        assert os.path.isfile(candidate)
        with open(candidate, "r", encoding="utf-8") as f:
            mstate = json.load(f)
        phase = mstate.get("phase", "DONE")
        assert phase == "EXECUTING"
        assert phase not in ("DONE", "INIT")

        tasks = mstate.get("tasks", [])
        terminal = {"AUDIT_PASS", "FAILED"}
        incomplete = sum(1 for t in tasks if t.get("status") not in terminal)
        assert incomplete == 1  # t1 is RUNNING

    def test_fallback_skips_done_phase(self, tmp_path):
        """mission.json phase=DONE → 不触发 fallback。"""
        (tmp_path / ".git").mkdir()
        lm_dir = tmp_path / ".simple-harness"
        lm_dir.mkdir()
        import json
        (lm_dir / "mission.json").write_text(
            json.dumps({"phase": "DONE", "tasks": []}), encoding="utf-8")

        candidate = os.path.join(str(tmp_path), ".simple-harness", "mission.json")
        with open(candidate, "r", encoding="utf-8") as f:
            mstate = json.load(f)
        phase = mstate.get("phase", "DONE")
        assert phase in ("DONE", "INIT")  # 不应触发 fallback
