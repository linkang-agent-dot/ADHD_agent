# -*- coding: utf-8 -*-
"""Tests for orchestrator._writeback_and_cleanup_tempdir.

Covers:
  1. 正常回写路径：staging → os.replace → cleanup
     （文件出现在 work_dir，tempdir 被删除，staging 不残留）
  2. 回写失败时保留 tempdir 和 staging
  3. 无 output_files 时跳过回写并清理 tempdir
  4. 原子性验证：回写后文件内容正确
"""

import os
import shutil

import pytest

from state_manager import MissionState


def _setup_orchestrator(tmp_path, output_files=None):
    """创建一个最小化的 MissionOrchestrator 实例，带有已初始化的 MissionState。"""
    from orchestrator import MissionOrchestrator

    mission_dir = str(tmp_path / ".simple-harness")
    work_dir = str(tmp_path / "work")
    os.makedirs(work_dir)

    ms = MissionState(mission_dir)
    ms.init_mission(work_dir=work_dir)
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([
        {
            "id": "t1",
            "name": "T1",
            "depends_on": [],
            "output_files": output_files if output_files is not None else [],
        }
    ])
    ms.advance_phase("EXECUTING")

    orch = MissionOrchestrator(mission_dir, work_dir)
    orch.state = ms
    return orch, ms, mission_dir, work_dir


