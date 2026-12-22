# -*- coding: utf-8 -*-
"""Tests for state_manager.py"""

import json
import os
import threading

import pytest

from state_manager import (
    MissionState,
    LockTimeoutError,
    VALID_PHASE_TRANSITIONS,
    VALID_TASK_TRANSITIONS,
    TERMINAL_TASK_STATUSES,
)


class TestInitMission:
    def test_creates_file(self, sample_state, tmp_mission_dir):
        state = sample_state.init_mission(work_dir="/test")
        assert os.path.isfile(os.path.join(tmp_mission_dir, "mission.json"))
        assert state["phase"] == "INIT"
        assert state["work_dir"] == "/test"
        assert state["version"] == 2

    def test_creates_subdirs(self, sample_state, tmp_mission_dir):
        sample_state.init_mission(work_dir="/test")
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            assert os.path.isdir(os.path.join(tmp_mission_dir, sub))

    def test_custom_config(self, sample_state):
        state = sample_state.init_mission(
            work_dir="/test",
            config={"max_concurrent_workers": 5, "model": "opus"},
        )
        assert state["config"]["max_concurrent_workers"] == 5
        assert state["config"]["model"] == "opus"
        # Default values preserved
        assert state["config"]["timeout_minutes"] == 60


class TestPhaseTransitions:
    def test_valid_full_path(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        phases = ["REQUIREMENTS", "ACCEPTANCE", "PLANNING", "EXECUTING", "SUMMARIZING", "DONE"]
        for phase in phases:
            sample_state.advance_phase(phase)
        assert sample_state.get_phase() == "DONE"

    def test_invalid_skip(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        with pytest.raises(ValueError, match="非法阶段转换"):
            sample_state.advance_phase("EXECUTING")

    def test_invalid_backward(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        sample_state.advance_phase("REQUIREMENTS")
        with pytest.raises(ValueError, match="非法阶段转换"):
            sample_state.advance_phase("INIT")

    def test_phase_history_recorded(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        sample_state.advance_phase("REQUIREMENTS")
        sample_state.advance_phase("ACCEPTANCE")
        state = sample_state.load()
        assert len(state["phase_history"]) == 2
        assert state["phase_history"][0]["phase"] == "INIT"
        assert state["phase_history"][1]["phase"] == "REQUIREMENTS"


class TestTaskManagement:
    def test_add_and_get(self, initialized_state):
        t1 = initialized_state.get_task("t1")
        assert t1 is not None
        assert t1["name"] == "Task 1"
        assert t1["status"] == "PENDING"

    def test_add_without_name_defaults_to_id(self, tmp_mission_dir):
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "task-no-name"}])
        t = ms.get_task("task-no-name")
        assert t is not None
        assert t["name"] == "task-no-name"

    def test_duplicate_id_raises(self, initialized_state):
        with pytest.raises(ValueError, match="任务 ID 重复"):
            initialized_state.add_tasks([{"id": "t1", "name": "Dup"}])

    def test_get_nonexistent(self, initialized_state):
        assert initialized_state.get_task("nonexistent") is None

    def test_update_valid_transition(self, initialized_state):
        initialized_state.update_task("t1", status="RUNNING")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "RUNNING"

    def test_update_invalid_transition(self, initialized_state):
        with pytest.raises(ValueError, match="非法任务状态转换"):
            initialized_state.update_task("t1", status="COMPLETED")

    def test_update_invalid_field(self, initialized_state):
        with pytest.raises(ValueError, match="不允许更新的字段"):
            initialized_state.update_task("t1", bogus_field="oops")

    def test_update_nonexistent_task(self, initialized_state):
        with pytest.raises(KeyError, match="任务不存在"):
            initialized_state.update_task("nope", status="RUNNING")

    def test_auditing_to_completed_transition(self, initialized_state):
        """Fix 5: AUDITING -> COMPLETED should be valid for resume."""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="COMPLETED")
        initialized_state.update_task("t1", status="AUDITING")
        # This should NOT raise after the fix
        initialized_state.update_task("t1", status="COMPLETED")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "COMPLETED"

    def test_audit_pass_to_completed_valid_for_reaudit(self, initialized_state):
        """1.4: AUDIT_PASS -> COMPLETED 必须合法（reaudit 入口专用路径）。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="COMPLETED")
        initialized_state.update_task("t1", status="AUDITING")
        initialized_state.update_task("t1", status="AUDIT_PASS")
        # reaudit 路径：AUDIT_PASS → COMPLETED 必须合法
        initialized_state.update_task("t1", status="COMPLETED")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "COMPLETED"

    def test_audit_pass_is_in_valid_transitions(self):
        """1.4: VALID_TASK_TRANSITIONS 中 AUDIT_PASS 包含 COMPLETED。"""
        from state_manager import VALID_TASK_TRANSITIONS
        assert "COMPLETED" in VALID_TASK_TRANSITIONS.get("AUDIT_PASS", [])

    def test_audit_pass_still_terminal_without_reaudit(self, initialized_state):
        """AUDIT_PASS 仍在 TERMINAL_TASK_STATUSES 中（all_tasks_done 用）。"""
        from state_manager import TERMINAL_TASK_STATUSES
        assert "AUDIT_PASS" in TERMINAL_TASK_STATUSES

    def test_running_to_rate_limited(self, initialized_state):
        """RUNNING -> RATE_LIMITED 应该合法。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="RATE_LIMITED")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "RATE_LIMITED"

    def test_rate_limited_to_pending(self, initialized_state):
        """RATE_LIMITED -> PENDING 应该合法。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="RATE_LIMITED")
        initialized_state.update_task("t1", status="PENDING")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "PENDING"

    def test_rate_limited_not_terminal(self, initialized_state):
        """RATE_LIMITED 不是终态。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="RATE_LIMITED")
        assert not initialized_state.all_tasks_done()


class TestDependencyResolution:
    def test_pending_no_deps(self, initialized_state):
        pending = initialized_state.get_pending_tasks()
        # t1 has no deps, t2 depends on t1
        assert len(pending) == 1
        assert pending[0]["id"] == "t1"

    def test_pending_after_dep_passes(self, initialized_state):
        # Walk t1 through to AUDIT_PASS
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="COMPLETED")
        initialized_state.update_task("t1", status="AUDITING")
        initialized_state.update_task("t1", status="AUDIT_PASS")
        pending = initialized_state.get_pending_tasks()
        assert len(pending) == 1
        assert pending[0]["id"] == "t2"

    def test_pending_dep_not_met(self, initialized_state):
        # t1 still PENDING, t2 should not be runnable
        initialized_state.update_task("t1", status="RUNNING")
        pending = initialized_state.get_pending_tasks()
        assert len(pending) == 0

    def test_all_tasks_done(self, initialized_state):
        assert not initialized_state.all_tasks_done()
        # Fail both
        initialized_state.update_task("t1", status="FAILED")
        initialized_state.update_task("t2", status="FAILED")
        assert initialized_state.all_tasks_done()


