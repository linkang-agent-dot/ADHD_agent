# -*- coding: utf-8 -*-
"""Tests for the new archive + current_feedback redo flow in auditor.py"""

import json
import os
import pytest

from auditor import Auditor, AuditResult


def _make_auditor(tmp_mission_dir, config=None):
    """Create an Auditor with a minimal state."""
    from state_manager import MissionState
    ms = MissionState(tmp_mission_dir)
    ms.init_mission(work_dir="/fake/work")
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "Task 1", "depends_on": []}])
    ms.advance_phase("EXECUTING")
    ms.update_task("t1", status="RUNNING")
    return Auditor(tmp_mission_dir, ms, config or {})


def _make_task_files(tmp_mission_dir, task_id="t1"):
    """Create minimal task files for archiving."""
    task_dir = os.path.join(tmp_mission_dir, "tasks", task_id)
    os.makedirs(task_dir, exist_ok=True)

    with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
        f.write("# Task context\n\nOriginal frozen context.")

    with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
        f.write("## Turn 1\n\n### Thinking\n\nSome reasoning\n")

    with open(os.path.join(task_dir, "audit.md"), "w", encoding="utf-8") as f:
        f.write("VERDICT: FAIL\n\nIssues found.")

    verdict = {"verdict": "FAIL", "score": 0.45, "issues": ["issue1"]}
    with open(os.path.join(task_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
        json.dump(verdict, f)

    report = {"any_change": True, "added": [], "removed": [], "modified": ["file.py"]}
    with open(os.path.join(task_dir, "change_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f)

    # acceptance files
    acc_dir = os.path.join(tmp_mission_dir, "acceptance")
    os.makedirs(acc_dir, exist_ok=True)
    with open(os.path.join(acc_dir, "criteria.md"), "w", encoding="utf-8") as f:
        f.write("1. Standard A\n2. Standard B")
    with open(os.path.join(acc_dir, "iron-rules.md"), "w", encoding="utf-8") as f:
        f.write("1. No cheating")

    return task_dir


class TestArchiveAndFeedback:
    def test_archive_moves_files(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        task_dir = _make_task_files(tmp_mission_dir)

        audit_result = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.45, feedback="Issues found", issues=["issue1", "issue2"],
        )
        auditor._archive_and_feedback("t1", audit_result, redo_count=1)

        # Files moved to attempts/001/
        attempt_dir = os.path.join(task_dir, "attempts", "001")
        assert os.path.isfile(os.path.join(attempt_dir, "result.md"))
        assert os.path.isfile(os.path.join(attempt_dir, "audit.md"))
        assert os.path.isfile(os.path.join(attempt_dir, "audit_verdict.json"))
        assert os.path.isfile(os.path.join(attempt_dir, "change_report.json"))

        # Original files removed
        assert not os.path.isfile(os.path.join(task_dir, "result.md"))
        assert not os.path.isfile(os.path.join(task_dir, "audit.md"))

    def test_attempts_index_appended(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        _make_task_files(tmp_mission_dir)

        audit_result = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.45, feedback="Bad", issues=["issue1"],
        )
        auditor._archive_and_feedback("t1", audit_result, redo_count=1)

        index_path = os.path.join(tmp_mission_dir, "tasks", "t1", "attempts_index.md")
        assert os.path.isfile(index_path)
        content = open(index_path, "r", encoding="utf-8").read()
        assert "第 1 次" in content
        assert "FAIL" in content
        assert "0.45" in content

    def test_attempts_index_accumulates(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        task_dir = _make_task_files(tmp_mission_dir)

        for i in range(1, 4):
            # Re-create files for each attempt
            with open(os.path.join(task_dir, "result.md"), "w") as f:
                f.write("attempt {}".format(i))
            with open(os.path.join(task_dir, "audit.md"), "w") as f:
                f.write("VERDICT: FAIL")

            audit_result = AuditResult(
                task_id="t1", verdict="FAIL", passed=False,
                score=0.3 + i * 0.1, feedback="Try {}".format(i),
                issues=["issue"],
            )
            auditor._archive_and_feedback("t1", audit_result, redo_count=i)

        index_path = os.path.join(tmp_mission_dir, "tasks", "t1", "attempts_index.md")
        content = open(index_path, "r", encoding="utf-8").read()
        assert "第 1 次" in content
        assert "第 2 次" in content
        assert "第 3 次" in content

    def test_current_feedback_written(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        _make_task_files(tmp_mission_dir)

        audit_result = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.5, feedback="Fix these issues",
            issues=["missing validation", "wrong format"],
        )
        auditor._archive_and_feedback("t1", audit_result, redo_count=1)

        fb_path = os.path.join(tmp_mission_dir, "tasks", "t1", "current_feedback.md")
        assert os.path.isfile(fb_path)
        content = open(fb_path, "r", encoding="utf-8").read()
        assert "VERDICT: FAIL" in content
        assert "0.50" in content
        assert "missing validation" in content or "Fix these issues" in content

    def test_current_feedback_overwritten_on_second_redo(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        task_dir = _make_task_files(tmp_mission_dir)

        # First redo
        audit_result1 = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.4, feedback="First feedback", issues=["first issue"],
        )
        auditor._archive_and_feedback("t1", audit_result1, redo_count=1)

        # Re-create files
        with open(os.path.join(task_dir, "result.md"), "w") as f:
            f.write("attempt 2")

        # Second redo
        audit_result2 = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.6, feedback="Second feedback", issues=["second issue"],
        )
        auditor._archive_and_feedback("t1", audit_result2, redo_count=2)

        fb_path = os.path.join(tmp_mission_dir, "tasks", "t1", "current_feedback.md")
        content = open(fb_path, "r", encoding="utf-8").read()
        # Should contain second feedback, not first
        assert "第 2 次" in content
        assert "first issue" not in content.lower() or "second issue" in content.lower()

    def test_context_md_not_modified(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        _make_task_files(tmp_mission_dir)

        context_path = os.path.join(tmp_mission_dir, "tasks", "t1", "context.md")
        original_content = open(context_path, "r", encoding="utf-8").read()

        audit_result = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.5, feedback="Issues", issues=["issue1"],
        )
        auditor._archive_and_feedback("t1", audit_result, redo_count=1)

        # context.md should be unchanged (frozen)
        new_content = open(context_path, "r", encoding="utf-8").read()
        assert new_content == original_content


class TestHandleAuditFailureNewFlow:
    def test_full_redo_flow(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        task_dir = _make_task_files(tmp_mission_dir)

        # Walk through the real state transitions: RUNNING -> COMPLETED -> AUDITING -> AUDIT_FAIL
        auditor.state.update_task("t1", status="COMPLETED")
        auditor.state.update_task("t1", status="AUDITING")
        auditor.state.update_task("t1", status="AUDIT_FAIL")

        audit_result = AuditResult(
            task_id="t1", verdict="FAIL", passed=False,
            score=0.5, feedback="Fix it", issues=["broken"],
        )
        auditor.handle_audit_failure("t1", audit_result)

        # Task should be PENDING with incremented redo_count
        task = auditor.state.get_task("t1")
        assert task["status"] == "PENDING"
        assert task["redo_count"] == 1
        assert task["attempt"] == 2
        assert task.get("session_id") is None

        # Files should be archived
        assert os.path.isdir(os.path.join(task_dir, "attempts", "001"))
        assert os.path.isfile(os.path.join(task_dir, "current_feedback.md"))
        assert os.path.isfile(os.path.join(task_dir, "attempts_index.md"))


class TestEscalationWritesToFeedback:
    def test_hard_escalation_writes_feedback(self, tmp_mission_dir):
        auditor = _make_auditor(tmp_mission_dir)
        task_dir = _make_task_files(tmp_mission_dir)

        auditor._apply_hard_escalation("t1", "reset", 5)

        fb_path = os.path.join(task_dir, "current_feedback.md")
        assert os.path.isfile(fb_path)
        content = open(fb_path, "r", encoding="utf-8").read()
        assert "升级指令" in content

        # context.md should NOT be modified
        ctx_path = os.path.join(task_dir, "context.md")
        ctx_content = open(ctx_path, "r", encoding="utf-8").read()
        assert "Original frozen context" in ctx_content
        assert "升级" not in ctx_content
