#!/usr/bin/env python3
"""
Schema Validator — 审计结果 JSON 的严格校验与交叉一致性检查。

对 audit_verdict.json 做：
1. 结构校验：必须字段、类型、枚举值
2. 交叉一致性：verdict 与 score/issues/criteria_results 之间的逻辑一致性
3. 自动修正：发现矛盾时降级 verdict 并生成修正说明
"""

# 合法的 verdict 枚举值
VALID_VERDICTS = {"PASS", "FAIL", "INCOMPLETE"}

# criteria_results 每项必须包含的字段
CRITERIA_REQUIRED_FIELDS = {"criterion", "passed", "evidence"}


_CN_VIOLATION_KEYWORDS = ("违反", "违背", "违犯", "违规", "破坏", "触犯", "未遵守", "不符")
_CN_NEGATION_PREFIXES = ("无", "未", "没", "不", "非", "毫无", "没有", "未发现", "无任何", "未出现")
_EN_VIOLATION_KEYWORDS = ("violat", "broke", "broken", "breach", "infringe")
_EN_NEGATION_TOKENS = ("no ", "not ", "without ", "never ", "free of ", "absent ", "negligible ")
_SENTENCE_SPLIT_RE = None  # lazy-compiled regex


def _split_sentences(text):
    global _SENTENCE_SPLIT_RE
    import re as _re
    if _SENTENCE_SPLIT_RE is None:
        # 中英分句：句号、问号、感叹号、换行（中英标点皆可），并保留分号边界
        _SENTENCE_SPLIT_RE = _re.compile(r"[。！？!\?；;\n\r]+")
    return _SENTENCE_SPLIT_RE.split(text)


def _cn_sentence_asserts_violation(sentence):
    """判断中文句子是否在断言铁律违规（剔除否定表述）。"""
    if "铁律" not in sentence:
        return False
    for kw in _CN_VIOLATION_KEYWORDS:
        idx = sentence.find(kw)
        while idx != -1:
            # 检查 kw 前 1~3 个字符内是否有否定词
            prefix = sentence[max(0, idx - 6):idx]
            negated = any(neg in prefix for neg in _CN_NEGATION_PREFIXES)
            if not negated:
                return True
            idx = sentence.find(kw, idx + len(kw))
    return False


def _en_sentence_asserts_violation(sentence_lower):
    if not any(t in sentence_lower for t in ("iron-rule", "iron_rule", "iron rule")):
        return False
    for kw in _EN_VIOLATION_KEYWORDS:
        idx = sentence_lower.find(kw)
        while idx != -1:
            prefix = sentence_lower[max(0, idx - 24):idx]
            negated = any(neg in prefix for neg in _EN_NEGATION_TOKENS)
            if not negated:
                return True
            idx = sentence_lower.find(kw, idx + len(kw))
    return False


def _has_iron_rule_violation(text):
    """检测文本是否在断言铁律违规（同句共现 + 排除否定表述）。

    用途:无论 verdict 为何,只要证据**断言**违反铁律,都强制降级为 FAIL。

    设计要点（防误伤）:
    1. 共现要求**同一句**内 — 跨段落同时出现"铁律"和"违反"不再触发
       （审计 prose 经常一段讲合规、另一段回顾历史违规）
    2. 否定前缀剔除 — "未违反铁律" / "无铁律违反" / "no iron-rule violation" 不触发
    3. 中英双语独立判定，互不影响
    """
    if not text:
        return False
    text_lower = text.lower()
    sentences = _split_sentences(text)
    sentences_lower = _split_sentences(text_lower)
    for s in sentences:
        if _cn_sentence_asserts_violation(s):
            return True
    for s in sentences_lower:
        if _en_sentence_asserts_violation(s):
            return True
    return False


class ValidationResult:
    """校验结果。"""
    __slots__ = ("valid", "errors", "warnings", "corrections", "corrected_data")

    def __init__(self):
        self.valid = True           # 结构是否合法
        self.errors = []            # 致命错误（结构不合法）
        self.warnings = []          # 警告（不阻塞但需注意）
        self.corrections = []       # 自动修正说明
        self.corrected_data = None  # 修正后的数据（如果有修正）


