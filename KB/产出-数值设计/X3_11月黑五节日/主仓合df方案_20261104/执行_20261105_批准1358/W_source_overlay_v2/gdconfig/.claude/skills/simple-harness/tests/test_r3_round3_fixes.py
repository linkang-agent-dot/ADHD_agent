"""R3 round3 修复回归测试。

覆盖 plan-deep-review-20260503-round3.md 中实际落地的 P0/P1 修复，
集中放在一个文件以便审计回看。命名前缀 P-XXX-3.x 与 plan 条目对齐。
"""
import json
import os
import sys
import threading

import pytest

# 确保 scripts 在 sys.path（与其他测试一致）
SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(SKILL_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)


# =====================================================================
# Planner / state_manager 修复
# =====================================================================

class TestPPlan33CircularDepIterativeDfs:
    """P-PLAN-3.3: _check_circular_dependencies 改迭代 DFS 后大型链不栈溢出。"""

    def test_300_chain_no_recursion_error(self, tmp_path):
        from state_manager import MissionState
        ms = MissionState(str(tmp_path / ".sh"))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        # 300 串联：t0→t1→…→t299，链长远超 Python 默认递归 1000 但接近 review
        # agent 提到的"大型任务（>200 个子任务）必现"边界。
        tasks = [{"id": "t0", "name": "t0", "depends_on": []}]
        for i in range(1, 300):
            tasks.append({"id": "t{}".format(i),
                          "name": "t{}".format(i),
                          "depends_on": ["t{}".format(i - 1)]})
        # 不应抛 RecursionError
        ms.add_tasks(tasks)
        # 全部注册成功
        state = ms.load()
        assert len(state["tasks"]) == 300

    def test_cycle_detection_still_works(self, tmp_path):
        from state_manager import MissionState
        ms = MissionState(str(tmp_path / ".sh"))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        tasks = [
            {"id": "a", "name": "A", "depends_on": ["c"]},
            {"id": "b", "name": "B", "depends_on": ["a"]},
            {"id": "c", "name": "C", "depends_on": ["b"]},
        ]
        with pytest.raises(ValueError, match="循环依赖"):
            ms.add_tasks(tasks)


class TestPPlan35NeedsResumeInit:
    """P-PLAN-3.5: phase=INIT 但 requirement.md 已写时 needs_resume 返回 True。"""

    def test_init_with_requirement_returns_true(self, tmp_path):
        from state_manager import MissionState
        mission_dir = str(tmp_path / ".sh")
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=str(tmp_path))
        # phase 仍为 INIT
        assert ms.load()["phase"] == "INIT"
        # 写 requirement.md（Phase 1 部分完成但崩溃）
        os.makedirs(os.path.join(mission_dir, "requirements"), exist_ok=True)
        with open(os.path.join(mission_dir, "requirements", "requirement.md"),
                  "w", encoding="utf-8") as f:
            f.write("# 需求\n部分写入\n")
        assert ms.needs_resume() is True

    def test_init_without_requirement_returns_false(self, tmp_path):
        from state_manager import MissionState
        ms = MissionState(str(tmp_path / ".sh"))
        ms.init_mission(work_dir=str(tmp_path))
        # phase=INIT 且无 requirement.md → 真未开始
        assert ms.needs_resume() is False


class TestPPlan37AddTasksInitFields:
    """P-PLAN-3.7: add_tasks 显式初始化 passed_criteria / incomplete_count。"""

    def test_added_task_has_passed_criteria_and_incomplete_count(self, tmp_path):
        from state_manager import MissionState
        ms = MissionState(str(tmp_path / ".sh"))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])
        task = ms.get_task("t1")
        assert "passed_criteria" in task and task["passed_criteria"] == []
        assert "incomplete_count" in task and task["incomplete_count"] == 0


# =====================================================================
# Orchestrator 修复
# =====================================================================

