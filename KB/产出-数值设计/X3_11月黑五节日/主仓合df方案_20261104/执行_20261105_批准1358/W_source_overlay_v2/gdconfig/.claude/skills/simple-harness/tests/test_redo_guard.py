# -*- coding: utf-8 -*-
"""Tests for redo guard review and global stop behavior."""

import json
import os

import pytest

from agent_runner import AgentResult
from auditor import AuditResult, Auditor
from state_manager import MissionState


def _make_orchestrator(tmp_path, config=None):
    from orchestrator import MissionOrchestrator

    mission_dir = str(tmp_path / ".simple-harness")
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir, exist_ok=True)
    ms = MissionState(mission_dir)
    state = ms.init_mission(work_dir=work_dir, config=config or {})
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "Task 1", "depends_on": []}])
    ms.advance_phase("EXECUTING")
    task_dir = os.path.join(mission_dir, "tasks", "t1")
    os.makedirs(task_dir, exist_ok=True)
    with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
        f.write("# task context")
    with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
        f.write("# result")
    orch = MissionOrchestrator(mission_dir, work_dir)
    orch.state = ms
    orch.config = state["config"]
    return orch, ms


class TestRedoGuardParser:
    def test_json_objects_from_text_handles_mixed_json(self):
        from redo_guard import _json_objects_from_text

        text = (
            "prefix {bad json\n"
            "```json\n"
            '{"verdict":"CONTINUE","nested":{"x":1}}\n'
            "```\n"
            '{"verdict":"ABORT","classification":"framework_bug"}'
        )

        objects = _json_objects_from_text(text)

        assert len(objects) == 2
        assert objects[0]["nested"]["x"] == 1
        assert objects[1]["verdict"] == "ABORT"

    def test_parse_uses_last_complete_guard_json(self):
        from redo_guard import parse_guard_decision

        text = (
            '{"verdict":"ABORT","classification":"framework_bug","evidence":["fake"]}\n'
            'final: {"verdict":"CONTINUE","classification":"worker_output_issue",'
            '"confidence":0.8,"evidence":["tasks/t1/audit.md: real issue"],'
            '"summary":"worker still wrong","recommended_fix":"fix worker",'
            '"should_abort_all":false}'
        )

        decision = parse_guard_decision(text, "t1", 7, False)

        assert decision.verdict == "CONTINUE"
        assert decision.classification == "worker_output_issue"
        assert not decision.is_blocking_stop

    def test_abort_requires_blocking_classification_and_evidence(self):
        from redo_guard import parse_guard_decision

        no_evidence = parse_guard_decision(
            '{"verdict":"ABORT","classification":"framework_bug","evidence":[]}',
            "t1", 11, True)
        worker_issue = parse_guard_decision(
            '{"verdict":"ABORT","classification":"worker_output_issue",'
            '"evidence":["tasks/t1/result.md: missing output"]}',
            "t1", 11, True)
        framework_bug = parse_guard_decision(
            '{"verdict":"ABORT","classification":"framework_bug",'
            '"evidence":["orchestrator.py: stale AUDITING loop"],'
            '"should_abort_all":true}',
            "t1", 11, True)

        assert not no_evidence.is_blocking_stop
        assert not worker_issue.is_blocking_stop
        assert framework_bug.is_blocking_stop

    def test_string_false_should_abort_all_does_not_stop(self):
        from redo_guard import parse_guard_decision

        decision = parse_guard_decision(
            '{"verdict":"CONTINUE","classification":"framework_bug",'
            '"evidence":["audit.jsonl: suspicious but not blocking"],'
            '"should_abort_all":"false"}',
            "t1", 11, True)

        assert decision.should_abort_all is False
        assert not decision.is_blocking_stop

    def test_unknown_classification_and_confidence_bounds_are_safe(self):
        from redo_guard import parse_guard_decision

        high = parse_guard_decision(
            '{"verdict":"ABORT","classification":"surprise","confidence":2,'
            '"evidence":["x"]}',
            "t1", 11, True)
        low = parse_guard_decision(
            '{"verdict":"CONTINUE","classification":"worker_output_issue",'
            '"confidence":-1,"evidence":["x"]}',
            "t1", 11, True)
        bad = parse_guard_decision(
            '{"verdict":"CONTINUE","classification":"worker_output_issue",'
            '"confidence":"not-a-number","evidence":["x"]}',
            "t1", 11, True)
        nan = parse_guard_decision(
            '{"verdict":"CONTINUE","classification":"worker_output_issue",'
            '"confidence":NaN,"evidence":["x"]}',
            "t1", 11, True)

        assert high.classification == "unclear"
        assert not high.is_blocking_stop
        assert high.confidence == 1.0
        assert low.confidence == 0.0
        assert bad.confidence == 0.0
        assert nan.confidence == 0.0