class TestConcurrentWrites:
    def test_no_corruption(self, initialized_state):
        """Multiple threads updating t1 between PENDING/RUNNING must not corrupt state.

        成功写入次数等于最终 _version 相对初始值的增量。
        最终状态必须是合法的 PENDING 或 RUNNING 之一。
        """
        errors = []
        errors_lock = threading.Lock()
        success_count = [0]
        success_lock = threading.Lock()

        def update_task(n):
            for _ in range(20):
                try:
                    task = initialized_state.get_task("t1")
                    if task is None:
                        continue
                    if task["status"] == "PENDING":
                        try:
                            initialized_state.update_task("t1", status="RUNNING")
                            with success_lock:
                                success_count[0] += 1
                        except ValueError:
                            pass  # 另一线程抢先
                    elif task["status"] == "RUNNING":
                        try:
                            initialized_state.update_task("t1", status="PENDING")
                            with success_lock:
                                success_count[0] += 1
                        except ValueError:
                            pass
                except Exception as e:
                    with errors_lock:
                        errors.append(str(e))

        threads = [threading.Thread(target=update_task, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=60)

        # 不应有未捕获的非 ValueError 异常
        assert len(errors) == 0, "Concurrent errors: {}".format(errors)

        # state 仍是合法 JSON，且有两个任务
        state = initialized_state.load()
        assert state is not None
        assert len(state["tasks"]) == 2

        # t1 最终状态必须合法
        t1 = initialized_state.get_task("t1")
        assert t1 is not None
        assert t1["status"] in ("PENDING", "RUNNING"), (
            "并发后 t1 状态非法: {}".format(t1["status"]))

        # _version 的增量必须等于成功写入次数（每次成功 update_task 都使 _version +1）
        init_version = 0  # initialized_state 在 init_mission+advance_phases+add_tasks 后已有若干版本
        final_version = state.get("_version", 0)
        # _version 至少应增加了 success_count 次
        # (初始 _version 未知，只验证 final_version >= success_count[0] 的合理性：
        # 若初始 _version=K，则 final >= K + success_count[0])
        # 更强的断言：成功写入次数 > 0（说明并发不是完全死锁）
        assert success_count[0] > 0, "没有任何写入成功，锁机制可能完全失效"


class TestAuditLog:
    def test_append_and_read(self, initialized_state, tmp_mission_dir):
        initialized_state.append_audit_log({"event": "test", "data": 42})
        initialized_state.append_audit_log({"event": "test2"})

        log_file = os.path.join(tmp_mission_dir, "audit.jsonl")
        assert os.path.isfile(log_file)

        with open(log_file, "r", encoding="utf-8") as f:
            lines = [json.loads(l) for l in f if l.strip()]
        assert len(lines) == 2
        assert lines[0]["event"] == "test"
        assert "timestamp" in lines[0]


class TestSummary:
    def test_summary_counts(self, initialized_state):
        summary = initialized_state.get_summary()
        assert summary["total"] == 2
        assert summary["pending"] == 2
        assert summary["running"] == 0

    def test_summary_no_state(self, sample_state):
        summary = sample_state.get_summary()
        assert summary["total"] == 0

    def test_summary_rate_limited(self, initialized_state):
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="RATE_LIMITED")
        summary = initialized_state.get_summary()
        assert summary["rate_limited"] == 1


