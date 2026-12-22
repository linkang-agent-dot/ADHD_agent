# -*- coding: utf-8 -*-
"""Tests for cleanup.py"""

import os
import tarfile

import pytest

from cleanup import (
    archive_mission,
    clean_mission,
    clean_locks,
    clean_transcripts,
    auto_cleanup,
)


@pytest.fixture
def mission_dir_with_files(tmp_path):
    """创建一个包含各种文件的 .simple-harness 目录。"""
    md = tmp_path / ".simple-harness"
    md.mkdir()

    # 任务目录
    t1 = md / "tasks" / "task-001"
    t1.mkdir(parents=True)

    # 各种文件
    (t1 / "context.md").write_text("# Task 1", encoding="utf-8")
    (t1 / "result.md").write_text("# Result", encoding="utf-8")
    (t1 / "transcript.ndjson").write_text('{"type":"assistant"}\n' * 100, encoding="utf-8")
    (t1 / "heartbeat.json").write_text('{"status":"running"}', encoding="utf-8")
    (t1 / "heartbeat.json.tmp").write_text('{}', encoding="utf-8")

    # lock/tmp 残留
    (md / "mission.json").write_text('{"phase":"EXECUTING"}', encoding="utf-8")
    (md / "mission.json.lock").write_text("", encoding="utf-8")
    (md / "stale.tmp").write_text("", encoding="utf-8")

    return str(md)


class TestArchiveMission:
    def test_creates_tarball(self, mission_dir_with_files, tmp_path):
        output = str(tmp_path / "archive.tar.gz")
        result = archive_mission(mission_dir_with_files, output_path=output)
        assert result is True
        assert os.path.isfile(output)
        # 验证 tar 内容
        with tarfile.open(output, "r:gz") as tar:
            names = tar.getnames()
            assert any("mission.json" in n for n in names)
            assert any("context.md" in n for n in names)

    def test_auto_output_path(self, mission_dir_with_files):
        result = archive_mission(mission_dir_with_files)
        assert result is True
        # 应该在当前目录生成 simple-harness-archive-*.tar.gz
        import glob
        archives = glob.glob("simple-harness-archive-*.tar.gz")
        assert len(archives) >= 1
        # 清理
        for a in archives:
            os.remove(a)

    def test_delete_after(self, mission_dir_with_files, tmp_path):
        output = str(tmp_path / "archive.tar.gz")
        archive_mission(mission_dir_with_files, output_path=output, delete_after=True)
        assert os.path.isfile(output)
        assert not os.path.isdir(mission_dir_with_files)

    def test_nonexistent_dir(self, tmp_path):
        result = archive_mission(str(tmp_path / "nonexistent"))
        assert result is False


class TestCleanMission:
    def test_removes_dir(self, mission_dir_with_files):
        assert os.path.isdir(mission_dir_with_files)
        clean_mission(mission_dir_with_files)
        assert not os.path.isdir(mission_dir_with_files)

    def test_nonexistent_dir(self, tmp_path, capsys):
        clean_mission(str(tmp_path / "nonexistent"))
        captured = capsys.readouterr()
        assert "不存在" in captured.out


class TestCleanLocks:
    def test_removes_lock_and_tmp(self, mission_dir_with_files, capsys):
        clean_locks(mission_dir_with_files)
        captured = capsys.readouterr()
        assert "已删除" in captured.out
        # lock 和 tmp 文件应该被删除
        assert not os.path.isfile(os.path.join(mission_dir_with_files, "mission.json.lock"))
        assert not os.path.isfile(os.path.join(mission_dir_with_files, "stale.tmp"))
        # heartbeat.json.tmp 也应该被删除
        assert not os.path.isfile(
            os.path.join(mission_dir_with_files, "tasks", "task-001", "heartbeat.json.tmp"))

    def test_preserves_other_files(self, mission_dir_with_files):
        clean_locks(mission_dir_with_files)
        # mission.json 和 context.md 应该保留
        assert os.path.isfile(os.path.join(mission_dir_with_files, "mission.json"))
        assert os.path.isfile(
            os.path.join(mission_dir_with_files, "tasks", "task-001", "context.md"))

    def test_no_residual(self, tmp_path, capsys):
        md = tmp_path / "empty-mission"
        md.mkdir()
        clean_locks(str(md))
        captured = capsys.readouterr()
        assert "无残留文件" in captured.out

    def test_nonexistent_dir(self, tmp_path):
        # 不应该报错
        clean_locks(str(tmp_path / "nonexistent"))


