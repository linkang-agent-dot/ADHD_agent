# -*- coding: utf-8 -*-
"""Tests covering the bug-fix wave from the worker/checker review.

每个测试对应一个修复点，编号与 plan task 一致：
- T2: iron-rules.md 缺失/为空 → ERROR
- T9: BOM/前置空白/小写 verdict 解析
- T10: 双源 verdict 矛盾时取严格者
- T21: 审计标准单调递增（discovered-criteria.md）
- T22: tempdir symlink 不死循环
- T23: prompt 截断保留 output_section + 铁律
- T24: rate_limit 关键词收紧（不再误报业务文本）
- T8: INCOMPLETE → resume 不清 session
"""

import json
import os
import sys
import tempfile
import textwrap

import pytest

# conftest 已经把 scripts/ 加进 sys.path


# ---------------------------------------------------------------------------
# T2: iron-rules.md 缺失/空 → ERROR
# ---------------------------------------------------------------------------

class TestIronRulesPresence:
    def _setup(self, tmp_mission_dir, write_iron_rules=True, iron_rules_content="# 铁律\n\n1. 不许偷懒"):
        from state_manager import MissionState
        from auditor import Auditor

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        # criteria.md
        acc_dir = os.path.join(tmp_mission_dir, "acceptance")
        os.makedirs(acc_dir, exist_ok=True)
        with open(os.path.join(acc_dir, "criteria.md"), "w", encoding="utf-8") as f:
            f.write("# 验收标准\n1. 完成任务")

        # iron-rules.md
        ir_path = os.path.join(acc_dir, "iron-rules.md")
        if write_iron_rules:
            with open(ir_path, "w", encoding="utf-8") as f:
                f.write(iron_rules_content)

        # context.md + result.md
        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
            f.write("# 任务 t1")
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("# 结果")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        # 1.9: 明确使用 allow_empty_iron_rules=False 测试严格模式（新默认值为 True）
        return ms, Auditor(tmp_mission_dir, ms, {"allow_empty_iron_rules": False})

    def test_missing_iron_rules_returns_error(self, tmp_mission_dir):
        """iron-rules.md 不存在 → allow_empty_iron_rules=False 时直接返回 ERROR，不会启动 audit agent。"""
        ms, auditor = self._setup(tmp_mission_dir, write_iron_rules=False)

        # 即使 mock AgentRunner，也不应被调用——但加上 mock 让测试更健壮
        from agent_runner import AgentRunner
        called = {"hit": False}

        def fake_run(self_runner):
            called["hit"] = True
            from agent_runner import AgentResult as AR
            return AR(task_id="t1-audit", status="SUCCESS", output_text="VERDICT: PASS")

        AgentRunner.run = fake_run  # 不用 monkeypatch 也行，本测试结束前不会再用

        result = auditor.audit_task("t1")
        assert result.verdict == "ERROR"
        assert "iron-rules.md" in result.feedback or "铁律" in result.feedback
        assert called["hit"] is False, "iron-rules 缺失时不应启动 audit agent"

    def test_empty_iron_rules_returns_error(self, tmp_mission_dir):
        """iron-rules.md 存在但为空（仅空白）→ ERROR。"""
        ms, auditor = self._setup(tmp_mission_dir, write_iron_rules=True, iron_rules_content="   \n\n  ")
        result = auditor.audit_task("t1")
        assert result.verdict == "ERROR"
        assert "为空" in result.feedback or "空" in result.feedback

    def test_allow_empty_iron_rules_bypass(self, tmp_mission_dir, monkeypatch):
        """config.allow_empty_iron_rules=True → 缺失/空文件不再报 ERROR。"""
        from state_manager import MissionState
        from auditor import Auditor
        from agent_runner import AgentRunner, AgentResult as AR

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        acc_dir = os.path.join(tmp_mission_dir, "acceptance")
        os.makedirs(acc_dir, exist_ok=True)
        with open(os.path.join(acc_dir, "criteria.md"), "w", encoding="utf-8") as f:
            f.write("# 验收标准\n1. 完成任务")

        task_dir = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
            f.write("# 任务")
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("# 结果")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")

        auditor = Auditor(tmp_mission_dir, ms, {"allow_empty_iron_rules": True})

        # audit_verdict.json with score
        with open(os.path.join(task_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
            json.dump({"verdict": "PASS", "issues": [], "score": 0.9}, f)

        def fake_run(self_runner):
            return AR(task_id="t1-audit", status="SUCCESS", output_text="VERDICT: PASS")

        monkeypatch.setattr(AgentRunner, "run", fake_run)
        result = auditor.audit_task("t1")
        # iron-rules 缺失被显式放行，不再 ERROR
        assert result.verdict != "ERROR"


# ---------------------------------------------------------------------------
# T9: VERDICT 解析容错（BOM / 前置空白 / 小写 / markdown 标题前缀）
# ---------------------------------------------------------------------------

class TestVerdictExtractionTolerant:
    def test_bom_prefix(self):
        from auditor import Auditor
        text = "﻿VERDICT: PASS\n\n详情"
        verdict, passed = Auditor._extract_verdict(text)
        assert verdict == "PASS"
        assert passed is True

    def test_leading_whitespace(self):
        from auditor import Auditor
        verdict, _ = Auditor._extract_verdict("   VERDICT: FAIL\n")
        assert verdict == "FAIL"

    def test_markdown_heading_prefix(self):
        from auditor import Auditor
        verdict, _ = Auditor._extract_verdict("# VERDICT: PASS\n\n详情")
        assert verdict == "PASS"

    def test_markdown_emphasis(self):
        from auditor import Auditor
        verdict, _ = Auditor._extract_verdict("**VERDICT: PASS**\n")
        assert verdict == "PASS"

    def test_lowercase_verdict_keyword(self):
        from auditor import Auditor
        # "verdict:" 小写也应识别（实现里做了 upper）
        verdict, _ = Auditor._extract_verdict("verdict: pass\n")
        assert verdict == "PASS"

    def test_invalid_keyword_returns_error(self):
        from auditor import Auditor
        verdict, _ = Auditor._extract_verdict("STATUS: PASS\n")
        assert verdict == "ERROR"


# ---------------------------------------------------------------------------
# T10: 双源 verdict 矛盾 → 取严格者
# ---------------------------------------------------------------------------

class TestVerdictCrossConsistency:
    def _setup(self, tmp_mission_dir, json_verdict, md_verdict, json_score=0.9):
        from state_manager import MissionState
        from auditor import Auditor

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        acc = os.path.join(tmp_mission_dir, "acceptance")
        os.makedirs(acc, exist_ok=True)
        with open(os.path.join(acc, "criteria.md"), "w", encoding="utf-8") as f:
            f.write("# c\n1. ok")
        with open(os.path.join(acc, "iron-rules.md"), "w", encoding="utf-8") as f:
            f.write("# 铁律\n1. 不许偷懒")

        td = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(td, exist_ok=True)
        with open(os.path.join(td, "context.md"), "w", encoding="utf-8") as f:
            f.write("ctx")
        with open(os.path.join(td, "result.md"), "w", encoding="utf-8") as f:
            f.write("res")

        # JSON 文件
        with open(os.path.join(td, "audit_verdict.json"), "w", encoding="utf-8") as f:
            payload = {"verdict": json_verdict, "issues": [], "score": json_score}
            json.dump(payload, f)
        # audit.md 文件（记录第一行 VERDICT）
        with open(os.path.join(td, "audit.md"), "w", encoding="utf-8") as f:
            f.write("VERDICT: {}\n\n详情".format(md_verdict))

        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        return ms, Auditor(tmp_mission_dir, ms, {})

    def test_json_pass_md_fail_takes_fail(self, tmp_mission_dir, monkeypatch):
        """JSON=PASS / md=FAIL → 取严格者 FAIL。"""
        from agent_runner import AgentRunner, AgentResult as AR
        ms, auditor = self._setup(tmp_mission_dir, "PASS", "FAIL")

        def fake_run(self_runner):
            return AR(task_id="t1-audit", status="SUCCESS", output_text="x")
        monkeypatch.setattr(AgentRunner, "run", fake_run)

        result = auditor.audit_task("t1")
        assert result.verdict == "FAIL"
        assert any("不一致" in i for i in result.issues), "应在 issues 中记录双源不一致"

    def test_json_pass_md_incomplete_takes_incomplete(self, tmp_mission_dir, monkeypatch):
        """JSON=PASS / md=INCOMPLETE → INCOMPLETE 严格于 PASS。"""
        from agent_runner import AgentRunner, AgentResult as AR
        ms, auditor = self._setup(tmp_mission_dir, "PASS", "INCOMPLETE")

        def fake_run(self_runner):
            return AR(task_id="t1-audit", status="SUCCESS", output_text="x")
        monkeypatch.setattr(AgentRunner, "run", fake_run)
        result = auditor.audit_task("t1")
        assert result.verdict == "INCOMPLETE"

    def test_consistent_both_pass(self, tmp_mission_dir, monkeypatch):
        """JSON=PASS / md=PASS → 一致，正常 PASS。"""
        from agent_runner import AgentRunner, AgentResult as AR
        ms, auditor = self._setup(tmp_mission_dir, "PASS", "PASS")

        def fake_run(self_runner):
            return AR(task_id="t1-audit", status="SUCCESS", output_text="x")
        monkeypatch.setattr(AgentRunner, "run", fake_run)
        result = auditor.audit_task("t1")
        assert result.verdict == "PASS"


# ---------------------------------------------------------------------------
# T21: 审计标准单调递增 — discovered-criteria.md 累积 + 下轮 prompt 包含
# ---------------------------------------------------------------------------

class TestMonotonicCriteria:
    def _make_auditor(self, tmp_mission_dir):
        from state_manager import MissionState
        from auditor import Auditor

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        acc = os.path.join(tmp_mission_dir, "acceptance")
        os.makedirs(acc, exist_ok=True)
        with open(os.path.join(acc, "criteria.md"), "w", encoding="utf-8") as f:
            f.write("# c\n1. ok")
        with open(os.path.join(acc, "iron-rules.md"), "w", encoding="utf-8") as f:
            f.write("# 铁律\n1. 不许偷懒")

        td = os.path.join(tmp_mission_dir, "tasks", "t1")
        os.makedirs(td, exist_ok=True)
        return ms, Auditor(tmp_mission_dir, ms, {}), td

    def test_first_fail_writes_discovered_criteria(self, tmp_mission_dir):
        from auditor import AuditResult
        ms, auditor, td = self._make_auditor(tmp_mission_dir)

        # 写 audit_verdict.json 模拟新发现的 criteria_results 失败项
        with open(os.path.join(td, "audit_verdict.json"), "w", encoding="utf-8") as f:
            json.dump({
                "verdict": "FAIL",
                "score": 0.4,
                "issues": ["缺少 trim 处理", "未实现批量删除"],
                "criteria_results": [
                    {"criterion": "处理空字符串", "passed": False, "evidence": "未处理"},
                ],
                "new_quality_findings": [
                    {
                        "criterion": "新增输入必须 trim",
                        "blocking": True,
                        "evidence": "输入处理路径没有 trim()",
                    },
                    {
                        "criterion": "必须实现批量删除",
                        "blocking": True,
                        "evidence": "批量删除入口缺失",
                    },
                ],
            }, f)

        ar = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            issues=["缺少 trim 处理", "未实现批量删除"],
            score=0.4,
        )
        auditor._append_discovered_criteria("t1", ar)

        disc_path = os.path.join(tmp_mission_dir, "acceptance", "discovered-criteria.md")
        assert os.path.isfile(disc_path)
        with open(disc_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "缺少 trim 处理" not in content
        assert "未实现批量删除" not in content
        assert "新增输入必须 trim" in content
        assert "必须实现批量删除" in content
        assert "处理空字符串" in content
        # 头部说明应该存在
        assert "单调递增" in content

    def test_dedup_across_rounds(self, tmp_mission_dir):
        """相同结构化 finding 第二次出现不应重复写入。"""
        from auditor import AuditResult
        ms, auditor, td = self._make_auditor(tmp_mission_dir)

        ar = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            issues=["软备注"], score=0.4,
            verdict_data={
                "verdict": "FAIL",
                "issues": ["软备注"],
                "criteria_results": [],
                "new_quality_findings": [
                    {
                        "criterion": "缺少 trim 处理",
                        "blocking": True,
                        "evidence": "输入路径没有 trim()",
                    },
                    {
                        "criterion": "重复问题 X",
                        "blocking": True,
                        "evidence": "重复问题 X 的证据",
                    },
                ],
            },
        )
        auditor._append_discovered_criteria("t1", ar)
        auditor._append_discovered_criteria("t1", ar)  # 第二次

        disc_path = os.path.join(tmp_mission_dir, "acceptance", "discovered-criteria.md")
        with open(disc_path, "r", encoding="utf-8") as f:
            content = f.read()
        # 每条 issue 只应出现一次
        assert content.count("缺少 trim 处理") == 1
        assert content.count("- [t1] 重复问题 X") == 1

    def test_audit_prompt_includes_discovered_criteria(self, tmp_mission_dir):
        """discovered-criteria.md 存在时 audit prompt 必须包含其路径。"""
        ms, auditor, td = self._make_auditor(tmp_mission_dir)
        # 预先写入 discovered-criteria.md
        disc_path = os.path.join(tmp_mission_dir, "acceptance", "discovered-criteria.md")
        with open(disc_path, "w", encoding="utf-8") as f:
            f.write("# 历轮发现\n- [t1 @ 2026-01-01] 旧问题\n")

        prompt = auditor._build_audit_prompt("t1")
        assert "discovered-criteria.md" in prompt
        assert "单调递增" in prompt


# ---------------------------------------------------------------------------
# T22: tempdir copytree 不会因符号链接死循环
# ---------------------------------------------------------------------------

class TestTempdirSymlinkSafe:
    @pytest.mark.skipif(sys.platform == "win32",
                        reason="Windows 创建 symlink 通常需要管理员权限，跳过")
    def test_symlink_to_ancestor_does_not_loop(self, tmp_path, monkeypatch):
        """input_files 含指向祖先的软链时不应死循环。"""
        from orchestrator import MissionOrchestrator
        from state_manager import MissionState

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # 构造目录 work/a/b 含一个指向 work/a 的软链
        a = work_dir / "a"
        b = a / "b"
        b.mkdir(parents=True)
        (b / "file.txt").write_text("data", encoding="utf-8")
        # b/loop -> a（向上指）
        os.symlink(str(a), str(b / "loop"), target_is_directory=True)

        mission_dir = tmp_path / ".simple-harness"
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            (mission_dir / sub).mkdir(parents=True)

        ms = MissionState(str(mission_dir))
        ms.init_mission(work_dir=str(work_dir))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1", "input_files": ["a"]}])
        ms.advance_phase("EXECUTING")

        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = {"max_input_total_bytes": 50 * 1024}  # 50KB 上限
        orch.mission_dir = str(mission_dir)
        orch.work_dir = str(work_dir)
        orch._log = lambda *a, **k: None

        # _create_tempdir 不应陷入死循环；softlink 保留为 link
        td = orch._create_tempdir("t1")
        assert td is not None
        # 复制后的 b/loop 应该是 symlink 而不是被解引用成完整子树
        copied_loop = os.path.join(td, "a", "b", "loop")
        # 注：os.path.exists 会跟随软链，os.path.islink 才能识别
        assert os.path.islink(copied_loop), "软链应被保留而非解引用"


# ---------------------------------------------------------------------------
# T23: prompt 截断保留 output_section + 结尾铁律
# ---------------------------------------------------------------------------

class TestPromptTruncation:
    def test_truncation_preserves_output_section_and_iron_rules(self, tmp_path):
        from orchestrator import MissionOrchestrator
        from state_manager import MissionState

        mission_dir = tmp_path / ".simple-harness"
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            (mission_dir / sub).mkdir(parents=True)

        # 构造一个超长 shared-context.md（150KB）
        huge_shared = "X" * (150 * 1024)
        (mission_dir / "tasks" / "shared-context.md").write_text(
            huge_shared, encoding="utf-8")

        # iron-rules.md 含独特字符串
        iron_text = "MUST_KEEP_IRON_RULES_TOKEN"
        (mission_dir / "acceptance" / "iron-rules.md").write_text(
            "# 铁律\n\n1. " + iron_text, encoding="utf-8")
        # criteria.md
        (mission_dir / "acceptance" / "criteria.md").write_text(
            "# 标准\n1. ok", encoding="utf-8")

        # task context
        td = mission_dir / "tasks" / "t1"
        td.mkdir()
        task_ctx_token = "MUST_KEEP_TASK_CTX_TOKEN"
        (td / "context.md").write_text(
            "# Task\n" + task_ctx_token + "\n", encoding="utf-8")

        ms = MissionState(str(mission_dir))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        orch = MissionOrchestrator.__new__(MissionOrchestrator)
        orch.state = ms
        orch.config = {}
        orch.mission_dir = str(mission_dir)
        orch.work_dir = str(tmp_path)

        prompt = orch._load_task_prompt("t1")

        # 必须保留：result_path（output_section）
        assert "result.md" in prompt
        # 必须保留：task context token
        assert task_ctx_token in prompt
        # 必须保留：结尾铁律 token
        assert iron_text in prompt
        # 应该有截断说明
        assert "截断" in prompt
        # 总长不超过 100k + 余量
        assert len(prompt) <= 110000


# ---------------------------------------------------------------------------
# T24: rate_limit 关键词收紧不再误报业务文本
# ---------------------------------------------------------------------------

class TestRateLimitPatternStricter:
    def test_business_overloaded_text_not_triggers(self):
        """业务日志含 monster/feature overloaded 等中性短语不应触发。"""
        from cli_adapter import build_adapter
        adapter = build_adapter("claude")
        # 这些是常见业务/翻译文本，不是 API 限流
        assert adapter.detect_rate_limit("monster overloaded with damage") is False
        assert adapter.detect_rate_limit("Feature overloaded sample text") is False
        assert adapter.detect_rate_limit("buffer over capacity check") is False

    def test_api_overloaded_text_triggers(self):
        """真正的 API 过载文案应触发。"""
        from cli_adapter import build_adapter
        adapter = build_adapter("claude")
        assert adapter.detect_rate_limit("Claude is overloaded, please retry") is True
        assert adapter.detect_rate_limit("Server is overloaded.") is True
        assert adapter.detect_rate_limit("API over capacity") is True
        assert adapter.detect_rate_limit("HTTP 429: Too Many Requests") is True


# ---------------------------------------------------------------------------
# T8: INCOMPLETE 走 last_audit_verdict 区分，resume 不清 session
# ---------------------------------------------------------------------------

class TestIncompleteResumeKeepsSession:
    def test_incomplete_marks_last_audit_verdict(self, tmp_mission_dir):
        """handle_audit_incomplete 必须设置 last_audit_verdict='INCOMPLETE'。"""
        from state_manager import MissionState
        from auditor import Auditor, AuditResult

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", session_id="sess-abc")

        # 必须先把 task 推到 AUDIT_FAIL 状态（合法转换）才能走 handle_audit_incomplete
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="AUDIT_FAIL")

        auditor = Auditor(tmp_mission_dir, ms, {})
        ar = AuditResult(
            task_id="t1", passed=False, verdict="INCOMPLETE",
            issues=["还差 X"], feedback="未完成",
        )
        auditor.handle_audit_incomplete("t1", ar)

        t1 = ms.get_task("t1")
        assert t1["last_audit_verdict"] == "INCOMPLETE"
        # session_id 应当被保留
        assert t1["session_id"] == "sess-abc"
        assert t1["status"] == "PENDING"

    def test_fail_marks_last_audit_verdict(self, tmp_mission_dir):
        """handle_audit_failure 必须设置 last_audit_verdict='FAIL'。"""
        from state_manager import MissionState
        from auditor import Auditor, AuditResult

        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t1", status="AUDIT_FAIL")

        auditor = Auditor(tmp_mission_dir, ms, {})
        ar = AuditResult(
            task_id="t1", passed=False, verdict="FAIL",
            issues=["错"], feedback="未通过",
        )
        auditor.handle_audit_failure("t1", ar)

        t1 = ms.get_task("t1")
        assert t1["last_audit_verdict"] == "FAIL"