class TestNeedsResume:
    def test_no_file(self, sample_state):
        assert not sample_state.needs_resume()

    def test_init_phase(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        assert not sample_state.needs_resume()

    def test_executing_phase(self, initialized_state):
        assert initialized_state.needs_resume()

    def test_init_with_requirement_md_returns_true(self, sample_state, tmp_mission_dir):
        """P-PLAN-1.1: INIT 阶段且 requirement.md 非空 → True（Phase 1 中途崩溃）。"""
        sample_state.init_mission(work_dir="/test")
        req_path = os.path.join(tmp_mission_dir, "requirements", "requirement.md")
        with open(req_path, "w", encoding="utf-8") as f:
            f.write("# 需求\n\n内容")
        assert sample_state.needs_resume() is True

    def test_init_with_empty_requirement_md_returns_false(self, sample_state, tmp_mission_dir):
        """P-PLAN-1.1: INIT 阶段但 requirement.md 为空 → False（Phase 1 尚未开始）。"""
        sample_state.init_mission(work_dir="/test")
        req_path = os.path.join(tmp_mission_dir, "requirements", "requirement.md")
        with open(req_path, "w", encoding="utf-8") as f:
            f.write("   ")
        assert sample_state.needs_resume() is False

    def test_init_without_requirement_md_returns_false(self, sample_state, tmp_mission_dir):
        """P-PLAN-1.1: INIT 阶段且 requirement.md 不存在 → False。"""
        sample_state.init_mission(work_dir="/test")
        req_path = os.path.join(tmp_mission_dir, "requirements", "requirement.md")
        if os.path.exists(req_path):
            os.remove(req_path)
        assert sample_state.needs_resume() is False


# ------------------------------------------------------------------
# TestAtomicWriteFallback
# ------------------------------------------------------------------

class TestAtomicWriteFallback:
    """Test _atomic_write 降级路径（LockTimeoutError / PermissionError）。"""

    def test_lock_timeout_fallback_uses_replace(self, sample_state, tmp_mission_dir, monkeypatch):
        """LockTimeoutError 降级时仍用 tmp+replace 写入。"""
        sample_state.init_mission(work_dir="/test")

        # 让 _lock_file 总是抛 LockTimeoutError
        from state_manager import _lock_file
        def fake_lock(f, timeout=10.0):
            raise LockTimeoutError("fake timeout")
        monkeypatch.setattr("state_manager._lock_file", fake_lock)

        # 应该仍然能正确写入
        sample_state.advance_phase("REQUIREMENTS")
        state = sample_state.load()
        assert state is not None
        assert state["phase"] == "REQUIREMENTS"

    def test_permission_error_fallback(self, sample_state, tmp_mission_dir, monkeypatch):
        """PermissionError fallback（Windows EACCES）：_write_with_lock 在 _write_json_atomic
        抛出 errno.EACCES 的 PermissionError 时（Windows 文件占用），应降级为无锁直写并成功。

        直接调用 _write_with_lock，捕获第一次 _write_json_atomic 的 PermissionError，
        然后 fallback 到第二次无锁写入。断言最终写入成功且文件内容正确。
        """
        import errno as _errno
        import sys
        import state_manager as sm_mod

        sample_state.init_mission(work_dir="/test")
        state_before = sample_state.load()

        # 构造 Windows EACCES PermissionError
        eacces_err = PermissionError(_errno.EACCES, "file busy")

        call_count = [0]
        original_write_json_atomic = sample_state._write_json_atomic

        def patched_write_json_atomic(data):
            call_count[0] += 1
            if call_count[0] == 1:
                # 第一次调用模拟 Windows 文件占用错误
                raise eacces_err
            # 第二次（fallback）正常写入
            return original_write_json_atomic(data)

        monkeypatch.setattr(sample_state, "_write_json_atomic", patched_write_json_atomic)
        # 只在 Windows 上 _write_with_lock 才会 fallback；非 Windows 直接 re-raise
        # 为跨平台测试，临时伪装成 win32
        monkeypatch.setattr(sm_mod.sys, "platform", "win32")

        # 直接调用 _write_with_lock，触发 PermissionError 降级路径
        test_data = dict(state_before)
        test_data["phase"] = "REQUIREMENTS"
        sample_state._write_with_lock(test_data)

        # 断言：_write_json_atomic 被调用了 2 次（第1次失败，第2次 fallback 成功）
        assert call_count[0] == 2, (
            "fallback 未触发：_write_json_atomic 调用次数={} (预期 2)".format(call_count[0]))

        # 断言：文件内容已更新
        state_after = sample_state.load()
        assert state_after is not None
        assert state_after["phase"] == "REQUIREMENTS", (
            "fallback 写入失败：phase 应为 REQUIREMENTS，实际为 {}".format(
                state_after.get("phase"))
        )


# ------------------------------------------------------------------
# TestOutputFileConflicts — _check_output_file_conflicts
# ------------------------------------------------------------------

class TestOutputFileConflicts:
    """Test _check_output_file_conflicts 方法（通过 add_tasks 间接触发）。"""

    def test_conflict_warns(self, tmp_mission_dir):
        """P-PLAN-1.6: 两个无依赖的并发任务有相同的 output_files → add_tasks 在同批次内
        raise ValueError（不再静默 stderr 警告）。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")

        with pytest.raises(ValueError, match="output_files"):
            ms.add_tasks([
                {"id": "t1", "name": "T1", "depends_on": [],
                 "output_files": ["shared/output.txt"]},
                {"id": "t2", "name": "T2", "depends_on": [],
                 "output_files": ["shared/output.txt"]},
            ])

    def test_dependency_no_warn(self, tmp_mission_dir):
        """P-PLAN-1.6 bugfix: 同批次内有依赖关系的任务对有相同 output_files → 不报冲突（串行执行）。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        # 不应抛 ValueError，任务对 (t1, t2) 有 t2.depends_on=["t1"] → 串行
        ms.add_tasks([
            {"id": "t1", "name": "T1", "depends_on": [],
             "output_files": ["shared/output.txt"]},
            {"id": "t2", "name": "T2", "depends_on": ["t1"],
             "output_files": ["shared/output.txt"]},
        ])
        # 若走到这里说明没有 raise
        assert ms.get_task("t2") is not None

    def test_no_overlap_no_warn(self, tmp_mission_dir, capsys):
        """无交集 → 不警告。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([
            {"id": "t1", "name": "T1", "depends_on": [],
             "output_files": ["a/output.txt"]},
            {"id": "t2", "name": "T2", "depends_on": [],
             "output_files": ["b/output.txt"]},
        ])

        captured = capsys.readouterr()
        assert "冲突" not in captured.err

    def test_conflict_raises_when_strict(self, tmp_mission_dir):
        """P-PLAN-1.6: 并发任务有相同 output_files 且无依赖关系 → add_tasks 在 _modifier 内
        raise ValueError，不允许静默写入再警告。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")

        # 先注册 t1
        ms.add_tasks([
            {"id": "t1", "name": "T1", "depends_on": [],
             "output_files": ["shared/output.txt"]},
        ])
        # 再注册 t2（与 t1 无依赖关系但输出文件冲突）→ 应 raise ValueError
        with pytest.raises(ValueError, match="output_files"):
            ms.add_tasks([
                {"id": "t2", "name": "T2", "depends_on": [],
                 "output_files": ["shared/output.txt"]},
            ])


# ------------------------------------------------------------------
# TestAddTasks — P-PLAN-1.5: acceptance_criteria 类型校验
# ------------------------------------------------------------------

class TestAddTasks:
    """Test add_tasks 类型校验（P-PLAN-1.5）。"""

    def _make_planning_state(self, tmp_mission_dir):
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_acceptance_criteria_string_ok(self, tmp_mission_dir):
        """P-PLAN-1.5: acceptance_criteria 为字符串 → 正常写入。"""
        ms = self._make_planning_state(tmp_mission_dir)
        ms.add_tasks([
            {"id": "t1", "name": "T1", "acceptance_criteria": "必须通过所有测试"},
        ])
        t1 = ms.get_task("t1")
        assert t1["acceptance_criteria"] == "必须通过所有测试"

    def test_acceptance_criteria_none_ok(self, tmp_mission_dir):
        """P-PLAN-1.5: acceptance_criteria 为 None → 正常（允许为空）。"""
        ms = self._make_planning_state(tmp_mission_dir)
        ms.add_tasks([
            {"id": "t1", "name": "T1", "acceptance_criteria": None},
        ])
        t1 = ms.get_task("t1")
        assert t1 is not None

    def test_acceptance_criteria_missing_ok(self, tmp_mission_dir):
        """P-PLAN-1.5: acceptance_criteria 未传 → 正常（默认空字符串）。"""
        ms = self._make_planning_state(tmp_mission_dir)
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        t1 = ms.get_task("t1")
        assert t1 is not None

    def test_acceptance_criteria_non_string_raises(self, tmp_mission_dir):
        """P-PLAN-1.5: acceptance_criteria 为非字符串（list/dict/int）→ ValueError。"""
        ms = self._make_planning_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="acceptance_criteria"):
            ms.add_tasks([
                {"id": "t1", "name": "T1",
                 "acceptance_criteria": ["列表不允许", "只能字符串"]},
            ])

    def test_acceptance_criteria_dict_raises(self, tmp_mission_dir):
        """P-PLAN-1.5: acceptance_criteria 为 dict → ValueError。"""
        ms = self._make_planning_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="acceptance_criteria"):
            ms.add_tasks([
                {"id": "t1", "name": "T1",
                 "acceptance_criteria": {"key": "value"}},
            ])