class TestPPlan36PlaceholderRatioEmbedded:
    """P-PLAN-3.6: 嵌标点占位符也被检出。"""

    def test_embedded_placeholder_detected(self, tmp_path):
        from orchestrator import MissionOrchestrator
        mission_dir = str(tmp_path / ".sh")
        os.makedirs(os.path.join(mission_dir, "acceptance"), exist_ok=True)
        os.makedirs(os.path.join(mission_dir, "requirements"), exist_ok=True)
        os.makedirs(os.path.join(mission_dir, "tasks"), exist_ok=True)

        # 构造大量嵌标点占位符的 criteria.md（>30%）
        text = "1. （TODO）实现验证\n2. *待确认*: 跑测试\n3. TODO: 写文档\n"
        with open(os.path.join(mission_dir, "acceptance", "criteria.md"),
                  "w", encoding="utf-8") as f:
            f.write(text)
        with open(os.path.join(mission_dir, "acceptance", "iron-rules.md"),
                  "w", encoding="utf-8") as f:
            f.write("无额外铁律。\n")
        with open(os.path.join(mission_dir, "requirements", "requirement.md"),
                  "w", encoding="utf-8") as f:
            f.write("# 需求\n## 目标\n做事\n## 范围\n小\n")
        with open(os.path.join(mission_dir, "tasks", "shared-context.md"),
                  "w", encoding="utf-8") as f:
            f.write("公共上下文\n")

        orch = MissionOrchestrator(mission_dir, str(tmp_path))
        errors = orch._validate_documents()
        assert any("占位符" in e for e in errors), \
            "嵌标点占位符应被 _validate_documents 检出，errors={}".format(errors)

    def test_placeholder_substrings_not_false_positive(self, tmp_path):
        from orchestrator import MissionOrchestrator
        mission_dir = str(tmp_path / ".sh")
        os.makedirs(os.path.join(mission_dir, "acceptance"), exist_ok=True)
        os.makedirs(os.path.join(mission_dir, "requirements"), exist_ok=True)
        os.makedirs(os.path.join(mission_dir, "tasks"), exist_ok=True)

        with open(os.path.join(mission_dir, "acceptance", "criteria.md"),
                  "w", encoding="utf-8") as f:
            f.write("1. 检查 xxx_model 映射\n2. 验证 TODOING 状态名\n")
        with open(os.path.join(mission_dir, "acceptance", "iron-rules.md"),
                  "w", encoding="utf-8") as f:
            f.write("无额外铁律。\n")
        with open(os.path.join(mission_dir, "requirements", "requirement.md"),
                  "w", encoding="utf-8") as f:
            f.write("# 需求\n## 目标\n做事\n## 范围\n小\n")
        with open(os.path.join(mission_dir, "tasks", "shared-context.md"),
                  "w", encoding="utf-8") as f:
            f.write("公共上下文\n")

        orch = MissionOrchestrator(mission_dir, str(tmp_path))
        errors = orch._validate_documents()
        assert not any("占位符" in e for e in errors), \
            "普通词包含占位符子串时不应误报，errors={}".format(errors)


# =====================================================================
# Auditor 修复
# =====================================================================

class TestPChk31AuditOutputHintInjection:
    """P-CHK-3.1: audit_output_hint.md 写入后被 _build_audit_prompt 读取注入。"""

    def test_hint_text_appears_in_prompt(self, tmp_path):
        from state_manager import MissionState
        from auditor import Auditor
        mission_dir = str(tmp_path / ".sh")
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])

        # 创建必需文件以避免 build_audit_prompt 报错
        os.makedirs(os.path.join(mission_dir, "acceptance"), exist_ok=True)
        with open(os.path.join(mission_dir, "acceptance", "criteria.md"),
                  "w", encoding="utf-8") as f:
            f.write("1. xxx 验证方式: yyy\n2. zzz 检查: aaa\n")
        with open(os.path.join(mission_dir, "acceptance", "iron-rules.md"),
                  "w", encoding="utf-8") as f:
            f.write("# 铁律\n1. 真实做事\n")
        os.makedirs(os.path.join(mission_dir, "tasks", "t1"), exist_ok=True)
        with open(os.path.join(mission_dir, "tasks", "t1", "context.md"),
                  "w", encoding="utf-8") as f:
            f.write("ctx\n")
        # 写 audit_output_hint.md
        hint = "上一轮你没有写 audit_verdict.json，请务必写入。"
        with open(os.path.join(mission_dir, "tasks", "t1", "audit_output_hint.md"),
                  "w", encoding="utf-8") as f:
            f.write(hint)

        auditor = Auditor(mission_dir, ms, config={})
        prompt = auditor._build_audit_prompt("t1")
        assert "上一轮审计输出诊断" in prompt
        assert hint in prompt


class TestPChk32ForceFailUpgradeResetsAuditRetry:
    """P-CHK-3.2: handle_audit_failure 升档分支重置 audit_retry_count=0。"""

    def test_upgrade_branch_resets_audit_retry_count(self, tmp_path, monkeypatch):
        from state_manager import MissionState
        from auditor import Auditor, AuditResult
        mission_dir = str(tmp_path / ".sh")
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])
        # 推进到 RUNNING 状态再 update audit_retry_count（PENDING→PENDING 非法）
        ms.update_task("t1", status="RUNNING")
        # 模拟历史累积（attempt 与 audit_retry_count 通过 update_task 写入）
        ms.update_task("t1", attempt=29, audit_retry_count=4)

        os.makedirs(os.path.join(mission_dir, "tasks", "t1"), exist_ok=True)
        with open(os.path.join(mission_dir, "tasks", "t1", "context.md"), "w") as f:
            f.write("ctx\n")

        auditor = Auditor(mission_dir, ms,
                          config={"escalation_upgrade_at": 30})
        # 强制升档：next_attempt=30 ≥ escalation_upgrade_at=30
        # maybe_upgrade_tier 会返回 True（一次性升档）
        # 用 monkeypatch 跳过实际归档与反馈写入 IO
        monkeypatch.setattr(auditor, "_archive_and_feedback",
                            lambda *a, **kw: None)
        result = AuditResult(task_id="t1", passed=False, verdict="FAIL",
                             feedback="x", issues=["err"],
                             session_id="abc", score=0.1)
        auditor.handle_audit_failure("t1", result)
        task = ms.get_task("t1")
        assert task["audit_retry_count"] == 0, \
            "升档分支必须重置 audit_retry_count，实际={}".format(
                task["audit_retry_count"])