class TestCleanTranscripts:
    def test_removes_targets(self, mission_dir_with_files, capsys):
        clean_transcripts(mission_dir_with_files)
        captured = capsys.readouterr()
        assert "已删除" in captured.out
        # transcript 和 heartbeat 应该被删除
        t1_dir = os.path.join(mission_dir_with_files, "tasks", "task-001")
        assert not os.path.isfile(os.path.join(t1_dir, "transcript.ndjson"))
        assert not os.path.isfile(os.path.join(t1_dir, "heartbeat.json"))
        assert not os.path.isfile(os.path.join(t1_dir, "heartbeat.json.tmp"))

    def test_preserves_other_files(self, mission_dir_with_files):
        clean_transcripts(mission_dir_with_files)
        # context.md 和 result.md 应该保留
        t1_dir = os.path.join(mission_dir_with_files, "tasks", "task-001")
        assert os.path.isfile(os.path.join(t1_dir, "context.md"))
        assert os.path.isfile(os.path.join(t1_dir, "result.md"))

    def test_reports_freed_size(self, mission_dir_with_files, capsys):
        clean_transcripts(mission_dir_with_files)
        captured = capsys.readouterr()
        # 应该报告释放的大小
        assert "MB" in captured.out

    def test_nonexistent_dir(self, tmp_path, capsys):
        clean_transcripts(str(tmp_path / "nonexistent"))
        captured = capsys.readouterr()
        assert "不存在" in captured.out


class TestAutoCleanup:
    def _make_mission_dir(self, tmp_path, phase="DONE"):
        md = tmp_path / ".simple-harness"
        md.mkdir()
        t1 = md / "tasks" / "task-001"
        t1.mkdir(parents=True)
        (t1 / "transcript.ndjson").write_text('{"type":"assistant"}\n', encoding="utf-8")
        (t1 / "heartbeat.json").write_text('{}', encoding="utf-8")
        (md / "mission.json.lock").write_text("", encoding="utf-8")
        (md / "stale.tmp").write_text("", encoding="utf-8")
        import json
        (md / "mission.json").write_text(
            json.dumps({"phase": phase, "tasks": []}), encoding="utf-8")
        return str(md)

    def test_done_cleans_transcripts_and_locks(self, tmp_path, capsys):
        md = self._make_mission_dir(tmp_path, "DONE")
        auto_cleanup(md)
        captured = capsys.readouterr()
        assert "DONE" in captured.out
        assert not os.path.isfile(os.path.join(md, "mission.json.lock"))
        assert not os.path.isfile(os.path.join(md, "stale.tmp"))
        assert not os.path.isfile(os.path.join(md, "tasks", "task-001", "transcript.ndjson"))

    def test_executing_only_cleans_locks(self, tmp_path, capsys):
        md = self._make_mission_dir(tmp_path, "EXECUTING")
        auto_cleanup(md)
        captured = capsys.readouterr()
        assert "活跃模式" in captured.out
        assert not os.path.isfile(os.path.join(md, "mission.json.lock"))
        # transcript 应该保留
        assert os.path.isfile(os.path.join(md, "tasks", "task-001", "transcript.ndjson"))

    def test_no_mission_json(self, tmp_path, capsys):
        md = tmp_path / "empty"
        md.mkdir()
        auto_cleanup(str(md))
        captured = capsys.readouterr()
        assert "无任务数据" in captured.out

    def test_nonexistent_dir(self, tmp_path, capsys):
        auto_cleanup(str(tmp_path / "nonexistent"))
        captured = capsys.readouterr()
        assert "不存在" in captured.out


# ------------------------------------------------------------------
# TestCleanTempdirs
# ------------------------------------------------------------------

class TestCleanTempdirs:
    """测试 clean_tempdirs 清理残留 lm-* 临时目录。"""

    def test_removes_lm_dirs(self, tmp_path, monkeypatch, capsys):
        """创建 lm-* 目录 → clean_tempdirs 删除它们。"""
        from cleanup import clean_tempdirs
        import tempfile as _tempfile

        # 在受控目录下创建 lm-* 目录
        fake_temp = str(tmp_path / "fake_temp")
        os.makedirs(fake_temp)
        for name in ["lm-t1-abc", "lm-t2-def", "lm-t3-ghi"]:
            d = os.path.join(fake_temp, name)
            os.makedirs(d)
            # 写入 marker 文件，模拟 orchestrator 创建的 tempdir
            with open(os.path.join(d, ".simple-harness-marker"), "w") as f:
                f.write(name)

        # 也创建一个非 lm- 目录，确保不被删除
        os.makedirs(os.path.join(fake_temp, "other-dir"))

        monkeypatch.setattr(_tempfile, "gettempdir", lambda: fake_temp)

        clean_tempdirs()

        captured = capsys.readouterr()
        assert "3" in captured.out
        # lm-* 目录应该被删除
        assert not os.path.isdir(os.path.join(fake_temp, "lm-t1-abc"))
        assert not os.path.isdir(os.path.join(fake_temp, "lm-t2-def"))
        assert not os.path.isdir(os.path.join(fake_temp, "lm-t3-ghi"))
        # 非 lm- 目录应该保留
        assert os.path.isdir(os.path.join(fake_temp, "other-dir"))

    def test_no_residual(self, tmp_path, monkeypatch, capsys):
        """空 temp 目录 → 输出 "无残留"。"""
        from cleanup import clean_tempdirs
        import tempfile as _tempfile

        fake_temp = str(tmp_path / "empty_temp")
        os.makedirs(fake_temp)

        monkeypatch.setattr(_tempfile, "gettempdir", lambda: fake_temp)

        clean_tempdirs()

        captured = capsys.readouterr()
        assert "无残留" in captured.out