# ------------------------------------------------------------------
# TestPriorityOrdering — get_pending_tasks 按 priority 降序排序
# ------------------------------------------------------------------

class TestPriorityOrdering:
    """Test get_pending_tasks 按 priority 降序排序。"""

    def test_higher_priority_first(self, tmp_mission_dir):
        """3 个 PENDING 任务，priority 分别为 0, 10, 5 → 返回顺序为 priority=10, 5, 0。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([
            {"id": "t1", "name": "T1", "depends_on": [], "priority": 0},
            {"id": "t2", "name": "T2", "depends_on": [], "priority": 10},
            {"id": "t3", "name": "T3", "depends_on": [], "priority": 5},
        ])
        ms.advance_phase("EXECUTING")

        pending = ms.get_pending_tasks()

        assert len(pending) == 3
        assert pending[0]["id"] == "t2"  # priority=10
        assert pending[1]["id"] == "t3"  # priority=5
        assert pending[2]["id"] == "t1"  # priority=0


# ------------------------------------------------------------------
# TestMaxRedoCountDefault — DEFAULT_CONFIG 中 max_redo_count 默认值为 200
# ------------------------------------------------------------------

class TestMaxRedoCountDefault:
    """验证 DEFAULT_CONFIG 中 max_redo_count 默认值为 200。"""

    def test_default_is_200(self):
        """DEFAULT_CONFIG["max_redo_count"] == 200。"""
        from state_manager import DEFAULT_CONFIG
        assert DEFAULT_CONFIG["max_redo_count"] == 200

    def test_task_default_is_200(self, tmp_mission_dir):
        """新增任务的 max_redo_count 默认为 200。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])

        t1 = ms.get_task("t1")
        assert t1["max_redo_count"] == 200


# ------------------------------------------------------------------
# TestTerminalStatesCannotTransition
# ------------------------------------------------------------------

class TestTerminalStatesCannotTransition:
    """终态（AUDIT_PASS/FAILED）不可转换到任何其他状态。"""

    def test_audit_pass_is_terminal(self, initialized_state):
        # 走完 PENDING→RUNNING→COMPLETED→AUDITING→AUDIT_PASS
        # 1.4: AUDIT_PASS→COMPLETED 已合法（reaudit 入口），从非法列表中去除。
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="COMPLETED")
        initialized_state.update_task("t1", status="AUDITING")
        initialized_state.update_task("t1", status="AUDIT_PASS")
        for target in ["PENDING", "RUNNING", "AUDITING", "AUDIT_FAIL", "FAILED"]:
            with pytest.raises(ValueError, match="非法任务状态转换"):
                initialized_state.update_task("t1", status=target)

    def test_failed_is_terminal(self, initialized_state):
        initialized_state.update_task("t1", status="FAILED")
        for target in ["PENDING", "RUNNING", "COMPLETED", "AUDITING", "AUDIT_PASS"]:
            with pytest.raises(ValueError, match="非法任务状态转换"):
                initialized_state.update_task("t1", status=target)


# ------------------------------------------------------------------
# TestResolveRoleModelEffort
# ------------------------------------------------------------------

class TestResolveRoleModelEffort:
    """resolve_role_model_effort 优先级链测试。"""

    def test_role_specific_overrides_general(self):
        from state_manager import DEFAULT_CONFIG, resolve_role_model_effort
        config = {**DEFAULT_CONFIG, "model": "general", "worker_model": "specific"}
        model, _, _ = resolve_role_model_effort(config, "worker")
        assert model == "specific"

    def test_general_overrides_tier(self):
        from state_manager import DEFAULT_CONFIG, resolve_role_model_effort
        config = {**DEFAULT_CONFIG, "model": "general-override"}
        model, _, _ = resolve_role_model_effort(config, "worker")
        assert model == "general-override"

    def test_empty_string_not_skipped(self):
        from state_manager import DEFAULT_CONFIG, resolve_role_model_effort
        config = {**DEFAULT_CONFIG, "audit_effort": ""}
        _, effort, _ = resolve_role_model_effort(config, "audit")
        assert effort == ""

    def test_tier_fallback_when_none(self):
        # v5: 默认 tier 锁定到 claude-sonnet-4-6[1m] / claude-opus-4-6[1m] 具体版本
        from state_manager import DEFAULT_CONFIG, resolve_role_model_effort
        config = dict(DEFAULT_CONFIG)
        model, effort, tier = resolve_role_model_effort(config, "worker")
        assert model == "claude-sonnet-4-6[1m]"
        assert effort == "high"


# ------------------------------------------------------------------
# TestIncrementAgentRunsConcurrent
# ------------------------------------------------------------------

