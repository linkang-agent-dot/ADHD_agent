# -*- coding: utf-8 -*-
"""Tests for escalation tier logic.

Covers:
  - effective_attempt_for_escalation: 升档后从 1 重新计数
  - should_upgrade_tier: 各条件分支
  - get_escalation_level: Tier 1-4 各自在正确的 attempt 数触发
  - test_tier5_actual_model_param_is_opus: 6.6 tier5 升档后 --model opus 端到端集成
"""

import json
import os

import pytest

from auditor import get_escalation_level, Auditor
from state_manager import (
    DEFAULT_CONFIG,
    MissionState,
    effective_attempt_for_escalation,
    should_upgrade_tier,
)


# ---------------------------------------------------------------------------
# get_escalation_level — Tier 1-4 触发边界
# ---------------------------------------------------------------------------

# 使用 DEFAULT_CONFIG 的默认阈值:
#   warn_at=10, reset_at=20, deep_reset_at=50, nuclear_at=100

class TestGetEscalationLevelTiers:
    """Tier 1-4 各自在正确的 attempt 数触发。"""

    def test_tier0_none_below_warn(self):
        """attempt < warn_at → none"""
        assert get_escalation_level(1, DEFAULT_CONFIG) == "none"
        assert get_escalation_level(9, DEFAULT_CONFIG) == "none"

    def test_tier1_warn_at_threshold(self):
        """attempt == warn_at → warn"""
        assert get_escalation_level(10, DEFAULT_CONFIG) == "warn"

    def test_tier1_warn_above_threshold(self):
        """warn_at <= attempt < reset_at → warn"""
        assert get_escalation_level(15, DEFAULT_CONFIG) == "warn"
        assert get_escalation_level(19, DEFAULT_CONFIG) == "warn"

    def test_tier2_reset_at_threshold(self):
        """attempt == reset_at → reset"""
        assert get_escalation_level(20, DEFAULT_CONFIG) == "reset"

    def test_tier2_reset_above_threshold(self):
        """reset_at <= attempt < deep_reset_at → reset"""
        assert get_escalation_level(30, DEFAULT_CONFIG) == "reset"
        assert get_escalation_level(49, DEFAULT_CONFIG) == "reset"

    def test_tier3_deep_reset_at_threshold(self):
        """attempt == deep_reset_at → deep_reset"""
        assert get_escalation_level(50, DEFAULT_CONFIG) == "deep_reset"

    def test_tier3_deep_reset_above_threshold(self):
        """deep_reset_at <= attempt < nuclear_at → deep_reset"""
        assert get_escalation_level(75, DEFAULT_CONFIG) == "deep_reset"
        assert get_escalation_level(99, DEFAULT_CONFIG) == "deep_reset"

    def test_tier4_nuclear_at_threshold(self):
        """attempt == nuclear_at → nuclear"""
        assert get_escalation_level(100, DEFAULT_CONFIG) == "nuclear"

    def test_tier4_nuclear_above_threshold(self):
        """attempt > nuclear_at → nuclear"""
        assert get_escalation_level(150, DEFAULT_CONFIG) == "nuclear"
        assert get_escalation_level(999, DEFAULT_CONFIG) == "nuclear"

    def test_zero_threshold_disables_tier(self):
        """阈值为 0 时该 tier 不触发。"""
        config = dict(DEFAULT_CONFIG)
        config["escalation_warn_at"] = 0
        config["escalation_reset_at"] = 0
        config["escalation_deep_reset_at"] = 0
        config["escalation_nuclear_at"] = 0
        assert get_escalation_level(999, config) == "none"

    def test_individual_tier_disabled(self):
        """单独禁用某个 tier 时，跳到下一个 tier。"""
        config = dict(DEFAULT_CONFIG)
        config["escalation_warn_at"] = 0  # 禁用 warn
        # attempt=15 应该是 none（warn 被禁用，reset_at=20 未到）
        assert get_escalation_level(15, config) == "none"
        # attempt=20 应该是 reset
        assert get_escalation_level(20, config) == "reset"

    def test_custom_thresholds(self):
        """自定义阈值时各 tier 在正确位置触发。"""
        config = {
            "escalation_warn_at": 5,
            "escalation_reset_at": 10,
            "escalation_deep_reset_at": 15,
            "escalation_nuclear_at": 20,
        }
        assert get_escalation_level(4, config) == "none"
        assert get_escalation_level(5, config) == "warn"
        assert get_escalation_level(9, config) == "warn"
        assert get_escalation_level(10, config) == "reset"
        assert get_escalation_level(14, config) == "reset"
        assert get_escalation_level(15, config) == "deep_reset"
        assert get_escalation_level(19, config) == "deep_reset"
        assert get_escalation_level(20, config) == "nuclear"


