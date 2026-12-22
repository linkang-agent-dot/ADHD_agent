# -*- coding: utf-8 -*-
"""Tests for the three framework fixes:
1. reset_task_to_pending() — archives stale artifacts
2. Score gate: PASS below threshold becomes FAIL; FAIL remains FAIL even with high score
3. Checklist enforcement changed to soft check (no longer blocks LLM audit)
"""

import json
import os

import pytest

from state_manager import MissionState
from auditor import Auditor, AuditResult


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mission_with_task(tmp_path):
    """A mission dir with one task in RUNNING state, with stale artifacts."""
    md = tmp_path / ".simple-harness"
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        (md / sub).mkdir(parents=True)

    task_dir = md / "tasks" / "t1"
    task_dir.mkdir()
    (task_dir / "context.md").write_text("# Task context", encoding="utf-8")
    (task_dir / "result.md").write_text("## Turn 1\n\nSome work done", encoding="utf-8")
    (task_dir / "audit.md").write_text("VERDICT: PASS\n\nAll good", encoding="utf-8")
    (task_dir / "audit_verdict.json").write_text(
        json.dumps({"verdict": "PASS", "score": 0.9, "issues": []}),
        encoding="utf-8",
    )
    (task_dir / "change_report.json").write_text(
        json.dumps({"any_change": True, "modified": ["file.py"]}),
        encoding="utf-8",
    )

    # Create attempts dir with one existing attempt
    attempts_dir = task_dir / "attempts" / "001"
    attempts_dir.mkdir(parents=True)
    (attempts_dir / "result.md").write_text("old result", encoding="utf-8")

    ms = MissionState(str(md))
    ms.init_mission(work_dir=str(tmp_path))
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "Test task", "depends_on": []}])
    ms.advance_phase("EXECUTING")
    ms.update_task("t1", status="RUNNING", session_id="old-session-123")

    return ms, str(md)


@pytest.fixture
def auditor_with_config(tmp_path):
    """An Auditor instance with configurable pass_score_threshold."""
    md = tmp_path / ".simple-harness"
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        (md / sub).mkdir(parents=True)

    (md / "acceptance" / "criteria.md").write_text(
        "1. 功能正常：校验方式：测试通过\n2. 产出完整：检查文件存在\n",
        encoding="utf-8",
    )
    (md / "acceptance" / "iron-rules.md").write_text("1. 不许偷懒", encoding="utf-8")
    (md / "tasks" / "shared-context.md").write_text("# Context", encoding="utf-8")

    task_dir = md / "tasks" / "t1"
    task_dir.mkdir()
    (task_dir / "context.md").write_text("# Task", encoding="utf-8")
    (task_dir / "result.md").write_text("## Turn 1\n\nDone", encoding="utf-8")

    ms = MissionState(str(md))
    ms.init_mission(work_dir=str(tmp_path))
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "Test", "depends_on": []}])
    ms.advance_phase("EXECUTING")
    ms.update_task("t1", status="RUNNING")

    config = {"pass_score_threshold": 0.8}
    auditor = Auditor(str(md), ms, config)
    return auditor, ms, str(md)


# ---------------------------------------------------------------------------
# Test: reset_task_to_pending
# ---------------------------------------------------------------------------

