"""Policy regressions and termination identity test using only our own sleeper."""
import os
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

import psutil
import host_process_guard as g


def facts(**changes):
    f = dict(kind="stdin_python", age=10000, orphan=True, cpu=6, handles=110,
             read_total=100 * 1024**3, write_total=0, read_rate=20 * 1024**2,
             write_rate=0, io_stalled=False)
    f.update(changes)
    return f


class GuardTest(unittest.TestCase):
    def test_find_requires_all_evidence(self):
        f = facts(kind="find", handles=1_000_000, io_stalled=True)
        self.assertEqual(g.rule(f), ("orphan_root_find_handle_leak", 2))
        for change in [dict(orphan=False), dict(orphan=None), dict(handles=100),
                       dict(io_stalled=False), dict(age=30), dict(cpu=0)]:
            self.assertEqual(g.rule(dict(f, **change)), (None, 0))

    def test_traceback_requires_output_and_stack(self):
        f = facts(stack_kind="interactive_traceback", write_rate=600000)
        self.assertEqual(g.rule(f), ("python_interactive_error_flood", 3))
        for change in [dict(stack_kind=None), dict(write_rate=0), dict(age=20), dict(cpu=0)]:
            self.assertEqual(g.rule(dict(f, **change)), (None, 0))

    def test_busy_orphan_is_never_enough(self):
        self.assertEqual(g.rule(facts()), (None, 0))

    def test_reload_requires_source_proof_and_no_output(self):
        f = facts(stack_kind="text_reload", source_proof={"session": "verified"})
        self.assertEqual(g.rule(f), ("orphan_verified_text_reload_loop", 3))
        for change in [dict(source_proof=None), dict(orphan=False), dict(write_total=10),
                       dict(read_rate=0), dict(age=6000)]:
            self.assertEqual(g.rule(dict(f, **change)), (None, 0))

    def test_streak_spacing_gaps_and_signature(self):
        h = g.hit({}, "a", 1000, "ref")
        self.assertEqual(g.hit(h, "a", 1300, "ref")["count"], 2)
        for now, reason, ref in [(1001, "a", "ref"), (2000, "a", "ref"),
                                 (1300, "b", "ref"), (1300, "a", "other")]:
            self.assertEqual(g.hit(h, reason, now, ref)["count"], 1)

    def test_normal_python_script_excluded(self):
        with patch.object(g.psutil.Process, "username", return_value="owner"):
            p = type("P", (), {"username": lambda s: "owner", "exe": lambda s: g.PYTHON,
                               "cmdline": lambda s: [g.PYTHON, "ExportTable.py"]})()
            self.assertIsNone(g.inspect(p, "owner"))

    def test_other_owner_excluded(self):
        p = type("P", (), {"username": lambda s: "someone_else"})()
        self.assertIsNone(g.inspect(p, "owner"))

    def test_protected_program_excluded(self):
        for name in ["Unity.exe", "claude.exe", "git.exe", "MsMpEng.exe", "pythonw.exe"]:
            p = type("P", (), {"username": lambda s: "owner", "exe": lambda s: "C:/" + name,
                               "cmdline": lambda s: [name, "-"]})()
            self.assertIsNone(g.inspect(p, "owner"))

    def test_stack_requires_active_gil(self):
        t = {"active": True, "owns_gil": True, "frames": [
            {"filename": r"C:\Python314\Lib\_pyrepl\console.py", "name": "_excepthook"},
            {"filename": r"C:\Python314\Lib\traceback.py", "name": "format_exception"}]}
        self.assertEqual(g.classify_stack([t]), ("interactive_traceback", None))
        self.assertEqual(g.classify_stack([dict(t, active=False)]), (None, None))

    def test_native_snapshot_has_current_process(self):
        self.assertIn(os.getpid(), g.native_processes())

    def test_termination_identity_and_real_exit(self):
        child = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(60)"],
                                 creationflags=g.CREATE_NO_WINDOW)
        try:
            p = psutil.Process(child.pid)
            f = dict(pid=p.pid, created=p.create_time(), exe=p.exe(), argv=p.cmdline(), owner=p.username())
            with self.assertRaises(RuntimeError):
                g.terminate_checked(dict(f, created=f["created"] - 100))
            self.assertIsNone(child.poll())
            self.assertEqual(g.terminate_checked(f), "terminated_verified")
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()


if __name__ == "__main__":
    unittest.main()
