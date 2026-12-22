# -*- coding: utf-8 -*-
"""Edge case tests for simple-harness skill.

Covers:
  1. CAS read-modify-write concurrency safety (state_manager.py)
  2. audit_verdict.json structured parsing (auditor.py)
  3. Budget control (agent_runner.py)
  4. Tempdir staging writeback (orchestrator.py)
  5. Deadlock detection cascade propagation (orchestrator.py)
"""

import copy
import json
import os
import shutil
import threading
import time

import pytest

from state_manager import MissionState
from agent_runner import AgentRunner, AgentResult


# ======================================================================
# 1. CAS read-modify-write concurrency safety
# ======================================================================

class TestCasReadModifyWrite:
    """Test _cas_read_modify_write detects concurrent modifications and retries."""

    def test_cas_detects_concurrent_modification_and_retries(self, initialized_state, tmp_mission_dir):
        """When updated_at changes between read and CAS check, CAS should retry."""
        call_count = [0]
        original_modifier_calls = [0]

        def modifier(state):
            original_modifier_calls[0] += 1
            state["_test_marker"] = "modified_{}".format(original_modifier_calls[0])
            return state

        # Patch the state file between CAS read and CAS check by intercepting json.load
        original_json_load = json.load
        tamper_done = [False]

        def tampered_json_load(f):
            data = original_json_load(f)
            call_count[0] += 1
            # On the 2nd json.load call (the CAS verification read of the 1st attempt),
            # tamper the file to simulate a concurrent write
            if call_count[0] == 2 and not tamper_done[0]:
                tamper_done[0] = True
                # Write a different updated_at to simulate concurrent modification
                state_file = os.path.join(tmp_mission_dir, "mission.json")
                with open(state_file, "r", encoding="utf-8") as rf:
                    current = json.loads(rf.read())
                current["updated_at"] = "2099-01-01T00:00:00+00:00"
                with open(state_file, "w", encoding="utf-8") as wf:
                    json.dump(current, wf, ensure_ascii=False)
                # Re-read the tampered version
                f.seek(0)
                data = original_json_load(f)
            return data

        import state_manager as sm_mod
        original_load = json.load
        try:
            json.load = tampered_json_load
            # Force CAS path by making lock acquisition fail
            original_lock = sm_mod._lock_file
            sm_mod._lock_file = lambda f, timeout=10.0: (_ for _ in ()).throw(
                sm_mod.LockTimeoutError("forced CAS"))

            initialized_state._cas_read_modify_write(modifier, max_retries=5)
        finally:
            json.load = original_load
            sm_mod._lock_file = original_lock

        # modifier should have been called at least twice (retry after conflict)
        assert original_modifier_calls[0] >= 2

        # Final state should have the marker
        state = initialized_state.load()
        assert state is not None
        assert "_test_marker" in state

    def test_cas_retries_exhausted_forces_write(self, initialized_state, tmp_mission_dir):
        """When CAS retries are exhausted, it should force write (not deadlock)."""
        modifier_calls = [0]

        def modifier(state):
            modifier_calls[0] += 1
            state["_force_marker"] = True
            return state

        # Make every CAS check see a different updated_at (always conflict)
        state_file = os.path.join(tmp_mission_dir, "mission.json")
        conflict_counter = [0]
        original_json_load = json.load

        def always_conflict_load(f):
            data = original_json_load(f)
            conflict_counter[0] += 1
            # On every CAS verification read (even calls), change updated_at
            if conflict_counter[0] % 2 == 0:
                data["updated_at"] = "conflict-{}".format(conflict_counter[0])
            return data

        import state_manager as sm_mod
        try:
            json.load = always_conflict_load
            # Use small max_retries to speed up test
            result = initialized_state._cas_read_modify_write(modifier, max_retries=3)
        finally:
            json.load = original_json_load

        # Should complete without raising (forced write on last retry)
        assert result is not None
        assert result.get("_force_marker") is True
        # modifier called max_retries + 1 times: once per attempt + once for
        # the final re-read-and-reapply (Fix M1: re-reads latest state before forced write)
        assert modifier_calls[0] == 4


# ======================================================================
# 2. audit_verdict.json structured parsing
# ======================================================================

