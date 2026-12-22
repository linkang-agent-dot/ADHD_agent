# -*- coding: utf-8 -*-
"""Tests for output_validator.py"""

import json
import os
import pytest

from output_validator import validate_worker_output, format_precheck_feedback


# ------------------------------------------------------------------ #
# 辅助函数
# ------------------------------------------------------------------ #

def make_mission_dir(tmp_path, task_id, output_files=None):
    """创建最小化的 mission 目录结构，返回 (mission_dir, work_dir)。"""
    mission_dir = str(tmp_path / ".simple-harness")
    work_dir = str(tmp_path / "work")
    task_dir = os.path.join(mission_dir, "tasks", task_id)
    os.makedirs(task_dir, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    # 写入 mission.json
    state = {
        "tasks": [
            {
                "id": task_id,
                "name": "Test Task",
                "output_files": output_files if output_files is not None else [],
            }
        ]
    }
    with open(os.path.join(mission_dir, "mission.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)

    return mission_dir, work_dir


def write_result_md(mission_dir, task_id, content):
    """在 tasks/{task_id}/result.md 写入内容。"""
    path = os.path.join(mission_dir, "tasks", task_id, "result.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ------------------------------------------------------------------ #
# result.md 检查
# ------------------------------------------------------------------ #

class TestResultMd:
    def test_result_md_missing(self, tmp_path):
        """result.md 不存在 → error"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is False
        assert any("result.md 不存在" in e for e in result.errors)

    def test_result_md_empty(self, tmp_path):
        """result.md 为空 → error"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        write_result_md(mission_dir, "t1", "")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is False
        assert any("为空" in e for e in result.errors)

    def test_result_md_no_section(self, tmp_path):
        """result.md 有内容但无关键 section → warning（不是 error）"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        write_result_md(mission_dir, "t1", "任务完成了，但没有标准 section 标题。\n\n做了一些事情。")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0
        assert any("未包含标准 section 标题" in w for w in result.warnings)

    def test_result_md_with_auto_generated_sections(self, tmp_path):
        """result_writer.py 生成的格式（含 ## 执行摘要 和 ## Agent 输出）→ passed"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        content = (
            "# 任务 t1 执行结果\n\n"
            "## 执行摘要\n\n"
            "状态: SUCCESS\n"
            "耗时: 12.3s\n\n"
            "## Agent 输出\n\n"
            "任务已完成。\n"
        )
        write_result_md(mission_dir, "t1", content)
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0
        assert not any("未包含标准 section 标题" in w for w in result.warnings)

    def test_result_md_with_custom_sections(self, tmp_path):
        """worker 自己写的包含 ## 工作结果 → passed"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        content = "# 我的报告\n\n## 工作结果\n\n完成了所有工作。\n"
        write_result_md(mission_dir, "t1", content)
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0


# ------------------------------------------------------------------ #
# output_files 检查
# ------------------------------------------------------------------ #

class TestOutputFiles:
    def test_output_files_all_exist(self, tmp_path):
        """所有文件存在 → passed"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        open(os.path.join(work_dir, "out.txt"), "w").write("content")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0

    def test_output_files_missing(self, tmp_path):
        """某文件不存在 → error"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["missing.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is False
        assert any("missing.txt" in e for e in result.errors)

    def test_output_files_zero_bytes(self, tmp_path):
        """文件存在但 0 字节 → warning"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["empty.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        open(os.path.join(work_dir, "empty.txt"), "w").close()  # 0 字节
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert any("0 字节" in w for w in result.warnings)

    def test_output_files_directory(self, tmp_path):
        """声明的是目录且存在 → passed"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["subdir"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        os.makedirs(os.path.join(work_dir, "subdir"), exist_ok=True)
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0

    def test_output_files_directory_missing(self, tmp_path):
        """声明的目录不存在 → error"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["no_such_dir"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is False
        assert any("no_such_dir" in e for e in result.errors)

    def test_output_files_empty_list(self, tmp_path):
        """output_files 为空 → passed（无需检查）"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=[])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0

    def test_output_files_backslash_normalized(self, tmp_path):
        """Windows 反斜杠路径 → 正确处理"""
        mission_dir, work_dir = make_mission_dir(
            tmp_path, "t1", output_files=["sub\\file.txt"]
        )
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        sub_dir = os.path.join(work_dir, "sub")
        os.makedirs(sub_dir, exist_ok=True)
        with open(os.path.join(sub_dir, "file.txt"), "w") as f:
            f.write("data")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert len(result.errors) == 0


# ------------------------------------------------------------------ #
# 综合场景
# ------------------------------------------------------------------ #

class TestCombined:
    def test_all_pass(self, tmp_path):
        """result.md 正常 + output_files 正常 → passed=True, errors=[]"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。\n\n## 产出物清单\n\n- out.txt")
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("result data")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert result.errors == []

    def test_result_missing_but_files_ok(self, tmp_path):
        """result.md 缺失 → passed=False"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("data")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is False
        assert any("result.md 不存在" in e for e in result.errors)

    def test_task_not_found(self, tmp_path):
        """mission.json 中找不到 task_id → warning（不阻塞）"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        # 在 t999 的 task 目录下写 result.md，确保 result.md 检查通过
        task_dir = os.path.join(mission_dir, "tasks", "t999")
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
            f.write("## 执行摘要\n\n完成。")
        # 用不存在于 mission.json 的 task_id 查询
        result = validate_worker_output(mission_dir, "t999", work_dir)
        assert result.passed is True
        assert any("找不到 task_id" in w for w in result.warnings)


# ------------------------------------------------------------------ #
# format_precheck_feedback
# ------------------------------------------------------------------ #

class TestFormatPrecheckFeedback:
    def test_format_with_errors(self, tmp_path):
        """有 errors → 输出包含致命问题段落"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        # 不写 result.md，触发 error
        result = validate_worker_output(mission_dir, "t1", work_dir)
        feedback = format_precheck_feedback(result)
        assert "预校验失败" in feedback
        assert len(feedback) > 0

    def test_format_empty(self, tmp_path):
        """无问题 → 空字符串"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1")
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        feedback = format_precheck_feedback(result)
        assert feedback == ""


# ------------------------------------------------------------------ #
# change_report.json 检查（指纹变更报告）
# ------------------------------------------------------------------ #

def _write_change_report(mission_dir, task_id, report):
    path = os.path.join(mission_dir, "tasks", task_id, "change_report.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f)


class TestChangeReport:
    def test_any_change_false_triggers_fail(self, tmp_path):
        """output_files 声明了，但 change_report any_change=false → warning（不再阻断审计）"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("data")
        _write_change_report(mission_dir, "t1", {
            "added": [], "removed": [], "modified": [],
            "unchanged": ["out.txt"], "errors": [],
            "any_change": False, "change_count": 0,
        })
        result = validate_worker_output(mission_dir, "t1", work_dir)
        # any_change=false 不再阻断审计，改为 warning
        assert result.passed is True
        assert any("any_change=false" in w for w in result.warnings)

    def test_any_change_true_no_error(self, tmp_path):
        """change_report any_change=true → 不触发错误"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("data")
        _write_change_report(mission_dir, "t1", {
            "added": ["out.txt"], "removed": [], "modified": [],
            "unchanged": [], "errors": [],
            "any_change": True, "change_count": 1,
        })
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True

    def test_missing_change_report_no_error(self, tmp_path):
        """change_report 不存在 → 不报错（留给审计 agent 用其他手段判断）"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("data")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True

    def test_corrupt_change_report_warns_only(self, tmp_path):
        """change_report 损坏 → 仅 warning，不阻断"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=["out.txt"])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        with open(os.path.join(work_dir, "out.txt"), "w") as f:
            f.write("data")
        report_path = os.path.join(mission_dir, "tasks", "t1", "change_report.json")
        with open(report_path, "w") as f:
            f.write("{not valid json")
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
        assert any("change_report" in w for w in result.warnings)

    def test_no_output_files_skips_check(self, tmp_path):
        """未声明 output_files → 不检查 change_report"""
        mission_dir, work_dir = make_mission_dir(tmp_path, "t1", output_files=[])
        write_result_md(mission_dir, "t1", "## 执行摘要\n\n完成。")
        # 即便写了 any_change=false 也不触发（因为没有声明）
        _write_change_report(mission_dir, "t1", {
            "added": [], "removed": [], "modified": [],
            "unchanged": [], "errors": [],
            "any_change": False, "change_count": 0,
        })
        result = validate_worker_output(mission_dir, "t1", work_dir)
        assert result.passed is True
