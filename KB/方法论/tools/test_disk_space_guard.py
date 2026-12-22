"""Deletion guard regressions, using disposable local fixtures only."""
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
import disk_space_guard as g


class Guards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="space-guard-test-")
        self.root = Path(self.temp.name)
        self.output = self.root / "task" / "official_export"
        for name in g.SIGNATURE:
            d = self.output / name
            d.mkdir(parents=True)
            (d / "sample.txt").write_text("rebuildable", encoding="utf-8")
        self.age()

    def tearDown(self):
        self.temp.cleanup()

    def age(self):
        old = time.time() - 10 * 86400
        for root, dirs, files in os.walk(self.root, topdown=False):
            for name in files:
                os.utime(Path(root, name), (old, old))
            os.utime(root, (old, old))

    def validate(self, **kw):
        values = dict(path=self.output, allowed_root=self.root, registered=[], rows=[], age_hours=72)
        values.update(kw)
        return g.validate_candidate(**values)

    def test_old_output_eligible(self):
        self.assertIsNone(self.validate()[1])

    def test_outside_allowlist_preserved(self):
        self.assertEqual(self.validate(allowed_root=self.root / "elsewhere")[1], "outside allowlist")

    def test_recent_file_preserved(self):
        (self.output / "data" / "sample.txt").write_text("active")
        self.assertIsNotNone(self.validate()[1])

    def test_recent_empty_directory_preserved(self):
        (self.output / "busy").mkdir()
        self.assertIsNotNone(self.validate()[1])

    def test_worktree_and_ancestor_preserved(self):
        self.assertIsNotNone(self.validate(registered=[str(self.root / "task")])[1])
        self.assertIsNotNone(self.validate(registered=[str(self.output / "data")])[1])

    def test_process_in_parent_preserved(self):
        rows = [{"ProcessId": 42, "Name": "builder", "CommandLine": str(self.root), "ExecutablePath": None}]
        self.assertIsNotNone(self.validate(rows=rows)[1])

    def test_signature_loss_preserved(self):
        (self.output / "ProtoGen").rename(self.output / "changed")
        self.assertEqual(self.validate()[1], "generated output signature changed")

    def test_nested_git_or_backup_preserved(self):
        (self.output / "data" / ".git").mkdir()
        self.age()
        self.assertIsNotNone(self.validate()[1])

    def test_changed_preview_preserved(self):
        m = self.validate()[0]
        (self.output / "data" / "sample.txt").write_text("different bytes")
        self.age()
        self.assertEqual(self.validate(expected=m)[1], "content changed since preview")

    def test_dry_run_does_not_delete(self):
        with patch.object(g, "processes", return_value=[]):
            result = g.cleanup_tree(self.output, self.root, [], 72, execute=False)
        self.assertEqual(result["status"], "preview")
        self.assertTrue(self.output.is_dir())

    def test_execute_removes_only_fixture(self):
        keep = self.root / "retain.txt"
        keep.write_text("keep")
        with patch.object(g, "processes", return_value=[]):
            result = g.cleanup_tree(self.output, self.root, [], 72, execute=True)
        self.assertEqual(result["status"], "deleted")
        self.assertTrue(keep.exists())

    def test_failure_is_not_counted_as_success(self):
        with patch.object(g, "processes", return_value=[]), patch.object(g.shutil, "rmtree", side_effect=PermissionError("locked")):
            result = g.cleanup_tree(self.output, self.root, [], 72, execute=True)
        self.assertEqual(result["status"], "partial")
        self.assertTrue(self.output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
