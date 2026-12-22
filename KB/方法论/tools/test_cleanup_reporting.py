"""清理报告与只读预览回归；只操作测试自己创建的临时目录。"""
import ast
import datetime
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent


def functions(name, selected, **values):
    tree = ast.parse((HERE / name).read_text(encoding="utf-8-sig"))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in selected]
    scope = dict(os=os, shutil=shutil, datetime=datetime, **values)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), name, "exec"), scope)
    return scope


class CleanupReportingTest(unittest.TestCase):
    def purge(self, dry=False):
        return functions("disk_auto_purge.py", {"add", "tree_stat", "rm_file", "rm_tree"},
                         args=SimpleNamespace(dry_run=dry), stats={}, failures=[])

    def test_preview_keeps_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            child = Path(tmp) / "candidate"
            child.mkdir()
            (child / "frame.png").write_bytes(b"frame")
            ns = self.purge(True)
            ns["rm_tree"](str(child), "frames")
            self.assertTrue((child / "frame.png").exists())
            self.assertEqual(ns["stats"], {"frames": [1, 5]})

    def test_completed_tree_is_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            child = Path(tmp) / "candidate"
            child.mkdir()
            (child / "frame.png").write_bytes(b"frame")
            ns = self.purge()
            ns["rm_tree"](str(child), "frames")
            self.assertFalse(child.exists())
            self.assertEqual(ns["stats"], {"frames": [1, 5]})

    def test_partial_tree_failure_is_not_reported_as_full_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            child = Path(tmp) / "candidate"
            child.mkdir()
            (child / "one.png").write_bytes(b"one")
            (child / "locked.png").write_bytes(b"locked")
            def partial(path):
                (Path(path) / "one.png").unlink()
                raise PermissionError("simulated locked file")
            ns = self.purge()
            ns["shutil"] = SimpleNamespace(rmtree=partial)
            ns["rm_tree"](str(child), "frames")
            self.assertEqual(ns["stats"], {})
            self.assertEqual(len(ns["failures"]), 1)
            self.assertTrue((child / "locked.png").exists())

    def test_worktree_preview_does_not_copy_ignored_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp) / "worktree"
            wt.mkdir()
            (wt / "_tmp_helper.py").write_text("pass", encoding="utf-8")
            backup = Path(tmp) / "backup"
            ns = functions("x3_worktree_autoclean.py", {"rescue_ignored"},
                           args=SimpleNamespace(dry_run=True), BACKUP_MAX_MB=50,
                           BACKUP_DIR=str(backup), IGNORED_SKIP=(),
                           git=lambda *a: (0, "!! _tmp_helper.py\n", ""))
            ns["shutil"] = SimpleNamespace(copy2=lambda *a: self.fail("preview copied a file"))
            self.assertEqual(ns["rescue_ignored"](str(wt), "test"), (1, None))
            self.assertFalse(backup.exists())


if __name__ == "__main__":
    unittest.main()