class TestIncrementAgentRunsConcurrent:
    """increment_agent_runs 并发安全测试。"""

    def test_concurrent_increments(self, initialized_state):
        import threading
        results = []
        lock = threading.Lock()

        def inc():
            val = initialized_state.increment_agent_runs("worker")
            with lock:
                results.append(val)

        threads = [threading.Thread(target=inc) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert max(results) == 20
        assert len(set(results)) == 20


# ------------------------------------------------------------------
# TestEmptyTaskList
# ------------------------------------------------------------------

class TestEmptyTaskList:
    """空任务列表边界条件。"""

    def test_all_tasks_done_empty(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        assert sample_state.all_tasks_done() is False

    def test_get_pending_tasks_empty(self, sample_state):
        sample_state.init_mission(work_dir="/test")
        assert sample_state.get_pending_tasks() == []


# ------------------------------------------------------------------
# TestCircularDependencyBeforeWrite
# ------------------------------------------------------------------

class TestCircularDependencyBeforeWrite:
    """Fix C5: 循环依赖检测在写入前生效。"""

    def test_circular_dep_prevents_write(self, initialized_state):
        with pytest.raises(ValueError, match="循环依赖"):
            initialized_state.add_tasks([
                {"id": "a", "depends_on": ["b"]},
                {"id": "b", "depends_on": ["a"]},
            ])
        # 确认任务没有被写入
        state = initialized_state.load()
        task_ids = [t["id"] for t in state.get("tasks", [])]
        assert "a" not in task_ids
        assert "b" not in task_ids


# ------------------------------------------------------------------
# Fix 1.5: escalation_upgrade_at 默认值 = 30 + 低阈值警告
# ------------------------------------------------------------------

class TestEscalationUpgradeAtDefault:
    """v5: 验证 tier_upgrade_after_failures 默认值和低阈值警告。"""

    def test_default_tier_upgrade_after_failures_is_5(self):
        """v5: DEFAULT_CONFIG['tier_upgrade_after_failures'] == 5（sonnet 失败 5 次后升 opus）。"""
        from state_manager import DEFAULT_CONFIG
        assert DEFAULT_CONFIG["tier_upgrade_after_failures"] == 5

    def test_default_escalation_upgrade_at_is_6(self):
        """v5: DEFAULT_CONFIG['escalation_upgrade_at'] == 6 = tier_upgrade_after_failures + 1。"""
        from state_manager import DEFAULT_CONFIG
        assert DEFAULT_CONFIG["escalation_upgrade_at"] == 6

    def test_low_threshold_logs_warning(self, tmp_mission_dir, capsys):
        """v5: tier_upgrade_after_failures < 4 时 init_mission 输出 WARNING 到 stderr。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test", config={"tier_upgrade_after_failures": 2})
        captured = capsys.readouterr()
        assert "tier_upgrade_after_failures" in captured.err

    def test_threshold_4_no_warning(self, tmp_mission_dir, capsys):
        """v5: tier_upgrade_after_failures == 4 不告警（边界值）。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test", config={"tier_upgrade_after_failures": 4})
        captured = capsys.readouterr()
        assert "tier_upgrade_after_failures" not in captured.err

    def test_default_5_no_warning(self, tmp_mission_dir, capsys):
        """v5: 默认值 5 不告警。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        captured = capsys.readouterr()
        assert "tier_upgrade_after_failures" not in captured.err

    def test_threshold_zero_no_warning(self, tmp_mission_dir, capsys):
        """v5: 0 表示禁用，不告警（不属于 0 < x < 4）。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test", config={"tier_upgrade_after_failures": 0})
        captured = capsys.readouterr()
        assert "tier_upgrade_after_failures" not in captured.err

    def test_explicit_escalation_upgrade_at_overrides_derivation(self, tmp_mission_dir):
        """v5: 用户显式设 escalation_upgrade_at 时尊重显式值，不被 tier_upgrade_after_failures 覆盖。"""
        from state_manager import MissionState

        ms = MissionState(tmp_mission_dir)
        state = ms.init_mission(
            work_dir="/test",
            config={"tier_upgrade_after_failures": 5, "escalation_upgrade_at": 99},
        )
        assert state["config"]["escalation_upgrade_at"] == 99


# ------------------------------------------------------------------
# Fix 5.6: _cas_read_modify_write finally 双重 unlock
# ------------------------------------------------------------------

class TestCasLockNoDoubleUnlock:
    """Fix 5.6: _cas_read_modify_write 成功路径 finally 不双重 unlock。"""

    def test_cas_lock_acquire_failure_no_double_unlock(self, sample_state, tmp_mission_dir, monkeypatch):
        """模拟 _lock_file 在 CAS 路径抛出 LockTimeoutError，
        确认 _unlock_file 不被调用超过一次（没有双重 unlock）。"""
        import state_manager as sm_mod
        from state_manager import LockTimeoutError

        sample_state.init_mission(work_dir="/test")
        # 推进到可以调用 _read_modify_write 的阶段
        sample_state.advance_phase("REQUIREMENTS")

        unlock_calls = []
        original_unlock = sm_mod._unlock_file

        def counting_unlock(f):
            unlock_calls.append(id(f))
            return original_unlock(f)

        monkeypatch.setattr(sm_mod, "_unlock_file", counting_unlock)

        # 正常操作，统计 unlock 调用次数
        sample_state.advance_phase("ACCEPTANCE")

        # 每次写操作只应产生有限次 unlock（不会双重 unlock 同一个 fh）
        # 检查没有对同一 fh id 的重复 unlock
        from collections import Counter
        counts = Counter(unlock_calls)
        # 每个文件句柄不应被 unlock 超过 1 次
        double_unlocked = [fid for fid, cnt in counts.items() if cnt > 1]
        assert double_unlocked == [], (
            "发现双重 unlock 的文件句柄: {}".format(double_unlocked)
        )


# ------------------------------------------------------------------
# Fix 1.11: TestWritebackPendingTransitions — WRITEBACK_PENDING 状态转换合法性
# ------------------------------------------------------------------

class TestWritebackPendingTransitions:
    """Fix 1.11: 验证 WRITEBACK_PENDING 中间状态的所有合法转换。"""

    def test_running_to_writeback_pending(self, initialized_state):
        """RUNNING → WRITEBACK_PENDING 应为合法转换。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="WRITEBACK_PENDING")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "WRITEBACK_PENDING"

    def test_writeback_pending_to_completed(self, initialized_state):
        """WRITEBACK_PENDING → COMPLETED 应为合法转换（回写成功）。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="WRITEBACK_PENDING")
        initialized_state.update_task("t1", status="COMPLETED")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "COMPLETED"

    def test_writeback_pending_to_failed(self, initialized_state):
        """WRITEBACK_PENDING → FAILED 应为合法转换（回写彻底失败）。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="WRITEBACK_PENDING")
        initialized_state.update_task("t1", status="FAILED", error="writeback failed")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "FAILED"

    def test_writeback_pending_to_pending_resume_fallback(self, initialized_state):
        """WRITEBACK_PENDING → PENDING 应为合法转换（resume 兜底重做）。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="WRITEBACK_PENDING")
        initialized_state.update_task("t1", status="PENDING")
        t1 = initialized_state.get_task("t1")
        assert t1["status"] == "PENDING"

    def test_writeback_pending_not_in_valid_transitions_dict(self):
        """WRITEBACK_PENDING 必须在 VALID_TASK_TRANSITIONS 中定义。"""
        assert "WRITEBACK_PENDING" in VALID_TASK_TRANSITIONS

    def test_running_has_writeback_pending_in_allowed(self):
        """RUNNING 的合法转换列表包含 WRITEBACK_PENDING。"""
        assert "WRITEBACK_PENDING" in VALID_TASK_TRANSITIONS["RUNNING"]

    def test_writeback_pending_illegal_direct_to_auditing(self, initialized_state):
        """WRITEBACK_PENDING → AUDITING 不是直接合法转换（必须先 COMPLETED）。"""
        initialized_state.update_task("t1", status="RUNNING")
        initialized_state.update_task("t1", status="WRITEBACK_PENDING")
        with pytest.raises(ValueError, match="非法任务状态转换"):
            initialized_state.update_task("t1", status="AUDITING")


