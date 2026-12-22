# -*- coding: utf-8 -*-
"""Tests for Tier 5 model upgrade (sonnet→opus) escalation path.

Covers:
- state_manager.effective_attempt_for_escalation / should_upgrade_tier
- orchestrator._resolve_tier honoring model_tier_override
- auditor.maybe_upgrade_tier side effects
- handle_audit_failure upgrade branch
"""

import json
import os

import pytest

from auditor import Auditor, AuditResult
from state_manager import (
    MissionState,
    effective_attempt_for_escalation,
    resolve_role_model_effort,
    should_upgrade_tier,
)


DEFAULT_TIERS = {
    "tiers": {
        "worker": {"model": "claude-sonnet-4-6", "effort": "high"},
        "advanced": {"model": "claude-opus-4-6", "effort": "xhigh"},
    },
    "role_tier": {
        "worker": "worker",
        "audit": "worker",
        "summarize": "worker",
    },
    "escalation_upgrade_at": 30,
}


# ---------------------------------------------------------------------------
# effective_attempt_for_escalation / should_upgrade_tier
# ---------------------------------------------------------------------------


class TestEffectiveAttempt:
    def test_no_task(self):
        assert effective_attempt_for_escalation(None, 42) == 42

    def test_no_upgrade(self):
        task = {"upgrade_attempt_base": 0}
        assert effective_attempt_for_escalation(task, 5) == 5

    def test_missing_key(self):
        assert effective_attempt_for_escalation({}, 7) == 7

    def test_after_upgrade_first_run(self):
        """升档后第一次 retry (attempt=31, base=30) 应回落到 effective=1。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 31) == 1

    def test_after_upgrade_deeper(self):
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 40) == 10

    def test_floor_at_one(self):
        """attempt 小于 base 时（理论不该出现）不返回 0/负数。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 30) == 1


class TestShouldUpgradeTier:
    def test_no_task(self):
        assert should_upgrade_tier(None, 30, DEFAULT_TIERS) is False

    def test_threshold_zero_disables(self):
        cfg = {"escalation_upgrade_at": 0}
        assert should_upgrade_tier({}, 100, cfg) is False

    def test_already_upgraded(self):
        task = {"model_tier_override": "advanced"}
        assert should_upgrade_tier(task, 100, DEFAULT_TIERS) is False

    def test_below_threshold(self):
        assert should_upgrade_tier({}, 29, DEFAULT_TIERS) is False

    def test_at_threshold(self):
        assert should_upgrade_tier({}, 30, DEFAULT_TIERS) is True

    def test_above_threshold(self):
        assert should_upgrade_tier({}, 100, DEFAULT_TIERS) is True


# ---------------------------------------------------------------------------
# resolve_role_model_effort baseline (sanity: default worker = sonnet)
# ---------------------------------------------------------------------------


class TestTierResolveBaseline:
    def test_default_worker_tier(self):
        model, effort, tier = resolve_role_model_effort(DEFAULT_TIERS, "worker")
        assert model == "claude-sonnet-4-6"
        assert effort == "high"
        assert tier == "worker"

    def test_default_audit_tier(self):
        model, effort, tier = resolve_role_model_effort(DEFAULT_TIERS, "audit")
        assert model == "claude-sonnet-4-6"
        assert effort == "high"
        assert tier == "worker"


# ---------------------------------------------------------------------------
# Orchestrator._resolve_tier honors model_tier_override
# ---------------------------------------------------------------------------


def _setup_state_with_task(tmp_mission_dir):
    ms = MissionState(tmp_mission_dir)
    ms.init_mission(work_dir="/test", config=DEFAULT_TIERS)
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "T1"}])
    ms.advance_phase("EXECUTING")
    # 创建 iron-rules.md 满足新校验（缺失/空时 audit_task 直接 ERROR）
    acc_dir = os.path.join(tmp_mission_dir, "acceptance")
    os.makedirs(acc_dir, exist_ok=True)
    ir_path = os.path.join(acc_dir, "iron-rules.md")
    if not os.path.isfile(ir_path):
        with open(ir_path, "w", encoding="utf-8") as _f:
            _f.write("# 铁律\n\n1. 不许偷懒\n")
    return ms