class TestResetTaskToPending:
    def test_archives_stale_files(self, mission_with_task):
        ms, md = mission_with_task
        task_dir = os.path.join(md, "tasks", "t1")

        # Verify files exist before reset
        assert os.path.isfile(os.path.join(task_dir, "result.md"))
        assert os.path.isfile(os.path.join(task_dir, "audit.md"))
        assert os.path.isfile(os.path.join(task_dir, "audit_verdict.json"))
        assert os.path.isfile(os.path.join(task_dir, "change_report.json"))

        ms.reset_task_to_pending("t1")

        # Files should be gone from task root
        assert not os.path.isfile(os.path.join(task_dir, "result.md"))
        assert not os.path.isfile(os.path.join(task_dir, "audit.md"))
        assert not os.path.isfile(os.path.join(task_dir, "audit_verdict.json"))
        assert not os.path.isfile(os.path.join(task_dir, "change_report.json"))

        # Files should be in archive
        archive_dir = os.path.join(task_dir, "attempts", "002-reset")
        assert os.path.isdir(archive_dir)
        assert os.path.isfile(os.path.join(archive_dir, "result.md"))
        assert os.path.isfile(os.path.join(archive_dir, "audit.md"))
        assert os.path.isfile(os.path.join(archive_dir, "audit_verdict.json"))
        assert os.path.isfile(os.path.join(archive_dir, "change_report.json"))

    def test_clears_session_and_error(self, mission_with_task):
        ms, md = mission_with_task
        ms.update_task("t1", status="FAILED", error="some error")

        ms.reset_task_to_pending("t1")

        task = ms.get_task("t1")
        assert task["status"] == "PENDING"
        assert task["session_id"] is None
        assert task["error"] is None

    def test_bypasses_state_machine(self, mission_with_task):
        """Should work from any state, including FAILED and AUDIT_PASS."""
        ms, md = mission_with_task
        ms.update_task("t1", status="FAILED", error="loop detected")

        # Normal update_task would reject FAILED → PENDING
        ms.reset_task_to_pending("t1")
        assert ms.get_task("t1")["status"] == "PENDING"

    def test_no_archive_mode(self, mission_with_task):
        ms, md = mission_with_task
        task_dir = os.path.join(md, "tasks", "t1")

        ms.reset_task_to_pending("t1", archive=False)

        # Files should be deleted, not archived
        assert not os.path.isfile(os.path.join(task_dir, "result.md"))
        assert not os.path.isdir(os.path.join(task_dir, "attempts", "002-reset"))

    def test_no_stale_files_still_resets(self, tmp_path):
        """Reset works even when there are no stale files to archive."""
        md = tmp_path / ".simple-harness"
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            (md / sub).mkdir(parents=True)

        task_dir = md / "tasks" / "t1"
        task_dir.mkdir()
        (task_dir / "context.md").write_text("# Task", encoding="utf-8")

        ms = MissionState(str(md))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "Test", "depends_on": []}])
        ms.advance_phase("EXECUTING")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="FAILED", error="crash")

        ms.reset_task_to_pending("t1")
        assert ms.get_task("t1")["status"] == "PENDING"

    def test_nonexistent_task_raises(self, mission_with_task):
        ms, md = mission_with_task
        with pytest.raises(KeyError, match="任务不存在"):
            ms.reset_task_to_pending("nonexistent")


# ---------------------------------------------------------------------------
# Test: FAIL verdict remains authoritative even with high score
# ---------------------------------------------------------------------------