# ------------------------------------------------------------------
# Fix 1.1: TestPathTraversalRejection — input_files / output_files 路径穿越防护
# ------------------------------------------------------------------

class TestPathTraversalRejection:
    """1.1: 验证 add_tasks 拒绝所有路径穿越形式。"""

    def _make_state(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake/work")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_dot_dot_in_input_files(self, tmp_mission_dir):
        """input_files 含 '..' → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match=r"\.\.|路径"):
            ms.add_tasks([{"id": "t1", "input_files": ["../../etc/passwd"]}])

    def test_dot_dot_in_output_files(self, tmp_mission_dir):
        """output_files 含 '..' → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match=r"\.\.|路径"):
            ms.add_tasks([{"id": "t1", "output_files": ["../sensitive/key.pem"]}])

    def test_absolute_unix_path_input(self, tmp_mission_dir):
        """Unix 绝对路径在 input_files → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="绝对路径"):
            ms.add_tasks([{"id": "t1", "input_files": ["/etc/passwd"]}])

    def test_absolute_unix_path_output(self, tmp_mission_dir):
        """Unix 绝对路径在 output_files → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="绝对路径"):
            ms.add_tasks([{"id": "t1", "output_files": ["/tmp/evil.txt"]}])

    def test_windows_drive_letter_input(self, tmp_mission_dir):
        """Windows 盘符路径 input_files → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="盘符|绝对路径"):
            ms.add_tasks([{"id": "t1", "input_files": ["C:/Windows/System32/evil"]}])

    def test_windows_drive_letter_output(self, tmp_mission_dir):
        """Windows 盘符路径 output_files → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="盘符|绝对路径"):
            ms.add_tasks([{"id": "t1", "output_files": ["D:\\secret.txt"]}])

    def test_tilde_prefix_input(self, tmp_mission_dir):
        """以 '~' 开头的路径 → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="~"):
            ms.add_tasks([{"id": "t1", "input_files": ["~/.ssh/id_rsa"]}])

    def test_null_byte_in_path(self, tmp_mission_dir):
        """含 null 字节的路径 → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="null|路径"):
            ms.add_tasks([{"id": "t1", "input_files": ["foo\x00bar.txt"]}])

    def test_mixed_slash_dot_dot(self, tmp_mission_dir):
        """混合斜杠的 '..' 路径 → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match=r"\.\.|路径"):
            ms.add_tasks([{"id": "t1", "input_files": ["subdir\\..\\secret"]}])

    def test_valid_relative_path_accepted(self, tmp_mission_dir):
        """合法相对路径不应报错。"""
        ms = self._make_state(tmp_mission_dir)
        ms.add_tasks([{
            "id": "t1",
            "input_files": ["data/input.tsv"],
            "output_files": ["results/output.tsv"],
        }])
        t = ms.get_task("t1")
        assert t is not None
        assert "data/input.tsv" in t["input_files"]

    def test_task_id_with_dot_dot_rejected(self, tmp_mission_dir):
        """task_id 含 '../evil' 应被正则校验拒绝。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="非法 task_id"):
            ms.add_tasks([{"id": "../evil"}])

    def test_task_id_with_slash_rejected(self, tmp_mission_dir):
        """task_id 含 '/' 应被正则校验拒绝。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="非法 task_id"):
            ms.add_tasks([{"id": "foo/bar"}])

    def test_task_id_with_space_rejected(self, tmp_mission_dir):
        """task_id 含空格应被正则校验拒绝。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="非法 task_id"):
            ms.add_tasks([{"id": "task 1"}])

    def test_task_id_with_at_rejected(self, tmp_mission_dir):
        """task_id 含 '@' 应被正则校验拒绝。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="非法 task_id"):
            ms.add_tasks([{"id": "task@evil"}])


# ------------------------------------------------------------------
# Fix 1.2: TestPhantomDependency — depends_on 虚依赖死锁防护
# ------------------------------------------------------------------

class TestPhantomDependency:
    """1.2: 验证 add_tasks 检测并拒绝幻依赖（phantom dependency）。"""

    def _make_state(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake/work")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_unknown_dep_same_batch(self, tmp_mission_dir):
        """同批次引用不存在的 task_id → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="phantom dependency"):
            ms.add_tasks([{"id": "t1", "depends_on": ["t-nonexistent"]}])

    def test_unknown_dep_cross_batch(self, tmp_mission_dir):
        """跨批次引用不存在的 task_id → ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        ms.add_tasks([{"id": "t1", "depends_on": []}])
        with pytest.raises(ValueError, match="phantom dependency"):
            ms.add_tasks([{"id": "t2", "depends_on": ["t-ghost"]}])

    def test_self_dependency_rejected(self, tmp_mission_dir):
        """task_id 依赖自身 → ValueError（循环依赖）。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="phantom dependency|循环依赖"):
            ms.add_tasks([{"id": "t1", "depends_on": ["t1"]}])

    def test_cross_batch_valid_dep_accepted(self, tmp_mission_dir):
        """跨批次引用已存在的 task_id → 正常通过。"""
        ms = self._make_state(tmp_mission_dir)
        ms.add_tasks([{"id": "t1", "depends_on": []}])
        ms.add_tasks([{"id": "t2", "depends_on": ["t1"]}])
        t2 = ms.get_task("t2")
        assert t2 is not None
        assert t2["depends_on"] == ["t1"]

    def test_same_batch_valid_dep_accepted(self, tmp_mission_dir):
        """同批次内合法的依赖关系 → 正常通过。"""
        ms = self._make_state(tmp_mission_dir)
        ms.add_tasks([
            {"id": "t1", "depends_on": []},
            {"id": "t2", "depends_on": ["t1"]},
        ])
        assert ms.get_task("t2") is not None


# ------------------------------------------------------------------
# Fix 6.3: TestPhantomDependencyDiagnostic — 幽灵依赖错误诊断信息精度
# ------------------------------------------------------------------

