#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Summary Aggregator — Phase 6 数据预聚合。

在 summary agent 启动前，自动收集所有 task 的结构化数据，
聚合统计信息，生成 summary/aggregated_data.json。
"""

import json
import os


def _read_json(path):
    """读取 JSON 文件，失败返回 None。"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (IOError, OSError, ValueError):
        return None


def _read_jsonl_event_count(path):
    """统计 audit.jsonl 中的事件行数，文件不存在返回 0。"""
    count = 0
    if not os.path.isfile(path):
        return count
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    count += 1
    except (IOError, OSError):
        pass
    return count


def aggregate_mission_data(mission_dir):
    """聚合整个 mission 的数据。

    收集：
    1. 从 mission.json 读取所有 task 的状态
    2. 从每个 task 的 audit_verdict.json 读取审计结果（如果存在）
    3. 从 audit.jsonl 读取关键事件统计

    聚合：
    - total_tasks: 总任务数
    - passed_tasks: 通过数
    - failed_tasks: 失败数
    - pass_rate: 通过率 (0.0-1.0)
    - average_score: 平均审计评分（仅计算有 score 的任务）
    - total_agent_runs: 总 agent 启动次数
    - tasks: 每个 task 的摘要信息列表
      - id, name, status
      - score (from audit_verdict.json, None if not available)
      - verdict (from audit_verdict.json, None if not available)
      - issues (from audit_verdict.json, [] if not available)
      - attempt, redo_count
      - error (if FAILED)

    返回聚合后的 dict。
    """
    mission_json = os.path.join(mission_dir, "mission.json")
    mission = _read_json(mission_json)
    if mission is None:
        mission = {}

    raw_tasks = mission.get("tasks", [])
    total_agent_runs = mission.get("total_agent_runs", 0)

    # 统计 audit.jsonl 事件数（丰富统计，可选）
    audit_jsonl = os.path.join(mission_dir, "audit.jsonl")
    audit_event_count = _read_jsonl_event_count(audit_jsonl)

    task_summaries = []
    passed_tasks = 0
    failed_tasks = 0
    scores = []

    for t in raw_tasks:
        task_id = t.get("id", "")
        status = t.get("status", "PENDING")

        # 读取 audit_verdict.json
        # 防御：FAILED 任务的 audit_verdict.json 可能是被 kill 的 audit agent 滞后 flush
        # 出来的"幽灵 verdict"——内容看似 PASS 但 task 实际已终态失败。orchestrator 已在
        # 终态化时 quarantine 文件，这里再做一道兜底：FAILED 直接跳过文件读取。
        verdict_path = os.path.join(mission_dir, "tasks", task_id, "audit_verdict.json")
        if status == "FAILED":
            verdict_data = None
        else:
            verdict_data = _read_json(verdict_path)

        if verdict_data is not None:
            score = verdict_data.get("score", None)
            verdict = verdict_data.get("verdict", None)
            issues = verdict_data.get("issues", [])
        else:
            score = None
            verdict = None
            issues = []

        # 统计通过/失败
        if status == "AUDIT_PASS":
            passed_tasks += 1
        elif status == "FAILED":
            failed_tasks += 1

        # 收集有效评分
        if score is not None:
            try:
                scores.append(float(score))
            except (TypeError, ValueError):
                pass

        summary = {
            "id": task_id,
            "name": t.get("name", ""),
            "status": status,
            "score": score,
            "verdict": verdict,
            "issues": issues,
            "attempt": t.get("attempt", 1),
            "redo_count": t.get("redo_count", 0),
        }

        # 仅 FAILED 任务附带 error 字段
        if status == "FAILED":
            summary["error"] = t.get("error", None)

        task_summaries.append(summary)

    total_tasks = len(task_summaries)

    # 通过率
    if total_tasks > 0:
        pass_rate = passed_tasks / float(total_tasks)
    else:
        pass_rate = 0.0

    # 平均评分（仅计算有 score 的任务）
    if scores:
        average_score = sum(scores) / float(len(scores))
    else:
        average_score = None

    return {
        "total_tasks": total_tasks,
        "passed_tasks": passed_tasks,
        "failed_tasks": failed_tasks,
        "pass_rate": pass_rate,
        "average_score": average_score,
        "total_agent_runs": total_agent_runs,
        "audit_event_count": audit_event_count,
        "tasks": task_summaries,
    }


def write_aggregated_data(mission_dir):
    """聚合数据并写入 summary/aggregated_data.json。

    返回写入的文件路径。
    """
    aggregated = aggregate_mission_data(mission_dir)

    summary_dir = os.path.join(mission_dir, "summary")
    os.makedirs(summary_dir, exist_ok=True)

    out_path = os.path.join(summary_dir, "aggregated_data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(aggregated, f, ensure_ascii=False, indent=2)

    return out_path


def format_summary_prompt_data(aggregated):
    """将聚合数据格式化为 summary agent 可直接使用的文本。

    格式：
    ## 任务执行统计

    - 总任务数: N
    - 通过: N (XX%)
    - 失败: N
    - 平均审计评分: X.XX
    - 总 agent 启动次数: N

    ## 各任务状态

    | 任务 | 状态 | 评分 | 重做次数 | 问题摘要 |
    |------|------|------|---------|---------|
    | task-001 | AUDIT_PASS | 0.92 | 0 | - |
    | task-002 | FAILED | 0.35 | 3 | 缺少错误处理 |
    """
    total = aggregated.get("total_tasks", 0)
    passed = aggregated.get("passed_tasks", 0)
    failed = aggregated.get("failed_tasks", 0)
    pass_rate = aggregated.get("pass_rate", 0.0)
    average_score = aggregated.get("average_score", None)
    total_agent_runs = aggregated.get("total_agent_runs", 0)

    pass_pct = "{:.0f}%".format(pass_rate * 100)

    if average_score is not None:
        score_str = "{:.2f}".format(average_score)
    else:
        score_str = "N/A"

    lines = [
        "## 任务执行统计",
        "",
        "- 总任务数: {0}".format(total),
        "- 通过: {0} ({1})".format(passed, pass_pct),
        "- 失败: {0}".format(failed),
        "- 平均审计评分: {0}".format(score_str),
        "- 总 agent 启动次数: {0}".format(total_agent_runs),
        "",
        "## 各任务状态",
        "",
        "| 任务 | 状态 | 评分 | 重做次数 | 问题摘要 |",
        "|------|------|------|---------|---------|",
    ]

    for t in aggregated.get("tasks", []):
        task_id = t.get("id", "")
        status = t.get("status", "")
        score = t.get("score", None)
        redo_count = t.get("redo_count", 0)
        issues = t.get("issues", [])

        score_cell = "{:.2f}".format(float(score)) if score is not None else "-"

        if issues:
            # 取第一条问题作为摘要，截断过长内容
            first_issue = str(issues[0])
            if len(first_issue) > 30:
                first_issue = first_issue[:30] + "..."
            issues_cell = first_issue
        else:
            issues_cell = "-"

        lines.append(
            "| {0} | {1} | {2} | {3} | {4} |".format(
                task_id, status, score_cell, redo_count, issues_cell
            )
        )

    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("用法: summary_aggregator.py <mission_dir>")
        sys.exit(1)

    mission_dir = sys.argv[1]
    out = write_aggregated_data(mission_dir)
    print("已写入: {0}".format(out))

    aggregated = _read_json(out)
    if aggregated:
        print(format_summary_prompt_data(aggregated))
