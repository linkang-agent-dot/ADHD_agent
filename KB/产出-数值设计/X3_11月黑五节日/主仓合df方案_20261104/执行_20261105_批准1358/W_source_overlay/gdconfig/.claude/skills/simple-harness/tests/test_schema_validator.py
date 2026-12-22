# -*- coding: utf-8 -*-
"""Tests for schema_validator.py"""

import pytest
from schema_validator import validate_audit_verdict, format_validation_feedback


# ---------------------------------------------------------------------------
# 辅助数据
# ---------------------------------------------------------------------------

def _full_data():
    return {
        "verdict": "PASS",
        "score": 0.9,
        "issues": [],
        "criteria_results": [
            {"criterion": "功能完整", "passed": True, "evidence": "所有接口均已实现"},
        ],
    }


# ---------------------------------------------------------------------------
# 结构校验
# ---------------------------------------------------------------------------

def test_valid_full_data():
    result = validate_audit_verdict(_full_data())
    assert result.valid is True
    assert result.errors == []


def test_valid_minimal():
    result = validate_audit_verdict({"verdict": "PASS"})
    assert result.valid is True
    assert result.errors == []


def test_missing_verdict():
    result = validate_audit_verdict({"score": 0.9})
    assert result.valid is False
    assert any("verdict" in e for e in result.errors)


def test_invalid_verdict_type():
    result = validate_audit_verdict({"verdict": 123})
    assert result.valid is False
    assert any("str" in e for e in result.errors)


def test_invalid_verdict_value():
    result = validate_audit_verdict({"verdict": "UNKNOWN"})
    assert result.valid is False
    assert any("UNKNOWN" in e for e in result.errors)


def test_invalid_score_type():
    result = validate_audit_verdict({"verdict": "PASS", "score": "high"})
    assert result.valid is False
    assert any("score" in e for e in result.errors)


def test_score_out_of_range_high():
    result = validate_audit_verdict({"verdict": "FAIL", "score": 1.5})
    assert result.valid is True
    assert any("1.5" in c or "clamp" in c for c in result.corrections)
    assert result.corrected_data["score"] == 1.0


def test_score_out_of_range_low():
    result = validate_audit_verdict({"verdict": "FAIL", "score": -0.5})
    assert result.valid is True
    assert any("clamp" in c for c in result.corrections)
    assert result.corrected_data["score"] == 0.0


def test_invalid_issues_type():
    """Non-list issues → warning + treated as None (tolerant degradation)."""
    result = validate_audit_verdict({"verdict": "PASS", "issues": "no issues"})
    assert result.valid is True
    assert any("issues" in w for w in result.warnings)


def test_invalid_issues_item():
    """Non-str items in issues → warning + skipped (tolerant degradation)."""
    result = validate_audit_verdict({"verdict": "FAIL", "issues": [42]})
    assert result.valid is True
    assert any("issues" in w for w in result.warnings)


def test_invalid_criteria_results_type():
    result = validate_audit_verdict({"verdict": "PASS", "criteria_results": "ok"})
    assert result.valid is False
    assert any("criteria_results" in e for e in result.errors)


def test_invalid_criteria_result_item_missing_fields():
    data = {
        "verdict": "PASS",
        "criteria_results": [{"passed": True, "evidence": "ok"}],  # 缺少 criterion
    }
    result = validate_audit_verdict(data)
    assert result.valid is False
    assert any("criterion" in e for e in result.errors)


def test_invalid_criteria_result_passed_type():
    data = {
        "verdict": "PASS",
        "criteria_results": [
            {"criterion": "测试", "passed": "yes", "evidence": "ok"}
        ],
    }
    result = validate_audit_verdict(data)
    assert result.valid is False
    assert any("passed" in e for e in result.errors)


def test_not_a_dict():
    result = validate_audit_verdict(["verdict", "PASS"])
    assert result.valid is False
    assert any("dict" in e for e in result.errors)


# ---------------------------------------------------------------------------
# 交叉一致性
# ---------------------------------------------------------------------------

def test_pass_with_issues_downgrades():
    data = {"verdict": "PASS", "issues": ["存在问题"]}
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert result.corrected_data["verdict"] == "FAIL"
    assert len(result.corrections) >= 1


