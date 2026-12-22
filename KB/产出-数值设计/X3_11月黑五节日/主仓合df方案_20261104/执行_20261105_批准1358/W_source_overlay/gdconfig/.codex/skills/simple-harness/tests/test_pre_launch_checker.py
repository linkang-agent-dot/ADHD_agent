# -*- coding: utf-8 -*-
"""Tests for pre_launch_checker.py"""

import json
import os

import pytest

from pre_launch_checker import check_task_ready, format_launch_check_feedback


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def _make_mission(tmp_path, tasks):
    """在 tmp_path 下创建标准 .simple-harness 目录结构并写入 mission.json。"""
    md = tmp_path / ".simple-harness"
    for sub in ("tasks", "acceptance"):
        (md / sub).mkdir(parents=True)
    mission_json = md / "mission.json"
    mission_json.write_text(
        json.dumps({"tasks": tasks}, ensure_ascii=False),
        encoding="utf-8",
    )
    return str(md)


def _write_file(path, content="内容"):
    """创建文件，content 为空字符串时写空文件。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _base_files(mission_dir, task_id, work_dir):
    """写入所有必需的基础文件，使检查默认通过。"""
    _write_file(os.path.join(mission_dir, "tasks", task_id, "context.md"), "# 任务上下文")
    _write_file(os.path.join(mission_dir, "tasks", "shared-context.md"), "# 公共上下文")
    _write_file(os.path.join(mission_dir, "acceptance", "criteria.md"), "# 验收标准")
    # R2 3.3：iron-rules.md 必须存在（缺失会引发 warning，破坏 test_format_empty）
    _write_file(os.path.join(mission_dir, "acceptance", "iron-rules.md"), "# 铁律")


# ---------------------------------------------------------------------------
# context.md 检查
# ---------------------------------------------------------------------------

def test_context_md_missing(tmp_path):
    """context.md 不存在 → error"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _write_file(os.path.join(md, "tasks", "shared-context.md"))
    _write_file(os.path.join(md, "acceptance", "criteria.md"))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert not result.ready
    assert any("context.md" in e and "不存在" in e for e in result.errors)


def test_context_md_empty(tmp_path):
    """context.md 为空 → error"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _write_file(os.path.join(md, "tasks", "t1", "context.md"), "")
    _write_file(os.path.join(md, "tasks", "shared-context.md"))
    _write_file(os.path.join(md, "acceptance", "criteria.md"))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert not result.ready
    assert any("context.md" in e and "空" in e for e in result.errors)


def test_context_md_ok(tmp_path):
    """context.md 有内容 → ready（其他文件也齐全）"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _base_files(md, "t1", str(tmp_path))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert result.ready
    assert result.errors == []


# ---------------------------------------------------------------------------
# shared-context.md 检查
# ---------------------------------------------------------------------------

def test_shared_context_missing(tmp_path):
    """shared-context.md 不存在 → error"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _write_file(os.path.join(md, "tasks", "t1", "context.md"), "内容")
    _write_file(os.path.join(md, "acceptance", "criteria.md"))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert not result.ready
    assert any("shared-context.md" in e for e in result.errors)


def test_shared_context_empty(tmp_path):
    """shared-context.md 为空但存在 → ready（允许为空）"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _write_file(os.path.join(md, "tasks", "t1", "context.md"), "内容")
    _write_file(os.path.join(md, "tasks", "shared-context.md"), "")
    _write_file(os.path.join(md, "acceptance", "criteria.md"))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert result.ready
    assert result.errors == []


# ---------------------------------------------------------------------------
# criteria.md 检查
# ---------------------------------------------------------------------------

def test_criteria_missing(tmp_path):
    """criteria.md 不存在 → error"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _write_file(os.path.join(md, "tasks", "t1", "context.md"), "内容")
    _write_file(os.path.join(md, "tasks", "shared-context.md"))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert not result.ready
    assert any("criteria.md" in e for e in result.errors)


def test_criteria_ok(tmp_path):
    """criteria.md 存在 → ready"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _base_files(md, "t1", str(tmp_path))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert result.ready