# ---------------------------------------------------------------------------
# effective_attempt_for_escalation
# ---------------------------------------------------------------------------

class TestEffectiveAttemptForEscalation:
    """升档后从 1 重新计数；未升档时返回原值。"""

    def test_no_task_returns_original(self):
        """task=None 时返回原始 attempt。"""
        assert effective_attempt_for_escalation(None, 42) == 42

    def test_no_upgrade_base_returns_original(self):
        """upgrade_attempt_base=0（未升档）时返回原始 attempt。"""
        task = {"upgrade_attempt_base": 0}
        assert effective_attempt_for_escalation(task, 5) == 5

    def test_missing_key_returns_original(self):
        """task 中无 upgrade_attempt_base 键时返回原始 attempt。"""
        assert effective_attempt_for_escalation({}, 7) == 7

    def test_after_upgrade_first_run(self):
        """升档后第一次 retry (attempt=31, base=30) → effective=1。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 31) == 1

    def test_after_upgrade_deeper(self):
        """升档后第 10 次 retry (attempt=40, base=30) → effective=10。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 40) == 10

    def test_floor_at_one(self):
        """attempt == base 时（理论不该出现）不返回 0/负数，下限为 1。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 30) == 1

    def test_floor_below_base(self):
        """attempt < base 时也不返回负数，下限为 1。"""
        task = {"upgrade_attempt_base": 30}
        assert effective_attempt_for_escalation(task, 25) == 1

    def test_large_base(self):
        """大 base 值时计算正确。"""
        task = {"upgrade_attempt_base": 100}
        assert effective_attempt_for_escalation(task, 115) == 15

    def test_escalation_level_after_upgrade(self):
        """升档后 effective_attempt 正确映射到 escalation level。
        升档点 base=30，attempt=40 → effective=10 → warn（不是 reset）。"""
        task = {"upgrade_attempt_base": 30}
        effective = effective_attempt_for_escalation(task, 40)
        level = get_escalation_level(effective, DEFAULT_CONFIG)
        assert level == "warn"  # effective=10，刚好触发 warn

    def test_no_escalation_right_after_upgrade(self):
        """升档后第一次 run (effective=1) 应为 none。"""
        task = {"upgrade_attempt_base": 30}
        effective = effective_attempt_for_escalation(task, 31)
        level = get_escalation_level(effective, DEFAULT_CONFIG)
        assert level == "none"  # effective=1，低于 warn_at=10


# ---------------------------------------------------------------------------
# should_upgrade_tier
# ---------------------------------------------------------------------------

class TestShouldUpgradeTier:
    """各条件（未升档+达阈值→True, 已升档→False, 禁用→False）。"""

    def test_no_task_returns_false(self):
        """task=None 时不升档。"""
        assert should_upgrade_tier(None, 30, DEFAULT_CONFIG) is False

    def test_threshold_zero_disables(self):
        """escalation_upgrade_at=0 时不触发升档。"""
        config = {"escalation_upgrade_at": 0}
        assert should_upgrade_tier({}, 100, config) is False

    def test_threshold_missing_disables(self):
        """config 中无 escalation_upgrade_at 时不触发（默认 0）。"""
        assert should_upgrade_tier({}, 100, {}) is False

    def test_already_upgraded_returns_false(self):
        """model_tier_override 已设置时不再升档。"""
        task = {"model_tier_override": "advanced"}
        assert should_upgrade_tier(task, 100, DEFAULT_CONFIG) is False

    def test_already_upgraded_any_value_returns_false(self):
        """model_tier_override 为任意非空值时不升档。"""
        task = {"model_tier_override": "some_other_tier"}
        assert should_upgrade_tier(task, 100, DEFAULT_CONFIG) is False

    def test_below_threshold_returns_false(self):
        """attempt < escalation_upgrade_at 时不升档。

        注：默认 escalation_upgrade_at == 30（铁律：先 sonnet 后 opus，充分尝试再升档）。
        """
        threshold = DEFAULT_CONFIG.get("escalation_upgrade_at", 30)
        assert should_upgrade_tier({}, threshold - 1, DEFAULT_CONFIG) is False

    def test_at_threshold_returns_true(self):
        """attempt == escalation_upgrade_at 时触发升档。"""
        threshold = DEFAULT_CONFIG.get("escalation_upgrade_at", 30)
        assert should_upgrade_tier({}, threshold, DEFAULT_CONFIG) is True

    def test_above_threshold_returns_true(self):
        """attempt > escalation_upgrade_at 时触发升档。"""
        assert should_upgrade_tier({}, 100, DEFAULT_CONFIG) is True

    def test_empty_task_no_override(self):
        """空 task（无 model_tier_override）且达阈值时触发升档。"""
        threshold = DEFAULT_CONFIG.get("escalation_upgrade_at", 30)
        assert should_upgrade_tier({}, threshold, DEFAULT_CONFIG) is True

    def test_none_override_not_treated_as_set(self):
        """model_tier_override=None 不视为已升档。"""
        task = {"model_tier_override": None}
        threshold = DEFAULT_CONFIG.get("escalation_upgrade_at", 30)
        assert should_upgrade_tier(task, threshold, DEFAULT_CONFIG) is True

    def test_empty_string_override_not_treated_as_set(self):
        """model_tier_override='' 不视为已升档（空字符串为 falsy）。"""
        task = {"model_tier_override": ""}
        assert should_upgrade_tier(task, 30, DEFAULT_CONFIG) is True

    def test_custom_threshold(self):
        """自定义阈值时在正确位置触发。"""
        config = {"escalation_upgrade_at": 5}
        assert should_upgrade_tier({}, 4, config) is False
        assert should_upgrade_tier({}, 5, config) is True
        assert should_upgrade_tier({}, 6, config) is True


# ---------------------------------------------------------------------------
# 6.6 — tier 5 升档后 --model opus 端到端集成
# ---------------------------------------------------------------------------

def _make_mission_with_task(tmp_mission_dir, config):
    """Helper: 建一个带有 t1 任务的 mission 并返回 MissionState。"""
    ms = MissionState(tmp_mission_dir)
    ms.init_mission(work_dir="/fake/work", config=config)
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "Task 1"}])
    ms.advance_phase("EXECUTING")

    # audit_task 需要 iron-rules.md 和 result.md
    acc_dir = os.path.join(tmp_mission_dir, "acceptance")
    os.makedirs(acc_dir, exist_ok=True)
    for fname, content in [
        ("criteria.md", "# 验收标准\n\n1. 功能正常"),
        ("iron-rules.md", "# 铁律\n\n1. 不许偷懒"),
    ]:
        with open(os.path.join(acc_dir, fname), "w", encoding="utf-8") as f:
            f.write(content)

    task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
    os.makedirs(task_dir, exist_ok=True)
    for fname, content in [
        ("context.md", "# 任务 t1\n\n## 目标\n做点什么"),
        ("result.md", "# 结果\n\n任务完成"),
    ]:
        with open(os.path.join(task_dir, fname), "w", encoding="utf-8") as f:
            f.write(content)

    ms.update_task("t1", status="RUNNING")
    ms.update_task("t1", status="COMPLETED")
    return ms


class TestTier5ActualModelParamIsOpus:
    """6.6: tier 5 升档后，agent 实际收到的 model 参数包含 opus。

    现有 test_tier_upgrade.py 只验证 model_tier_override 字段写入；
    本测试通过 FakeAgentRunner spy 验证 AgentRunner.__init__ 实际收到的 model 参数，
    确认 CLI 命令行会携带正确的 --model flag。
    """

    _OPUS_CONFIG = dict(DEFAULT_CONFIG)
    _OPUS_CONFIG["tiers"] = {
        "worker":   {"model": "claude-sonnet-4-6", "effort": "high"},
        "advanced": {"model": "claude-opus-4-6",   "effort": "xhigh"},
    }
    _OPUS_CONFIG["role_tier"] = {
        "worker": "worker", "audit": "worker", "summarize": "worker",
    }

    def test_tier5_actual_model_param_is_opus(
        self, tmp_mission_dir, monkeypatch, fake_agent_runner_class
    ):
        """升档后 audit agent 最后一次 retry 实际收到的 model 参数为 opus model id。

        流程：
        1. 配置 max_audit_retries=3，已重试 2 次（audit_retry_count=2）
        2. 第 3 次是最后一次 retry，auditor 应自动把 audit tier 升档到 advanced（opus）
        3. 用 FakeAgentRunner spy 捕获 AgentRunner.__init__ 收到的 model 参数
        4. 断言 model 包含 "opus"（即 advanced tier 的 claude-opus-4-6）

        这是主测试 (6.6)：补充验证 model 参数实际传入 AgentRunner，
        而不只是停留在 tier resolve 层面。
        """
        from agent_runner import AgentResult as AR

        cfg = dict(self._OPUS_CONFIG)
        cfg["max_audit_retries"] = 3  # 第 3 次（index 2）会触发 last-retry 升档

        ms = _make_mission_with_task(tmp_mission_dir, cfg)
        # 已重试 2 次（audit_retry_count=2），本次是第 3 次（最后一次）
        ms.update_task("t1", audit_retry_count=2)

        class _SpyRunner(fake_agent_runner_class):
            def run(self):
                # 返回带 SCORE 的 PASS，避免 score 门控把结果降为 FAIL
                return AR(task_id=self.task_id, status="SUCCESS",
                          output_text="VERDICT: PASS\nSCORE: 0.95\n\n通过")

        captured_instances = []
        _orig_init = _SpyRunner.__init__

        def _spying_init(self_r, **kwargs):
            _orig_init(self_r, **kwargs)
            captured_instances.append(self_r)

        _SpyRunner.__init__ = _spying_init

        import auditor as _auditor_mod
        monkeypatch.setattr(_auditor_mod, "AgentRunner", _SpyRunner)

        auditor_obj = Auditor(tmp_mission_dir, ms, cfg)
        auditor_obj.audit_task("t1")

        # audit_task 应该完成并至少启动了一个 runner
        assert len(captured_instances) >= 1, "没有 AgentRunner 实例被创建"

        runner_inst = captured_instances[0]
        model_param = runner_inst._init_kwargs.get("model")
        tier_param = runner_inst._init_kwargs.get("tier")

        # 核心断言 (6.6)：最后一次 audit retry 时 AgentRunner 收到的 model 含 opus
        assert model_param is not None, (
            "AgentRunner 没有收到 model 参数。_init_kwargs={}".format(
                runner_inst._init_kwargs))
        assert "opus" in model_param.lower(), (
            "最后一次 audit retry 时 model 参数应含 'opus'，实际为 '{}'. "
            "tier={}, config tiers={}".format(
                model_param, tier_param, cfg.get("tiers"))
        )
        assert tier_param == "advanced", (
            "最后一次 audit retry tier 应为 'advanced'，实际为 '{}'".format(tier_param))

    def test_tier5_model_before_last_retry_is_sonnet(
        self, tmp_mission_dir, monkeypatch, fake_agent_runner_class
    ):
        """最后一次 retry 前（audit_retry_count=0），audit agent model 应为 sonnet。

        这是对照测试：确认升档点两侧 model 参数正确切换。
        """
        from agent_runner import AgentResult as AR

        cfg = dict(self._OPUS_CONFIG)
        cfg["max_audit_retries"] = 3

        ms = _make_mission_with_task(tmp_mission_dir, cfg)
        # 还未重试（audit_retry_count=0，非最后一次）

        class _SpyRunner(fake_agent_runner_class):
            def run(self):
                return AR(task_id=self.task_id, status="SUCCESS",
                          output_text="VERDICT: PASS\nSCORE: 0.95\n\n通过")

        captured_instances = []
        _orig_init = _SpyRunner.__init__

        def _spying_init(self_r, **kwargs):
            _orig_init(self_r, **kwargs)
            captured_instances.append(self_r)

        _SpyRunner.__init__ = _spying_init

        import auditor as _auditor_mod
        monkeypatch.setattr(_auditor_mod, "AgentRunner", _SpyRunner)

        auditor_obj = Auditor(tmp_mission_dir, ms, cfg)
        auditor_obj.audit_task("t1")

        assert len(captured_instances) >= 1
        model_param = captured_instances[0]._init_kwargs.get("model")

        # 非最后一次 retry，audit 应走 worker tier（sonnet）
        assert model_param is not None
        assert "sonnet" in model_param.lower(), (
            "非最后一次 retry 时 model 参数应含 'sonnet'，实际为 '{}'".format(model_param))

    def test_tier5_worker_model_after_upgrade_is_opus(
        self, tmp_mission_dir, monkeypatch, fake_agent_runner_class
    ):
        """orchestrator._resolve_tier 对 worker 角色使用 advanced tier 后，
        返回值含 opus model id。

        注：本测试不跑 orchestrator 完整流程，只验证 _resolve_tier 返回值，
        确认 orchestrator 会把正确的 model 传给 AgentRunner。
        """
        from orchestrator import MissionOrchestrator

        cfg = dict(self._OPUS_CONFIG)
        ms = _make_mission_with_task(tmp_mission_dir, cfg)
        ms.update_task("t1", model_tier_override="advanced")

        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = dict(cfg)
        orch._log = lambda _msg: None

        model, effort, tier = orch._resolve_tier("worker", task_id="t1")

        # 核心断言：_resolve_tier 给出的 model 应含 opus
        assert "opus" in model.lower(), (
            "_resolve_tier 应返回 opus model，实际为 '{}'".format(model))
        assert tier == "advanced"