def test_pass_with_failed_criteria_downgrades():
    data = {
        "verdict": "PASS",
        "criteria_results": [
            {"criterion": "功能完整", "passed": False, "evidence": "未实现"}
        ],
    }
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert result.corrected_data["verdict"] == "FAIL"
    assert len(result.corrections) >= 1


def test_pass_with_low_score_downgrades():
    data = {"verdict": "PASS", "score": 0.5}
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert result.corrected_data["verdict"] == "FAIL"
    assert len(result.corrections) >= 1


def test_fail_with_empty_issues_warns():
    data = {"verdict": "FAIL", "issues": []}
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert result.corrections == []          # 不降级
    assert len(result.warnings) >= 1


def test_pass_high_score_no_issues_ok():
    data = {"verdict": "PASS", "score": 0.9, "issues": []}
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert result.corrections == []
    assert result.corrected_data is None


def test_multiple_corrections():
    # PASS + score 超范围 → score clamp correction
    # issues 非空不再触发降级（审计 agent 的 PASS 判定应被尊重）
    data = {"verdict": "PASS", "score": 1.5, "issues": ["问题一"]}
    result = validate_audit_verdict(data)
    assert result.valid is True
    assert len(result.corrections) >= 1  # score clamp
    assert any("clamp" in c or "范围" in c for c in result.corrections)


def test_custom_threshold():
    data = {"verdict": "PASS", "score": 0.65}
    result = validate_audit_verdict(data, pass_score_threshold=0.6)
    assert result.valid is True
    assert result.corrections == []
    assert result.corrected_data is None


# ---------------------------------------------------------------------------
# format_validation_feedback
# ---------------------------------------------------------------------------

def test_format_with_errors():
    data = {"score": 0.9}  # 缺少 verdict
    result = validate_audit_verdict(data)
    feedback = format_validation_feedback(result)
    assert "错误" in feedback or "verdict" in feedback


def test_format_with_corrections():
    data = {"verdict": "PASS", "issues": ["有问题"]}
    result = validate_audit_verdict(data)
    feedback = format_validation_feedback(result)
    assert "修正" in feedback or "降级" in feedback


def test_format_empty():
    data = {"verdict": "PASS", "score": 0.9, "issues": []}
    result = validate_audit_verdict(data)
    feedback = format_validation_feedback(result)
    assert feedback == ""


# ---------------------------------------------------------------------------
# 1.2 INCOMPLETE 一致性校验：防止「伪 INCOMPLETE」绕过门控
# ---------------------------------------------------------------------------


class TestIncompleteConsistency:
    """INCOMPLETE 一致性 — score 缺失或 issues/criteria 含铁律违规时强制降级 FAIL。"""

    def test_incomplete_missing_score_downgrades(self):
        data = {"verdict": "INCOMPLETE", "issues": ["仍需补充测试"]}
        result = validate_audit_verdict(data)
        assert result.valid is True
        assert result.corrected_data["verdict"] == "FAIL"
        assert any("INCOMPLETE" in c and "score" in c for c in result.corrections)

    def test_incomplete_with_score_low_kept(self):
        # INCOMPLETE 本身就承认未达标，score 低于阈值是预期表现，不降级
        data = {"verdict": "INCOMPLETE", "score": 0.5, "issues": ["未实现 X"]}
        result = validate_audit_verdict(data)
        assert result.valid is True
        # score=0.5 在 [0,1] 范围内不 clamp，且不因 INCOMPLETE+低分降级
        assert result.corrected_data is None or result.corrected_data["verdict"] == "INCOMPLETE"

    def test_incomplete_with_normal_issues_kept(self):
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.6,
            "issues": ["接口 X 未实现", "缺少单元测试"],
        }
        result = validate_audit_verdict(data)
        assert result.valid is True
        # 普通缺漏不触发铁律降级，保留 INCOMPLETE
        assert result.corrected_data is None or result.corrected_data["verdict"] == "INCOMPLETE"