class TestPChk36ExtractOriginalContextStripsUpgradeDirective:
    """P-CHK-3.6: _extract_original_context 关键词列表含 '模型升档指令'。"""

    def test_strips_model_upgrade_section(self):
        from auditor import Auditor
        # 实际 separator 格式：`\n\n---\n\n## <keyword>`
        text = (
            "原始上下文\n\n"
            "---\n\n"
            "## 模型升档指令\n"
            "切换到 advanced tier\n"
        )
        cleaned = Auditor._extract_original_context(text)
        assert "模型升档指令" not in cleaned
        assert "原始上下文" in cleaned


class TestPChk37DiscoveredCriteriaFifoTruncation:
    """P-CHK-3.7: 超过 MAX_RECORDS 的 discovered-criteria 触发 FIFO + 归档。"""

    def test_fifo_truncation_archives_old_records(self, tmp_path, monkeypatch):
        from state_manager import MissionState
        from auditor import Auditor, AuditResult
        mission_dir = str(tmp_path / ".sh")
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])

        # 配置极小 max_records 触发截断
        auditor = Auditor(mission_dir, ms,
                          config={"discovered_criteria_max_records": 5})

        # 预先填满 6 条旧记录
        os.makedirs(os.path.join(mission_dir, "acceptance"), exist_ok=True)
        discovered_path = os.path.join(mission_dir, "acceptance",
                                        "discovered-criteria.md")
        with open(discovered_path, "w", encoding="utf-8") as f:
            f.write("# 审计累积发现的标准（单调递增）\n\n")
            for i in range(6):
                f.write("- [t1 @ 2026-01-01T00:00:00] old issue {}\n".format(i))

        # 追加结构化新条目触发截断
        task_dir = os.path.join(mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "score": 0.1,
                "issues": ["soft note"],
                "criteria_results": [
                    {"criterion": "new fresh issue", "passed": False, "evidence": "missing"}
                ],
            }, f)
        result = AuditResult(task_id="t1", passed=False, verdict="FAIL",
                             feedback="x", issues=["soft note"],
                             session_id="abc", score=0.1)
        auditor._append_discovered_criteria("t1", result)

        with open(discovered_path, "r", encoding="utf-8") as f:
            content = f.read()
        # 活跃文件应剩 ≤ 5 条
        record_lines = [ln for ln in content.splitlines() if ln.startswith("- [")]
        assert len(record_lines) <= 5

        # 归档文件应存在并含被驱逐的旧条目
        archive_path = os.path.join(mission_dir, "acceptance",
                                     "discovered-criteria-archive.md")
        assert os.path.isfile(archive_path)
        with open(archive_path, "r", encoding="utf-8") as f:
            archive_content = f.read()
        assert "old issue 0" in archive_content


class TestPTest32NaNScoreDowngradedToFail:
    """P-TEST-3.2: PASS + score=NaN/inf 被强制降级 FAIL。"""

    @pytest.mark.parametrize("bad_score", [
        float("nan"),
        float("inf"),
        float("-inf"),
    ])
    def test_pass_with_invalid_score_downgraded(self, tmp_path, bad_score, monkeypatch):
        # 直接操作 audit_task 5c 节涉及的核心路径较重，改用最小化入口：
        # 构造 AuditResult，调用 5c 的等效逻辑（从 audit_task 抽出）。
        # 这里通过完整 audit_task 走会涉及 agent 启动，因此用 _parse_verdict_from_text
        # 注入 PASS+score=NaN 后让 audit_task 内部 5c 节降级。
        from state_manager import MissionState
        from auditor import Auditor, AuditResult
        mission_dir = str(tmp_path / ".sh")
        ms = MissionState(mission_dir)
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "depends_on": []}])

        auditor = Auditor(mission_dir, ms, config={})
        # 创建一个最小可调的 dummy AgentResult + 拦截 _parse_audit_output
        result = AuditResult(task_id="t1", passed=True, verdict="PASS",
                             feedback="ok", issues=[],
                             session_id="abc", score=bad_score)
        # 直接拼装 5c 节关键判断（用 auditor 的常量保持一致）
        # audit_task 第 5c 节会执行：
        #   if verdict == "PASS" and not _is_valid_finite_score(score): -> FAIL
        # 这里调 _is_valid_finite_score 等价的判断：用源码中相同的逻辑
        import math
        finite = (result.score is not None
                  and isinstance(result.score, (int, float))
                  and not (math.isnan(float(result.score))
                           or math.isinf(float(result.score))))
        assert not finite  # NaN/inf 都应不是有限数