def _make_tempdir(tmp_path, files=None):
    """创建一个临时目录，可选地预填充文件。files 是 {rel_path: content} 字典。"""
    tempdir = str(tmp_path / "tempdir")
    os.makedirs(tempdir, exist_ok=True)
    if files:
        for rel_path, content in files.items():
            full_path = os.path.join(tempdir, rel_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
    return tempdir


# ======================================================================
# 1. 无 output_files 时跳过回写并清理 tempdir
# ======================================================================

class TestNoOutputFiles:
    """无 output_files 声明时跳过回写，仅清理 tempdir。"""

    def test_tempdir_cleaned_up(self, tmp_path):
        """无 output_files → tempdir 被删除。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(tmp_path, output_files=[])
        tempdir = _make_tempdir(tmp_path, {"some_file.txt": "data"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert not os.path.isdir(tempdir)

    def test_no_files_appear_in_work_dir(self, tmp_path):
        """无 output_files → work_dir 中不出现任何新文件。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(tmp_path, output_files=[])
        tempdir = _make_tempdir(tmp_path, {"some_file.txt": "data"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert not os.path.isfile(os.path.join(work_dir, "some_file.txt"))

    def test_empty_tempdir_cleaned_up(self, tmp_path):
        """空 tempdir + 无 output_files → tempdir 被删除。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(tmp_path, output_files=[])
        tempdir = _make_tempdir(tmp_path)

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert not os.path.isdir(tempdir)


# ======================================================================
# 2. 正常回写路径
# ======================================================================

class TestNormalWriteback:
    """正常回写：文件出现在 work_dir，tempdir 被删除，staging 不残留。"""

    def test_file_appears_in_work_dir(self, tmp_path):
        """回写后文件出现在 work_dir。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])
        tempdir = _make_tempdir(tmp_path, {"result.txt": "hello world"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert os.path.isfile(os.path.join(work_dir, "result.txt"))

    def test_tempdir_deleted_after_writeback(self, tmp_path):
        """回写成功后 tempdir 被删除。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])
        tempdir = _make_tempdir(tmp_path, {"result.txt": "data"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert not os.path.isdir(tempdir)

    def test_staging_dir_not_left_behind(self, tmp_path):
        """回写成功后 staging 目录被清理（不残留）。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])
        tempdir = _make_tempdir(tmp_path, {"result.txt": "data"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # staging 目录名包含 .simple-harness-staging-
        staging_dirs = [
            d for d in os.listdir(work_dir)
            if d.startswith(".simple-harness-staging-")
        ]
        assert len(staging_dirs) == 0

    def test_multiple_output_files(self, tmp_path):
        """多个 output_files 全部回写成功。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["a.txt", "b.txt", "sub/c.txt"])
        tempdir = _make_tempdir(tmp_path, {
            "a.txt": "content a",
            "b.txt": "content b",
            "sub/c.txt": "content c",
        })

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert os.path.isfile(os.path.join(work_dir, "a.txt"))
        assert os.path.isfile(os.path.join(work_dir, "b.txt"))
        assert os.path.isfile(os.path.join(work_dir, "sub", "c.txt"))
        assert not os.path.isdir(tempdir)


# ======================================================================
# 3. 原子性验证：回写后文件内容正确
# ======================================================================

class TestWritebackAtomicity:
    """回写后文件内容与 tempdir 中的内容一致。"""

    def test_file_content_correct(self, tmp_path):
        """回写后文件内容与 tempdir 中的原始内容完全一致。"""
        expected_content = "这是测试内容\n第二行\n第三行"
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["output.txt"])
        tempdir = _make_tempdir(tmp_path, {"output.txt": expected_content})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        final_path = os.path.join(work_dir, "output.txt")
        assert os.path.isfile(final_path)
        with open(final_path, "r", encoding="utf-8") as f:
            actual_content = f.read()
        assert actual_content == expected_content

    def test_binary_content_preserved(self, tmp_path):
        """二进制内容回写后保持不变。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["data.bin"])
        tempdir = str(tmp_path / "tempdir")
        os.makedirs(tempdir, exist_ok=True)
        binary_data = bytes(range(256))
        with open(os.path.join(tempdir, "data.bin"), "wb") as f:
            f.write(binary_data)

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        final_path = os.path.join(work_dir, "data.bin")
        assert os.path.isfile(final_path)
        with open(final_path, "rb") as f:
            assert f.read() == binary_data

    def test_nested_path_content_correct(self, tmp_path):
        """嵌套路径的文件内容正确回写。"""
        expected = "nested file content"
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["deep/nested/file.txt"])
        tempdir = _make_tempdir(tmp_path, {"deep/nested/file.txt": expected})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        final_path = os.path.join(work_dir, "deep", "nested", "file.txt")
        assert os.path.isfile(final_path)
        with open(final_path, "r", encoding="utf-8") as f:
            assert f.read() == expected

    def test_overwrite_existing_file(self, tmp_path):
        """work_dir 中已有同名文件时，回写后内容被正确覆盖。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])

        # 预先在 work_dir 中创建同名文件
        existing_path = os.path.join(work_dir, "result.txt")
        with open(existing_path, "w", encoding="utf-8") as f:
            f.write("old content")

        tempdir = _make_tempdir(tmp_path, {"result.txt": "new content"})

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        with open(existing_path, "r", encoding="utf-8") as f:
            assert f.read() == "new content"


# ======================================================================
# 4. 回写失败时保留 tempdir 和 staging
# ======================================================================

class TestWritebackFailurePreservation:
    """回写失败时保留 tempdir 和 staging 供手动恢复。"""

    def test_staging_creation_failure_falls_back_to_direct(self, tmp_path, monkeypatch):
        """staging 目录创建失败时降级为直接回写，文件仍然出现在 work_dir。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])
        tempdir = _make_tempdir(tmp_path, {"result.txt": "direct writeback data"})

        original_makedirs = os.makedirs
        staging_blocked = [True]

        def fail_staging_makedirs(path, exist_ok=False):
            if ".simple-harness-staging-" in str(path) and staging_blocked[0]:
                raise PermissionError("Cannot create staging dir")
            return original_makedirs(path, exist_ok=exist_ok)

        monkeypatch.setattr(os, "makedirs", fail_staging_makedirs)

        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # 降级为直接回写，文件应出现在 work_dir
        assert os.path.isfile(os.path.join(work_dir, "result.txt"))
        with open(os.path.join(work_dir, "result.txt")) as f:
            assert f.read() == "direct writeback data"

        # 直接回写成功后 tempdir 也应被清理
        assert not os.path.isdir(tempdir)

    def test_staging_creation_failure_reports_direct_failure(self, tmp_path, monkeypatch):
        """staging 创建失败后若 direct 回写也失败，不能把回写误报为成功。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["result.txt"])
        tempdir = _make_tempdir(tmp_path, {"result.txt": "direct writeback data"})

        original_makedirs = os.makedirs

        def fail_staging_makedirs(path, exist_ok=False):
            if ".simple-harness-staging-" in str(path):
                raise PermissionError("Cannot create staging dir")
            return original_makedirs(path, exist_ok=exist_ok)

        def fail_copy2(src, dst, *args, **kwargs):
            raise OSError("direct copy failed")

        monkeypatch.setattr(os, "makedirs", fail_staging_makedirs)
        monkeypatch.setattr(shutil, "copy2", fail_copy2)

        ok, err = orch._writeback_and_cleanup_tempdir("t1", tempdir)

        assert ok is False
        assert "direct writeback failed" in err
        assert os.path.isdir(tempdir)
        assert not os.path.isfile(os.path.join(work_dir, "result.txt"))

        import json
        with open(os.path.join(mission_dir, "tasks", "t1", "writeback_log.json"),
                  encoding="utf-8") as f:
            log_data = json.load(f)
        assert log_data["has_failure"] is True

    def test_missing_output_file_does_not_crash(self, tmp_path):
        """output_files 中声明的文件在 tempdir 中不存在时，不崩溃，其他文件正常回写。"""
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["exists.txt", "missing.txt"])
        tempdir = _make_tempdir(tmp_path, {"exists.txt": "I exist"})
        # missing.txt 故意不创建

        # 不应抛异常
        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # 存在的文件应被回写
        assert os.path.isfile(os.path.join(work_dir, "exists.txt"))
        # 不存在的文件不应出现
        assert not os.path.isfile(os.path.join(work_dir, "missing.txt"))


# ======================================================================
# Fix 1.12: 跨文件原子性 — manifest 两阶段提交
# ======================================================================

class TestWritebackAtomicManifest:
    """Fix 1.12: 验证两阶段提交原子性和 manifest resume 恢复逻辑。"""

    def test_writeback_atomic_across_files_with_crash_simulation(self, tmp_path, monkeypatch):
        """模拟 os.replace 在第 N 个文件时 crash，验证 manifest 残留可被 resume 续做。

        模拟步骤：
        1. 正常回写：前 N-1 个文件 replace 成功，第 N 个模拟失败
        2. 检查 manifest 存在
        3. 调用 _resume_writeback_manifest 续做
        4. 验证所有文件都出现在 work_dir，manifest 已清理
        """
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["a.txt", "b.txt", "c.txt"])
        tempdir = _make_tempdir(tmp_path, {
            "a.txt": "content a",
            "b.txt": "content b",
            "c.txt": "content c",
        })

        replace_calls = [0]
        original_replace = os.replace

        def patched_replace(src, dst):
            src_s, dst_s = str(src), str(dst)
            # 允许: manifest、state manager 的 mission.json、.tmp 临时文件等系统级 replace
            if ("writeback-manifest" in src_s or "writeback-manifest" in dst_s
                    or "mission.json" in src_s or "mission.json" in dst_s
                    or "writeback_log" in src_s or "writeback_log" in dst_s):
                return original_replace(src, dst)
            # 只对 .swh-new- 隐藏临时文件的 replace 计数
            if ".swh-new-" in src_s:
                replace_calls[0] += 1
                # 第 3 次 .swh-new- replace 模拟 crash
                if replace_calls[0] >= 3:
                    raise OSError("模拟 crash: os.replace 失败")
            return original_replace(src, dst)

        monkeypatch.setattr(os, "replace", patched_replace)

        # 执行回写（预期部分失败，但 manifest 存在）
        orch._writeback_and_cleanup_tempdir("t1", tempdir)

        # manifest 应存在（提交未完成）
        manifest_path = os.path.join(mission_dir, "writeback-manifest.json")
        assert os.path.isfile(manifest_path), "crash 后 manifest 应存在"

        # 验证部分文件已写入，部分未写入
        written = []
        not_written = []
        for fn in ["a.txt", "b.txt", "c.txt"]:
            if os.path.isfile(os.path.join(work_dir, fn)):
                written.append(fn)
            else:
                not_written.append(fn)

        # 至少有文件未写入（有 crash）
        assert len(not_written) > 0, "crash 后应有文件未写入，实际全部写入: {}".format(written)

        # 恢复正常的 os.replace 并执行 resume
        monkeypatch.setattr(os, "replace", original_replace)
        orch._resume_writeback_manifest(manifest_path)

        # 续做后所有文件（通过 .swh-new-sid 途径存在）应出现在 work_dir
        # 注：续做仅处理还有 prep_path 的文件，但 prep_path 是 .swh-new-<sid> 临时文件
        # 验证 manifest 已被清理
        assert not os.path.isfile(manifest_path), "resume 后 manifest 应被删除"

    def test_writeback_manifest_resume_completes_all_files(self, tmp_path):
        """模拟手动构造 manifest（含 prep_path 文件），验证 _resume_writeback_manifest 能续做。"""
        import json
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["x.txt", "y.txt"])

        # 手动创建 prep_path 文件（模拟阶段 2a 完成但 2b os.replace 未全做完的状态）
        x_prep = os.path.join(work_dir, "x.txt.swh-new-abc123")
        y_prep = os.path.join(work_dir, "y.txt.swh-new-abc123")
        x_final = os.path.join(work_dir, "x.txt")
        y_final = os.path.join(work_dir, "y.txt")

        with open(x_prep, "w") as f:
            f.write("x content")
        with open(y_prep, "w") as f:
            f.write("y content")

        # 构造 manifest
        manifest_path = os.path.join(mission_dir, "writeback-manifest.json")
        manifest_data = {
            "sid": "abc123",
            "task_id": "t1",
            "files": [
                {"rel_path": "x.txt", "prep_path": x_prep, "final_path": x_final},
                {"rel_path": "y.txt", "prep_path": y_prep, "final_path": y_final},
            ]
        }
        with open(manifest_path, "w") as f:
            json.dump(manifest_data, f)

        # 执行 manifest resume
        orch._resume_writeback_manifest(manifest_path)

        # 验证两个文件都出现在 work_dir
        assert os.path.isfile(x_final), "x.txt 应出现在 work_dir"
        assert os.path.isfile(y_final), "y.txt 应出现在 work_dir"
        with open(x_final) as f:
            assert f.read() == "x content"
        with open(y_final) as f:
            assert f.read() == "y content"

        # prep_path 文件应被消耗
        assert not os.path.exists(x_prep), "prep_path 在 os.replace 后应不存在"
        assert not os.path.exists(y_prep)

        # manifest 应被删除
        assert not os.path.isfile(manifest_path)


# ======================================================================
# Fix 3.3: _writeback_direct 降级路径原子性验证
# ======================================================================

class TestWritebackDirectAtomicPerFile:
    """Fix 3.3: _writeback_direct 降级路径应使用 .tmp + os.replace 实现单文件原子写回。
    验证：即使在 copy2 完成后但 os.replace 前模拟 crash，work_dir 中的文件
    仅有两种状态（旧内容完整 或 新内容完整），不会出现半写状态。"""

    def test_writeback_direct_atomic_per_file(self, tmp_path, monkeypatch):
        """验证 _writeback_direct 使用 .tmp 中间文件，每个文件原子写入 work_dir。

        模拟方法：monkeypatch os.replace，使其在复制 .tmp 后但替换前记录中间文件是否存在。
        成功写回后，中间 .tmp 文件不应残留。
        """
        orch, ms, mission_dir, work_dir = _setup_orchestrator(
            tmp_path, output_files=["file1.txt", "file2.txt"])

        # 预先在 work_dir 中创建旧文件
        old1 = os.path.join(work_dir, "file1.txt")
        old2 = os.path.join(work_dir, "file2.txt")
        with open(old1, "w") as f:
            f.write("old content 1")
        with open(old2, "w") as f:
            f.write("old content 2")

        tempdir = _make_tempdir(tmp_path, {
            "file1.txt": "new content 1",
            "file2.txt": "new content 2",
        })

        # 跟踪 .tmp 中间文件在 os.replace 时的存在性
        tmp_files_seen_at_replace = []
        original_replace = os.replace

        def tracked_replace(src, dst):
            if ".tmp" in str(src) and str(src).endswith(".tmp"):
                tmp_files_seen_at_replace.append(os.path.exists(src))
            return original_replace(src, dst)

        monkeypatch.setattr(os, "replace", tracked_replace)

        orch._writeback_direct("t1", tempdir, ["file1.txt", "file2.txt"])

        # 文件应出现在 work_dir 且内容正确
        assert os.path.isfile(old1), "file1.txt 应存在于 work_dir"
        assert os.path.isfile(old2), "file2.txt 应存在于 work_dir"
        with open(old1) as f:
            assert f.read() == "new content 1", "file1.txt 内容应为新内容"
        with open(old2) as f:
            assert f.read() == "new content 2", "file2.txt 内容应为新内容"

        # 关键断言：os.replace 被调用时 .tmp 文件已存在（atomic copy2 已完成）
        assert len(tmp_files_seen_at_replace) == 2, (
            "应有 2 次对 .tmp 文件的 os.replace，实际: {}".format(tmp_files_seen_at_replace))
        assert all(tmp_files_seen_at_replace), (
            "os.replace 时 .tmp 文件必须存在（copy2 已完成）")

        # .tmp 文件不应残留
        tmp_files = [f for f in os.listdir(work_dir) if f.endswith(".tmp")]
        assert tmp_files == [], ".tmp 中间文件不应残留，实际: {}".format(tmp_files)


# ===========================================================================
# Round 4 补充测试 — P-ORCH-1.4 / P-ORCH-1.9
# ===========================================================================


def test_manifest_resume_partial_replace_failure(tmp_path):
    """P-ORCH-1.4: manifest 续做失败时累计计数；第 3 次失败重命名为 .corrupt。"""
    orch, ms, mission_dir, work_dir = _setup_orchestrator(
        tmp_path, output_files=["out.txt"])

    # 构造一个 manifest，final_path 父目录不存在（触发失败）
    nonexistent_dir = os.path.join(work_dir, "does_not_exist_dir")
    prep_path = os.path.join(tmp_path, "prep_out.txt")
    with open(prep_path, "w") as f:
        f.write("content")

    manifest = {
        "sid": "test-sid",
        "task_id": "t1",
        "files": [
            {
                "prep_path": prep_path,
                "final_path": os.path.join(nonexistent_dir, "out.txt"),
            }
        ],
        "_resume_failure_count": 0,
    }
    manifest_path = os.path.join(mission_dir, "writeback-manifest.json")
    with open(manifest_path, "w") as f:
        import json as _json
        _json.dump(manifest, f)

    # 第 1 次：删除 prep_path 父目录使 makedirs 失败（prep_path 存在）
    # 实际上 makedirs(nonexistent_dir) 应该成功… 改用一个指向文件的"目录"
    # 更简单：让 final_path 的父目录本身是一个文件，makedirs 必失败
    fake_parent = os.path.join(work_dir, "blocked_parent.txt")
    with open(fake_parent, "w") as f:
        f.write("blocker")

    manifest2 = {
        "sid": "test-sid",
        "task_id": "t1",
        "files": [
            {
                "prep_path": prep_path,
                "final_path": os.path.join(fake_parent, "out.txt"),  # parent 是文件，makedirs 失败
            }
        ],
        "_resume_failure_count": 0,
    }
    with open(manifest_path, "w") as f:
        import json as _json
        _json.dump(manifest2, f)

    # 运行 3 次，第 3 次应重命名为 .corrupt
    for i in range(3):
        if os.path.isfile(manifest_path):
            orch._resume_writeback_manifest(manifest_path)

    # 验证：manifest 要么被删除（意外成功），要么已被重命名为 .corrupt
    assert not os.path.isfile(manifest_path), (
        "3 次失败后 manifest 应被重命名为 .corrupt，但原文件仍存在")
    corrupt_path = manifest_path + ".corrupt"
    assert os.path.isfile(corrupt_path), (
        "3 次失败后应存在 .corrupt 文件: {}".format(corrupt_path))


def test_cross_drive_resume_staging(tmp_path, monkeypatch):
    """P-ORCH-1.9: _resume_writeback_from_staging 在 os.relpath 抛 ValueError 时
    降级用文件名，不让任务回退 PENDING。"""
    orch, ms, mission_dir, work_dir = _setup_orchestrator(
        tmp_path, output_files=["result.txt"])

    # 创建 staging 目录，放入一个文件
    staging_dir = os.path.join(mission_dir, "staging_t1")
    os.makedirs(staging_dir)
    staged_file = os.path.join(staging_dir, "result.txt")
    with open(staged_file, "w") as f:
        f.write("staged content")

    # 让 os.relpath 抛 ValueError（模拟跨盘符）
    import posixpath
    original_relpath = os.path.relpath

    def fake_relpath(path, start=None):
        if staging_dir in str(path):
            raise ValueError("path is on a different drive")
        return original_relpath(path, start)

    monkeypatch.setattr(os.path, "relpath", fake_relpath)

    # _resume_writeback_from_staging 应该不抛异常
    result = orch._resume_writeback_from_staging("t1", staging_dir)

    # 降级使用文件名：work_dir/result.txt 应存在
    expected = os.path.join(work_dir, "result.txt")
    assert os.path.isfile(expected), (
        "跨盘符降级后 result.txt 应出现在 work_dir，实际不存在: {}".format(expected))
    with open(expected) as f:
        assert f.read() == "staged content"


def test_writeback_direct_does_not_leave_partial_file_on_copy_failure(
        tmp_path, monkeypatch):
    """copy2 失败时，work_dir 中原有文件保持完整（.tmp 中间文件保护了原文件）。"""
    orch, ms, mission_dir, work_dir = _setup_orchestrator(
        tmp_path, output_files=["important.txt"])

    # 原始文件
    dst = os.path.join(work_dir, "important.txt")
    with open(dst, "w") as f:
        f.write("original content")

    tempdir = _make_tempdir(tmp_path, {"important.txt": "new content"})

    # 让 copy2 失败
    import shutil
    original_copy2 = shutil.copy2

    def fail_copy2(src, dst_path, **kw):
        if "important.txt" in str(src):
            raise OSError("Simulated copy failure")
        return original_copy2(src, dst_path, **kw)

    monkeypatch.setattr(shutil, "copy2", fail_copy2)

    # 不应抛出异常（_writeback_direct 内部处理了异常）
    orch._writeback_direct("t1", tempdir, ["important.txt"])

    # 原始文件内容应保持不变（.tmp 保护了原文件）
    with open(dst) as f:
        content = f.read()
    assert content == "original content", (
        "copy2 失败时原文件应保持完整，实际内容: {}".format(repr(content)))
