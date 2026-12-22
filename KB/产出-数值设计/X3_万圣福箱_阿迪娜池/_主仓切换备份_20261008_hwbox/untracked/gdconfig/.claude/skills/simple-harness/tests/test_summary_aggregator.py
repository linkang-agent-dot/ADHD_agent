# -*- coding: utf-8 -*-
"""Tests for summary_aggregator.py"""

import json
import os
import pytest

from summary_aggregator import (
    aggregate_mission_data,
    write_aggregated_data,
    format_summary_prompt_data,
)


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def _make_mission_dir(tmp_path):
    """创建标准 mission 目录结构。"""
    md = tmp_path / ".simple-harness"
    for sub in ("tasks", "summary"):
        (md / sub).mkdir(parents=True)
    return str(md)


def _write_mission_json(mission_dir, tasks, total_agent_runs=0, phase="EXECUTING"):
    """写入 mission.json。"""
    data = {
        "version": 2,
        "phase": phase,
        "tasks": tasks,
        "total_agent_runs": total_agent_runs,
    }
    with open(os.path.join(mission_dir, "mission.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def _write_verdict(mission_dir, task_id, score, verdict, issues=None):
    """写入 audit_verdict.json。"""
    task_dir = os.path.join(mission_dir, "tasks", task_id)
    os.makedirs(task_dir, exist_ok=True)
    data = {
        "score": score,
        "verdict": verdict,
        "issues": issues or [],
    }
    with open(os.path.join(task_dir, "audit_verdict.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


# ---------------------------------------------------------------------------
# aggregate_mission_data
# ---------------------------------------------------------------------------

class TestAggregateMissionData:

    def test_all_pass(self, tmp_path):
        """所有任务 AUDIT_PASS + 有 audit_verdict.json → 正确聚合。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
            {"id": "t2", "name": "Task 2", "status": "AUDIT_PASS", "attempt": 2, "redo_count": 1, "error": None},
        ]
        _write_mission_json(md, tasks, total_agent_runs=5)
        _write_verdict(md, "t1", score=0.95, verdict="PASS")
        _write_verdict(md, "t2", score=0.80, verdict="PASS")

        result = aggregate_mission_data(md)

        assert result["total_tasks"] == 2
        assert result["passed_tasks"] == 2
        assert result["failed_tasks"] == 0
        assert result["pass_rate"] == 1.0
        assert result["total_agent_runs"] == 5
        assert result["average_score"] == pytest.approx(0.875)

        t1 = next(t for t in result["tasks"] if t["id"] == "t1")
        assert t1["score"] == 0.95
        assert t1["verdict"] == "PASS"
        assert t1["issues"] == []

    def test_mixed_status(self, tmp_path):
        """混合状态（PASS + FAILED + PENDING）→ 正确统计。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
            {"id": "t2", "name": "Task 2", "status": "FAILED", "attempt": 3, "redo_count": 2, "error": "审计重做 2 次后放弃"},
            {"id": "t3", "name": "Task 3", "status": "PENDING", "attempt": 1, "redo_count": 0, "error": None},
        ]
        _write_mission_json(md, tasks, total_agent_runs=10)

        result = aggregate_mission_data(md)

        assert result["total_tasks"] == 3
        assert result["passed_tasks"] == 1
        assert result["failed_tasks"] == 1
        assert result["pass_rate"] == pytest.approx(1 / 3)

    def test_no_verdict_json(self, tmp_path):
        """无 audit_verdict.json → score/verdict 为 None，issues 为 []。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
        ]
        _write_mission_json(md, tasks)
        # 不写 audit_verdict.json

        result = aggregate_mission_data(md)

        t1 = result["tasks"][0]
        assert t1["score"] is None
        assert t1["verdict"] is None
        assert t1["issues"] == []
        assert result["average_score"] is None

    def test_empty_tasks(self, tmp_path):
        """任务列表为空 → total=0, pass_rate=0。"""
        md = _make_mission_dir(tmp_path)
        _write_mission_json(md, [])

        result = aggregate_mission_data(md)

        assert result["total_tasks"] == 0
        assert result["passed_tasks"] == 0
        assert result["failed_tasks"] == 0
        assert result["pass_rate"] == 0.0
        assert result["tasks"] == []

    def test_average_score(self, tmp_path):
        """多个任务有不同 score → 平均值正确。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
            {"id": "t2", "name": "Task 2", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
            {"id": "t3", "name": "Task 3", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
        ]
        _write_mission_json(md, tasks)
        _write_verdict(md, "t1", score=0.6, verdict="PASS")
        _write_verdict(md, "t2", score=0.8, verdict="PASS")
        _write_verdict(md, "t3", score=1.0, verdict="PASS")

        result = aggregate_mission_data(md)

        assert result["average_score"] == pytest.approx(0.8)

    def test_failed_task_includes_error(self, tmp_path):
        """FAILED 任务包含 error 字段。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {
                "id": "t1", "name": "Task 1", "status": "FAILED",
                "attempt": 3, "redo_count": 2, "error": "审计重做 2 次后放弃",
            },
        ]
        _write_mission_json(md, tasks)

        result = aggregate_mission_data(md)

        t1 = result["tasks"][0]
        assert "error" in t1
        assert t1["error"] == "审计重做 2 次后放弃"

    def test_pass_task_no_error_key(self, tmp_path):
        """AUDIT_PASS 任务不包含 error 字段。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
        ]
        _write_mission_json(md, tasks)

        result = aggregate_mission_data(md)

        t1 = result["tasks"][0]
        assert "error" not in t1


# ---------------------------------------------------------------------------
# write_aggregated_data
# ---------------------------------------------------------------------------

class TestWriteAggregatedData:

    def test_writes_json_file(self, tmp_path):
        """写入文件存在且可解析。"""
        md = _make_mission_dir(tmp_path)
        tasks = [
            {"id": "t1", "name": "Task 1", "status": "AUDIT_PASS", "attempt": 1, "redo_count": 0, "error": None},
        ]
        _write_mission_json(md, tasks, total_agent_runs=3)
        _write_verdict(md, "t1", score=0.9, verdict="PASS")

        out_path = write_aggregated_data(md)

        assert os.path.isfile(out_path)
        with open(out_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["total_tasks"] == 1
        assert data["passed_tasks"] == 1
        assert data["total_agent_runs"] == 3

    def test_creates_summary_dir(self, tmp_path):
        """summary 目录不存在时自动创建。"""
        md = _make_mission_dir(tmp_path)
        # 删除 summary 目录
        summary_dir = os.path.join(md, "summary")
        os.rmdir(summary_dir)
        assert not os.path.isdir(summary_dir)

        _write_mission_json(md, [])
        out_path = write_aggregated_data(md)

        assert os.path.isdir(summary_dir)
        assert os.path.isfile(out_path)


# ---------------------------------------------------------------------------
# format_summary_prompt_data
# ---------------------------------------------------------------------------

class TestFormatSummaryPromptData:

    def _make_aggregated(self, tasks, passed=0, failed=0, total_agent_runs=0, average_score=None):
        total = len(tasks)
        pass_rate = passed / float(total) if total > 0 else 0.0
        return {
            "total_tasks": total,
            "passed_tasks": passed,
            "failed_tasks": failed,
            "pass_rate": pass_rate,
            "average_score": average_score,
            "total_agent_runs": total_agent_runs,
            "tasks": tasks,
        }

    def test_format_includes_stats(self):
        """输出包含统计数据。"""
        aggregated = self._make_aggregated(
            tasks=[
                {"id": "t1", "status": "AUDIT_PASS", "score": 0.9, "redo_count": 0, "issues": []},
            ],
            passed=1,
            total_agent_runs=5,
            average_score=0.9,
        )
        text = format_summary_prompt_data(aggregated)

        assert "总任务数: 1" in text
        assert "通过: 1" in text
        assert "失败: 0" in text
        assert "总 agent 启动次数: 5" in text
        assert "0.90" in text  # average_score

    def test_format_includes_table(self):
        """输出包含 markdown 表格。"""
        aggregated = self._make_aggregated(
            tasks=[
                {"id": "task-001", "status": "AUDIT_PASS", "score": 0.92, "redo_count": 0, "issues": []},
                {"id": "task-002", "status": "FAILED", "score": 0.35, "redo_count": 3, "issues": ["缺少错误处理"]},
            ],
            passed=1,
            failed=1,
            average_score=0.635,
        )
        text = format_summary_prompt_data(aggregated)

        assert "| 任务 | 状态 | 评分 | 重做次数 | 问题摘要 |" in text
        assert "task-001" in text
        assert "AUDIT_PASS" in text
        assert "task-002" in text
        assert "FAILED" in text
        assert "缺少错误处理" in text

    def test_format_empty_tasks(self):
        """空任务列表 → 表格只有表头。"""
        aggregated = self._make_aggregated(tasks=[])
        text = format_summary_prompt_data(aggregated)

        assert "| 任务 | 状态 | 评分 | 重做次数 | 问题摘要 |" in text
        # 表头后只有分隔行，没有数据行
        lines = [l for l in text.splitlines() if l.startswith("|")]
        assert len(lines) == 2  # 表头 + 分隔行

    def test_format_no_score(self):
        """average_score 为 None 时显示 N/A。"""
        aggregated = self._make_aggregated(
            tasks=[{"id": "t1", "status": "PENDING", "score": None, "redo_count": 0, "issues": []}],
            average_score=None,
        )
        text = format_summary_prompt_data(aggregated)

        assert "N/A" in text