class TestResolveTierOverride:
    def test_no_override_returns_default(self, tmp_mission_dir):
        from orchestrator import MissionOrchestrator

        ms = _setup_state_with_task(tmp_mission_dir)
        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = dict(DEFAULT_TIERS)
        orch._log = lambda _msg: None

        model, effort, tier = orch._resolve_tier("worker", task_id="t1")
        assert model == "claude-sonnet-4-6"
        assert tier == "worker"

    def test_override_advanced_promotes_worker(self, tmp_mission_dir):
        from orchestrator import MissionOrchestrator

        ms = _setup_state_with_task(tmp_mission_dir)
        ms.update_task("t1", model_tier_override="advanced")
        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = dict(DEFAULT_TIERS)
        orch._log = lambda _msg: None

        model, effort, tier = orch._resolve_tier("worker", task_id="t1")
        assert model == "claude-opus-4-6"
        assert effort == "xhigh"
        assert tier == "advanced"

    def test_override_does_not_affect_audit_role(self, tmp_mission_dir):
        """override 只应用于 worker 角色，audit 仍走默认 worker tier（不受 worker 的 override 影响）。"""
        from orchestrator import MissionOrchestrator

        ms = _setup_state_with_task(tmp_mission_dir)
        ms.update_task("t1", model_tier_override="advanced")
        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = dict(DEFAULT_TIERS)
        orch._log = lambda _msg: None

        # audit 角色不受 worker override 影响，保持自身默认 tier（worker）
        model, effort, tier = orch._resolve_tier("audit", task_id="t1")
        assert tier == "worker"

    def test_unknown_override_falls_back(self, tmp_mission_dir):
        """override 指向未定义的 tier 名时回落到默认。"""
        from orchestrator import MissionOrchestrator

        ms = _setup_state_with_task(tmp_mission_dir)
        ms.update_task("t1", model_tier_override="nonexistent")
        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = dict(DEFAULT_TIERS)
        logs = []
        orch._log = logs.append

        model, effort, tier = orch._resolve_tier("worker", task_id="t1")
        assert tier == "worker"  # 回落默认
        assert any("model_tier_override" in line for line in logs)


# ---------------------------------------------------------------------------
# Auditor.maybe_upgrade_tier
# ---------------------------------------------------------------------------