class TestIronRuleViolationDowngrade:
    """无论 verdict 为何，issues / criteria evidence 描述铁律违规时强制 FAIL。"""

    def test_pass_with_iron_rule_violation_in_issues(self):
        # PASS + 铁律关键词 issues 应降级；普通 issues 仅作为诊断记录
        data = {
            "verdict": "PASS",
            "score": 0.9,
            "issues": ["违反铁律: 提交了带 TODO 的占位代码"],
        }
        result = validate_audit_verdict(data)
        assert result.corrected_data["verdict"] == "FAIL"

    def test_incomplete_with_iron_rule_violation_in_issues_chinese(self):
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.7,
            "issues": ["worker 违背铁律(禁止糊弄)，提交了空壳实现"],
        }
        result = validate_audit_verdict(data)
        assert result.corrected_data["verdict"] == "FAIL"
        assert any("铁律违规" in c for c in result.corrections)

    def test_incomplete_with_iron_rule_violation_english(self):
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.7,
            "issues": ["worker has violated iron-rule about no placeholder code"],
        }
        result = validate_audit_verdict(data)
        assert result.corrected_data["verdict"] == "FAIL"

    def test_incomplete_with_iron_rule_in_criteria_evidence(self):
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.7,
            "criteria_results": [
                {
                    "criterion": "代码质量",
                    "passed": False,
                    "evidence": "存在空壳函数,违反铁律「禁止占位代码」",
                },
            ],
        }
        result = validate_audit_verdict(data)
        assert result.corrected_data["verdict"] == "FAIL"

    def test_iron_rule_passed_criteria_not_downgraded(self):
        # criteria 中铁律被遵守(passed=true) → 不应降级
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.7,
            "criteria_results": [
                {
                    "criterion": "铁律遵守",
                    "passed": True,
                    "evidence": "已遵守所有铁律,无违反",
                },
            ],
        }
        result = validate_audit_verdict(data)
        # passed=true 的 criteria evidence 不被铁律检测扫描
        assert result.corrected_data is None or result.corrected_data["verdict"] == "INCOMPLETE"

    def test_iron_rule_negative_phrasing_not_match(self):
        # "no iron-rule problem" 这种否定表述不应误判
        data = {
            "verdict": "INCOMPLETE",
            "score": 0.7,
            "issues": ["完成度 80%,no iron-rule problem detected"],
        }
        result = validate_audit_verdict(data)
        # "iron-rule" 需要与"violat/broke/breach"共现才触发,这里只有 "problem" 不匹配
        assert result.corrected_data is None or result.corrected_data["verdict"] == "INCOMPLETE"

    def test_iron_rule_violation_pass_path_records_correction(self):
        # PASS + 铁律违规 issues —— 应降级 FAIL，且 corrections 包含铁律诊断
        data = {
            "verdict": "PASS",
            "score": 0.95,
            "issues": ["违反铁律: 修改了未声明的输出文件"],
            "criteria_results": [],
        }
        result = validate_audit_verdict(data)
        assert result.corrected_data["verdict"] == "FAIL"
        assert any(("铁律违规" in c) or ("issues 非空" in c) for c in result.corrections)


# P-CHK-3.2
def test_iron_rule_in_audit_md_text_forces_fail(tmp_path):
    """audit.md 正文含铁律违规描述时，_parse_verdict_from_file 强制 FAIL。"""
    import os
    import sys
    # scripts/ is already on sys.path via conftest
    from auditor import Auditor
    from agent_runner import AgentResult as AR

    # 构建最小 mission dir
    mission_dir = str(tmp_path / ".simple-harness")
    acc_dir = os.path.join(mission_dir, "acceptance")
    task_dir = os.path.join(mission_dir, "tasks", "t1")
    os.makedirs(acc_dir, exist_ok=True)
    os.makedirs(task_dir, exist_ok=True)

    from state_manager import MissionState
    ms = MissionState(mission_dir)
    ms.init_mission(work_dir="/test")
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t1", "name": "T1"}])
    ms.advance_phase("EXECUTING")

    with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
        f.write("# 任务 t1")
    with open(os.path.join(acc_dir, "criteria.md"), "w", encoding="utf-8") as f:
        f.write("# 验收标准")
    with open(os.path.join(acc_dir, "iron-rules.md"), "w", encoding="utf-8") as f:
        f.write("# 铁律\n\n1. 不许偷懒")

    auditor = Auditor(mission_dir, ms, {})

    # audit.md 声明 PASS 但正文含铁律违规描述
    audit_md_path = os.path.join(task_dir, "audit.md")
    with open(audit_md_path, "w", encoding="utf-8") as f:
        f.write("VERDICT: PASS\nSCORE: 0.9\n\n工作中违反铁律，修改了禁止修改的文件。")

    agent_result = AR(task_id="t1-audit", status="SUCCESS", output_text="VERDICT: PASS")
    result = auditor._parse_verdict_from_file("t1", audit_md_path, agent_result)
    assert result is not None
    assert result.verdict == "FAIL"
    assert result.passed is False
    assert any("铁律" in i for i in (result.issues or []))