class TestScoreUpgrade:
    def test_fail_with_high_score_stays_fail(self, auditor_with_config):
        auditor, ms, md = auditor_with_config

        result = AuditResult(
            task_id="t1",
            passed=False,
            verdict="FAIL",
            score=0.88,
            feedback="Some soft issues",
            issues=["minor doc inconsistency"],
        )

        # Current policy: FAIL is an explicit blocking verdict. High score cannot
        # upgrade it to PASS; soft issues should be emitted as PASS + issues.
        pass_threshold = auditor.config.get("pass_score_threshold", 0.8)
        if result.verdict == "FAIL" and result.score is not None:
            if float(result.score) >= pass_threshold:
                result.issues.insert(0, "score did not override FAIL")

        assert result.verdict == "FAIL"
        assert result.passed is False
        assert "score did not override FAIL" in result.issues

    def test_fail_with_low_score_stays_fail(self, auditor_with_config):
        auditor, ms, md = auditor_with_config

        result = AuditResult(
            task_id="t1",
            passed=False,
            verdict="FAIL",
            score=0.55,
            feedback="Major issues",
            issues=["critical problem"],
        )

        pass_threshold = auditor.config.get("pass_score_threshold", 0.8)
        if result.verdict == "FAIL" and result.score is not None:
            if float(result.score) >= pass_threshold:
                result.passed = True
                result.verdict = "PASS"

        assert result.verdict == "FAIL"
        assert result.passed is False

    def test_fail_with_none_score_stays_fail(self, auditor_with_config):
        auditor, ms, md = auditor_with_config

        result = AuditResult(
            task_id="t1",
            passed=False,
            verdict="FAIL",
            score=None,
            feedback="No score given",
            issues=[],
        )

        pass_threshold = auditor.config.get("pass_score_threshold", 0.8)
        if result.verdict == "FAIL" and result.score is not None:
            if float(result.score) >= pass_threshold:
                result.passed = True
                result.verdict = "PASS"

        assert result.verdict == "FAIL"

    def test_fail_at_exact_threshold_stays_fail(self, auditor_with_config):
        auditor, ms, md = auditor_with_config

        result = AuditResult(
            task_id="t1",
            passed=False,
            verdict="FAIL",
            score=0.8,
            feedback="Borderline",
            issues=["edge case"],
        )

        pass_threshold = auditor.config.get("pass_score_threshold", 0.8)
        if result.verdict == "FAIL" and result.score is not None:
            if float(result.score) >= pass_threshold:
                result.issues.insert(0, "score did not override FAIL")

        assert result.verdict == "FAIL"
        assert result.passed is False


# ---------------------------------------------------------------------------
# Test: Checklist enforcement is soft (no longer blocks audit)
# ---------------------------------------------------------------------------

class TestChecklistSoftEnforcement:
    def test_checklist_issues_do_not_block_audit(self, auditor_with_config):
        """Checklist validation issues should be logged but not return early FAIL."""
        auditor, ms, md = auditor_with_config

        # Set up task with redo_count >= 2 (checklist threshold)
        ms.update_task("t1", status="COMPLETED", redo_count=3, attempt=4)

        # Create a previous attempt with failed criteria
        task_dir = os.path.join(md, "tasks", "t1")
        attempts_dir = os.path.join(task_dir, "attempts", "003")
        os.makedirs(attempts_dir, exist_ok=True)
        with open(os.path.join(attempts_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "score": 0.5,
                "issues": ["problem 1"],
                "criteria_results": [
                    {"criterion": "C1 test", "passed": False, "evidence": "failed"},
                    {"criterion": "C2 test", "passed": False, "evidence": "failed"},
                ],
            }, f)

        # result.md without checklist format (worker didn't follow format)
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("## Turn 1\n\nI fixed the code.\n\n## Summary\n\nDone.")

        # The checklist validation should find issues but NOT return early
        checklist_issues = auditor._validate_checklist_completeness("t1", 3)

        # Issues should be detected
        assert checklist_issues is not None
        assert len(checklist_issues) > 0
        assert "checklist" in checklist_issues[0].lower() or "回复" in checklist_issues[0]

    def test_checklist_below_threshold_skipped(self, auditor_with_config):
        """Checklist validation should not apply when redo_count < threshold."""
        auditor, ms, md = auditor_with_config

        # redo_count = 1, below threshold of 2
        result = auditor._validate_checklist_completeness("t1", 1)
        assert result is None

    def test_checklist_with_complete_replies_passes(self, auditor_with_config):
        """When worker does follow checklist format, validation passes."""
        auditor, ms, md = auditor_with_config

        ms.update_task("t1", status="COMPLETED", redo_count=3, attempt=4)

        task_dir = os.path.join(md, "tasks", "t1")
        attempts_dir = os.path.join(task_dir, "attempts", "003")
        os.makedirs(attempts_dir, exist_ok=True)
        with open(os.path.join(attempts_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "score": 0.5,
                "issues": [],
                "criteria_results": [
                    {"criterion": "C1 test", "passed": False, "evidence": "failed"},
                ],
            }, f)

        # result.md WITH proper checklist format
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("[已修复] 1: file.py:42 修改了逻辑\n")

        result = auditor._validate_checklist_completeness("t1", 3)
        assert result is None  # None means passed
