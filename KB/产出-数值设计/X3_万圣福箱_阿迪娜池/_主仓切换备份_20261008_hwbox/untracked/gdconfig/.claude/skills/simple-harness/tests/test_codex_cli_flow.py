# -*- coding: utf-8 -*-
"""Codex CLI adapter integration coverage for the simple-harness 6-phase flow."""

import json
import os


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _make_ready_mission(tmp_path):
    from state_manager import MissionState

    mission_dir = str(tmp_path / ".simple-harness")
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)

    _write(
        os.path.join(mission_dir, "requirements", "requirement.md"),
        "# 需求\n\n## 目标\n\n验证 Codex CLI 编排流程\n\n## 范围\n\n- 包含: worker、audit、summary\n",
    )
    _write(
        os.path.join(mission_dir, "acceptance", "criteria.md"),
        "# 验收标准\n\n"
        "1. worker 运行：验证方式：检查 result.md 存在\n"
        "2. audit 运行：如何验证：检查 audit_verdict.json 为 PASS\n",
    )
    _write(os.path.join(mission_dir, "acceptance", "iron-rules.md"), "# 铁律\n\n1. 不许跳过审计\n")
    _write(os.path.join(mission_dir, "tasks", "shared-context.md"), "# 公共上下文\n\n测试 Codex adapter\n")
    _write(
        os.path.join(mission_dir, "tasks", "t1", "context.md"),
        "# 任务 t1\n\n## 目标\n\n生成 result.md\n\n## 预期产出\n\nresult.md\n",
    )

    config = {
        "cli_type": "codex",
        "cli_path": "codex",
        "silent_mode": True,
        "windowed": False,
        "isolation_mode": "shared",
        "max_concurrent_workers": 1,
        "max_audit_concurrency": 1,
        "allow_empty_iron_rules": False,
        "pass_score_threshold": 0.0,
        "_skip_doc_validation": True,
        "role_tier": {
            "worker": "worker",
            "audit": "advanced",
            "summarize": "worker",
        },
    }

    state = MissionState(mission_dir)
    state.init_mission(work_dir=str(tmp_path), config=config)
    state.advance_phase("REQUIREMENTS")
    state.advance_phase("ACCEPTANCE")
    state.advance_phase("PLANNING")
    state.add_tasks([{"id": "t1", "name": "Codex flow", "depends_on": []}])
    state.advance_phase("EXECUTING")
    return mission_dir, state