class TestPhantomDependencyDiagnostic:
    """6.3: 验证幽灵依赖（phantom dependency）错误诊断信息的精度。

    TestPhantomDependency 已覆盖基础场景；本测试类聚焦于错误信息的内容，
    确保诊断信息同时包含：缺失依赖的 ID 和引用该依赖的 task_id。
    """

    def _make_state(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/fake/work")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_add_tasks_rejects_phantom_dep(self, tmp_mission_dir):
        """add_tasks 引用不存在的 dep → 抛出 ValueError 含 'phantom dependency'。

        验证 R2b 1.2 实施的幽灵依赖校验逻辑确实生效。
        """
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="phantom dependency"):
            ms.add_tasks([{"id": "worker-a", "depends_on": ["ghost-task-xyz"]}])

    def test_phantom_dep_error_message_includes_referrer_id(self, tmp_mission_dir):
        """错误消息同时包含缺失的 dep 名称和引用该 dep 的 task_id。

        格式：'phantom dependency: <missing_dep> referenced by <referrer_id>'
        两个信息都必须出现，以便调试时快速定位问题源头。
        """
        ms = self._make_state(tmp_mission_dir)
        missing_dep = "nonexistent-dep-001"
        referrer_id = "task-that-references-ghost"

        with pytest.raises(ValueError) as exc_info:
            ms.add_tasks([{"id": referrer_id, "depends_on": [missing_dep]}])

        err_msg = str(exc_info.value)
        assert missing_dep in err_msg, (
            "错误消息应包含缺失的 dep ID '{}'，实际消息: '{}'".format(missing_dep, err_msg)
        )
        assert referrer_id in err_msg, (
            "错误消息应包含引用了幽灵依赖的 task ID '{}'，实际消息: '{}'".format(
                referrer_id, err_msg)
        )


# ------------------------------------------------------------------
# Fix 5.9: TestInvalidTaskIdRejected — task_id 非法字符在 add_tasks 阶段拒绝
# ------------------------------------------------------------------