# ---------------------------------------------------------------------------
# 依赖任务 output_files 检查
# ---------------------------------------------------------------------------

def test_dep_output_files_exist(tmp_path):
    """依赖任务的 output_files 都存在 → ready"""
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)
    out_file = os.path.join(work_dir, "out.txt")
    _write_file(out_file, "产出")

    tasks = [
        {"id": "dep1", "depends_on": [], "output_files": ["out.txt"]},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert result.ready
    assert result.errors == []


def test_dep_output_files_missing(tmp_path):
    """依赖任务的某个 output_file 不存在 → error"""
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)

    tasks = [
        {"id": "dep1", "depends_on": [], "output_files": ["missing.txt"]},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert not result.ready
    assert any("missing.txt" in e for e in result.errors)


def test_dep_no_output_files(tmp_path):
    """依赖任务没有声明 output_files → ready（跳过）"""
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)

    tasks = [
        {"id": "dep1", "depends_on": []},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert result.ready
    assert result.errors == []


def test_no_dependencies(tmp_path):
    """任务没有依赖 → ready"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _base_files(md, "t1", str(tmp_path))
    result = check_task_ready(md, "t1", str(tmp_path))
    assert result.ready
    assert result.errors == []


def test_dep_output_dir_exists(tmp_path):
    """依赖声明的是目录且存在 → ready"""
    work_dir = str(tmp_path / "work")
    out_dir = os.path.join(work_dir, "output_dir")
    os.makedirs(out_dir)

    tasks = [
        {"id": "dep1", "depends_on": [], "output_files": ["output_dir"]},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert result.ready
    assert result.errors == []


def test_dep_output_dir_missing(tmp_path):
    """依赖声明的目录不存在 → error"""
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)

    tasks = [
        {"id": "dep1", "depends_on": [], "output_files": ["no_such_dir"]},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert not result.ready
    assert any("no_such_dir" in e for e in result.errors)


# ---------------------------------------------------------------------------
# 综合
# ---------------------------------------------------------------------------

def test_all_pass(tmp_path):
    """所有检查通过 → ready=True, errors=[]"""
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)
    _write_file(os.path.join(work_dir, "dep_out.txt"), "产出")

    tasks = [
        {"id": "dep1", "depends_on": [], "output_files": ["dep_out.txt"]},
        {"id": "t1", "depends_on": ["dep1"]},
    ]
    md = _make_mission(tmp_path, tasks)
    _base_files(md, "t1", work_dir)
    result = check_task_ready(md, "t1", work_dir)
    assert result.ready
    assert result.errors == []


def test_multiple_errors(tmp_path):
    """多个问题 → errors 包含所有问题"""
    # context.md 缺失、shared-context.md 缺失、criteria.md 缺失
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    # 不写任何文件
    result = check_task_ready(md, "t1", str(tmp_path))
    assert not result.ready
    assert len(result.errors) >= 3


def test_task_not_in_mission(tmp_path):
    """mission.json 中找不到 task_id → warning（不阻塞）"""
    md = _make_mission(tmp_path, [{"id": "other", "depends_on": []}])
    _base_files(md, "t1", str(tmp_path))
    result = check_task_ready(md, "t1", str(tmp_path))
    # 基础文件都在，只有 warning
    assert result.ready
    assert result.errors == []
    assert any("找不到" in w for w in result.warnings)


# ---------------------------------------------------------------------------
# format_launch_check_feedback
# ---------------------------------------------------------------------------

def test_format_with_errors(tmp_path):
    """有 errors 时输出包含 ERROR 标记"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    # 不写任何文件，触发多个 error
    result = check_task_ready(md, "t1", str(tmp_path))
    feedback = format_launch_check_feedback(result)
    assert "[ERROR]" in feedback
    assert "PRE-LAUNCH" in feedback


def test_format_empty(tmp_path):
    """无问题 → 空字符串"""
    md = _make_mission(tmp_path, [{"id": "t1", "depends_on": []}])
    _base_files(md, "t1", str(tmp_path))
    result = check_task_ready(md, "t1", str(tmp_path))
    feedback = format_launch_check_feedback(result)
    assert feedback == ""