def _check_structure(data, result):
    """
    校验必须字段、类型和枚举值。
    返回 (verdict, score, issues, criteria_results) 或在出错时返回 None。
    """
    # 顶层必须是 dict
    if not isinstance(data, dict):
        result.valid = False
        result.errors.append("顶层数据必须是 dict，实际类型: {}".format(type(data).__name__))
        return None

    # --- verdict ---
    if "verdict" not in data:
        result.valid = False
        result.errors.append("缺少必须字段: verdict")
        return None

    verdict = data["verdict"]
    if not isinstance(verdict, str):
        result.valid = False
        result.errors.append(
            "verdict 必须是 str，实际类型: {}".format(type(verdict).__name__)
        )
        return None

    if verdict not in VALID_VERDICTS:
        result.valid = False
        result.errors.append(
            "verdict 值非法: '{}'，合法值为 {}".format(verdict, sorted(VALID_VERDICTS))
        )
        return None

    # --- score（可选）---
    score = data.get("score", None)
    if score is not None:
        if not isinstance(score, (int, float)):
            result.valid = False
            result.errors.append(
                "score 必须是 float 或 int，实际类型: {}".format(type(score).__name__)
            )
            return None

    # --- issues（可选）---
    issues = data.get("issues", None)
    if issues is not None:
        if not isinstance(issues, list):
            result.warnings.append(
                "issues 字段类型为 {}，已忽略".format(type(issues).__name__)
            )
            issues = None
        else:
            cleaned_issues = []
            for idx, item in enumerate(issues):
                if not isinstance(item, str):
                    result.warnings.append(
                        "issues[{}] 必须是 str，实际类型: {}，已跳过".format(idx, type(item).__name__)
                    )
                else:
                    cleaned_issues.append(item)
            issues = cleaned_issues

    # --- criteria_results（可选）---
    criteria_results = data.get("criteria_results", None)
    if criteria_results is not None:
        if not isinstance(criteria_results, list):
            result.valid = False
            result.errors.append(
                "criteria_results 必须是 list，实际类型: {}".format(
                    type(criteria_results).__name__
                )
            )
            return None
        filtered_criteria = []
        for idx, item in enumerate(criteria_results):
            if not isinstance(item, dict):
                result.warnings.append(
                    "criteria_results[{}] 必须是 dict，实际类型: {}，已跳过".format(
                        idx, type(item).__name__
                    )
                )
                continue
            for field in CRITERIA_REQUIRED_FIELDS:
                if field not in item:
                    result.valid = False
                    result.errors.append(
                        "criteria_results[{}] 缺少必须字段: {}".format(idx, field)
                    )
                    return None
            if not isinstance(item["criterion"], str):
                result.valid = False
                result.errors.append(
                    "criteria_results[{}].criterion 必须是 str，实际类型: {}".format(
                        idx, type(item["criterion"]).__name__
                    )
                )
                return None
            if not isinstance(item["passed"], bool):
                result.valid = False
                result.errors.append(
                    "criteria_results[{}].passed 必须是 bool，实际类型: {}".format(
                        idx, type(item["passed"]).__name__
                    )
                )
                return None
            if not isinstance(item["evidence"], str):
                result.valid = False
                result.errors.append(
                    "criteria_results[{}].evidence 必须是 str，实际类型: {}".format(
                        idx, type(item["evidence"]).__name__
                    )
                )
                return None
            filtered_criteria.append(item)
        criteria_results = filtered_criteria

    return verdict, score, issues, criteria_results