class TestMaybeUpgradeTier:
    def _setup(self, tmp_mission_dir, config=None):
        cfg = dict(DEFAULT_TIERS)
        if config:
            cfg.update(config)
        ms = _setup_state_with_task(tmp_mission_dir)
        # 重写 config 以便传给 Auditor
        auditor = Auditor(tmp_mission_dir, ms, cfg)
        return ms, auditor

    def test_below_threshold_no_upgrade(self, tmp_mission_dir):
        ms, auditor = self._setup(tmp_mission_dir)
        assert auditor.maybe_upgrade_tier("t1", next_attempt=29) is False
        t1 = ms.get_task("t1")
        assert t1.get("model_tier_override") in (None, "")

    def test_at_threshold_upgrades(self, tmp_mission_dir):
        ms, auditor = self._setup(tmp_mission_dir)
        # 准备 context.md
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        ctx_path = os.path.join(task_dir, "context.md")
        with open(ctx_path, "w", encoding="utf-8") as f:
            f.write("# 原始任务\n\n做点什么")

        assert auditor.maybe_upgrade_tier("t1", next_attempt=30) is True
        t1 = ms.get_task("t1")
        assert t1["model_tier_override"] == "advanced"
        assert t1["upgrade_attempt_base"] == 29  # next_attempt - 1

    def test_upgrade_is_one_shot(self, tmp_mission_dir):
        ms, auditor = self._setup(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        ctx_path = os.path.join(task_dir, "context.md")
        with open(ctx_path, "w", encoding="utf-8") as f:
            f.write("# 原始任务")

        assert auditor.maybe_upgrade_tier("t1", next_attempt=30) is True
        # 第二次调用不再触发
        assert auditor.maybe_upgrade_tier("t1", next_attempt=60) is False

    def test_upgrade_rewrites_context(self, tmp_mission_dir):
        ms, auditor = self._setup(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        ctx_path = os.path.join(task_dir, "context.md")
        original = "# 原始任务\n\n做点什么"
        with open(ctx_path, "w", encoding="utf-8") as f:
            f.write(original + "\n\n---\n\n## 上次审计反馈\n\n旧反馈")

        auditor.maybe_upgrade_tier("t1", next_attempt=30)

        # 新架构：升级指令写入 current_feedback.md（context.md 冻结不变）
        fb_path = os.path.join(task_dir, "current_feedback.md")
        assert os.path.isfile(fb_path)
        with open(fb_path, "r", encoding="utf-8") as f:
            fb_content = f.read()
        assert "升档" in fb_content or "升级指令" in fb_content

    def test_upgrade_logs_event(self, tmp_mission_dir):
        ms, auditor = self._setup(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        ctx_path = os.path.join(task_dir, "context.md")
        with open(ctx_path, "w", encoding="utf-8") as f:
            f.write("# 原始任务")

        auditor.maybe_upgrade_tier("t1", next_attempt=30)

        audit_log = os.path.join(tmp_mission_dir, "audit.jsonl")
        assert os.path.isfile(audit_log)
        with open(audit_log, "r", encoding="utf-8") as f:
            lines = [json.loads(ln) for ln in f if ln.strip()]
        upgrade_events = [ln for ln in lines if ln.get("event") == "tier_upgrade"]
        assert len(upgrade_events) == 1
        assert upgrade_events[0]["task_id"] == "t1"
        assert upgrade_events[0]["new_tier"] == "advanced"


# ---------------------------------------------------------------------------
# handle_audit_failure wires maybe_upgrade_tier correctly
# ---------------------------------------------------------------------------


class TestHandleAuditFailureUpgrade:
    def _setup(self, tmp_mission_dir, attempt):
        ms = _setup_state_with_task(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        ctx_path = os.path.join(task_dir, "context.md")
        with open(ctx_path, "w", encoding="utf-8") as f:
            f.write("# 原始任务\n\n做点什么")
        # 推到 COMPLETED → AUDITING → AUDIT_FAIL（合法状态机路径）
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="AUDIT_FAIL", attempt=attempt)

        auditor = Auditor(tmp_mission_dir, ms, DEFAULT_TIERS)
        ar = AuditResult(task_id="t1", passed=False, verdict="FAIL",
                         feedback="不行", issues=["问题"])
        return ms, auditor, ar

    def test_upgrade_preempts_nuclear(self, tmp_mission_dir):
        """attempt=29 → new=30，应触发升档而不是 nuclear（虽然 30 也 >= nuclear 默认 100，
        但本用例把 nuclear 保持默认 100，30 命中 upgrade_at=30 优先级最高）。"""
        ms, auditor, ar = self._setup(tmp_mission_dir, attempt=29)
        auditor.handle_audit_failure("t1", ar)

        t1 = ms.get_task("t1")
        assert t1["model_tier_override"] == "advanced"
        assert t1["attempt"] == 30
        assert t1["upgrade_attempt_base"] == 29
        assert t1["status"] == "PENDING"
        assert t1["session_id"] is None  # 升档必清 session

    def test_audit_last_retry_tier_upgrades(self, tmp_mission_dir, monkeypatch,
                                             fake_agent_runner_class):
        """M3: audit 默认 worker tier（sonnet），达到 max_audit_retries 阈值时应升档到 advanced（opus）。
        6.12: 重构为 FakeAgentRunner 继承式，防止 AgentRunner.__init__ 新增字段时静默跳过。
        """
        FakeAgentRunner = fake_agent_runner_class
        from agent_runner import AgentResult as AR

        cfg = dict(DEFAULT_TIERS)  # audit 默认已是 worker tier
        cfg["max_audit_retries"] = 3

        ms = _setup_state_with_task(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        # audit_task 需要 result.md 存在
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("# 结果")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        # 已重试 2 次，现在是第 3 次（即 retry_count=2，最后一次 == max-1）
        ms.update_task("t1", audit_retry_count=2)

        class _FakeRunner(FakeAgentRunner):
            def run(self):
                return AR(task_id=self.task_id, status="SUCCESS",
                          output_text="VERDICT: PASS")

        instances = []

        original_new = _FakeRunner.__init__

        def _capturing_new(self_r, **kwargs):
            original_new(self_r, **kwargs)
            instances.append(self_r)

        _FakeRunner.__init__ = _capturing_new

        import auditor as _auditor_mod
        monkeypatch.setattr(_auditor_mod, "AgentRunner", _FakeRunner)

        auditor = Auditor(tmp_mission_dir, ms, cfg)
        auditor.audit_task("t1")

        assert len(instances) == 1
        captured = instances[0]._init_kwargs
        assert captured["tier"] == "advanced"
        assert captured["model"] == "claude-opus-4-6"
        assert captured["effort"] == "xhigh"

        # audit.jsonl 应记录升档事件
        audit_log = os.path.join(tmp_mission_dir, "audit.jsonl")
        assert os.path.isfile(audit_log)
        with open(audit_log, "r", encoding="utf-8") as f:
            events = [json.loads(ln) for ln in f if ln.strip()]
        upgrades = [e for e in events if e.get("event") == "audit_tier_upgrade"]
        assert len(upgrades) == 1
        assert upgrades[0]["from_tier"] == "worker"
        assert upgrades[0]["to_tier"] == "advanced"

    def test_audit_no_upgrade_when_already_advanced(self, tmp_mission_dir, monkeypatch,
                                                     fake_agent_runner_class):
        """audit 已显式设为 advanced 时，不应再触发升档事件。
        6.12: 重构为 FakeAgentRunner 继承式，防止 AgentRunner.__init__ 新增字段时静默跳过。
        """
        FakeAgentRunner = fake_agent_runner_class
        from agent_runner import AgentResult as AR

        cfg = dict(DEFAULT_TIERS)
        cfg["role_tier"] = {"worker": "worker", "audit": "advanced", "summarize": "worker"}
        cfg["max_audit_retries"] = 3

        ms = _setup_state_with_task(tmp_mission_dir)
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("# 结果")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", audit_retry_count=2)

        class _FakeRunner(FakeAgentRunner):
            def run(self):
                return AR(task_id=self.task_id, status="SUCCESS",
                          output_text="VERDICT: PASS")

        instances = []

        original_new = _FakeRunner.__init__

        def _capturing_new(self_r, **kwargs):
            original_new(self_r, **kwargs)
            instances.append(self_r)

        _FakeRunner.__init__ = _capturing_new

        import auditor as _auditor_mod
        monkeypatch.setattr(_auditor_mod, "AgentRunner", _FakeRunner)

        auditor = Auditor(tmp_mission_dir, ms, cfg)
        auditor.audit_task("t1")

        assert len(instances) == 1
        captured = instances[0]._init_kwargs
        assert captured["tier"] == "advanced"  # 本来就是 advanced

        audit_log = os.path.join(tmp_mission_dir, "audit.jsonl")
        if os.path.isfile(audit_log):
            with open(audit_log, "r", encoding="utf-8") as f:
                events = [json.loads(ln) for ln in f if ln.strip()]
            upgrades = [e for e in events if e.get("event") == "audit_tier_upgrade"]
            assert len(upgrades) == 0  # 没触发升档事件

    def test_post_upgrade_uses_effective_attempt(self, tmp_mission_dir):
        """升档后 attempt=31（effective=1），不应触发任何硬重置分支。"""
        ms, auditor, ar = self._setup(tmp_mission_dir, attempt=30)
        ms.update_task("t1", model_tier_override="advanced",
                       upgrade_attempt_base=29)

        auditor.handle_audit_failure("t1", ar)

        t1 = ms.get_task("t1")
        # effective = 31 - 29 = 2，属于 none / warn 边界（warn_at=10 默认），应走正常 redo
        assert t1["attempt"] == 31
        assert t1["status"] == "PENDING"
        # 没有再次触发升档，override 保持不变
        assert t1["model_tier_override"] == "advanced"