# 同句共现 + 否定剔除 — 防止跨段落"铁律"+"违反"误伤通过的审计 prose
class TestIronRuleSentenceLevelDetection:
    """_has_iron_rule_violation 必须要求**同一句**断言违规，且能识别否定表述。"""

    def test_cross_sentence_no_match(self):
        # 关键退化案例：审计 prose 一段讲合规、另一段回顾历史违规
        # 文档同时含「铁律」和「违反」但分布在不同句子里 → 不应触发
        from schema_validator import _has_iron_rule_violation
        text = (
            "## A5: IR-1~IR-9 铁律证据齐全 — PASS\n\n"
            "全部铁律均有具体工具证据，本次完整通过。\n\n"
            "## A8 历史回顾\n\n"
            "task-005 历史上发生过 6 次同模式违反，本次为首次完整执行。"
        )
        assert _has_iron_rule_violation(text) is False

    def test_same_sentence_match(self):
        # 同句共现 — 触发降级
        from schema_validator import _has_iron_rule_violation
        text = "本次提交违反铁律：修改了禁止修改的输出文件。"
        assert _has_iron_rule_violation(text) is True

    def test_negated_chinese_no_match_with_未(self):
        # "未违反铁律" 应被识别为否定，不触发
        from schema_validator import _has_iron_rule_violation
        text = "本次审计未违反任何铁律，全部通过。"
        assert _has_iron_rule_violation(text) is False

    def test_negated_chinese_no_match_with_无(self):
        from schema_validator import _has_iron_rule_violation
        text = "结论：无铁律违反情况发生。"
        assert _has_iron_rule_violation(text) is False

    def test_negated_chinese_no_match_with_未发现(self):
        from schema_validator import _has_iron_rule_violation
        text = "未发现铁律违规，audit 通过。"
        assert _has_iron_rule_violation(text) is False

    def test_english_negated_no_match(self):
        from schema_validator import _has_iron_rule_violation
        text = "No iron-rule violation detected. Audit passes."
        assert _has_iron_rule_violation(text) is False

    def test_english_positive_match(self):
        from schema_validator import _has_iron_rule_violation
        text = "Worker violated iron-rule about no placeholder code."
        assert _has_iron_rule_violation(text) is True

    def test_attempt_7_audit_md_pattern_no_match(self):
        # 复刻 task-005 attempt 7 的真实模式：
        # 句 A 讲铁律证据齐全（无违反类词），句 B 历史性提到「违反」但无「铁律」二字。
        # 旧检测器：text 里既有「铁律」又有「违反」 → 误触发
        # 新检测器：要求同句共现 → 不触发
        from schema_validator import _has_iron_rule_violation
        text = (
            "### A5: IR-1~IR-9 铁律证据齐全 — PASS\n"
            "- IR-1 FK 自查: 全部 FK 类错误均直接读目标 TSV 并引用具体行号 ✓\n\n"
            "### A8 — 所有表在单次 run 全部完成 — PASS\n"
            "- change_count: 5\n"
            "- 修复 task-005 历史性 A8 违反（连续 6+ 次仅修复 2-4 张表，本次首次全部审计）\n"
        )
        assert _has_iron_rule_violation(text) is False

    def test_legacy_global_detection_still_catches_real_violation(self):
        # 防止 over-fix：真实违规仍要被抓住
        from schema_validator import _has_iron_rule_violation
        text = (
            "## 审计结论\n\n"
            "VERDICT: PASS\n"
            "## 实际问题\n\n"
            "实施过程中违反了 IR-3 铁律，未对枚举字段做 def_*.go grep 自查。"
        )
        assert _has_iron_rule_violation(text) is True