class TestRedoGuardPrompt:
    def test_prompt_points_to_harness_sources_and_attempt_results(self, tmp_path):
        from redo_guard import build_guard_prompt

        mission_dir = str(tmp_path / ".simple-harness")
        work_dir = str(tmp_path / "work")
        task_dir = os.path.join(mission_dir, "tasks", "t1")
        attempt_dir = os.path.join(task_dir, "attempts", "attempt-001")
        os.makedirs(attempt_dir, exist_ok=True)
        with open(os.path.join(attempt_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("worker result v1")
        with open(os.path.join(attempt_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
            f.write('{"verdict":"FAIL"}')

        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])
        prompt = build_guard_prompt(
            mission_dir, work_dir, {"id": "t1", "status": "AUDITING"},
            11, audit_result, True)

        assert "Read these harness source paths" in prompt
        assert "orchestrator.py" in prompt
        assert "auditor.py" in prompt
        assert "state_manager.py" in prompt
        assert "If you suspect framework_bug" in prompt
        assert "result.md tail" in prompt
        assert "worker result v1" in prompt

    def test_prompt_treats_feedback_braces_as_literal_text(self, tmp_path):
        from redo_guard import build_guard_prompt

        mission_dir = str(tmp_path / ".simple-harness")
        work_dir = str(tmp_path / "work")
        os.makedirs(os.path.join(mission_dir, "tasks", "t1"), exist_ok=True)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="LLM text with {verdict} and {unknown_key}",
            issues=["issue with {braces}"])

        prompt = build_guard_prompt(
            mission_dir, work_dir, {"id": "t1", "status": "AUDITING"},
            7, audit_result, False)

        assert "{verdict}" in prompt
        assert "{unknown_key}" in prompt

    def test_attempts_summary_uses_numeric_order(self, tmp_path):
        from redo_guard import _attempts_summary

        task_dir = tmp_path / "task"
        attempts_dir = task_dir / "attempts"
        for name in ("1", "2", "9", "10", "11"):
            path = attempts_dir / name
            path.mkdir(parents=True, exist_ok=True)
            (path / "result.md").write_text("result {}".format(name), encoding="utf-8")

        rows = _attempts_summary(str(task_dir), max_attempts=3)

        joined = "\n".join(rows)
        assert "### attempt 9" in joined
        assert "### attempt 10" in joined
        assert "### attempt 11" in joined
        assert "### attempt 2" not in joined


class TestRedoGuardPersistence:
    def test_decision_from_payload_validates_types_and_confidence(self):
        from redo_guard import decision_from_payload

        assert decision_from_payload("not-dict") is None
        decision = decision_from_payload({
            "task_id": "t1",
            "redo_count": "7",
            "detailed": False,
            "verdict": "CONTINUE",
            "classification": "worker_output_issue",
            "confidence": "NaN",
            "evidence": "not-list",
        }, artifact_path="artifact.json")

        assert decision is not None
        assert decision.confidence == 0.0
        assert decision.evidence == []
        assert decision.artifact_path == "artifact.json"

    def test_read_tail_missing_large_and_invalid_utf8(self, tmp_path):
        from redo_guard import _read_tail

        missing = tmp_path / "missing.txt"
        path = tmp_path / "tail.bin"
        path.write_bytes(b"abc" + b"x" * 20 + b"\xff")

        assert _read_tail(str(missing)) == ""
        tail = _read_tail(str(path), max_chars=5)
        assert len(tail) <= 5
        assert "\ufffd" in tail

    def test_persist_guard_decision_uses_unique_artifacts(self, tmp_path, monkeypatch):
        import redo_guard
        from redo_guard import RedoGuardDecision, persist_guard_decision

        mission_dir = str(tmp_path / ".simple-harness")
        decision = RedoGuardDecision(
            task_id="t1",
            redo_count=7,
            detailed=False,
            verdict="CONTINUE",
            classification="worker_output_issue",
            evidence=["tasks/t1/result.md: missing output"],
        )
        monkeypatch.setattr(redo_guard.time, "strftime", lambda _fmt: "20260509-010203")
        monkeypatch.setattr(redo_guard.time, "time", lambda: 123.456)

        first = persist_guard_decision(mission_dir, decision)
        second = persist_guard_decision(mission_dir, decision)

        assert first != second
        assert os.path.isfile(first)
        assert os.path.isfile(second)

    def test_persist_guard_decision_removes_tmp_on_json_failure(self, tmp_path, monkeypatch):
        import io_utils
        from redo_guard import RedoGuardDecision, persist_guard_decision

        mission_dir = str(tmp_path / ".simple-harness")
        decision = RedoGuardDecision(task_id="t1", redo_count=7, detailed=False)

        def fail_dump(*args, **kwargs):
            raise OSError("disk full")

        monkeypatch.setattr(io_utils.json, "dump", fail_dump)

        try:
            persist_guard_decision(mission_dir, decision)
            raise AssertionError("persist should fail")
        except OSError:
            pass

        guard_dir = os.path.join(mission_dir, "guard")
        leftovers = [p for p in os.listdir(guard_dir) if p.endswith(".tmp")]
        assert leftovers == []

    def test_cleanup_guard_tmp_files_covers_guard_and_attempts(self, tmp_path):
        from redo_guard import cleanup_guard_tmp_files

        mission = tmp_path / ".simple-harness"
        guard_dir = mission / "guard"
        attempts_dir = mission / "attempts"
        attempt_child = attempts_dir / "attempt-1"
        deep_child = attempt_child / "deep"
        for path in (guard_dir, attempts_dir, attempt_child, deep_child):
            path.mkdir(parents=True, exist_ok=True)
        (guard_dir / "guard.tmp").write_text("x", encoding="utf-8")
        (attempts_dir / "root.tmp").write_text("x", encoding="utf-8")
        (attempt_child / "child.tmp").write_text("x", encoding="utf-8")
        (deep_child / "deep.tmp").write_text("x", encoding="utf-8")
        (attempt_child / "keep.txt").write_text("x", encoding="utf-8")

        assert cleanup_guard_tmp_files(str(mission)) == 3

        assert not (guard_dir / "guard.tmp").exists()
        assert not (attempts_dir / "root.tmp").exists()
        assert not (attempt_child / "child.tmp").exists()
        assert (deep_child / "deep.tmp").exists()
        assert (attempt_child / "keep.txt").exists()

    def test_find_persisted_guard_decision_filters_and_uses_newest(self, tmp_path, monkeypatch):
        from redo_guard import (
            RedoGuardDecision,
            find_persisted_guard_decision,
            persist_guard_decision,
        )

        mission_dir = str(tmp_path / ".simple-harness")
        bad = RedoGuardDecision(
            task_id="t1", redo_count=7, detailed=False,
            parse_error="no guard verdict JSON found")
        good = RedoGuardDecision(
            task_id="t1", redo_count=7, detailed=False,
            verdict="CONTINUE", classification="worker_output_issue",
            evidence=["tasks/t1/result.md: still wrong"])
        other = RedoGuardDecision(task_id="t1", redo_count=8, detailed=False)

        good_path = persist_guard_decision(mission_dir, good)
        bad_path = persist_guard_decision(mission_dir, bad)
        persist_guard_decision(mission_dir, other)
        corrupt_path = tmp_path / ".simple-harness" / "guard" / "redo-guard-t1-redo-7-corrupt.json"
        corrupt_path.write_text("{bad json", encoding="utf-8")
        mtimes = {
            os.path.abspath(good_path): 1000,
            os.path.abspath(bad_path): 2000,
            os.path.abspath(str(corrupt_path)): 3000,
        }
        monkeypatch.setattr(
            os.path,
            "getmtime",
            lambda path: mtimes.get(os.path.abspath(path), 0),
        )

        decision = find_persisted_guard_decision(mission_dir, "t1", 7)

        assert decision is not None
        assert decision.parse_error is None
        assert decision.artifact_path == good_path

        parse_error_decision = find_persisted_guard_decision(
            mission_dir, "t1", 7, require_completed=False)
        assert parse_error_decision is not None
        assert parse_error_decision.parse_error == "no guard verdict JSON found"
        assert parse_error_decision.artifact_path == bad_path


class TestRedoGuardOrchestrator:
    def test_thresholds_run_once_then_every_detailed(self, tmp_path):
        orch, ms = _make_orchestrator(tmp_path)
        task = ms.get_task("t1")

        assert not orch._should_run_redo_guard(task, 6)
        assert orch._should_run_redo_guard(task, 7)
        ms.update_task("t1", last_redo_guard_at_count=7)
        task = ms.get_task("t1")
        assert not orch._should_run_redo_guard(task, 8)
        assert orch._should_run_redo_guard(task, 11)
        assert orch._should_run_redo_guard(task, 12)

    def test_redo_guard_disabled_skips_threshold(self, tmp_path):
        orch, ms = _make_orchestrator(tmp_path, {"redo_guard_enabled": False})
        task = ms.get_task("t1")

        assert not orch._should_run_redo_guard(task, 7)
        assert not orch._should_run_redo_guard(task, 11)

    def test_guard_skips_runner_when_shutdown_already_set(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        orch._shutdown_event.set()
        started = []

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                started.append(True)
                return AgentResult(task_id=self.task_id, status="SUCCESS")

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is True
        assert started == []

    def test_guard_respects_global_agent_limit(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(
            tmp_path, {"windowed": False, "max_total_agent_runs": 1})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        assert ms.increment_agent_runs("worker") == 1
        started = []

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                started.append(True)
                return AgentResult(task_id=self.task_id, status="SUCCESS")

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is True
        assert started == []
        assert ms.get_task("t1")["status"] == "PENDING"
        assert ms.get_task("t1").get("last_redo_guard_at_count", 0) == 0
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        assert any(e.get("event") == "global_agent_limit_reached" for e in events)

    def test_guard_stop_file_preserves_first_writer(
            self, tmp_path):
        from redo_guard import RedoGuardDecision

        orch, _ms = _make_orchestrator(tmp_path, {"windowed": False})
        first = RedoGuardDecision(
            task_id="t1", redo_count=11, detailed=True,
            verdict="ABORT", classification="framework_bug",
            summary="first", evidence=["audit.jsonl: first evidence"])
        second = RedoGuardDecision(
            task_id="t1", redo_count=11, detailed=True,
            verdict="ABORT", classification="redo_dead_loop",
            summary="second", evidence=["audit.jsonl: second evidence"])

        orch._trigger_redo_guard_stop("t1", first)
        orch._trigger_redo_guard_stop("t1", second)

        with open(os.path.join(orch.mission_dir, "redo-guard-stop.json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["decision"]["classification"] == "framework_bug"

    def test_redo_guard_stop_write_failure_does_not_set_memory_shutdown(
            self, tmp_path, monkeypatch):
        import orchestrator as orch_mod
        from redo_guard import RedoGuardDecision

        orch, _ms = _make_orchestrator(tmp_path, {"windowed": False})
        decision = RedoGuardDecision(
            task_id="t1",
            redo_count=7,
            detailed=False,
            verdict="ABORT",
            classification="framework_bug",
            summary="framework stop",
            evidence=["audit.jsonl: concrete framework evidence"],
        )

        def fail_write(_path, _payload):
            raise OSError("disk full")

        monkeypatch.setattr(orch_mod, "write_json_exclusive", fail_write)

        with pytest.raises(OSError):
            orch._trigger_redo_guard_stop("t1", decision)

        assert orch._redo_guard_triggered is False
        assert orch._shutdown_event.is_set() is False
        assert not os.path.exists(os.path.join(orch.mission_dir, "redo-guard-stop.json"))
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        assert any(e.get("event") == "redo_guard_stop_write_failed" for e in events)

    def test_guard_continue_persists_review_without_stopping(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "CONTINUE",
                        "classification": "worker_output_issue",
                        "confidence": 0.9,
                        "summary": "worker output still misses required file",
                        "evidence": ["tasks/t1/result.md: missing required file"],
                        "recommended_fix": "worker must add the file",
                        "should_abort_all": False,
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="missing required file", issues=["missing required file"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        task = ms.get_task("t1")
        assert stopped is False
        assert task["status"] == "AUDITING"
        assert task["last_redo_guard_at_count"] == 7
        assert task["redo_guard_review_count"] == 1
        assert not os.path.exists(os.path.join(orch.mission_dir, "redo-guard-stop.json"))
        assert os.path.isdir(os.path.join(orch.mission_dir, "guard"))

    def test_guard_reuses_persisted_review_after_counter_crash_window(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        calls = []

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                calls.append(self.task_id)
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "CONTINUE",
                        "classification": "worker_output_issue",
                        "summary": "worker still wrong",
                        "evidence": ["tasks/t1/result.md: missing output"],
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        assert orch._maybe_run_redo_guard("t1", 7, audit_result) is False
        guard_dir = os.path.join(orch.mission_dir, "guard")
        first_artifacts = sorted(p for p in os.listdir(guard_dir) if p.endswith(".json"))
        assert len(first_artifacts) == 1

        # Simulate crash after artifact persist but before task counter update.
        ms.update_task("t1", last_redo_guard_at_count=0, redo_guard_review_count=0)
        assert orch._maybe_run_redo_guard("t1", 7, audit_result) is False

        assert calls == ["t1-redo-guard-7"]
        assert ms.get_task("t1")["last_redo_guard_at_count"] == 7
        second_artifacts = sorted(p for p in os.listdir(guard_dir) if p.endswith(".json"))
        assert second_artifacts == first_artifacts
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        assert any(e.get("event") == "redo_guard_review_reused" for e in events)

    def test_guard_reuses_persisted_parse_error_without_counting_completed_review(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod
        from redo_guard import RedoGuardDecision, persist_guard_decision

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        persist_guard_decision(
            orch.mission_dir,
            RedoGuardDecision(
                task_id="t1", redo_count=7, detailed=False,
                verdict="CONTINUE", classification="unclear",
                evidence=["no guard verdict JSON found"],
                parse_error="no guard verdict JSON found",
            ))

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                raise AssertionError("persisted parse-error guard should be reused")

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        task = ms.get_task("t1")
        assert stopped is False
        assert task["last_redo_guard_at_count"] == 0
        assert task["redo_guard_review_count"] == 0
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        reused = [e for e in events if e.get("event") == "redo_guard_review_reused"]
        assert reused[-1]["parse_error"] == "no guard verdict JSON found"
        assert reused[-1]["counted_as_completed"] is False

    def test_guard_retries_parse_failure_and_uses_valid_retry(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(
            tmp_path, {"windowed": False, "redo_guard_max_retries": 1})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        calls = []
        prompts = []

        class FakeGuardRunner(fake_agent_runner_class):
            def __init__(self, **kwargs):
                prompts.append(kwargs.get("prompt", ""))
                super().__init__(**kwargs)

            def run(self):
                calls.append(self.task_id)
                if len(calls) == 1:
                    return AgentResult(
                        task_id=self.task_id,
                        status="SUCCESS",
                        output_text="not a guard json",
                    )
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "CONTINUE",
                        "classification": "worker_output_issue",
                        "summary": "valid retry",
                        "evidence": ["tasks/t1/result.md: still wrong"],
                        "recommended_fix": "fix output",
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is False
        assert calls == ["t1-redo-guard-7", "t1-redo-guard-7-retry1"]
        assert "Previous redo guard attempt failed" in prompts[1]
        task = ms.get_task("t1")
        assert task["last_redo_guard_at_count"] == 7
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        warnings = [e for e in events if e.get("event") == "redo_guard_warning"]
        reviews = [e for e in events if e.get("event") == "redo_guard_review"]
        assert warnings[-1]["warning_type"] == "parse_error"
        assert warnings[-1]["will_retry"] is True
        assert reviews[-1]["attempts_used"] == 2
        assert reviews[-1]["parse_error"] is None

    def test_guard_runner_registered_only_during_run(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        seen_during_run = []

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                seen_during_run.append(self.task_id in orch._active_runners)
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "CONTINUE",
                        "classification": "worker_output_issue",
                        "summary": "valid",
                        "evidence": ["tasks/t1/result.md: still wrong"],
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is False
        assert seen_during_run == [True]
        assert "t1-redo-guard-7" not in orch._active_runners

    def test_guard_retries_transient_agent_failure(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(
            tmp_path, {"windowed": False, "redo_guard_max_retries": 1})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)
        calls = []

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                calls.append(self.task_id)
                if len(calls) == 1:
                    return AgentResult(
                        task_id=self.task_id,
                        status="FAILED",
                        error="temporary cli spawn failure",
                    )
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "CONTINUE",
                        "classification": "worker_output_issue",
                        "summary": "valid after retry",
                        "evidence": ["tasks/t1/audit.md: real issue"],
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is False
        assert calls == ["t1-redo-guard-7", "t1-redo-guard-7-retry1"]
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        warnings = [e for e in events if e.get("event") == "redo_guard_warning"]
        assert warnings[-1]["warning_type"] == "agent_failure"
        assert warnings[-1]["will_retry"] is True

    def test_guard_exhausted_parse_failure_is_logged_not_silent(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(
            tmp_path, {"windowed": False, "redo_guard_max_retries": 0})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text="no json here",
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is False
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        warnings = [e for e in events if e.get("event") == "redo_guard_warning"]
        reviews = [e for e in events if e.get("event") == "redo_guard_review"]
        assert warnings[-1]["warning_type"] == "parse_error"
        assert warnings[-1]["will_retry"] is False
        assert reviews[-1]["parse_error"] == "no guard verdict JSON found"
        guard_dir = os.path.join(orch.mission_dir, "guard")
        artifacts = [p for p in os.listdir(guard_dir) if p.endswith(".json")]
        assert artifacts
        with open(os.path.join(guard_dir, artifacts[-1]), "r", encoding="utf-8") as f:
            artifact = json.load(f)
        assert artifact["parse_error"] == "no guard verdict JSON found"

    def test_guard_interruption_is_marked_in_persisted_decision(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                orch._shutdown_event.set()
                return AgentResult(
                    task_id=self.task_id,
                    status="KILLED",
                    error="terminated by shutdown",
                    output_text="partial output",
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is True
        task = ms.get_task("t1")
        assert task["status"] == "COMPLETED"
        assert int(task.get("last_redo_guard_at_count", 0) or 0) == 0
        with open(os.path.join(orch.mission_dir, "audit.jsonl"), "r", encoding="utf-8") as f:
            events = [json.loads(line) for line in f if line.strip()]
        reviews = [e for e in events if e.get("event") == "redo_guard_review"]
        assert reviews[-1]["parse_error"] == "interrupted_by_shutdown"
        guard_dir = os.path.join(orch.mission_dir, "guard")
        artifacts = [p for p in os.listdir(guard_dir) if p.endswith(".json")]
        assert artifacts
        with open(os.path.join(guard_dir, artifacts[-1]), "r", encoding="utf-8") as f:
            artifact = json.load(f)
        assert artifact["parse_error"] == "interrupted_by_shutdown"

    def test_guard_framework_bug_stops_mission_and_marks_task_failed(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=10)

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "ABORT",
                        "classification": "framework_bug",
                        "confidence": 0.95,
                        "summary": "AUDITING is restored to COMPLETED repeatedly",
                        "evidence": [
                            "audit.jsonl: same audit_no_output_retry repeats",
                            "mission.json: task stuck at redo_count 11",
                        ],
                        "recommended_fix": "fix audit retry state transition",
                        "should_abort_all": True,
                    }),
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 11, audit_result)

        task = ms.get_task("t1")
        stop_path = os.path.join(orch.mission_dir, "redo-guard-stop.json")
        assert stopped is True
        assert orch._shutdown_event.is_set()
        assert task["status"] == "FAILED"
        assert os.path.isfile(stop_path)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["decision"]["classification"] == "framework_bug"

    def test_guard_rate_limit_triggers_global_cooldown(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING", redo_count=6)

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                return AgentResult(
                    task_id=self.task_id,
                    status="ERROR",
                    error="rate limit",
                    is_rate_limited=True,
                    rate_limit_message="rate limit exceeded; retry in 1 hour",
                )

        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)
        audit_result = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            feedback="same failure", issues=["same failure"])

        stopped = orch._maybe_run_redo_guard("t1", 7, audit_result)

        assert stopped is True
        assert orch._shutdown_event.is_set()
        assert orch._rate_limit_triggered is True
        assert ms.get_task("t1")["status"] == "RATE_LIMITED"
        assert int(ms.get_task("t1").get("last_redo_guard_at_count", 0) or 0) == 0
        assert os.path.isfile(os.path.join(orch.mission_dir, "rate-limit-stop.json"))
        assert os.path.isdir(os.path.join(orch.mission_dir, "guard"))

    def test_audit_task_guard_abort_skips_normal_redo(
            self, tmp_path, monkeypatch, fake_agent_runner_class):
        import orchestrator as orch_mod

        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED", redo_count=10)

        def fake_audit_task(self, task_id, **kwargs):
            return AuditResult(
                task_id=task_id, passed=False, verdict="FAIL",
                feedback="same checker feedback", issues=["same checker feedback"])

        def fail_if_called(self, task_id, audit_result, already_appended=False):
            raise AssertionError("normal redo should be skipped after guard abort")

        class FakeGuardRunner(fake_agent_runner_class):
            def run(self):
                return AgentResult(
                    task_id=self.task_id,
                    status="SUCCESS",
                    output_text=json.dumps({
                        "verdict": "ABORT",
                        "classification": "redo_dead_loop",
                        "confidence": 0.91,
                        "summary": "checker feedback repeats with no change",
                        "evidence": ["tasks/t1/attempts_index.md: same issue repeated"],
                        "recommended_fix": "split task or fix feedback generation",
                        "should_abort_all": True,
                    }),
                )

        monkeypatch.setattr(Auditor, "audit_task", fake_audit_task)
        monkeypatch.setattr(Auditor, "handle_audit_failure", fail_if_called)
        monkeypatch.setattr(orch_mod, "AgentRunner", FakeGuardRunner)

        orch._audit_task("t1")

        task = ms.get_task("t1")
        assert task["status"] == "FAILED"
        assert os.path.isfile(os.path.join(orch.mission_dir, "redo-guard-stop.json"))

    def test_clear_redo_guard_removes_stop_and_resets_source_task(
            self, tmp_path, capsys):
        orch, ms = _make_orchestrator(tmp_path, {"windowed": False})
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="FAILED",
                       error="Redo guard stopped mission: framework_bug (bad loop)")
        stop_path = os.path.join(orch.mission_dir, "redo-guard-stop.json")
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({"source_task_id": "t1"}, f)
        guard_dir = os.path.join(orch.mission_dir, "guard")
        os.makedirs(guard_dir, exist_ok=True)
        with open(os.path.join(guard_dir, "orphan.tmp"), "w", encoding="utf-8") as f:
            f.write("stale")

        orch._phase_clear_redo_guard()

        output = json.loads(capsys.readouterr().out)
        task = ms.get_task("t1")
        assert output["status"] == "cleared"
        assert output["source_task_reset"] is True
        assert output["tmp_removed"] == 1
        assert task["status"] == "PENDING"
        assert not os.path.exists(stop_path)
        assert not os.path.exists(os.path.join(guard_dir, "orphan.tmp"))


class TestRedoGuardMonitor:
    def test_monitor_renders_running_guard_heartbeat(self, tmp_path):
        from monitor import render_table

        orch, ms = _make_orchestrator(tmp_path)
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        guard_dir = os.path.join(orch.mission_dir, "guard")
        os.makedirs(guard_dir, exist_ok=True)
        with open(os.path.join(guard_dir, "t1-redo-guard-7-heartbeat.json"), "w", encoding="utf-8") as f:
            json.dump({"turn": 3, "elapsed_sec": 12, "last_tool": "Read"}, f)

        table, all_done = render_table(orch.mission_dir)

        assert "[REDO GUARD] running" in table
        assert "t1-redo-guard-7" in table
        assert all_done is False

    def test_monitor_renders_guard_stop_banner(self, tmp_path):
        from monitor import render_table

        orch, _ms = _make_orchestrator(tmp_path)
        stop_path = os.path.join(orch.mission_dir, "redo-guard-stop.json")
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({
                "source_task_id": "t1",
                "message": "guard stopped mission",
                "decision": {
                    "classification": "redo_dead_loop",
                    "artifact_path": os.path.join(orch.mission_dir, "guard", "x.json"),
                },
            }, f)

        table, all_done = render_table(orch.mission_dir)

        assert "[REDO GUARD]" in table
        assert "redo_dead_loop" in table
        assert all_done is True
