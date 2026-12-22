#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pre-Launch Checker — Worker agent 启动前的文件齐全性检查。

在 orchestrator._run_single_task 中，Worker agent 启动前 Python 检查：
1. context.md 存在且非空
2. shared-context.md 存在（允许为空但文件必须存在）
3. 依赖任务的 output_files 已回写到位（如果有依赖且依赖声明了 output_files）
4. acceptance/criteria.md 存在（审计需要）
5. acceptance/iron-rules.md 存在（R2 3.3：与全局 _validate_prerequisites 对称；
   缺失时只 warning 不 error，因 _validate_prerequisites 已做强制校验，本检查器仅兜底感知
   "全局检查通过后被手动误删"的场景）

检查失败时返回结构化错误信息，调用方据此决定是否中止任务。
"""

import json
import os


class LaunchCheckResult:
    """启动前检查结果。"""
    __slots__ = ("ready", "errors", "warnings")

    def __init__(self):
        self.ready = True
        self.errors = []    # 致命问题（应中止任务）
        self.warnings = []  # 非致命问题（记录但不阻塞）


def check_task_ready(
    mission_dir,
    task_id,
    work_dir,
):
    """检查任务是否准备好启动 Worker agent。

    检查项：
    1. tasks/{task_id}/context.md 存在且非空
    2. tasks/shared-context.md 存在
    3. acceptance/criteria.md 存在
    4. 依赖任务的 output_files 检查：
       - 从 mission.json 读取该任务的 depends_on 列表
       - 对每个依赖任务，读取其 output_files 列表
       - 检查每个 output_file 是否存在于 work_dir 中
       - 如果依赖任务没有声明 output_files，跳过（不报错）

    参数：
    - mission_dir: .simple-harness 目录路径
    - task_id: 要启动的任务 ID
    - work_dir: 工作目录（output_files 的基准路径）

    返回 LaunchCheckResult。
    """
    result = LaunchCheckResult()

    # --- 1. context.md 存在且非空 ---
    context_path = os.path.join(mission_dir, "tasks", task_id, "context.md")
    if not os.path.isfile(context_path):
        result.ready = False
        result.errors.append(
            "tasks/{}/context.md 不存在".format(task_id)
        )
    elif os.path.getsize(context_path) == 0:
        result.ready = False
        result.errors.append(
            "tasks/{}/context.md 存在但内容为空".format(task_id)
        )

    # --- 2. shared-context.md 存在（允许为空）---
    shared_path = os.path.join(mission_dir, "tasks", "shared-context.md")
    if not os.path.isfile(shared_path):
        result.ready = False
        result.errors.append("tasks/shared-context.md 不存在")

    # --- 3. acceptance/criteria.md 存在 ---
    criteria_path = os.path.join(mission_dir, "acceptance", "criteria.md")
    if not os.path.isfile(criteria_path):
        result.ready = False
        result.errors.append("acceptance/criteria.md 不存在")

    # --- 3b. R2 3.3: acceptance/iron-rules.md 存在性（warning only） ---
    # 与 orchestrator._validate_prerequisites 检查对称，但只警告不阻塞——
    # 全局检查已做强制校验，这里兜底感知"全局通过后文件被手动误删"的场景。
    iron_rules_path = os.path.join(mission_dir, "acceptance", "iron-rules.md")
    if not os.path.isfile(iron_rules_path):
        result.warnings.append(
            "acceptance/iron-rules.md 不存在（疑似全局检查通过后被手动删除）"
        )

    # --- 4. 依赖任务的 output_files 检查 ---
    mission_json = os.path.join(mission_dir, "mission.json")
    task = None
    dep_tasks = {}

    if os.path.isfile(mission_json):
        try:
            with open(mission_json, "r", encoding="utf-8") as f:
                state = json.load(f)
            # 找到当前任务
            for t in state.get("tasks", []):
                if t["id"] == task_id:
                    task = t
                    break
            if task is None:
                result.warnings.append(
                    "mission.json 中找不到任务 {}，跳过依赖检查".format(task_id)
                )
            else:
                # 找到依赖任务
                depends_on = task.get("depends_on", [])
                dep_tasks = {
                    t["id"]: t
                    for t in state.get("tasks", [])
                    if t["id"] in depends_on
                }
                # 检查每个依赖任务的 output_files
                for dep_id, dep_task in dep_tasks.items():
                    output_files = dep_task.get("output_files", [])
                    if not output_files:
                        # 没有声明 output_files，跳过
                        continue
                    for rel_path in output_files:
                        # 路径规范化
                        norm_path = rel_path.replace("\\", "/")
                        abs_path = os.path.join(work_dir, norm_path)
                        # 支持目录级别声明
                        if not os.path.isfile(abs_path) and not os.path.isdir(abs_path):
                            result.ready = False
                            result.errors.append(
                                "依赖任务 {} 的 output_file 不存在: {}".format(
                                    dep_id, norm_path
                                )
                            )
        except (json.JSONDecodeError, OSError) as e:
            result.warnings.append(
                "读取 mission.json 失败，跳过依赖检查: {}".format(e)
            )
    else:
        result.warnings.append("mission.json 不存在，跳过依赖检查")

    return result


def format_launch_check_feedback(result):
    """将检查结果格式化为反馈文本。"""
    if not result.errors and not result.warnings:
        return ""

    lines = []
    if result.errors:
        lines.append("[PRE-LAUNCH] 启动前检查失败，以下问题需要解决：")
        for err in result.errors:
            lines.append("  [ERROR] {}".format(err))
    if result.warnings:
        if not result.errors:
            lines.append("[PRE-LAUNCH] 启动前检查警告：")
        for warn in result.warnings:
            lines.append("  [WARN]  {}".format(warn))
    return "\n".join(lines)