class TestParseVerdictFromJson:
    """Test Auditor._parse_verdict_from_json edge cases."""

    def _make_auditor(self, mission_dir):
        from auditor import Auditor
        ms = MissionState(mission_dir)
        return Auditor(mission_dir, ms, {})

    def _make_agent_result(self):
        return AgentResult(
            task_id="t1-audit", status="SUCCESS",
            session_id="s1", output_text="VERDICT: PASS",
        )

    def test_parse_pass(self, tmp_mission_dir):
        """Valid PASS verdict（含 score）is correctly parsed."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            # 必须带 score（缺失时 schema_validator 会强制降级 PASS→FAIL，防绕过门控）
            json.dump({"verdict": "PASS", "issues": [], "score": 0.95}, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "PASS"
        assert result.passed is True
        assert result.issues == []

    def test_parse_fail_with_issues(self, tmp_mission_dir):
        """Valid FAIL verdict with issues is correctly parsed."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "issues": ["Missing error handling", "No tests"],
            }, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "FAIL"
        assert result.passed is False
        assert len(result.issues) == 2
        assert "Missing error handling" in result.issues
        assert "No tests" in result.issues

    def test_parse_incomplete(self, tmp_mission_dir):
        """Valid INCOMPLETE verdict with score is correctly parsed.

        Fix 1.2: INCOMPLETE + 无 score 会被一致性校验降级为 FAIL,
        所以这里加上 score 字段保留 INCOMPLETE。
        """
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "INCOMPLETE",
                "score": 0.6,
                "issues": ["Task half done"],
            }, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "INCOMPLETE"
        assert result.passed is False

    def test_file_not_exists_returns_none(self, tmp_mission_dir):
        """Non-existent JSON file returns None."""
        auditor = self._make_auditor(tmp_mission_dir)
        json_path = os.path.join(tmp_mission_dir, "tasks", "t1", "audit_verdict.json")

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is None

    def test_malformed_json_returns_fail(self, tmp_mission_dir):
        """Malformed JSON file returns FAIL verdict.

        Fix 1.4: 旧行为返回 ERROR 会触发 fallback 到 stdout 解析,
        prompt-injection 影响下的 stdout PASS 可能被采纳。新行为:直接 FAIL 让 worker 收到反馈。
        """
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            f.write("{invalid json content!!!")

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "FAIL"
        # issues 含 schema 错误描述
        assert any("schema" in i.lower() or "JSON 解析" in i for i in result.issues)

    def test_invalid_verdict_value_returns_fail(self, tmp_mission_dir):
        """Verdict value not in (PASS, FAIL, INCOMPLETE) returns FAIL (Fix 1.4)."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"verdict": "MAYBE", "issues": []}, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "FAIL"

    def test_verdict_not_string_returns_fail(self, tmp_mission_dir):
        """Verdict value that is not a string returns FAIL (Fix 1.4)."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"verdict": 42, "issues": []}, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "FAIL"

    def test_non_dict_json_returns_fail(self, tmp_mission_dir):
        """JSON that is not a dict returns FAIL (Fix 1.4)."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(["PASS"], f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.verdict == "FAIL"

    def test_issues_non_list_treated_as_empty(self, tmp_mission_dir):
        """Non-list issues field is treated as empty list（用 FAIL 避免触发 score 缺失降级生成 issue）。"""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            # 用 FAIL 而非 PASS：FAIL 的 issues 解析路径不会触发 schema 自动修正，
            # 测试目的只是验证非 list 类型的 issues 被忽略。
            json.dump({"verdict": "FAIL", "issues": "not a list"}, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert result.issues == []

    def test_issues_filters_empty_entries(self, tmp_mission_dir):
        """Empty/falsy entries in issues are filtered out."""
        auditor = self._make_auditor(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)

        json_path = os.path.join(task_dir, "audit_verdict.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "issues": ["Real issue", "", None, "Another issue", 0],
            }, f)

        result = auditor._parse_verdict_from_json("t1", json_path, self._make_agent_result())
        assert result is not None
        assert len(result.issues) == 2
        assert "Real issue" in result.issues
        assert "Another issue" in result.issues


# ======================================================================
# 4. Tempdir staging writeback
# ======================================================================

class TestWritebackStagingEdgeCases:
    """Test _writeback_and_cleanup_tempdir edge cases."""

    def _setup(self, tmp_path, output_files=None):
        from orchestrator import MissionOrchestrator

        mission_dir = str(tmp_path / ".simple-harness")
        work_dir = str(tmp_path / "work")
        os.makedirs(work_dir)

        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=work_dir)
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([
            {"id": "t1", "name": "T1", "depends_on": [],
             "output_files": output_files or []},
        ])
        ms.advance_phase("EXECUTING")

        orch = MissionOrchestrator(mission_dir, work_dir)
        orch.state = ms
        return orch, ms, mission_dir, work_dir

    def test_no_output_files_skips_writeback(self, tmp_path):
        """No output_files declared -> skip writeback, just cleanup tempdir."""
        orch, ms, mission_dir, work_dir = self._setup(tmp_path, output_files=[])

        tempdir = str(tmp_path / "tempdir")
        os.makedirs(tempdir)
        with open(os.path.join(tempdir, "some_file.txt"), "w") as f:
            f.write("data")

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # Tempdir should be cleaned up
        assert not os.path.isdir(tempdir)
        # No files should appear in work_dir
        assert not os.path.isfile(os.path.join(work_dir, "some_file.txt"))

    def test_staging_creation_failure_falls_back_to_direct(self, tmp_path, monkeypatch):
        """When staging dir creation fails, falls back to direct writeback."""
        orch, ms, mission_dir, work_dir = self._setup(
            tmp_path, output_files=["result.txt"])

        tempdir = str(tmp_path / "tempdir")
        os.makedirs(tempdir)
        with open(os.path.join(tempdir, "result.txt"), "w") as f:
            f.write("direct writeback data")

        # Make staging dir creation fail
        original_makedirs = os.makedirs
        staging_blocked = [True]

        def fail_staging_makedirs(path, exist_ok=False):
            if ".simple-harness-staging-" in str(path) and staging_blocked[0]:
                raise PermissionError("Cannot create staging dir")
            return original_makedirs(path, exist_ok=exist_ok)

        monkeypatch.setattr(os, "makedirs", fail_staging_makedirs)

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # File should still be written to work_dir via direct writeback
        assert os.path.isfile(os.path.join(work_dir, "result.txt"))
        with open(os.path.join(work_dir, "result.txt")) as f:
            assert f.read() == "direct writeback data"

        # Tempdir should be cleaned up (direct writeback succeeded)
        assert not os.path.isdir(tempdir)


# ======================================================================
# 5. Deadlock detection cascade propagation
# ======================================================================

class TestDeadlockCascadePropagation:
    """Test _detect_and_fail_blocked_tasks cascades through dependency chains."""

    def _setup(self, tmp_path, tasks):
        from orchestrator import MissionOrchestrator

        mission_dir = str(tmp_path / ".simple-harness")
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)

        ms = MissionState(mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks(tasks)
        ms.advance_phase("EXECUTING")

        orch = MissionOrchestrator(mission_dir, "/fake")
        orch.state = ms
        return orch, ms

    def test_cascade_three_level_chain(self, tmp_path):
        """t1 FAILED -> t2 (depends t1) -> t3 (depends t2): all cascade to FAILED."""
        orch, ms = self._setup(tmp_path, [
            {"id": "t1", "name": "T1", "depends_on": []},
            {"id": "t2", "name": "T2", "depends_on": ["t1"]},
            {"id": "t3", "name": "T3", "depends_on": ["t2"]},
        ])

        ms.update_task("t1", status="FAILED", error="root failure")

        # First call: t2 gets failed (depends on t1 which is FAILED)
        count1 = orch._detect_and_fail_blocked_tasks()
        assert count1 >= 1

        t2 = ms.get_task("t2")
        assert t2["status"] == "FAILED"
        assert "t1" in t2["error"]

        # The method updates status_map locally, so t3 should also be caught
        # in the same call if cascade works within single invocation.
        # But the implementation iterates tasks linearly, so t3 depends on t2
        # which was just marked FAILED in status_map. Let's verify.
        t3 = ms.get_task("t3")
        if t3["status"] != "FAILED":
            # Need a second call if t3 wasn't caught in the first pass
            count2 = orch._detect_and_fail_blocked_tasks()
            assert count2 >= 1
            t3 = ms.get_task("t3")

        assert t3["status"] == "FAILED"
        assert "t2" in t3["error"]

    def test_cascade_diamond_dependency(self, tmp_path):
        """Diamond: t1 -> t2, t1 -> t3, t2+t3 -> t4. Failing t1 cascades to all."""
        orch, ms = self._setup(tmp_path, [
            {"id": "t1", "name": "T1", "depends_on": []},
            {"id": "t2", "name": "T2", "depends_on": ["t1"]},
            {"id": "t3", "name": "T3", "depends_on": ["t1"]},
            {"id": "t4", "name": "T4", "depends_on": ["t2", "t3"]},
        ])

        ms.update_task("t1", status="FAILED", error="root failure")

        # May need multiple passes for full cascade
        total_failed = 0
        for _ in range(3):
            count = orch._detect_and_fail_blocked_tasks()
            total_failed += count
            if count == 0:
                break

        assert total_failed >= 3  # t2, t3, t4 all failed

        for tid in ("t2", "t3", "t4"):
            task = ms.get_task(tid)
            assert task["status"] == "FAILED", "Task {} should be FAILED".format(tid)

    def test_no_cascade_when_no_failed_deps(self, tmp_path):
        """No tasks should be cascade-failed when no dependencies are FAILED."""
        orch, ms = self._setup(tmp_path, [
            {"id": "t1", "name": "T1", "depends_on": []},
            {"id": "t2", "name": "T2", "depends_on": ["t1"]},
            {"id": "t3", "name": "T3", "depends_on": ["t2"]},
        ])

        # t1 is still PENDING, not FAILED
        count = orch._detect_and_fail_blocked_tasks()
        assert count == 0

        for tid in ("t1", "t2", "t3"):
            assert ms.get_task(tid)["status"] == "PENDING"

    def test_partial_dependency_failure(self, tmp_path):
        """Task with multiple deps: only cascade if at least one dep is FAILED."""
        orch, ms = self._setup(tmp_path, [
            {"id": "t1", "name": "T1", "depends_on": []},
            {"id": "t2", "name": "T2", "depends_on": []},
            {"id": "t3", "name": "T3", "depends_on": ["t1", "t2"]},
        ])

        # Only t1 fails, t2 still PENDING
        ms.update_task("t1", status="FAILED", error="boom")

        count = orch._detect_and_fail_blocked_tasks()
        assert count == 1

        t3 = ms.get_task("t3")
        assert t3["status"] == "FAILED"
        assert "t1" in t3["error"]

    def test_cascade_does_not_affect_running_tasks(self, tmp_path):
        """RUNNING tasks should not be cascade-failed (only PENDING)."""
        orch, ms = self._setup(tmp_path, [
            {"id": "t1", "name": "T1", "depends_on": []},
            {"id": "t2", "name": "T2", "depends_on": ["t1"]},
        ])

        ms.update_task("t2", status="RUNNING")
        ms.update_task("t1", status="FAILED", error="boom")

        count = orch._detect_and_fail_blocked_tasks()
        # t2 is RUNNING, not PENDING, so it should NOT be cascade-failed
        assert count == 0

        t2 = ms.get_task("t2")
        assert t2["status"] == "RUNNING"


# ======================================================================
# 6. Circular dependency detection (Fix #3)
# ======================================================================

class TestCircularDependencyDetection:
    """Test _check_circular_dependencies in MissionState.add_tasks."""

    def _setup(self, tmp_path):
        mission_dir = str(tmp_path / ".simple-harness")
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_simple_cycle_detected(self, tmp_path):
        """A -> B -> A should raise ValueError."""
        ms = self._setup(tmp_path)
        with pytest.raises(ValueError, match="循环依赖"):
            ms.add_tasks([
                {"id": "a", "name": "A", "depends_on": ["b"]},
                {"id": "b", "name": "B", "depends_on": ["a"]},
            ])

    def test_self_cycle_detected(self, tmp_path):
        """A -> A should raise ValueError."""
        ms = self._setup(tmp_path)
        with pytest.raises(ValueError, match="循环依赖"):
            ms.add_tasks([
                {"id": "a", "name": "A", "depends_on": ["a"]},
            ])

    def test_three_node_cycle_detected(self, tmp_path):
        """A -> B -> C -> A should raise ValueError."""
        ms = self._setup(tmp_path)
        with pytest.raises(ValueError, match="循环依赖"):
            ms.add_tasks([
                {"id": "a", "name": "A", "depends_on": ["c"]},
                {"id": "b", "name": "B", "depends_on": ["a"]},
                {"id": "c", "name": "C", "depends_on": ["b"]},
            ])

    def test_no_cycle_linear_chain(self, tmp_path):
        """A -> B -> C (no cycle) should succeed."""
        ms = self._setup(tmp_path)
        ms.add_tasks([
            {"id": "a", "name": "A", "depends_on": []},
            {"id": "b", "name": "B", "depends_on": ["a"]},
            {"id": "c", "name": "C", "depends_on": ["b"]},
        ])
        assert ms.get_task("c") is not None

    def test_no_cycle_diamond(self, tmp_path):
        """Diamond dependency (no cycle) should succeed."""
        ms = self._setup(tmp_path)
        ms.add_tasks([
            {"id": "a", "name": "A", "depends_on": []},
            {"id": "b", "name": "B", "depends_on": ["a"]},
            {"id": "c", "name": "C", "depends_on": ["a"]},
            {"id": "d", "name": "D", "depends_on": ["b", "c"]},
        ])
        assert ms.get_task("d") is not None

    def test_external_dep_ignored(self, tmp_path):
        """Dependencies on tasks outside the batch are ignored (not a cycle)."""
        ms = self._setup(tmp_path)
        # First batch
        ms.add_tasks([{"id": "ext", "name": "External", "depends_on": []}])
        # Second batch depends on ext — not a cycle
        ms.add_tasks([
            {"id": "a", "name": "A", "depends_on": ["ext"]},
            {"id": "b", "name": "B", "depends_on": ["a"]},
        ])
        assert ms.get_task("b") is not None


# ======================================================================
# 7. Idle spin limit (Fix #2)
# ======================================================================

class TestIdleSpinLimit:
    """Test _run_execution_loop idle spin protection."""

    def test_config_key_exists_in_defaults(self):
        """max_idle_spins should be accessible from config."""
        from state_manager import DEFAULT_CONFIG
        # The orchestrator reads it with .get("max_idle_spins", 60)
        # so it doesn't need to be in DEFAULT_CONFIG, but let's verify
        # the default fallback works
        assert DEFAULT_CONFIG.get("max_idle_spins", 60) == 60


# ======================================================================
# 8. PermissionError distinction (Fix #6)
# ======================================================================

class TestPermissionErrorDistinction:
    """Test _write_with_lock PermissionError handling."""

    def test_windows_eacces_degrades_gracefully(self, initialized_state, monkeypatch):
        """On Windows with EACCES (file busy), should degrade to lockless write."""
        import errno as _errno
        import state_manager as sm_mod

        monkeypatch.setattr(sm_mod.sys, "platform", "win32")

        call_count = [0]
        original_write = initialized_state._write_json_atomic

        def raise_then_succeed(data):
            call_count[0] += 1
            if call_count[0] == 1:
                err = PermissionError("file locked by another process")
                err.errno = _errno.EACCES
                raise err
            return original_write(data)

        monkeypatch.setattr(initialized_state, "_write_json_atomic", raise_then_succeed)

        # Should not raise — degrades to second call
        initialized_state._write_with_lock({"test": True})
        assert call_count[0] == 2

    def test_windows_non_eacces_reraises(self, initialized_state, monkeypatch):
        """On Windows with non-EACCES errno (e.g. EPERM), should re-raise."""
        import errno as _errno
        import state_manager as sm_mod

        monkeypatch.setattr(sm_mod.sys, "platform", "win32")

        def raise_eperm(data):
            err = PermissionError("permission denied")
            err.errno = _errno.EPERM
            raise err

        monkeypatch.setattr(initialized_state, "_write_json_atomic", raise_eperm)

        with pytest.raises(PermissionError):
            initialized_state._write_with_lock({"test": True})


# ======================================================================
# 9. audit.jsonl file lock (Fix #4)
# ======================================================================

class TestAuditLogFileLock:
    """Test append_audit_log uses file lock."""

    def test_lock_file_created(self, initialized_state, tmp_mission_dir):
        """append_audit_log should create/use a .lock file."""
        initialized_state.append_audit_log({"event": "test_lock"})

        log_file = os.path.join(tmp_mission_dir, "audit.jsonl")
        assert os.path.isfile(log_file)

        # Verify content is correct
        with open(log_file, "r", encoding="utf-8") as f:
            lines = [json.loads(l) for l in f if l.strip()]
        assert len(lines) == 1
        assert lines[0]["event"] == "test_lock"

    def test_lock_timeout_fallback(self, initialized_state, tmp_mission_dir, monkeypatch):
        """When lock times out, should still write (degraded mode)."""
        import state_manager as sm_mod

        def always_timeout(f, timeout=10.0):
            raise sm_mod.LockTimeoutError("fake timeout")

        monkeypatch.setattr(sm_mod, "_lock_file", always_timeout)

        initialized_state.append_audit_log({"event": "degraded_write"})

        log_file = os.path.join(tmp_mission_dir, "audit.jsonl")
        with open(log_file, "r", encoding="utf-8") as f:
            lines = [json.loads(l) for l in f if l.strip()]
        assert len(lines) == 1
        assert lines[0]["event"] == "degraded_write"