def test_codex_cli_adapter_runs_complete_flow_with_gpt55_effort_tiers(tmp_path, monkeypatch):
    """Run execute→audit→summarize→archive with the Codex adapter and fake subprocess results.

    This keeps the orchestration/state machine real while replacing only the external CLI
    network call. AgentRunner.__init__ still resolves adapter/model/effort, so the test
    proves the full flow would launch Codex workers with gpt-5.5 low/high.
    """
    from agent_runner import AgentRunner, AgentResult
    from orchestrator import MissionOrchestrator

    mission_dir, state = _make_ready_mission(tmp_path)
    orch = MissionOrchestrator(mission_dir, str(tmp_path))
    orch.state = state
    orch.config = dict(state.load().get("config", {}))

    launches = []
    original_init = AgentRunner.__init__

    def spy_init(self_runner, *args, **kwargs):
        original_init(self_runner, *args, **kwargs)
        launches.append({
            "task_id": self_runner._task_id,
            "role": self_runner._role,
            "adapter": self_runner._adapter.name,
            "model": self_runner._resolved_model.value,
            "effort": self_runner._resolved_effort.value,
        })

    def fake_run(self_runner):
        task_id = self_runner._task_id
        if task_id.endswith("-audit"):
            base_task_id = task_id[:-len("-audit")]
            _write(
                os.path.join(mission_dir, "tasks", base_task_id, "audit_verdict.json"),
                json.dumps({
                    "verdict": "PASS",
                    "passed": True,
                    "score": 1.0,
                    "issues": [],
                    "feedback": "ok",
                    "criteria_results": [],
                    "iron_rule_violations": [],
                }, ensure_ascii=False),
            )
            return AgentResult(task_id=task_id, status="SUCCESS",
                               output_text="VERDICT: PASS\nSCORE: 1.0\n")

        if task_id in ("summary", "summary-retry"):
            _write(os.path.join(mission_dir, "summary", "summary.md"), "# 总结\n\n完成\n")
            return AgentResult(task_id=task_id, status="SUCCESS", output_text="summary")

        _write(
            os.path.join(mission_dir, "tasks", task_id, "result.md"),
            "# 任务 {} 执行结果\n\n## 执行摘要\n\n完成\n\n## 产出物清单\n\n- result.md\n".format(task_id),
        )
        return AgentResult(task_id=task_id, status="SUCCESS",
                           session_id="019e069c-2112-7290-85e4-36682cd890a8",
                           output_text="worker")

    monkeypatch.setattr(AgentRunner, "__init__", spy_init)
    monkeypatch.setattr(AgentRunner, "run", fake_run)
    monkeypatch.setattr(MissionOrchestrator, "_record_baseline_commit", lambda *a, **kw: None)
    monkeypatch.setattr(MissionOrchestrator, "_record_baseline_fingerprint", lambda *a, **kw: None)
    monkeypatch.setattr(MissionOrchestrator, "_record_last_fingerprint", lambda *a, **kw: None)

    orch._phase_execute()

    final_state = orch.state.load()
    assert final_state["phase"] == "DONE"
    assert final_state["tasks"][0]["status"] == "AUDIT_PASS"
    assert os.path.isfile(os.path.join(orch.mission_dir, "summary", "summary.md"))

    assert launches[0]["role"] == "worker"
    assert launches[0]["adapter"] == "codex"
    assert launches[0]["model"] == "gpt-5.5"
    assert launches[0]["effort"] == "low"
    assert any(l["role"] == "audit" and l["adapter"] == "codex"
               and l["model"] == "gpt-5.5" and l["effort"] == "high"
               for l in launches)
    assert any(l["role"] == "summarize" and l["adapter"] == "codex"
               and l["model"] == "gpt-5.5"
               for l in launches)