def _check_consistency(verdict, score, issues, criteria_results, pass_score_threshold, result, working):
    """
    交叉一致性校验，直接修改 result 和 working（工作副本）。
    """
    # score 超出范围 → clamp
    if score is not None:
        clamped = max(0.0, min(1.0, float(score)))
        if clamped != float(score):
            result.corrections.append(
                "score {:.4f} 超出 [0, 1] 范围，已 clamp 为 {:.4f}".format(score, clamped)
            )
            working["score"] = clamped
            score = clamped

    # PASS + issues 非空：不再自动降级。
    # issues 可以是 informational（如"轻微逻辑不一致但不影响安全性"），
    # 不应仅因 issues 非空就否定审计 agent 的 PASS 判定。
    # 审计 agent 给出 PASS 说明它综合评估后认为达标，issues 只是备注。

    # PASS + criteria_results 中有 passed=false → 降级 FAIL
    if verdict == "PASS" and criteria_results:
        failed_criteria = [
            item["criterion"] for item in criteria_results if not item["passed"]
        ]
        if failed_criteria:
            result.corrections.append(
                "verdict 为 PASS 但 criteria_results 中有 {} 项 passed=false（{}），已降级为 FAIL".format(
                    len(failed_criteria),
                    ", ".join(failed_criteria[:3]) + ("..." if len(failed_criteria) > 3 else ""),
                )
            )
            working["verdict"] = "FAIL"
            verdict = "FAIL"

    # PASS + score < threshold → 降级 FAIL
    if verdict == "PASS" and score is not None and score < pass_score_threshold:
        result.corrections.append(
            "verdict 为 PASS 但 score {:.4f} 低于阈值 {:.4f}，已降级为 FAIL".format(
                score, pass_score_threshold
            )
        )
        working["verdict"] = "FAIL"
        verdict = "FAIL"

    # PASS + score 缺失（score is None）→ 降级 FAIL
    # 不允许审计 agent 通过省略 score 来绕过门控；score 是必须给出的判据。
    if verdict == "PASS" and score is None:
        result.corrections.append(
            "verdict 为 PASS 但缺少 score 字段，无法判定是否达标，已降级为 FAIL"
        )
        working["verdict"] = "FAIL"
        verdict = "FAIL"

    # FAIL + issues 为空 → warning（不降级）
    if verdict == "FAIL" and issues is not None and len(issues) == 0:
        result.warnings.append(
            "verdict 为 FAIL 但 issues 为空列表，建议在 feedback 中补充失败原因"
        )

    # INCOMPLETE 一致性校验：防止「伪 INCOMPLETE」绕过 redo 计数与门控
    # 设计原则：INCOMPLETE 表示「量的不足而非质的问题」，因此对 score 低于阈值不强制降级
    # （那是 INCOMPLETE 的正常表现），但对「方向无法判定」与「铁律违规」必须降级。
    if verdict == "INCOMPLETE" and score is None:
        result.corrections.append(
            "verdict 为 INCOMPLETE 但缺少 score 字段，无法判定方向是否正确，已降级为 FAIL"
        )
        working["verdict"] = "FAIL"
        verdict = "FAIL"

    # 铁律违规检测：无论 verdict 为何，issues 或 criteria evidence 描述铁律违规时强制 FAIL
    # 防止审计 agent 用 INCOMPLETE/PASS 包装铁律违规事实绕过门控
    iron_violation_evidence = []
    if issues:
        for issue in issues:
            if _has_iron_rule_violation(issue):
                iron_violation_evidence.append("issues: " + issue[:120])
    if criteria_results:
        for item in criteria_results:
            if not item.get("passed", True) and _has_iron_rule_violation(item.get("evidence", "")):
                iron_violation_evidence.append(
                    "criteria '{}' evidence: {}".format(
                        (item.get("criterion", "") or "")[:80],
                        (item.get("evidence", "") or "")[:120],
                    )
                )

    if iron_violation_evidence and verdict in ("PASS", "INCOMPLETE"):
        result.corrections.append(
            "检测到铁律违规证据但 verdict={}，已强制降级为 FAIL。证据: {}".format(
                verdict,
                "; ".join(iron_violation_evidence[:3]),
            )
        )
        working["verdict"] = "FAIL"
        verdict = "FAIL"


def validate_audit_verdict(data, pass_score_threshold=0.8):
    """校验 audit_verdict.json 的结构和一致性。

    结构校验：
    - verdict: 必须存在，必须是 str，必须是 PASS/FAIL/INCOMPLETE 之一
    - score: 可选，如果存在必须是 float/int，范围 0.0-1.0
    - issues: 可选，如果存在必须是 list，每项必须是 str
    - criteria_results: 可选，如果存在必须是 list，每项必须是 dict 且包含
      criterion(str), passed(bool), evidence(str)

    交叉一致性校验（仅在结构合法时执行）：
    - PASS + 普通 issues 非空 → 保留 PASS（仅作为诊断记录）
    - PASS + criteria_results 中有 passed=false → 降级为 FAIL + correction 说明
    - PASS + score < pass_score_threshold → 降级为 FAIL + correction 说明
    - FAIL + issues 为空 → warning（不降级）
    - score 超出 0-1 范围 → clamp 到 [0, 1] + correction 说明

    返回 ValidationResult。
    """
    result = ValidationResult()

    parsed = _check_structure(data, result)
    if parsed is None:
        # 结构校验失败，跳过一致性检查
        return result

    verdict, score, issues, criteria_results = parsed

    # 构造工作副本，仅在有修正时赋给 corrected_data
    working = dict(data)

    _check_consistency(verdict, score, issues, criteria_results, pass_score_threshold, result, working)

    if result.corrections:
        result.corrected_data = working

    return result


def format_validation_feedback(result):
    """将校验结果格式化为人类可读的反馈文本，用于注入到审计反馈中。

    无任何问题时返回空字符串。
    """
    parts = []

    if result.errors:
        parts.append("[Schema 校验错误]")
        for err in result.errors:
            parts.append("  - {}".format(err))

    if result.corrections:
        parts.append("[自动修正]")
        for cor in result.corrections:
            parts.append("  - {}".format(cor))

    if result.warnings:
        parts.append("[警告]")
        for warn in result.warnings:
            parts.append("  - {}".format(warn))

    return "\n".join(parts)
