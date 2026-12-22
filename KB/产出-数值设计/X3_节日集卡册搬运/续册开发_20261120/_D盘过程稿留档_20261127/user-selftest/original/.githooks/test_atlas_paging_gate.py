"""pre-commit 第 14 道闸与 pre-push 图集分页段的回归。

功能: 提交 / 合并 / 推送时拦住「往受管图集目录加图却没跑分页维护」
  场景: 暂存新图没带分页产物
    那么 pre-commit 第 14 道闸阻断
  场景: 暂存区没碰受管目录
    那么 不启动 python，零开销放行
  场景: SKIP_ATLAS_PAGING_CHECK=1
    那么 放行
  场景: 把已经不一致的上游合进来（冲突解决后提交，有 MERGE_HEAD）
    那么 放行：不一致不是合并者引入的
  场景: 同上，但走无冲突合并的 pre-merge-commit（没有 MERGE_HEAD，只有 GIT_REFLOG_ACTION）
    那么 从 GIT_REFLOG_ACTION 取对方分支作基线，放行；取不到对方分支则阻断
  场景: scope 显式收了 Res/UI 以外的纹理，改它的 .meta 造出不一致
    那么 pre-commit 与 pre-push 都不在预筛处跳过，照样阻断
  场景: 新图文件名含非 ASCII 字符（git 默认把这类路径输出成带引号的转义串）
    那么 预筛仍能认出扩展名，pre-commit 与 pre-push 照样阻断
  场景: 功能分支已推过，合入一个已经不一致的 dev 后再推（不一致是从 dev 继承的存量）
    那么 pre-push 放行；功能分支自己再引入的不一致照样阻断
  场景: 推送带不一致的提交
    那么 pre-push 阻断；推送一致的提交放行
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
from test_check_atlas_paging import CONFIG, G_FOLDER, Repo, config, guid, sheet_meta


def bash() -> str:
    if os.name != "nt":
        return shutil.which("bash")
    # git 可能解析到 Git\cmd 或 Git\mingw64\bin；不用 which("bash")，那可能是 WSL 的
    git_exe = Path(shutil.which("git"))
    return str(next(p / "bin" / "bash.exe" for p in git_exe.parents if (p / "bin" / "bash.exe").exists()))


class AtlasPagingGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "work").mkdir()
        self.repo = Repo(Path(self.tmp.name) / "work")
        self.repo.write(CONFIG, config())
        self.repo.write("client/Assets/Res/UI/Icons.meta", f"fileFormatVersion: 2\nguid: {G_FOLDER}\nfolderAsset: yes\n")
        self.repo.image("a.png", guid(1))
        self.repo.image("b.png", guid(2))
        self.repo.atlases([guid(1)], [guid(2)])
        (self.repo.root / "scripts").mkdir()
        for name in ("check_atlas_paging.py", "resolve-python.sh"):
            shutil.copy(ROOT / "scripts" / name, self.repo.root / "scripts" / name)
        self.repo.git("config", "core.quotepath", "true")
        self.repo.commit("consistent")

    def tearDown(self):
        self.tmp.cleanup()

    def gate(self, env=None):
        source = (HERE / "pre-commit").read_text(encoding="utf-8")
        start = source.index("run_atlas_paging_check() {")
        end = source.index("\n}\n", start) + 3
        script = f'ROOT="{self.repo.root.as_posix()}"\n'
        script += 'resolve_python() { PYTHON_CMD="' + Path(sys.executable).as_posix() + '"; }\n'
        script += source[start:end] + "\nrun_atlas_paging_check\n"
        runner = Path(self.tmp.name) / "run.sh"
        runner.write_text(script, encoding="utf-8", newline="\n")
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("SKIP_", "GIT_REFLOG_ACTION"))}
        return subprocess.run([bash(), str(runner)], cwd=self.repo.root, env={**clean, **(env or {})}, check=False,
                              capture_output=True)

    def break_paging(self):
        self.repo.image("c.png", guid(3))

    def test_new_image_without_paging_is_blocked(self):
        self.break_paging()
        self.repo.git("add", "-A")
        r = self.gate()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("c.png", r.stdout.decode("utf-8", "replace"))

    def test_unrelated_change_does_not_run_checker(self):
        self.repo.write("client/Other/readme.txt", "x")
        self.repo.git("add", "-A")
        (self.repo.root / "scripts" / "check_atlas_paging.py").unlink()
        r = self.gate()
        self.assertEqual((0, b""), (r.returncode, r.stderr))

    def test_skip_env_passes(self):
        self.break_paging()
        self.repo.git("add", "-A")
        self.assertEqual(0, self.gate({"SKIP_ATLAS_PAGING_CHECK": "1"}).returncode)

    def merge_broken_upstream(self, drop_merge_head: bool):
        self.repo.git("checkout", "-q", "-b", "upstream")
        self.break_paging()
        self.repo.commit("upstream adds image without paging")
        self.repo.git("checkout", "-q", "-")
        self.repo.write("client/Other/readme.txt", "x")
        self.repo.commit("ours unrelated")
        self.repo.git("merge", "-q", "--no-commit", "--no-ff", "upstream")
        if drop_merge_head:
            (self.repo.root / self.repo.git("rev-parse", "--git-path", "MERGE_HEAD")).unlink()

    def test_merging_broken_upstream_with_merge_head_passes(self):
        self.merge_broken_upstream(drop_merge_head=False)
        r = self.gate()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_pre_merge_commit_reads_other_side_from_reflog_action(self):
        self.merge_broken_upstream(drop_merge_head=True)
        r = self.gate({"GIT_REFLOG_ACTION": "merge upstream"})
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual(1, self.gate().returncode)

    FAR = "client/Assets/Res/Unit/Tex/far.png"

    def add_far_scope_texture(self, *page_extra):
        g = guid(50)
        self.repo.write(CONFIG, config(f"\n    - {{fileID: 2800000, guid: {g}, type: 3}}"))
        self.repo.write(self.FAR, "png")
        self.repo.write(self.FAR + ".meta",
                        f"fileFormatVersion: 2\nguid: {g}\nTextureImporter:\n  spriteMode: 1\n  textureType: 8\n")
        self.repo.atlases([guid(1)], [guid(2), *page_extra, g])
        self.repo.commit("scope lists a texture outside Res/UI")
        self.repo.write(self.FAR + ".meta", sheet_meta(g, [("a", -1), ("b", -2)]))

    def test_scope_texture_outside_res_ui_is_checked(self):
        self.add_far_scope_texture()
        self.repo.git("add", self.FAR + ".meta")
        r = self.gate()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("far.png", r.stdout.decode("utf-8", "replace"))

    NON_ASCII = "中文图标.png"

    def test_non_ascii_image_name_is_checked(self):
        self.repo.image(self.NON_ASCII, guid(60))
        self.repo.git("add", "-A")
        r = self.gate()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)

    def with_remote(self):
        remote = Path(self.tmp.name) / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
        (self.repo.root / ".githooks").mkdir()
        shutil.copy(HERE / "pre-push", self.repo.root / ".githooks" / "pre-push")
        self.repo.git("config", "core.hooksPath", ".githooks")
        self.repo.git("remote", "add", "origin", str(remote))
        env = {k: v for k, v in os.environ.items() if not k.startswith("SKIP_")}
        return lambda: subprocess.run(["git", "-C", str(self.repo.root), "push", "-q", "origin", "HEAD:refs/heads/dev"],
                                      env=env, capture_output=True, check=False)

    def test_pre_push_blocks_non_ascii_image_without_paging(self):
        push = self.with_remote()
        self.assertEqual(0, push().returncode)
        self.repo.git("fetch", "-q", "origin")
        self.repo.image(self.NON_ASCII, guid(60))
        self.repo.commit("add non-ascii image without paging")
        r = push()
        self.assertNotEqual(0, r.returncode, r.stderr)
        self.assertIn("atlas-paging", r.stderr.decode("utf-8", "replace"))

    def test_pre_push_allows_inconsistency_inherited_from_dev(self):
        push = self.with_remote()
        self.assertEqual(0, push().returncode)
        env = {k: v for k, v in os.environ.items() if not k.startswith("SKIP_")}

        def git(*args, extra=None):
            return subprocess.run(["git", "-C", str(self.repo.root), *args], env={**env, **(extra or {})},
                                  capture_output=True, check=False)

        self.repo.git("checkout", "-q", "-b", "feature")
        self.repo.write("client/Other/readme.txt", "x")
        self.repo.commit("feature work")
        self.assertEqual(0, git("push", "-q", "origin", "feature:refs/heads/feature").returncode)
        # 别人的 MR 在服务端合进 dev，带进分页不一致
        self.repo.git("checkout", "-q", "-b", "other", "origin/dev")
        self.break_paging()
        self.repo.commit("other adds image without paging")
        self.assertEqual(0, git("push", "-q", "origin", "other:refs/heads/dev", extra={"SKIP_ATLAS_PAGING_CHECK": "1"}).returncode)
        self.repo.git("checkout", "-q", "feature")
        self.repo.git("fetch", "-q", "origin")
        self.repo.git("merge", "-q", "--no-edit", "origin/dev")
        r = git("push", "origin", "feature:refs/heads/feature")
        self.assertEqual(0, r.returncode, r.stderr.decode("utf-8", "replace"))
        self.repo.image(self.NON_ASCII, guid(60))
        self.repo.commit("feature adds its own image without paging")
        r = git("push", "origin", "feature:refs/heads/feature")
        self.assertNotEqual(0, r.returncode, r.stderr)
        self.assertIn("atlas-paging", r.stderr.decode("utf-8", "replace"))

    def test_pre_push_blocks_inconsistent_push(self):
        push = self.with_remote()
        r = push()
        self.assertEqual(0, r.returncode, r.stderr)
        self.repo.git("fetch", "-q", "origin")
        self.break_paging()
        self.repo.commit("add image without paging")
        r = push()
        self.assertNotEqual(0, r.returncode, r.stderr)
        self.assertIn("atlas-paging", r.stderr.decode("utf-8", "replace"))
        self.repo.atlases([guid(1)], [guid(2), guid(3)])
        self.repo.commit("paging maintained")
        r = push()
        self.assertEqual(0, r.returncode, r.stderr)
        self.add_far_scope_texture(guid(3))
        self.assertEqual(0, push().returncode)
        self.repo.commit("break a scope texture outside Res/UI")
        r = push()
        self.assertNotEqual(0, r.returncode, r.stderr)
        self.assertIn("far.png", r.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