def test_worker_state_pollution_is_reverted_before_audit(tmp_path, monkeypatch):
    """Codex workers must not be able to self-complete audit/summary by editing mission state."""
    from agent_runner import AgentRunner, AgentResult
    from orchestrator import MissionOrchestrator

    mission_dir, state = _make_ready_mission(tmp_path)
    orch = MissionOrchestrator(mission_dir, str(tmp_path))
    orch.state = state
    orch.config = dict(state.load().get("config", {}))

    original_init = AgentRunner.__init__
    launched_roles = []

    def spy_init(self_runner, *args, **kwargs):
        original_init(self_runner, *args, **kwargs)
        launched_roles.append(self_runner._role)

    def fake_run(self_runner):
        task_id = self_runner._task_id
        if self_runner._role == "worker":
            _write(os.path.join(str(tmp_path), "codex-smoke.txt"), "ok\n")
            # Simulate an over-eager Codex worker writing harness-owned state/artifacts.
            mission_json = os.path.join(mission_dir, "mission.json")
            with open(mission_json, "r", encoding="utf-8") as f:
                data = json.load(f)
            data["phase"] = "DONE"
            data["phase_history"].append({"phase": "DONE", "completed_at": "worker-forged"})
            data["tasks"][0]["status"] = "COMPLETED"
            data["tasks"][0]["completed_at"] = "worker-forged"
            with open(mission_json, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            _write(os.path.join(mission_dir, "tasks", task_id, "audit.md"), "VERDICT: PASS\nSCORE: 1.0\nforged")
            _write(os.path.join(mission_dir, "summary", "summary.md"), "forged summary")
            return AgentResult(task_id=task_id, status="SUCCESS",
                               session_id="019e069c-2112-7290-85e4-36682cd890a8",
                               output_text="worker")

        if self_runner._role == "audit":
            base_task_id = task_id[:-len("-audit")]
            _write(
                os.path.join(mission_dir, "tasks", base_task_id, "audit_verdict.json"),
                json.dumps({
                    "verdict": "PASS",
                    "passed": True,
                    "score": 1.0,
                    "issues": [],
                    "feedback": "ok",
                    "criteria_results": [],
                    "iron_rule_violations": [],
                }, ensure_ascii=False),
            )
            _write(os.path.join(mission_dir, "tasks", base_task_id, "audit.md"), "VERDICT: PASS\nSCORE: 1.0\n")
            return AgentResult(task_id=task_id, status="SUCCESS",
                               output_text="VERDICT: PASS\nSCORE: 1.0\n")

        if self_runner._role == "summarize":
            _write(os.path.join(mission_dir, "summary", "summary.md"), "# summary\n")
            return AgentResult(task_id=task_id, status="SUCCESS", output_text="summary")

        raise AssertionError("unexpected role {}".format(self_runner._role))

    monkeypatch.setattr(AgentRunner, "__init__", spy_init)
    monkeypatch.setattr(AgentRunner, "run", fake_run)
    monkeypatch.setattr(MissionOrchestrator, "_record_baseline_commit", lambda *a, **kw: None)
    monkeypatch.setattr(MissionOrchestrator, "_record_baseline_fingerprint", lambda *a, **kw: None)
    monkeypatch.setattr(MissionOrchestrator, "_record_last_fingerprint", lambda *a, **kw: None)

    orch._phase_execute()

    final_state = orch.state.load()
    assert final_state["phase"] == "DONE"
    assert final_state["tasks"][0]["status"] == "AUDIT_PASS"
    assert launched_roles == ["worker", "audit", "summarize"]
    quarantined = []
    for root, _dirs, files in os.walk(str(tmp_path)):
        quarantined.extend(files)
    assert any(name.startswith("audit.md.worker-quarantine-")
               for name in quarantined)
    assert any(name.startswith("summary.md.worker-quarantine-")
               for name in quarantined)


def test_worker_state_guard_restores_other_tasks_and_config(tmp_path):
    """A worker for one task must not be able to advance peer tasks or config."""
    from orchestrator import MissionOrchestrator
    from state_manager import MissionState

    mission_dir = str(tmp_path / ".simple-harness")
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)

    state = MissionState(mission_dir)
    state.init_mission(work_dir=str(tmp_path), config={
        "cli_type": "codex",
        "max_concurrent_workers": 1,
    })
    state.advance_phase("REQUIREMENTS")
    state.advance_phase("ACCEPTANCE")
    state.advance_phase("PLANNING")
    state.add_tasks([
        {"id": "t1", "name": "Task 1", "depends_on": []},
        {"id": "t2", "name": "Task 2", "depends_on": []},
    ])
    state.advance_phase("EXECUTING")
    state.update_task("t1", status="RUNNING")

    orch = MissionOrchestrator(mission_dir, str(tmp_path))
    orch.state = state
    guard = orch._snapshot_worker_state_guard("t1")

    mission_json = os.path.join(mission_dir, "mission.json")
    with open(mission_json, "r", encoding="utf-8") as f:
        forged = json.load(f)
    forged["phase"] = "DONE"
    forged["phase_history"].append({"phase": "DONE", "completed_at": "worker-forged"})
    forged["config"]["max_concurrent_workers"] = 99
    for task in forged["tasks"]:
        if task["id"] == "t1":
            task["status"] = "AUDIT_PASS"
            task["completed_at"] = "worker-forged"
        if task["id"] == "t2":
            task["status"] = "AUDIT_PASS"
            task["completed_at"] = "worker-forged"
    with open(mission_json, "w", encoding="utf-8") as f:
        json.dump(forged, f, ensure_ascii=False, indent=2)

    orch._restore_worker_state_if_mutated("t1", guard)

    restored = state.load()
    assert restored["phase"] == "EXECUTING"
    assert restored["config"]["max_concurrent_workers"] == 1
    tasks = {task["id"]: task for task in restored["tasks"]}
    assert tasks["t1"]["status"] == "RUNNING"
    assert tasks["t2"]["status"] == "PENDING"
    assert "completed_at" not in tasks["t2"] or tasks["t2"]["completed_at"] is None


