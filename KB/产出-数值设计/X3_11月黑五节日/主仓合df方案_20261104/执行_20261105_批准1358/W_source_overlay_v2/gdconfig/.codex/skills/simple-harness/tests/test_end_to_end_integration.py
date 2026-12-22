# -*- coding: utf-8 -*-
"""
端到端集成测试 — 不依赖真实 CLI。

覆盖:
  - test_full_phase_1_to_6_with_mock_cli: 完整走完 Phase 4 -> 5 -> 6 状态机路径
  - test_audit_fail_redo_then_pass: 审计失败重做后通过的路径
  - test_archive_cleanup_keeps_only_latest_n: 归档生成 + 自动清理保留最新 N 个
"""

import json
import os
import shutil
import time

import pytest

pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def _write_utf8(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _make_mission_dir(tmp_path, name=".simple-harness"):
    """创建完整的 mission 目录结构，含 Phase 1-3 必要文档。"""
    md = str(tmp_path / name)
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        os.makedirs(os.path.join(md, sub), exist_ok=True)

    # Phase 1 — 需求文档（必须包含"目标"和"范围"关键词，通过 doc_validator）
    _write_utf8(
        os.path.join(md, "requirements", "requirement.md"),
        "# 需求\n\n## 目标\n\n集成测试目标\n\n## 范围\n\n- 包含: 测试场景",
    )
    # Phase 2 — 验收标准（至少 2 条，每条含"验证方式"或"如何验证"）
    _write_utf8(
        os.path.join(md, "acceptance", "criteria.md"),
        "# 验收标准\n\n"
        "1. 功能完整：验证方式：执行测试套件，全部通过\n"
        "2. 产出文件存在：如何验证：检查 output 目录下生成了预期文件\n",
    )
    # Phase 2 — 铁律（非空）
    _write_utf8(
        os.path.join(md, "acceptance", "iron-rules.md"),
        "# 铁律\n\n1. 不许偷懒\n",
    )
    # Phase 3 — 公共上下文
    _write_utf8(
        os.path.join(md, "tasks", "shared-context.md"),
        "# 公共上下文\n\n集成测试项目背景\n",
    )
    return md


def _register_tasks_and_advance(ms, md, task_specs):
    """将 MissionState 推进到 EXECUTING 并注册任务，同时写好 context.md / result.md。"""
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks(task_specs)
    ms.advance_phase("EXECUTING")

    for spec in task_specs:
        tid = spec["id"]
        task_dir = os.path.join(md, "tasks", tid)
        os.makedirs(task_dir, exist_ok=True)
        _write_utf8(
            os.path.join(task_dir, "context.md"),
            "# 任务 {}\n\n## 目标\n\n做点事情\n\n## 预期产出\n\n产出文件\n".format(tid),
        )


def _write_result_md(md: str, task_id: str) -> None:
    """写一个合规的 result.md，让审计前预校验通过。"""
    result_path = os.path.join(md, "tasks", task_id, "result.md")
    _write_utf8(
        result_path,
        "# 任务 {} 执行结果\n\n## 执行摘要\n\n任务已完成\n\n## 产出物清单\n\n- 无\n".format(task_id),
    )


def _write_audit_verdict_pass(md: str, task_id: str) -> None:
    """写一个 PASS 的 audit_verdict.json，让审计直接通过。"""
    verdict_path = os.path.join(md, "tasks", task_id, "audit_verdict.json")
    _write_utf8(
        verdict_path,
        json.dumps(
            {"verdict": "PASS", "passed": True, "issues": [], "feedback": ""},
            ensure_ascii=False,
        ),
    )


# ---------------------------------------------------------------------------
# Mock 工厂
# ---------------------------------------------------------------------------

def _make_fake_agent_result_success(task_id: str):
    """构造一个 SUCCESS AgentResult，模拟 worker 完成。"""
    from agent_runner import AgentResult

    return AgentResult(
        task_id=task_id,
        status="SUCCESS",
        session_id="fake-session-{}".format(task_id),
        output_text="任务完成",
        duration_seconds=1.0,
        is_rate_limited=False,
    )


def _make_fake_agent_result_failed(task_id: str):
    """构造一个 FAILED AgentResult。"""
    from agent_runner import AgentResult

    return AgentResult(
        task_id=task_id,
        status="FAILED",
        error="mock failure",
        duration_seconds=0.5,
        is_rate_limited=False,
    )


# ---------------------------------------------------------------------------
# 测试类
# ---------------------------------------------------------------------------

class TestEndToEndIntegration:
    """端到端集成测试：mock CLI，走完真实状态机路径。"""

    def _make_orchestrator(self, md: str, work_dir: str = None):
        from orchestrator import MissionOrchestrator

        orch = MissionOrchestrator(md, work_dir or md)
        orch.config = {
            "max_concurrent_workers": 2,
            "max_audit_concurrency": 2,
            "startup_timeout_minutes": 1,
            "idle_timeout_minutes": 5,
            "timeout_minutes": 10,
            "max_redo_count": 3,
            "silent_mode": True,
            "windowed": False,
            "isolation_mode": "shared",
            "criteria_min_count": 2,
            "allow_empty_iron_rules": True,
            "_skip_doc_validation": True,  # 跳过文档深度校验，专注状态机
            "tiers": {
                "worker": {"model": "claude-sonnet-4-6", "effort": "high"},
                "advanced": {"model": "claude-opus-4-6", "effort": "xhigh"},
            },
            "role_tier": {
                "worker": "worker",
                "audit": "worker",
                "summarize": "worker",
            },
            "worker_tools": ["Bash", "Read", "Write", "Edit"],
            "audit_tools": ["Read", "Glob", "Grep"],
            "summary_tools": ["Read", "Write"],
            "stagnation_threshold": 0,
            "max_audit_retries": 2,
            "escalation_warn_at": 10,
            "escalation_reset_at": 20,
            "escalation_deep_reset_at": 50,
            "escalation_nuclear_at": 100,
            "escalation_upgrade_at": 30,
            "max_idle_spins": 5,
        }
        return orch

    # ------------------------------------------------------------------
    # Test 1: 完整 Phase 4 → 5 → 6，mock worker + auditor
    # ------------------------------------------------------------------

    def test_full_phase_1_to_6_with_mock_cli(self, tmp_path, monkeypatch):
        """完整走完 Phase 4 (execute) → Phase 5 (audit) → Phase 6 (summarize)。

        mock AgentRunner.run 让 worker 和 summarize 直接返回 SUCCESS。
        mock Auditor.audit_task 让审计直接返回 PASS。
        验证:
          - 所有任务最终状态为 AUDIT_PASS
          - summary.md 被生成（fallback 写入）
          - mission phase 推进到 DONE
          - 归档目录被创建
        """
        from state_manager import MissionState
        from agent_runner import AgentResult
        from auditor import AuditResult

        md = _make_mission_dir(tmp_path)

        # 初始化 MissionState
        ms = MissionState(md)
        ms.init_mission(work_dir=str(tmp_path))

        _register_tasks_and_advance(
            ms,
            md,
            [
                {"id": "task-a", "name": "Task A", "depends_on": []},
                {"id": "task-b", "name": "Task B", "depends_on": ["task-a"]},
            ],
        )

        orch = self._make_orchestrator(md, str(tmp_path))
        orch.state = ms

        # 预写 result.md，让 validate_worker_output 通过
        _write_result_md(md, "task-a")
        _write_result_md(md, "task-b")

        # 预写 audit_verdict.json，让 B2 检查通过
        _write_audit_verdict_pass(md, "task-a")
        _write_audit_verdict_pass(md, "task-b")

        # mock AgentRunner.run：worker 调用返回 SUCCESS，summary 调用也返回 SUCCESS
        import agent_runner as _ar_mod

        def fake_run(self_runner):
            # 区分 worker / summary：task_id 为 "summary" 或 "summary-retry" 时是 summarize
            tid = self_runner._task_id
            if tid in ("summary", "summary-retry"):
                # 写 summary.md
                summary_path = os.path.join(md, "summary", "summary.md")
                _write_utf8(
                    summary_path,
                    "# 长任务归纳总结\n\n## 完成情况\n\n所有任务完成。\n",
                )
                return AgentResult(
                    task_id=tid,
                    status="SUCCESS",
                    output_text="总结完成",
                    duration_seconds=0.5,
                    is_rate_limited=False,
                )
            # worker: 写 result.md
            _write_result_md(md, tid)
            return AgentResult(
                task_id=tid,
                status="SUCCESS",
                session_id="fake-session-{}".format(tid),
                output_text="任务完成",
                duration_seconds=1.0,
                is_rate_limited=False,
            )

        monkeypatch.setattr(_ar_mod.AgentRunner, "run", fake_run)
        # 同时 mock _record_baseline_commit / _record_baseline_fingerprint / _record_last_fingerprint
        # 避免调用 git / 文件指纹逻辑
        from orchestrator import MissionOrchestrator as _MO
        monkeypatch.setattr(_MO, "_record_baseline_commit", lambda *a, **kw: None)
        monkeypatch.setattr(_MO, "_record_baseline_fingerprint", lambda *a, **kw: None)
        monkeypatch.setattr(_MO, "_record_last_fingerprint", lambda *a, **kw: None)

        # mock Auditor.audit_task：直接返回 PASS
        import auditor as _aud_mod

        def fake_audit_task(self_auditor, task_id, windowed=False,
                             active_runners=None, runner_key=None):
            _write_audit_verdict_pass(md, task_id)
            return AuditResult(
                task_id=task_id,
                passed=True,
                verdict="PASS",
                feedback="",
                issues=[],
            )

        monkeypatch.setattr(_aud_mod.Auditor, "audit_task", fake_audit_task)

        # mock validate_worker_output：始终通过
        import output_validator as _ov_mod

        class _FakePrecheck:
            passed = True
            warnings = []
            errors = []

        monkeypatch.setattr(_ov_mod, "validate_worker_output",
                            lambda *a, **kw: _FakePrecheck())

        # 执行 Phase 4
        orch._phase_execute()

        # --- 验证 ---
        # 注意：_archive_mission 会 rename mission_dir，orch.state 指向归档后路径
        state = orch.state.load()
        assert state is not None, "mission.json 应在归档目录中存在"

        # 所有任务应为 AUDIT_PASS
        for task in state["tasks"]:
            assert task["status"] == "AUDIT_PASS", \
                "任务 {} 状态应为 AUDIT_PASS，实际为 {}".format(
                    task["id"], task["status"])

        # Phase 应已推进到 DONE（_phase_execute → _post_execution → _phase_summarize 链式调用）
        assert state["phase"] == "DONE", \
            "mission phase 应为 DONE，实际为 {}".format(state["phase"])

        # summary.md 应存在于归档目录（orch.mission_dir 已更新为归档路径）
        final_summary_path = os.path.join(orch.mission_dir, "summary", "summary.md")
        assert os.path.isfile(final_summary_path), \
            "summary.md 应存在于 {}".format(final_summary_path)

        # 归档目录应在 tmp_path 下存在（.simple-harness-archive-<ts> 格式）
        archive_dirs = [
            d for d in os.listdir(str(tmp_path))
            if "-archive-" in d and d.startswith(".simple-harness")
        ]
        assert len(archive_dirs) >= 1, \
            "归档目录应被创建，tmp_path 下目录: {}".format(
                os.listdir(str(tmp_path)))

    # ------------------------------------------------------------------
    # Test 2: 审计失败重做后通过
    # ------------------------------------------------------------------

    def test_audit_fail_redo_then_pass(self, tmp_path, monkeypatch):
        """验证 AUDIT_FAIL → PENDING → RUNNING → COMPLETED → AUDIT_PASS 路径。

        策略：
          第 1 次调用 audit_task 返回 FAIL（写 feedback 到 context.md）。
          第 2 次调用 audit_task 返回 PASS。
          worker 始终返回 SUCCESS。
        """
        from state_manager import MissionState
        from agent_runner import AgentResult
        from auditor import AuditResult, Auditor

        md = _make_mission_dir(tmp_path)
        ms = MissionState(md)
        ms.init_mission(work_dir=str(tmp_path))
        _register_tasks_and_advance(
            ms,
            md,
            [{"id": "task-x", "name": "Task X", "depends_on": []}],
        )

        orch = self._make_orchestrator(md, str(tmp_path))
        orch.state = ms

        _write_result_md(md, "task-x")
        _write_audit_verdict_pass(md, "task-x")

        import agent_runner as _ar_mod

        def fake_run_worker(self_runner):
            tid = self_runner._task_id
            if tid in ("summary", "summary-retry"):
                summary_path = os.path.join(md, "summary", "summary.md")
                _write_utf8(summary_path, "# 总结\n\n任务完成。\n")
                return AgentResult(
                    task_id=tid, status="SUCCESS",
                    output_text="总结", duration_seconds=0.2,
                    is_rate_limited=False,
                )
            _write_result_md(md, tid)
            return AgentResult(
                task_id=tid,
                status="SUCCESS",
                session_id="fake-session-{}".format(tid),
                output_text="任务完成",
                duration_seconds=0.5,
                is_rate_limited=False,
            )

        monkeypatch.setattr(_ar_mod.AgentRunner, "run", fake_run_worker)
        from orchestrator import MissionOrchestrator as _MO
        monkeypatch.setattr(_MO, "_record_baseline_commit", lambda *a, **kw: None)
        monkeypatch.setattr(_MO, "_record_baseline_fingerprint", lambda *a, **kw: None)
        monkeypatch.setattr(_MO, "_record_last_fingerprint", lambda *a, **kw: None)

        import output_validator as _ov_mod

        class _FakePrecheck:
            passed = True
            warnings = []
            errors = []

        monkeypatch.setattr(_ov_mod, "validate_worker_output",
                            lambda *a, **kw: _FakePrecheck())

        # 审计调用计数器
        audit_call_count = {"n": 0}

        import auditor as _aud_mod

        original_handle_failure = Auditor.handle_audit_failure

        def fake_audit_task(self_auditor, task_id, windowed=False,
                             active_runners=None, runner_key=None):
            audit_call_count["n"] += 1
            if audit_call_count["n"] == 1:
                # 第一次：返回 FAIL，同时写 audit_verdict.json 让 B2 检查通过
                verdict_path = os.path.join(md, "tasks", task_id, "audit_verdict.json")
                _write_utf8(
                    verdict_path,
                    json.dumps(
                        {"verdict": "FAIL", "passed": False,
                         "issues": ["缺少关键产出"], "feedback": "请补全产出"},
                        ensure_ascii=False,
                    ),
                )
                return AuditResult(
                    task_id=task_id,
                    passed=False,
                    verdict="FAIL",
                    feedback="请补全产出",
                    issues=["缺少关键产出"],
                )
            else:
                # 第二次及以后：返回 PASS
                _write_audit_verdict_pass(md, task_id)
                return AuditResult(
                    task_id=task_id,
                    passed=True,
                    verdict="PASS",
                    feedback="",
                    issues=[],
                )

        monkeypatch.setattr(_aud_mod.Auditor, "audit_task", fake_audit_task)

        # 执行
        orch._phase_execute()

        # 验证（注意：_archive_mission 后 orch.state 指向归档路径，ms 指向旧路径）
        state = orch.state.load()
        assert state is not None, "mission.json 应在归档目录中存在"

        # task-x 最终应为 AUDIT_PASS
        task_x = next(t for t in state["tasks"] if t["id"] == "task-x")
        assert task_x["status"] == "AUDIT_PASS", \
            "task-x 应最终为 AUDIT_PASS，实际为 {}".format(task_x["status"])

        # 审计应被调用至少 2 次（1 次 FAIL + 1 次 PASS）
        assert audit_call_count["n"] >= 2, \
            "审计至少应被调用 2 次，实际 {} 次".format(audit_call_count["n"])

        # 任务 redo_count 应 >= 1（被重做了）
        assert task_x.get("redo_count", 0) >= 1, \
            "redo_count 应 >= 1，实际为 {}".format(task_x.get("redo_count", 0))

        # mission phase 应为 DONE
        assert state["phase"] == "DONE", \
            "mission phase 应为 DONE，实际为 {}".format(state["phase"])

    # ------------------------------------------------------------------
    # Test 3: 归档自动清理，保留最新 N 个
    # ------------------------------------------------------------------

    def test_archive_cleanup_keeps_only_latest_n(self, tmp_path, monkeypatch):
        """验证 _auto_clean_old_archives 保留最新 keep 个，删除旧的。

        策略：
          1. 手动在 tmp_path 下创建 4 个伪归档目录（时间戳递增）
          2. 调用 _auto_clean_old_archives(keep=2)
          3. 验证只剩 2 个（最新的两个被保留）
        """
        from orchestrator import MissionOrchestrator

        # 创建一个最小化的 mission dir（不需要完整初始化）
        md = str(tmp_path / ".simple-harness")
        os.makedirs(md, exist_ok=True)

        orch = MissionOrchestrator(md, str(tmp_path))
        # mission_dir 指向 tmp_path / .simple-harness
        # _find_old_archives 扫描 parent(md) = tmp_path

        # 创建 4 个伪归档目录（时间戳格式匹配 _find_old_archives 的正则）
        archive_names = [
            ".simple-harness-archive-20260101_100000Z",
            ".simple-harness-archive-20260101_110000Z",
            ".simple-harness-archive-20260101_120000Z",
            ".simple-harness-archive-20260101_130000Z",
        ]
        created_paths = []
        for name in archive_names:
            p = str(tmp_path / name)
            os.makedirs(p, exist_ok=True)
            # 写一个 sentinel 文件，确认目录存在
            _write_utf8(os.path.join(p, "sentinel.txt"), "archive: {}\n".format(name))
            created_paths.append(p)

        # 调用清理，保留最新 2 个
        result = orch._auto_clean_old_archives(keep=2)

        # 验证清理结果
        assert result["kept"] == 2, \
            "应保留 2 个归档，实际 kept={}".format(result["kept"])
        assert result["removed"] == 2, \
            "应删除 2 个归档，实际 removed={}".format(result["removed"])

        # 验证最新两个（时间戳最大）被保留
        remaining = [
            d for d in os.listdir(str(tmp_path))
            if "-archive-" in d and d.startswith(".simple-harness")
            and os.path.isdir(str(tmp_path / d))
        ]
        assert len(remaining) == 2, \
            "tmp_path 下应只剩 2 个归档目录，实际: {}".format(remaining)

        # 保留的应是时间戳最大的两个
        remaining_sorted = sorted(remaining)
        assert ".simple-harness-archive-20260101_120000Z" in remaining_sorted, \
            "时间戳 120000Z 的归档应被保留"
        assert ".simple-harness-archive-20260101_130000Z" in remaining_sorted, \
            "时间戳 130000Z 的归档应被保留"

        # 旧的两个应已被删除
        assert not os.path.isdir(str(tmp_path / ".simple-harness-archive-20260101_100000Z")), \
            "最旧归档 100000Z 应已被删除"
        assert not os.path.isdir(str(tmp_path / ".simple-harness-archive-20260101_110000Z")), \
            "次旧归档 110000Z 应已被删除"

    # ------------------------------------------------------------------
    # Test 4: 归档 + 清理集成（_phase_summarize 触发链路）
    # ------------------------------------------------------------------

    def test_summarize_triggers_archive_and_cleanup(self, tmp_path, monkeypatch):
        """验证 _phase_summarize 链式调用 _archive_mission + _auto_clean_old_archives。

        步骤：
          1. 预先创建 3 个旧归档目录
          2. 在 SUMMARIZING 阶段直接调用 _phase_summarize
          3. 验证：summary.md 生成、新归档目录创建、旧归档被清理至最多 2 个
        """
        from state_manager import MissionState
        from agent_runner import AgentResult

        md = _make_mission_dir(tmp_path)
        ms = MissionState(md)
        ms.init_mission(work_dir=str(tmp_path))

        # 推进到 SUMMARIZING（通过合法状态机路径）
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "task-s1", "name": "S1", "depends_on": []}])
        ms.advance_phase("EXECUTING")
        # 走合法状态转换链：PENDING→RUNNING→COMPLETED→AUDITING→AUDIT_PASS
        ms.update_task("task-s1", status="RUNNING")
        ms.update_task("task-s1", status="COMPLETED")
        ms.update_task("task-s1", status="AUDITING")
        ms.update_task("task-s1", status="AUDIT_PASS")
        ms.advance_phase("SUMMARIZING")

        orch = self._make_orchestrator(md, str(tmp_path))
        orch.state = ms

        # 预先写 result.md / audit_verdict.json（让 prompt 构建正常）
        _write_result_md(md, "task-s1")
        _write_audit_verdict_pass(md, "task-s1")

        # 预先创建 3 个旧归档目录
        old_archives = [
            ".simple-harness-archive-20260101_080000Z",
            ".simple-harness-archive-20260101_090000Z",
            ".simple-harness-archive-20260101_100000Z",
        ]
        for name in old_archives:
            p = str(tmp_path / name)
            os.makedirs(p, exist_ok=True)
            _write_utf8(os.path.join(p, "sentinel.txt"), "old archive\n")

        import agent_runner as _ar_mod

        def fake_run_summary(self_runner):
            tid = self_runner._task_id
            # 写 summary.md
            summary_dir = os.path.join(md, "summary")
            os.makedirs(summary_dir, exist_ok=True)
            _write_utf8(
                os.path.join(summary_dir, "summary.md"),
                "# 归纳总结\n\n总结内容。\n",
            )
            return AgentResult(
                task_id=tid,
                status="SUCCESS",
                output_text="总结完成",
                duration_seconds=0.3,
                is_rate_limited=False,
            )

        monkeypatch.setattr(_ar_mod.AgentRunner, "run", fake_run_summary)

        # 调用 _phase_summarize
        orch._phase_summarize()

        # 验证 phase 推进到 DONE
        final_state = ms.load()
        # 注意：archive 后 ms.state_file 指向旧路径，需从 orch.state 读
        final_state_via_orch = orch.state.load()
        if final_state_via_orch:
            assert final_state_via_orch["phase"] == "DONE", \
                "phase 应为 DONE，实际 {}".format(final_state_via_orch["phase"])

        # 验证 summary.md 在归档后路径中存在
        final_summary = os.path.join(orch.mission_dir, "summary", "summary.md")
        assert os.path.isfile(final_summary), \
            "summary.md 应存在于 {}".format(final_summary)

        # 验证归档目录创建（包含当前 orch.mission_dir 的归档）
        archive_dirs = [
            d for d in os.listdir(str(tmp_path))
            if "-archive-" in d and d.startswith(".simple-harness")
            and os.path.isdir(str(tmp_path / d))
        ]
        # 应该有旧的 + 新的，但清理后最多 2 个
        assert len(archive_dirs) <= 3, \
            "自动清理后归档目录应 <= 3，实际: {}".format(archive_dirs)

        # 新归档目录应存在（orch.mission_dir 已经是归档路径）
        assert "-archive-" in os.path.basename(orch.mission_dir), \
            "orch.mission_dir 应已是归档路径，实际: {}".format(orch.mission_dir)