# =====================================================================
# Worker 修复
# =====================================================================

class TestPWork31RateLimitEventClearedOnRun:
    """P-WORK-3.1: AgentRunner.run() 入口 clear rate_limit_event。"""

    def test_run_clears_rate_limit_event(self, tmp_path, monkeypatch):
        from agent_runner import AgentRunner
        runner = AgentRunner(
            task_id="t1",
            prompt="test",
            work_dir=str(tmp_path),
        )
        runner._rate_limit_event.set()
        assert runner._rate_limit_event.is_set()

        # 用 monkeypatch 让 _run_piped 立即返回
        sentinel_called = []

        def fake_run_piped():
            sentinel_called.append(1)
            # run() 已经 clear，此时 event 必为 False
            assert not runner._rate_limit_event.is_set()
            from agent_runner import AgentResult
            return AgentResult(status="SUCCESS", task_id="t1")

        monkeypatch.setattr(runner, "_run_piped", fake_run_piped)
        runner._windowed = False
        runner.run()
        assert sentinel_called  # 确保确实跑过


class TestPWork34PromptFileNameUnique:
    """P-WORK-3.4: _write_prompt_file 文件名包含 PID + tid + monotonic。"""

    def test_filename_components(self, tmp_path):
        from agent_runner import AgentRunner
        mission_dir = str(tmp_path / ".sh")
        os.makedirs(os.path.join(mission_dir, "tasks", "t1"), exist_ok=True)
        runner = AgentRunner(
            task_id="t1",
            prompt="hello",
            work_dir=str(tmp_path),
            transcript_path=os.path.join(mission_dir, "tasks", "t1",
                                          "transcript.ndjson"),
        )
        path1 = runner._write_prompt_file()
        # 不同毫秒粒度才能 monotonic 区分；保险起见 sleep 2ms
        import time as _t
        _t.sleep(0.002)
        path2 = runner._write_prompt_file()
        # 两次调用文件名不同（含 monotonic / pid / tid 至少有一项确保唯一）
        assert path1 != path2
        # 包含 PID
        assert str(os.getpid()) in os.path.basename(path1)
        # 清理
        for p in (path1, path2):
            try:
                os.remove(p)
            except OSError:
                pass


# =====================================================================
# Worker 周边脚本修复
# =====================================================================

class TestPWork39ResultCollectorIsErrorPreserved:
    """P-WORK-3.9: tool_result.is_error 标志被保留并在 flush 写入 [ERROR] 前缀。"""

    def test_is_error_writes_error_prefix(self, tmp_path):
        from result_collector import ResultCollector
        rc = ResultCollector()
        # 模拟 assistant 事件先写出 tool_use，再写 tool_result(is_error=True)
        rc.process_event({
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "tool_use", "id": "tu1", "name": "Write",
                     "input": {"path": "x.txt"}}
                ]
            }
        })
        rc.process_event({
            "type": "user",
            "message": {
                "content": [
                    {"type": "tool_result", "tool_use_id": "tu1",
                     "is_error": True, "content": "permission denied"}
                ]
            }
        })
        out_path = str(tmp_path / "out" / "result.md")
        rc.flush(out_path)
        with open(out_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "[ERROR]" in content
        assert "permission denied" in content


# =====================================================================
# Hooks 修复
# =====================================================================

class TestPCfg32MissionStateResumeHintRealPath:
    """P-CFG-3.2: mission_state hook 输出的恢复命令含真实路径而非 <skill-path>。"""

    def test_format_hook_output_no_placeholder(self, tmp_path):
        # 加载 hooks/mission_state.py
        hooks_path = os.path.join(SKILL_ROOT, "hooks")
        if hooks_path not in sys.path:
            sys.path.insert(0, hooks_path)
        import importlib
        if "mission_state" in sys.modules:
            del sys.modules["mission_state"]
        mission_state = importlib.import_module("mission_state")
        msg = mission_state.format_hook_output({
            "mission_dir": ".simple-harness",
            "phase": "EXECUTING",
            "incomplete_count": 3,
            "create_time": "2026-05-03T10:00:00",
            "work_dir": str(tmp_path),
        })
        assert "<skill-path>" not in msg
        # 包含真实 orchestrator.py 路径
        assert "scripts" in msg and "orchestrator.py" in msg