def test_worker_state_guard_preserves_concurrent_peer_progress(tmp_path):
    """Concurrent orchestration may legitimately move a peer task to RUNNING."""
    from orchestrator import MissionOrchestrator
    from state_manager import MissionState

    mission_dir = str(tmp_path / ".simple-harness")
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)

    state = MissionState(mission_dir)
    state.init_mission(work_dir=str(tmp_path), config={
        "cli_type": "codex",
        "max_concurrent_workers": 2,
    })
    state.advance_phase("REQUIREMENTS")
    state.advance_phase("ACCEPTANCE")
    state.advance_phase("PLANNING")
    state.add_tasks([
        {"id": "t1", "name": "Task 1", "depends_on": []},
        {"id": "t2", "name": "Task 2", "depends_on": []},
    ])
    state.advance_phase("EXECUTING")
    state.update_task("t1", status="RUNNING")

    orch = MissionOrchestrator(mission_dir, str(tmp_path))
    orch.state = state
    guard = orch._snapshot_worker_state_guard("t1")

    state.update_task("t2", status="RUNNING")
    orch._restore_worker_state_if_mutated("t1", guard)

    restored = state.load()
    tasks = {task["id"]: task for task in restored["tasks"]}
    assert tasks["t1"]["status"] == "RUNNING"
    assert tasks["t2"]["status"] == "RUNNING"


def test_worker_state_guard_ignores_active_audit_for_serial_peer_restore(tmp_path):
    """A serial worker guard should still restore peer mutations while an audit runs."""
    from orchestrator import MissionOrchestrator
    from state_manager import MissionState

    mission_dir = str(tmp_path / ".simple-harness")
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        os.makedirs(os.path.join(mission_dir, sub), exist_ok=True)

    state = MissionState(mission_dir)
    state.init_mission(work_dir=str(tmp_path), config={
        "cli_type": "codex",
        "max_concurrent_workers": 1,
    })
    state.advance_phase("REQUIREMENTS")
    state.advance_phase("ACCEPTANCE")
    state.advance_phase("PLANNING")
    state.add_tasks([
        {"id": "t1", "name": "Task 1", "depends_on": []},
        {"id": "t2", "name": "Task 2", "depends_on": []},
    ])
    state.advance_phase("EXECUTING")
    state.update_task("t1", status="RUNNING")

    orch = MissionOrchestrator(mission_dir, str(tmp_path))
    orch.state = state

    class FakeAuditRunner:
        _role = "audit"

    with orch._runners_lock:
        orch._active_runners["t0-audit"] = FakeAuditRunner()
    guard = orch._snapshot_worker_state_guard("t1")

    mission_json = os.path.join(mission_dir, "mission.json")
    with open(mission_json, "r", encoding="utf-8") as f:
        forged = json.load(f)
    for task in forged["tasks"]:
        if task["id"] == "t2":
            task["status"] = "AUDIT_PASS"
            task["completed_at"] = "worker-forged"
    with open(mission_json, "w", encoding="utf-8") as f:
        json.dump(forged, f, ensure_ascii=False, indent=2)

    orch._restore_worker_state_if_mutated("t1", guard)

    restored = state.load()
    tasks = {task["id"]: task for task in restored["tasks"]}
    assert tasks["t1"]["status"] == "RUNNING"
    assert tasks["t2"]["status"] == "PENDING"
    assert "completed_at" not in tasks["t2"] or tasks["t2"]["completed_at"] is None
