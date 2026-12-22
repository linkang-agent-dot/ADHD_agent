import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
import zipfile
import completed_task_archive as a


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="closed-task-test-")
        self.base = Path(self.tmp.name)
        self.src = self.base / "X3Completed"
        self.src.mkdir()
        (self.src / "source.cs").write_text("preserve source", encoding="utf-8")
        (self.src / "final.mp4").write_bytes(bytes(range(256)) * 4)
        old = time.time() - 10 * 86400
        for p in self.src.iterdir():
            os.utime(p, (old, old))
        self.archive = self.base / "archive"

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, execute=False, registered=None):
        with patch.object(a, "norm_root", return_value=True), patch.object(a.g, "processes", return_value=[]):
            return a.archive_one(self.src, self.archive, registered or [], execute)

    def test_preview_preserves(self):
        self.assertEqual(self.call()["status"], "preview")
        self.assertTrue(self.src.exists())

    def test_verified_archive_preserves_every_byte(self):
        expected = {p.name: p.read_bytes() for p in self.src.iterdir()}
        r = self.call(True)
        self.assertEqual(r["status"], "archived_removed")
        self.assertFalse(self.src.exists())
        with zipfile.ZipFile(r["archive"]) as z:
            for name, data in expected.items():
                self.assertEqual(z.read(name), data)

    def test_worktree_preserved(self):
        self.assertEqual(self.call(True, [str(self.src)])["status"], "kept")
        self.assertTrue(self.src.exists())

    def test_recent_preserved(self):
        (self.src / "active.txt").write_text("new")
        self.assertEqual(self.call(True)["status"], "kept")

    def test_nested_git_preserved(self):
        (self.src / ".git").write_text("gitdir: other")
        with self.assertRaises(ValueError):
            self.call(True)
        self.assertTrue(self.src.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