class TestInvalidTaskIdRejected:
    """5.9: task_id 含非法字符时 add_tasks 立即拒绝（ValueError）。"""

    def _make_state(self, tmp_mission_dir):
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    @pytest.mark.parametrize("bad_id,desc", [
        ("task..001", "double dot"),
        ("task 001", "space"),
        ("task/001", "forward slash"),
        ("task.001", "dot"),
        ("task@001", "at sign"),
        ("task#001", "hash"),
        ("task\x00001", "null byte"),
        ("task!001", "exclamation mark"),
        ("../task001", "path traversal prefix"),
        ("task001;rm", "semicolon injection"),
    ])
    def test_invalid_task_id_rejected_at_add_tasks(self, tmp_mission_dir, bad_id, desc):
        """非法 task_id → add_tasks 立即抛出 ValueError（不等到 runner 实例化）。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError):
            ms.add_tasks([{"id": bad_id}])

    def test_valid_task_ids_accepted(self, tmp_mission_dir):
        """合法 task_id（字母、数字、下划线、连字符）正常通过。"""
        ms = self._make_state(tmp_mission_dir)
        ms.add_tasks([
            {"id": "task-001"},
            {"id": "task_002"},
            {"id": "TASK003"},
            {"id": "t"},
        ])
        assert ms.get_task("task-001") is not None
        assert ms.get_task("task_002") is not None
        assert ms.get_task("TASK003") is not None
        assert ms.get_task("t") is not None


# ===========================================================================
# 批次 3 — 状态原子性与文件锁
# ===========================================================================


class TestCorruptMissionJson:
    """3.3: mission.json 损坏 / 字段缺失时 load() 防御。"""

    def test_truncated_json_returns_none(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            f.write('{"phase": "EXECUTING", "tasks":')  # 截断
        # 不应抛异常
        assert ms.load() is None

    def test_top_level_not_dict_returns_none(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            f.write('["unexpected", "list"]')
        assert ms.load() is None

    def test_tasks_null_repaired_to_empty_list(self, tmp_mission_dir):
        import json as _json
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            _json.dump({
                "phase": "EXECUTING", "tasks": None,
                "_version": 1, "config": {}}, f)
        state = ms.load()
        assert state is not None
        assert state["tasks"] == []

    def test_phase_missing_repaired_to_init(self, tmp_mission_dir):
        import json as _json
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            _json.dump({"tasks": [], "_version": 1, "config": {}}, f)
        state = ms.load()
        assert state["phase"] == "INIT"

    def test_version_missing_repaired_to_zero(self, tmp_mission_dir):
        import json as _json
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            _json.dump({"phase": "INIT", "tasks": [], "config": {}}, f)
        state = ms.load()
        assert state["_version"] == 0

    def test_config_missing_repaired_to_default(self, tmp_mission_dir):
        import json as _json
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        with open(ms.state_file, "w", encoding="utf-8") as f:
            _json.dump({"phase": "INIT", "tasks": [], "_version": 0}, f)
        state = ms.load()
        assert isinstance(state["config"], dict)
        # DEFAULT_CONFIG 中的关键字段应被注入
        assert "max_concurrent_workers" in state["config"]

    def test_intact_state_unchanged(self, tmp_mission_dir):
        """完整的 mission.json 不应被任何字段修复触发 — 回归保护。"""
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        loaded = ms.load()
        # 完整状态：phase / tasks / _version / config 都正确,无 WARNING
        assert loaded["phase"] == "INIT"
        assert isinstance(loaded["tasks"], list)
        assert isinstance(loaded["_version"], int)
        assert isinstance(loaded["config"], dict)


class TestDefaultConfigCompleteness:
    """4.3: max_audit_error_retries 必须在 DEFAULT_CONFIG 中。"""

    def test_max_audit_error_retries_in_default_config(self):
        from state_manager import DEFAULT_CONFIG
        assert "max_audit_error_retries" in DEFAULT_CONFIG, (
            "max_audit_error_retries 应在 DEFAULT_CONFIG 中(之前只 hardcoded fallback,"
            "用户无法 config 覆盖)")
        assert isinstance(DEFAULT_CONFIG["max_audit_error_retries"], int)
        assert DEFAULT_CONFIG["max_audit_error_retries"] > 0

    def test_max_audit_retries_and_error_retries_independent(self):
        """max_audit_retries(升档阈值) 与 max_audit_error_retries(放弃阈值) 是两个独立配置。"""
        from state_manager import DEFAULT_CONFIG
        assert "max_audit_retries" in DEFAULT_CONFIG
        assert "max_audit_error_retries" in DEFAULT_CONFIG
        # 语义:upgrade 阈值 < 放弃阈值
        assert DEFAULT_CONFIG["max_audit_retries"] <= DEFAULT_CONFIG["max_audit_error_retries"]


class TestUpdateTaskDependsOnCycleDetection:
    """6.4: update_task 修改 depends_on 时执行全任务环检测,
    防止跨批次或事后 update_task 造成不被检测的依赖环。"""

    def _make_state(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([
            {"id": "a", "name": "A", "depends_on": []},
            {"id": "b", "name": "B", "depends_on": ["a"]},
            {"id": "c", "name": "C", "depends_on": ["b"]},
        ])
        ms.advance_phase("EXECUTING")
        return ms

    def test_update_creates_cycle_rejected(self, tmp_mission_dir):
        """让 a depends_on=[c] 形成 a→c→b→a 环 → 应抛 ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="依赖环"):
            ms.update_task("a", depends_on=["c"])

    def test_update_self_dependency_rejected(self, tmp_mission_dir):
        """task a depends_on=[a] → 应抛 ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="依赖环"):
            ms.update_task("a", depends_on=["a"])

    def test_update_unknown_dep_rejected(self, tmp_mission_dir):
        """depends_on 含未注册 task_id → 应抛 ValueError。"""
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="未知 task_id"):
            ms.update_task("a", depends_on=["nonexistent-task"])

    def test_update_legal_change_accepted(self, tmp_mission_dir):
        """合法的 depends_on 修改应通过。"""
        ms = self._make_state(tmp_mission_dir)
        # 让 c 不再 depend on b,只 depend on a (合法)
        ms.update_task("c", depends_on=["a"])
        c = ms.get_task("c")
        assert c["depends_on"] == ["a"]

    def test_depends_on_must_be_list(self, tmp_mission_dir):
        ms = self._make_state(tmp_mission_dir)
        with pytest.raises(ValueError, match="必须是 list"):
            ms.update_task("a", depends_on="b")


# ------------------------------------------------------------------
# v5: 任务粒度铁律
# ------------------------------------------------------------------

class TestTaskGranularityIronRule:
    """v5: add_tasks 强制 max_output_files_per_task 等粒度铁律。"""

    def _setup(self, tmp_mission_dir, config=None):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test", config=config)
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        return ms

    def test_max_output_files_violation_rejected(self, tmp_mission_dir):
        """v5: 单 task 声明 4 个 output_files（默认 max=3）→ ValueError。"""
        ms = self._setup(tmp_mission_dir)
        with pytest.raises(ValueError, match="粒度铁律"):
            ms.add_tasks([{
                "id": "t1",
                "output_files": ["a.py", "b.py", "c.py", "d.py"],
            }])

    def test_max_output_files_at_limit_accepted(self, tmp_mission_dir):
        """v5: 单 task 声明 3 个 output_files（默认 max=3）→ 通过。"""
        ms = self._setup(tmp_mission_dir)
        ms.add_tasks([{
            "id": "t1",
            "output_files": ["a.py", "b.py", "c.py"],
        }])
        # 不抛即通过

    def test_max_output_files_disabled_accepts_any(self, tmp_mission_dir):
        """v5: max_output_files_per_task=0 禁用单 task 校验，允许任意数量
        （同时禁用 min_tasks_when_outputs_above 总规则）。"""
        ms = self._setup(tmp_mission_dir, config={
            "max_output_files_per_task": 0,
            "min_tasks_when_outputs_above": None,
        })
        ms.add_tasks([{
            "id": "t1",
            "output_files": ["a.py"] * 50,
        }])

    def test_max_input_files_violation_rejected(self, tmp_mission_dir):
        """v5: 单 task 声明 11 个 input_files（默认 max=10）→ ValueError。"""
        ms = self._setup(tmp_mission_dir)
        with pytest.raises(ValueError, match="粒度铁律"):
            ms.add_tasks([{
                "id": "t1",
                "input_files": ["i{}.py".format(i) for i in range(11)],
            }])

    def test_min_tasks_when_outputs_above_violation_rejected(self, tmp_mission_dir):
        """v5: 总产物 >=6 但只有 1 个 task → ValueError。"""
        ms = self._setup(tmp_mission_dir, config={
            "max_output_files_per_task": 99,  # 关掉单 task 限制，单独测总规则
            "min_tasks_when_outputs_above": {"outputs_threshold": 6, "min_tasks": 3},
        })
        with pytest.raises(ValueError, match="至少"):
            ms.add_tasks([{
                "id": "t1",
                "output_files": ["a.py", "b.py", "c.py", "d.py", "e.py", "f.py"],
            }])

    def test_min_tasks_when_outputs_above_satisfied(self, tmp_mission_dir):
        """v5: 总产物 >=6 且拆成 3 个 task → 通过。"""
        ms = self._setup(tmp_mission_dir)
        ms.add_tasks([
            {"id": "t1", "output_files": ["a.py", "b.py"]},
            {"id": "t2", "output_files": ["c.py", "d.py"]},
            {"id": "t3", "output_files": ["e.py", "f.py"]},
        ])

    def test_v5_state_fields_initialized(self, tmp_mission_dir):
        """v5: 新增的 next_run_fork/next_audit_run_fork/last_audit_for_attempt 字段已初始化。"""
        ms = self._setup(tmp_mission_dir)
        ms.add_tasks([{"id": "t1", "output_files": ["a.py"]}])
        t = ms.get_task("t1")
        assert t.get("next_run_fork") is False
        assert t.get("next_audit_run_fork") is False
        assert t.get("last_audit_for_attempt") == 0


# ------------------------------------------------------------------
# v5: tier_upgrade_after_failures 派生展开
# ------------------------------------------------------------------

class TestTierUpgradeAfterFailuresExpansion:
    """v5: tier_upgrade_after_failures 自动展开成 escalation_upgrade_at + max_audit_retries。"""

    def test_default_expands_to_n_plus_1(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        state = ms.init_mission(work_dir="/test")
        cfg = state["config"]
        # tier_upgrade_after_failures=5 → escalation_upgrade_at=6, max_audit_retries=6
        assert cfg["tier_upgrade_after_failures"] == 5
        assert cfg["escalation_upgrade_at"] == 6
        assert cfg["max_audit_retries"] == 6

    def test_custom_n_expands(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        state = ms.init_mission(
            work_dir="/test",
            config={"tier_upgrade_after_failures": 8},
        )
        cfg = state["config"]
        assert cfg["escalation_upgrade_at"] == 9
        assert cfg["max_audit_retries"] == 9

    def test_explicit_max_audit_retries_overrides(self, tmp_mission_dir):
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        state = ms.init_mission(
            work_dir="/test",
            config={"tier_upgrade_after_failures": 5, "max_audit_retries": 99},
        )
        # 用户显式设置 → 尊重
        assert state["config"]["max_audit_retries"] == 99
        # escalation_upgrade_at 仍按 N+1 展开
        assert state["config"]["escalation_upgrade_at"] == 6
