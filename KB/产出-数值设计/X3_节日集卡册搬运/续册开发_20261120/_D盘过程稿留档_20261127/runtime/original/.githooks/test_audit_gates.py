"""Exercise staged Git snapshots and actual hook functions in disposable repositories."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_large_files import ALLOWED  # noqa: E402


class AuditGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="x3-audit-gates-")
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Audit fixture")
        self.git("config", "user.email", "audit-fixture@invalid")
        self.git("commit", "-q", "--allow-empty", "-m", "fixture")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args])

    def stage(self, name, content):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self.git("add", "--", name)
        return path

    def large_gate(self):
        return subprocess.run([sys.executable, str(HERE / "check_large_files.py")],
                              cwd=self.repo, capture_output=True)

    def test_new_large_blob_rejected_including_unicode_filename(self):
        self.stage("大 文件.bin", b"x" * (10 * 1024 * 1024 + 1))
        self.assertEqual(1, self.large_gate().returncode)

    def test_size_limit_inclusive(self):
        self.stage("at-limit.bin", b"x" * (10 * 1024 * 1024))
        self.assertEqual(0, self.large_gate().returncode)

    def test_lfs_pointer_uses_index_not_large_working_file(self):
        path = self.stage("asset.bin", b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"a" * 64 + b"\nsize 99999999\n")
        path.write_bytes(b"x" * (11 * 1024 * 1024))
        self.assertEqual(0, self.large_gate().returncode)

    def test_existing_large_history_does_not_block_unrelated_change(self):
        self.stage("legacy.bin", b"x" * (11 * 1024 * 1024))
        self.git("commit", "-q", "-m", "legacy fixture")
        self.stage("small.txt", b"hello")
        self.assertEqual(0, self.large_gate().returncode)

    def test_modified_large_blob_rejected(self):
        path = self.stage("legacy.bin", b"x" * (11 * 1024 * 1024))
        self.git("commit", "-q", "-m", "legacy fixture")
        path.write_bytes(b"y" * (11 * 1024 * 1024))
        self.git("add", "--", "legacy.bin")
        self.assertEqual(1, self.large_gate().returncode)

    def test_allowed_paths_are_tracked_config_tables(self):
        for path in ALLOWED:
            name = path.decode()
            self.assertTrue(name.startswith("gdconfig/tsv/") and name.endswith(".tsv"),
                            f"{name} must be a live gdconfig/tsv table merged by tsv3way, not a copy")
            subprocess.check_output(["git", "-C", str(HERE.parent), "ls-files", "--error-unmatch", "--", name])

    def test_allowed_config_tables_pass_when_modified(self):
        for path in ALLOWED:
            name = path.decode()
            file = self.stage(name, b"x" * (11 * 1024 * 1024))
            self.git("commit", "-q", "-m", "legacy table")
            file.write_bytes(b"y" * (11 * 1024 * 1024))
            self.git("add", "--", name)
            result = self.large_gate()
            self.assertEqual(0, result.returncode)
            self.assertIn(b"allowed: " + path, result.stderr)

    def test_allowlist_is_per_path_not_per_blob(self):
        content = b"x" * (11 * 1024 * 1024)
        self.stage("gdconfig/tsv/i18n/Text__Text.tsv", content)
        self.stage("copy.tsv", content)
        result = self.large_gate()
        self.assertEqual(1, result.returncode)
        self.assertIn(b"allowed: gdconfig/tsv/i18n/Text__Text.tsv", result.stderr)
        self.assertIn(b"copy.tsv: 11534336 bytes exceeds", result.stderr)

    def test_allowlist_is_exact_path(self):
        self.stage("gdconfig/tsv/Other__Other.tsv", b"x" * (11 * 1024 * 1024))
        self.stage("AIDocs/copy/gdconfig/tsv/i18n/Text__Text.tsv", b"x" * (11 * 1024 * 1024))
        result = self.large_gate()
        self.assertEqual(1, result.returncode)
        self.assertIn(b"Other__Other.tsv", result.stderr)
        self.assertIn(b"AIDocs/copy", result.stderr)

    def hook_function(self, name, checker_name, checker_exit):
        source = (HERE / "pre-commit").read_text(encoding="utf-8")
        start = source.index(name + "() {")
        end = source.index("\n}\n", start) + 3
        checker = self.repo / ".githooks" / checker_name
        checker.parent.mkdir()
        checker.write_text("import sys\n# Report-only must not be passed by CI.\nsys.exit(0 if '--report-only' in sys.argv else " + str(checker_exit) + ")\n", encoding="utf-8")
        git_exe = Path(shutil.which("git"))
        bash = git_exe.parent.parent / "bin" / "bash.exe" if os.name == "nt" else Path(shutil.which("bash"))
        script = 'ROOT="' + self.repo.as_posix() + '"\n'
        script += 'resolve_python() { PYTHON_CMD="' + Path(sys.executable).as_posix() + '"; }\n'
        script += 'is_ci() { return 0; }\n' + source[start:end] + '\n' + name + '\n'
        runner = self.repo / "run.sh"
        runner.write_text(script, encoding="utf-8", newline="\n")
        env = {k: v for k, v in os.environ.items() if not k.startswith("SKIP_")}
        env["CI"] = "true"
        return subprocess.run([str(bash), str(runner)], cwd=self.repo, env=env, capture_output=True)

    def test_ci_proto_failure_blocks(self):
        self.stage("client/Assets/Scripts/Protos/fixture.cs", b"fixture")
        self.assertEqual(1, self.hook_function("run_proto_gen_check", "check_proto_gen.py", 1).returncode)

    def test_ci_proto_success_passes(self):
        self.stage("client/Assets/Scripts/Protos/fixture.cs", b"fixture")
        self.assertEqual(0, self.hook_function("run_proto_gen_check", "check_proto_gen.py", 0).returncode)

    def test_guid_timeout_warns_and_allows_commit(self):
        self.stage("client/Assets/fixture.prefab", b"fixture")
        self.assertEqual(0, self.hook_function("run_guid_check", "check_guid_integrity.py", 3).returncode)

    def test_guid_success_passes(self):
        self.stage("client/Assets/fixture.prefab", b"fixture")
        self.assertEqual(0, self.hook_function("run_guid_check", "check_guid_integrity.py", 0).returncode)


if __name__ == "__main__":
    unittest.main()
