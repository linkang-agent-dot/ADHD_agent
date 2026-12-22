#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Output Validator — Worker 产出的确定性预校验。

在审计 agent 启动前，Python 先做一轮确定性检查：
1. result.md 是否存在且非空
2. result.md 是否包含关键 section（执行摘要、产出物清单）
3. 声明的 output_files 是否实际存在于文件系统
4. output_files 文件大小是否合理（>0 bytes）

预校验失败时生成结构化反馈，调用方可据此决定是否跳过审计 agent。
"""

import json
import os
import re


# result.md 关键 section 标题匹配模式（任意一个即可）
RESULT_SECTION_PATTERNS = [
    r"^##\s+Turn\s+\d+",
    r"^##\s+执行摘要",
    r"^##\s+Agent\s+输出",
    r"^##\s+详细步骤",
    r"^##\s+产出物清单",
    r"^##\s+工作结果",
    r"^##\s+Summary",
    r"^##\s+Results?",
    r"^###\s+Thinking",
    r"^###\s+Output",
    r"^###\s+Tool:",
]


class PreCheckResult:
    """预校验结果。"""
    __slots__ = ("passed", "errors", "warnings")

    def __init__(self):
        self.passed = True
        self.errors = []    # 致命问题（应跳过审计，直接 FAIL）
        self.warnings = []  # 非致命问题（仍启动审计，但在反馈中提示）


def _load_output_files(mission_dir, task_id):
    """从 mission.json 读取指定 task 的 output_files 列表。

    返回 (output_files, task_found) 元组。
    task_found=False 表示 mission.json 中找不到该 task_id。
    """
    mission_json = os.path.join(mission_dir, "mission.json")
    if not os.path.isfile(mission_json):
        return [], False

    try:
        with open(mission_json, "r", encoding="utf-8") as f:
            state = json.load(f)
    except (json.JSONDecodeError, IOError):
        return [], False

    task = None
    for t in state.get("tasks", []):
        if t.get("id") == task_id:
            task = t
            break

    if task is None:
        return [], False

    output_files = task.get("output_files", []) if task else []
    return output_files, True


def validate_worker_output(mission_dir, task_id, work_dir):
    """校验 Worker agent 的产出。

    检查项：
    1. result.md 存在性和非空性
    2. result.md 内容结构（检查是否包含关键 section 标题）
       - 只要包含任意一个关键 section 标题就算通过
    3. output_files 存在性检查（从 mission.json 读取 task 的 output_files 列表）
       - 文件路径相对于 work_dir
       - 支持目录级别声明
    4. output_files 文件大小检查（0 字节文件 → warning）

    参数：
    - mission_dir: .simple-harness 目录路径
    - task_id: 任务 ID
    - work_dir: 工作目录（output_files 的基准路径）

    返回 PreCheckResult。
    """
    result = PreCheckResult()

    # ------------------------------------------------------------------ #
    # 1 & 2. 检查 result.md
    # ------------------------------------------------------------------ #
    result_md_path = os.path.join(mission_dir, "tasks", task_id, "result.md")

    if not os.path.isfile(result_md_path):
        result.passed = False
        result.errors.append("result.md 不存在: {}".format(result_md_path))
        # result.md 缺失时无需继续检查内容，但仍继续检查 output_files
    else:
        try:
            with open(result_md_path, "r", encoding="utf-8") as f:
                content = f.read()
        except IOError as e:
            result.passed = False
            result.errors.append("result.md 读取失败: {}".format(e))
            content = ""

        if content is not None and len(content.strip()) == 0:
            result.passed = False
            result.errors.append("result.md 为空文件")
        elif content:
            # 检查是否包含任意一个关键 section 标题
            has_section = any(
                re.search(pattern, content, re.MULTILINE)
                for pattern in RESULT_SECTION_PATTERNS
            )
            if not has_section:
                # worker 可能用自定义格式，降级为 warning
                result.warnings.append(
                    "result.md 未包含标准 section 标题（如 ## 执行摘要、## Agent 输出 等），"
                    "可能是 worker 自定义格式，审计 agent 仍会启动"
                )

    # ------------------------------------------------------------------ #
    # 3 & 4. 检查 output_files
    # ------------------------------------------------------------------ #
    output_files, task_found = _load_output_files(mission_dir, task_id)

    if not task_found:
        # 找不到 task_id 不阻塞，可能是手动创建的任务
        result.warnings.append(
            "mission.json 中找不到 task_id={}，跳过 output_files 检查".format(task_id)
        )
    else:
        allowed_work_dir = os.path.realpath(work_dir)
        for rel_path in output_files:
            # 规范化路径分隔符
            normalized = rel_path.replace("\\", "/")
            abs_path = os.path.join(work_dir, normalized)
            # 1.1: realpath 二次防御 — 拒绝指向 work_dir 外部的路径
            abs_resolved = os.path.realpath(abs_path)
            if not (abs_resolved.startswith(allowed_work_dir + os.sep) or
                    abs_resolved == allowed_work_dir):
                result.passed = False
                result.errors.append(
                    "output_files 路径穿越被拒绝: {}".format(normalized))
                continue

            if not os.path.exists(abs_path):
                result.passed = False
                result.errors.append(
                    "output_files 声明的路径不存在: {} (完整路径: {})".format(
                        normalized, abs_path)
                )
                continue

            # 目录不检查大小
            if os.path.isdir(abs_path):
                continue

            # 文件存在但大小为 0
            if os.path.getsize(abs_path) == 0:
                result.warnings.append(
                    "output_files 中的文件大小为 0 字节: {}".format(normalized)
                )

    # ------------------------------------------------------------------ #
    # 5. 指纹变更报告检查（change_report.json）
    #    any_change=false 不再作为 PRE-GATE 阻断审计。
    #    改为 warning 信号，交由审计 agent 综合判断（Read 文件 + run-one 实测）。
    #    审计 agent 在正式审计失败后，可参考此信号判断 worker 是否偷懒。
    # ------------------------------------------------------------------ #
    if task_found and output_files:
        _check_change_report(mission_dir, task_id, result)

    return result


def _check_change_report(mission_dir, task_id, result):
    """读取 change_report.json，any_change=false 时记录 warning（不阻断审计）。

    设计原则：change_report 是审计的补充证据，不是前置门控。
    审计 agent 应通过 Read 文件 + run-one 实测来判断产出质量。
    any_change=false 只是一个信号，提示审计 agent 重点关注 worker 是否真的做了工作。
    """
    report_path = os.path.join(mission_dir, "tasks", task_id, "change_report.json")
    if not os.path.isfile(report_path):
        return
    try:
        with open(report_path, "r", encoding="utf-8") as f:
            report = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        result.warnings.append("change_report.json 读取失败: {}".format(e))
        return

    if report.get("any_change") is False:
        result.warnings.append(
            "change_report 显示 output_files 内容指纹无任何变更（any_change=false）。"
            "审计 agent 应重点验证 worker 是否做了实质工作（Read 产出文件 + run-one 实测）。"
        )


def format_precheck_feedback(result):
    """将预校验结果格式化为反馈文本。

    无问题时返回空字符串。
    """
    if not result.errors and not result.warnings:
        return ""

    parts = []

    if result.errors:
        parts.append("## 预校验失败（致命问题）")
        parts.append("")
        for i, err in enumerate(result.errors, 1):
            parts.append("{}. {}".format(i, err))
        parts.append("")

    if result.warnings:
        parts.append("## 预校验警告（非致命）")
        parts.append("")
        for i, warn in enumerate(result.warnings, 1):
            parts.append("{}. {}".format(i, warn))
        parts.append("")

    return "\n".join(parts)
