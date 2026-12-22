"""共享 GUID 缓存必须与文件系统扫描等价，尤其不能漏掉本机改动。"""
import importlib.util
import contextlib
import io
import json
import shutil
import os
from pathlib import Path
import subprocess
import sqlite3
import tempfile
import sys
import time
import itertools
import unittest
from unittest.mock import patch
from types import SimpleNamespace

SPEC = importlib.util.spec_from_file_location(
    "guid_check", Path(__file__).with_name("check_guid_integrity.py"))
GUID = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUID)


class MetaCacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.asset = "client/Assets/中文 test.asset.meta"
        self.write(self.asset, "1" * 32)
        self.write("client/Packages/test/package.asset.meta", "2" * 32)
        self.git("add", ".")
        self.cache = self.root / GUID.META_CACHE
        self.cache.parent.mkdir()
        blobs = {}
        for row in self.git("ls-files", "--stage", "-z").split(b"\0"):
            if row:
                info, path = row.split(b"\t", 1)
                oid = info.split()[1].decode()
                content = (self.root / path.decode()).read_text()
                blobs[oid] = GUID.RE_META_GUID.search(content).group(1)
        self.cache.write_text(json.dumps({"version": 1, "blobs": blobs}))

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

    def write(self, path, guid):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("fileFormatVersion: 2\nguid: " + guid + "\n", encoding="utf-8")

    def assert_equivalent(self):
        expected = GUID.build_meta_index(str(self.root), use_cache=False)
        self.assertEqual(expected, GUID.build_meta_index(str(self.root)))
        return expected[0]

    def test_unchanged_files_do_not_read_meta(self):
        real_open = open
        def guarded_open(path, *args, **kwargs):
            self.assertFalse(str(path).endswith(".meta"), "缓存命中还读取了 .meta")
            return real_open(path, *args, **kwargs)
        with patch("builtins.open", side_effect=guarded_open):
            idx, count = GUID.build_meta_index(str(self.root))
        self.assertEqual(count, 2)
        self.assertIn("1" * 32, idx)

    def test_unstaged_and_staged_guid_changes(self):
        self.write(self.asset, "3" * 32)
        self.assertNotIn("1" * 32, self.assert_equivalent())
        self.git("add", self.asset)
        self.assertIn("3" * 32, self.assert_equivalent())
        self.write(self.asset, "4" * 32)
        self.assertNotIn("3" * 32, self.assert_equivalent())

    def test_new_deleted_duplicate_and_local_packages(self):
        self.write("client/Assets/new.asset.meta", "1" * 32)
        self.write("client/Library/PackageCache/pkg/a.meta", "5" * 32)
        idx = self.assert_equivalent()
        self.assertEqual(len(idx["1" * 32]), 2)
        self.assertEqual(idx["5" * 32], ["[pkg] client/Library/PackageCache/pkg/a"])
        (self.root / self.asset).unlink()
        self.assertEqual(len(self.assert_equivalent()["1" * 32]), 1)
        self.git("add", "client/Assets")
        self.assert_equivalent()

    def test_ignored_meta_is_still_indexed(self):
        (self.root / ".gitignore").write_text("client/Assets/ignored/\n")
        self.write("client/Assets/ignored/a.meta", "8" * 32)
        self.assertIn("8" * 32, self.assert_equivalent())

    def test_many_new_meta_blobs_are_read_from_git_in_bulk(self):
        for i in range(101):
            self.write("client/Assets/new/%d.meta" % i, "%032x" % (i + 1000))
        self.git("add", "client/Assets/new")
        expected = GUID.build_meta_index(str(self.root), use_cache=False)
        real_open = open
        def guarded_open(path, *args, **kwargs):
            self.assertFalse(str(path).endswith(".meta"), "新 blob 应批量从 Git 读取")
            return real_open(path, *args, **kwargs)
        with patch("builtins.open", side_effect=guarded_open):
            self.assertEqual(expected, GUID.build_meta_index(str(self.root)))

    def test_new_blob_is_persisted_and_reused_across_content_changes(self):
        self.write(self.asset, "3" * 32)
        self.git("add", self.asset)
        self.assert_equivalent()
        real_run = subprocess.run
        def no_blob_read(args, *a, **kw):
            self.assertNotIn("cat-file", args, "第二次检测不应重复读取已缓存 blob")
            return real_run(args, *a, **kw)
        with patch.object(GUID.subprocess, "run", side_effect=no_blob_read):
            self.assertIn("3" * 32, GUID.build_meta_index(str(self.root))[0])
        # 内容变更得到新 blob，必须补齐新的 GUID；回到旧内容仍命中先前缓存。
        self.write(self.asset, "4" * 32)
        self.git("add", self.asset)
        self.assertNotIn("3" * 32, self.assert_equivalent())
        self.write(self.asset, "3" * 32)
        self.git("add", self.asset)
        with patch.object(GUID.subprocess, "run", side_effect=no_blob_read):
            self.assertIn("3" * 32, GUID.build_meta_index(str(self.root))[0])

    def test_local_file_cache_reused_and_invalidated(self):
        untracked = "client/Assets/test/untracked.meta"
        self.write(untracked, "7" * 32)
        self.write(self.asset, "3" * 32)  # 未暂存修改
        self.assert_equivalent()
        real_open = open
        def no_meta_read(path, *a, **kw):
            self.assertFalse(str(path).endswith(".meta"), "未变化的文件应命中本机缓存")
            return real_open(path, *a, **kw)
        with patch("builtins.open", side_effect=no_meta_read):
            idx, _ = GUID.build_meta_index(str(self.root))
        self.assertIn("7" * 32, idx)
        self.write(untracked, "8" * 32)
        self.write(self.asset, "4" * 32)
        idx = self.assert_equivalent()
        self.assertNotIn("3" * 32, idx)
        self.assertNotIn("7" * 32, idx)

    def test_access_time_changes_do_not_invalidate_file_cache(self):
        stat = (self.root / self.asset).stat()
        count = [0]
        def accessed(path):
            count[0] += 1
            return SimpleNamespace(st_mtime_ns=stat.st_mtime_ns, st_ctime_ns=stat.st_ctime_ns,
                                   st_size=stat.st_size, st_ino=stat.st_ino, st_dev=stat.st_dev,
                                   st_atime_ns=count[0])
        with GUID.LocalMetaCache(str(self.root)) as cache:
            with patch.object(GUID.os, "stat", side_effect=accessed):
                self.assertEqual(cache.file_guid(self.asset), "1" * 32)
                with patch("builtins.open", side_effect=AssertionError("访问时间变化不应重读")):
                    self.assertEqual(cache.file_guid(self.asset), "1" * 32)

    def test_local_cache_damage_or_write_failure_does_not_change_result(self):
        self.write(self.asset, "3" * 32)
        self.git("add", self.asset)
        cache_path = self.root / self.git("rev-parse", "--git-path", "x3-guid-cache-v1.sqlite3").decode().strip()
        cache_path.write_bytes(b"damaged database")
        self.assertIn("3" * 32, self.assert_equivalent())
        with patch.object(GUID.sqlite3, "connect", side_effect=sqlite3.OperationalError("readonly")):
            self.assert_equivalent()

    def test_index_blob_cache_is_not_polluted_by_unstaged_meta(self):
        before = self.git("write-tree").decode().strip()
        self.write(self.asset, "3" * 32)
        self.git("add", self.asset)
        self.write(self.asset, "4" * 32)
        self.assertIn("4" * 32, self.assert_equivalent())
        self.write("client/Assets/test/a.mat", "3" * 32)
        self.git("add", "client/Assets/test/a.mat")
        self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)

    def test_shared_cache_is_never_changed_and_local_cache_is_not_tracked(self):
        shared_before = self.cache.read_bytes()
        self.write(self.asset, "3" * 32)
        self.git("add", self.asset)
        self.assert_equivalent()
        self.assertEqual(shared_before, self.cache.read_bytes())
        cache_path = self.git("rev-parse", "--git-path", "x3-guid-cache-v1.sqlite3").decode().strip()
        self.assertTrue((self.root / cache_path).exists())
        self.assertNotIn("x3-guid-cache", self.git("status", "--porcelain").decode())

    def test_scoped_range_and_new_meta_collision(self):
        empty_tree = subprocess.run(["git", "hash-object", "-w", "-t", "tree", "--stdin"],
                                    input=b"", cwd=self.root, check=True,
                                    stdout=subprocess.PIPE).stdout.decode().strip()
        self.write("client/Assets/new/a.meta", "1" * 32)
        self.write("client/Assets/new/a.mat", "1" * 32)
        self.write("client/Assets/new/a.prefab", "2" * 32)
        self.write("client/Assets/new/a.asset", "9" * 32)
        self.git("add", "client/Assets/new")
        changed = GUID.changed_files_in_range(str(self.root), empty_tree, scoped=True)
        self.assertNotIn(("A", "client/Assets/new/a.asset"), changed)
        self.assertIn(("A", "client/Assets/new/a.mat"), changed)
        self.assertIn(("A", "client/Assets/new/a.meta"), changed)
        idx, _ = GUID.build_meta_index(str(self.root))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertGreater(GUID.gate_a(str(self.root), changed, idx), 0)
            self.assertEqual(GUID.gate_b(str(self.root), empty_tree, changed, idx,
                                       batch_diff=True), 0)

    def test_batched_modified_reference_diff_matches_individual_check(self):
        target = "client/Assets/test/a.mat"
        self.write(target, "1" * 32)
        self.git("add", target)
        before = self.git("write-tree").decode().strip()
        self.write(target, "9" * 32)
        changed = GUID.changed_files_in_range(str(self.root), before, scoped=True)
        idx, _ = GUID.build_meta_index(str(self.root))
        with contextlib.redirect_stderr(io.StringIO()):
            GUID._GUID_CACHE.clear()
            individual = GUID.gate_b(str(self.root), before, changed, idx)
            GUID._GUID_CACHE.clear()
            batched = GUID.gate_b(str(self.root), before, changed, idx, batch_diff=True)
        self.assertEqual(individual, 1)
        self.assertEqual(individual, batched)

    def test_staged_check_ignores_unstaged_fixes_and_resources(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/a.mat"
        self.write(target, "9" * 32)
        self.git("add", target)
        # 工作区修正了引用，并补了资源，但都没有 add，不能掩盖 index 内的悬空引用。
        self.write(target, "1" * 32)
        self.write("client/Assets/test/new.meta", "9" * 32)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 1)
        self.git("add", "client/Assets/test/new.meta")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)

    def test_merge_skips_incoming_reference_but_checks_resolution(self):
        target = "client/Assets/test/a.mat"
        self.write(target, "1" * 32)
        self.git("add", target)
        before = self.git("write-tree").decode().strip()
        self.write(target, "9" * 32)
        self.git("add", target)
        incoming = self.git("write-tree").decode().strip()
        (self.root / ".git/MERGE_HEAD").write_text(incoming + "\n")
        # 仅继承上游的引用，不在当前提交重复报告。
        self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
        # 解决合并时换成双方父树都没有的新引用，必须检查。
        self.write(target, "a" * 32)
        self.git("add", target)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 1)

    def test_merge_skips_incoming_meta_but_checks_own_new_meta(self):
        before = self.git("write-tree").decode().strip()
        self.write("client/Assets/incoming/a.meta", "1" * 32)
        self.git("add", "client/Assets/incoming/a.meta")
        incoming = self.git("write-tree").decode().strip()
        (self.root / ".git/MERGE_HEAD").write_text(incoming + "\n")
        self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
        self.write("client/Assets/own/a.meta", "1" * 32)
        self.git("add", "client/Assets/own/a.meta")
        warnings = []
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before, warnings=warnings), 0)
        self.assertEqual(warnings, [1])
        self.assertIn("仅告警，不阻止提交", output.getvalue())
        self.assertIn("client/Assets/own/a", output.getvalue())

    def test_collision_warning_cli_exits_zero_and_does_not_claim_clean(self):
        before = self.git("write-tree").decode().strip()
        self.write("client/Assets/own/a.meta", "1" * 32)
        self.git("add", "client/Assets/own/a.meta")
        staged_check = GUID.gate_staged
        def check(root, warnings=None):
            return staged_check(root, base=before, warnings=warnings)
        for quiet in (False, True):
            args = ["guid", "--staged"] + (["--quiet-ok"] if quiet else [])
            output = io.StringIO()
            with patch.object(GUID, "repo_root", return_value=str(self.root)), \
                    patch.object(GUID, "gate_staged", side_effect=check), \
                    patch("sys.argv", args), contextlib.redirect_stderr(output):
                self.assertEqual(GUID.main(), 0)
            self.assertIn("GUID 撞号", output.getvalue())
            self.assertIn("client/Assets/own/a", output.getvalue())
            self.assertNotIn("完整性检查通过", output.getvalue())

    def test_missing_corrupt_or_wrong_version_falls_back(self):
        for content in ("broken", "[]", '{"version": 2}',
                        '{"version":1,"blobs":{"invalid":"guid"}}'):
            self.cache.write_text(content)
            self.assert_equivalent()
        self.cache.unlink()
        self.assert_equivalent()

    def test_git_failure_falls_back(self):
        with patch.object(GUID, "git_bytes", side_effect=OSError("git unavailable")):
            self.assert_equivalent()

    def test_large_guid_query_exceeds_windows_argument_limit(self):
        nested = "client/Assets/test/a.meta"
        self.write(nested, "1" * 32)
        self.git("add", nested)
        guids = {"1" * 32} | {"%032x" % i for i in range(1100)}
        # 旧写法的命令长度超出 Windows 上限；新写法仍须查到真实主人。
        old_args = ["git", "grep", "-n", "-F"]
        for guid in guids:
            old_args.extend(["-e", "guid: " + guid])
        self.assertGreater(len(subprocess.list2cmdline(old_args)), 32767)
        result = GUID.grep_guids(str(self.root), guids, ["client/Assets/**/*.meta"])
        self.assertEqual(result["1" * 32], [nested])

    def package_hints(self, paths):
        cache = json.loads(self.cache.read_text())
        cache["packages"] = {"5" * 32: paths}
        self.cache.write_text(json.dumps(cache))

    def test_package_hit_verifies_file_without_full_scan(self):
        path = "client/Library/PackageCache/pkg/a.meta"
        self.write(path, "5" * 32)
        self.package_hints([path])
        lookup = GUID.PackageGuidLookup(str(self.root))
        with patch.object(GUID, "build_meta_index", side_effect=AssertionError("全量扫描")):
            self.assertTrue(lookup.contains("5" * 32))
        # 同路径的 GUID 已改变，不能继续信任提示。
        self.write(path, "6" * 32)
        lookup = GUID.PackageGuidLookup(str(self.root))
        self.assertFalse(lookup.contains("5" * 32))
        self.assertTrue(lookup.contains("6" * 32))

    def test_package_missing_moved_or_invalid_hint_falls_back(self):
        self.write("client/Library/PackageCache/new-version/a.meta", "5" * 32)
        self.package_hints(["client/Library/PackageCache/old-version/a.meta",
                            "client/Library/PackageCache/../../outside.meta", None])
        lookup = GUID.PackageGuidLookup(str(self.root))
        self.assertTrue(lookup.contains("5" * 32))
        self.assertFalse(lookup.contains("7" * 32))

    def test_package_scan_does_not_reload_shared_blob_index(self):
        self.write("client/Library/PackageCache/pkg/nested/a.meta", "5" * 32)
        real_open = open
        def no_shared_read(path, *args, **kwargs):
            self.assertNotEqual(Path(path), self.cache)
            return real_open(path, *args, **kwargs)
        with patch("builtins.open", side_effect=no_shared_read):
            idx, count = GUID.build_meta_index(str(self.root), roots=GUID.INDEX_ROOTS[2:])
        self.assertEqual(count, 1)
        self.assertEqual(idx, {"5" * 32: ["[pkg] client/Library/PackageCache/pkg/nested/a"]})

    def test_package_scan_tracks_nested_add_change_move_and_delete(self):
        root = "client/Library/PackageCache/pkg/目录 with spaces"
        self.write(root + "/a.meta", "5" * 32)
        self.write(root + "/deep/b.meta", "6" * 32)
        idx, count = GUID.build_meta_index(str(self.root), roots=GUID.INDEX_ROOTS[2:])
        self.assertEqual(count, 2)
        self.assertEqual(set(idx), {"5" * 32, "6" * 32})
        self.write(root + "/a.meta", "7" * 32)
        (self.root / (root + "/deep/b.meta")).rename(self.root / (root + "/b.meta"))
        self.write(root + "/new.meta", "8" * 32)
        idx, count = GUID.build_meta_index(str(self.root), roots=GUID.INDEX_ROOTS[2:])
        self.assertEqual(count, 3)
        self.assertEqual(idx, {"7" * 32: ["[pkg] " + root + "/a"],
                               "6" * 32: ["[pkg] " + root + "/b"],
                               "8" * 32: ["[pkg] " + root + "/new"]})
        (self.root / (root + "/a.meta")).unlink()
        idx, count = GUID.build_meta_index(str(self.root), roots=GUID.INDEX_ROOTS[2:])
        self.assertEqual(count, 2)
        self.assertNotIn("7" * 32, idx)

    def test_file_replaced_while_reading_is_not_cached(self):
        before = (self.root / self.asset).stat()
        after = SimpleNamespace(st_mtime_ns=before.st_mtime_ns, st_ctime_ns=before.st_ctime_ns,
                                st_size=before.st_size, st_ino=before.st_ino + 1,
                                st_dev=before.st_dev)
        with GUID.LocalMetaCache(str(self.root)) as cache:
            with patch.object(GUID.os, "fstat", return_value=before), \
                    patch.object(GUID.os, "stat", return_value=after):
                self.assertEqual(cache.file_guid(self.asset), "1" * 32)
            self.assertIsNone(cache.query("SELECT guid FROM files WHERE path=?", (self.asset,)))

    def test_first_file_read_uses_open_handle_and_checks_path_afterwards(self):
        real_stat = GUID.os.stat
        real_fstat = GUID.os.fstat
        with GUID.LocalMetaCache(str(self.root)) as cache:
            with patch.object(GUID.os, "stat", wraps=real_stat) as path_stat, \
                    patch.object(GUID.os, "fstat", wraps=real_fstat) as handle_stat:
                self.assertEqual(cache.file_guid(self.asset), "1" * 32)
                self.assertEqual(path_stat.call_count, 1)
                self.assertEqual(handle_stat.call_count, 1)

    def test_file_cache_batches_writes_without_hiding_changes(self):
        first = "client/Library/PackageCache/pkg/a.meta"
        second = "client/Library/PackageCache/pkg/b.meta"
        self.write(first, "5" * 32)
        self.write(second, "6" * 32)
        with GUID.LocalMetaCache(str(self.root), load_shared=False) as cache:
            self.assertEqual(cache.file_guid(first), "5" * 32)
            self.assertEqual(cache.file_guid(second), "6" * 32)
            self.assertEqual(len(cache.pending_files), 2)
            self.assertIsNone(cache.query("SELECT guid FROM files WHERE path=?", (first,)))
            self.write(first, "7" * 32)
            self.assertEqual(cache.file_guid(first), "7" * 32)
        with GUID.LocalMetaCache(str(self.root), load_shared=False) as cache:
            self.assertEqual(cache.query("SELECT guid FROM files WHERE path=?", (first,)), ("7" * 32,))
            with patch("builtins.open", side_effect=AssertionError("已补齐的 meta 不应重读")):
                self.assertEqual(cache.file_guid(first), "7" * 32)
                self.assertEqual(cache.file_guid(second), "6" * 32)

    def test_staged_package_fallback_reuses_open_local_cache(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/a.mat"
        self.write(target, "5" * 32)
        self.git("add", target)
        self.write("client/Library/PackageCache/pkg/a.meta", "5" * 32)
        with patch.object(GUID, "LocalMetaCache", wraps=GUID.LocalMetaCache) as cache:
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
            self.assertEqual(cache.call_count, 1)


    def test_remote_fix_reserialization_is_not_a_new_reference(self):
        guid = "9" * 32
        diff = "diff --git a/test.mat b/test.mat\n-guid: %s\n+guid: %s\n" % (guid, guid)
        GUID._absorb_guids(str(self.root), "reserialization", diff)
        self.assertEqual(GUID._GUID_CACHE[(str(self.root), "reserialization", "test.mat")], set())

    def test_quoted_unicode_path_does_not_hide_staged_dangling_guid(self):
        self.git("config", "core.quotePath", "true")
        before = self.git("write-tree").decode().strip()
        target = 'client/Assets/test/中文 quoted.prefab'
        self.write(target, "9" * 32)
        self.git("add", target)
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 1)
        self.assertIn(target, output.getvalue())

    def test_diff_header_uses_single_paths_instead_of_ambiguous_separator(self):
        path = "client/Assets/test/a b/file.mat"
        diff = (f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n"
                + "-guid: " + "1" * 32 + "\n+guid: " + "9" * 32 + "\n")
        GUID._absorb_guids(str(self.root), "ambiguous-path", diff)
        self.assertEqual(GUID._GUID_CACHE[(str(self.root), "ambiguous-path", path)], {"9" * 32})

    def test_remote_fix_extra_duplicate_reference_is_still_new(self):
        guid = "9" * 32
        diff = "diff --git a/test.mat b/test.mat\n-guid: %s\n+guid: %s\n+guid: %s\n" % (guid, guid, guid)
        GUID._absorb_guids(str(self.root), "duplicate", diff)
        self.assertEqual(GUID._GUID_CACHE[(str(self.root), "duplicate", "test.mat")], {guid})

    def test_blob_counts_match_old_diff_for_reorder_and_duplicate(self):
        target = "client/Assets/test/中文 with spaces.prefab"
        initial = "guid: " + "9" * 32 + "\nother: 1\nguid: " + "1" * 32 + "\n"
        self.write(target, "1" * 32)
        (self.root / target).write_text(initial, encoding="utf-8")
        self.git("add", target)
        before = self.git("write-tree").decode().strip()
        for extra in (False, True):
            content = "guid: " + "1" * 32 + "\nother: 2\nguid: " + "9" * 32 + "\n"
            if extra:
                content += "again: {guid: " + "9" * 32 + "}\n"
            (self.root / target).write_text(content, encoding="utf-8")
            self.git("add", target)
            diff = self.git("diff", "--cached", "-U0", before, "--", target).decode()
            GUID._absorb_guids(str(self.root), "expected", diff)
            with GUID.LocalMetaCache(str(self.root)) as cache:
                actual = GUID.staged_reference_candidates(str(self.root),
                    [GUID.staged_blob_changes(str(self.root), before)], [target], cache)
            self.assertEqual(actual[target], GUID._GUID_CACHE[(str(self.root), "expected", target)])
            self.assertEqual(actual[target], {"9" * 32} if extra else set())

    def test_shared_reference_cache_hits_without_text_diff_or_blob_search(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/new.mat"
        self.write(target, "1" * 32)
        self.git("add", target)
        oid = self.git("ls-files", "--stage", target).split()[1].decode()
        shared = self.root / GUID.REF_CACHE
        shared.write_text(json.dumps({"version": 1, "blobs": {oid: {"1" * 32: 1}}}))
        real_run = subprocess.run
        def no_reference_scan(args, *a, **kw):
            self.assertNotIn("-U0", args)
            self.assertNotIn("mktree", args)
            self.assertNotIn("grep", args)
            return real_run(args, *a, **kw)
        with patch.object(GUID.subprocess, "run", side_effect=no_reference_scan):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
        self.assertEqual(json.loads(shared.read_text())["blobs"], {oid: {"1" * 32: 1}})

    def test_reference_counts_persist_empty_results_and_do_not_mutate_index(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/empty.prefab"
        (self.root / target).parent.mkdir(parents=True)
        (self.root / target).write_text("%YAML 1.1\nname: NoReferences\n")
        self.git("add", target)
        snapshot = self.git("write-tree")
        self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
        with patch.object(GUID, "read_reference_counts", wraps=GUID.read_reference_counts) as read:
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
            read.assert_not_called()
        self.assertEqual(snapshot, self.git("write-tree"))
        self.assertFalse((self.root / GUID.REF_CACHE).exists())

    def test_bad_reference_cache_or_sqlite_failure_still_reports_missing(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/new.mat"
        self.write(target, "9" * 32)
        self.git("add", target)
        oid = self.git("ls-files", "--stage", target).split()[1].decode()
        for value in ({"9" * 32: 0}, {"9" * 32: -1}, {"9" * 32: True}, {"bad": 1}, []):
            (self.root / GUID.REF_CACHE).write_text(json.dumps({"version": 1, "blobs": {oid: value}}))
            with patch.object(GUID.sqlite3, "connect", side_effect=sqlite3.OperationalError("readonly")), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(GUID.gate_staged(str(self.root), base=before), 1)

    def test_blob_reference_scan_handles_multiple_matches_and_line_boundaries(self):
        target = "client/Assets/test/a.mat"
        self.write(target, "1" * 32)
        content = ("same line: {guid:\t" + "1" * 32 + ", guid:\u00a0" + "1" * 32 + "}\n"
                   + "guid:\n" + "9" * 32 + "\nguid:\u2028" + "a" * 32 + "\n")
        (self.root / target).write_text(content, encoding="utf-8")
        self.git("add", target)
        oid = self.git("ls-files", "--stage", target).split()[1].decode()
        self.assertEqual(GUID.read_reference_counts(str(self.root), [oid]), {oid: {"1" * 32: 2}})

    def test_merge_reference_counts_only_check_increase_over_both_parents(self):
        target = "client/Assets/test/a.mat"
        self.write(target, "9" * 32)
        self.git("add", target)
        before = self.git("write-tree").decode().strip()
        (self.root / target).write_text(("guid: " + "9" * 32 + "\n") * 2)
        self.git("add", target)
        incoming = self.git("write-tree").decode().strip()
        (self.root / ".git/MERGE_HEAD").write_text(incoming + "\n")
        (self.root / target).write_text("name: Reserialized\n" + ("guid: " + "9" * 32 + "\n") * 2)
        self.git("add", target)
        self.assertEqual(GUID.gate_staged(str(self.root), base=before), 0)
        (self.root / target).write_text(("guid: " + "9" * 32 + "\n") * 3)
        self.git("add", target)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(GUID.gate_staged(str(self.root), base=before), 1)

    def test_batch_meta_search_preserves_exact_first_200_byte_rule(self):
        target = "client/Assets/test/header.meta"
        guid = "7" * 32
        contents = [b"", ("guid: " + guid).encode(),
                    ("fileFormatVersion: 2\r\n\r\nguid: " + guid + "\r\n").encode(),
                    ("x" * 199 + "\nguid: " + guid + "\n").encode(),
                    ("x" * 169 + "\nguid: " + guid + "\n").encode(),
                    b"\0binary\n" + ("guid: " + guid + "\n").encode(),
                    ("\n" * 170 + "guid: " + guid + "\n").encode()]
        self.write(target, guid)
        for content in contents:
            (self.root / target).write_bytes(content)
            self.git("add", target)
            rows = self.git("ls-files", "--stage", "-z")
            match = GUID.RE_META_GUID.search(content[:200].decode("utf-8", "replace"))
            with GUID.LocalMetaCache(str(self.root)) as cache:
                self.assertEqual(GUID.indexed_meta_guids(str(self.root), rows, cache)[target],
                                 match.group(1) if match else None)

    def test_shared_reference_writer_uses_head_not_worktree_or_index_changes(self):
        target = "client/Assets/test/head.mat"
        self.write(target, "1" * 32)
        self.git("add", target)
        head = self.git("write-tree").decode().strip()
        oid = self.git("ls-files", "--stage", target).split()[1].decode()
        self.write(target, "9" * 32)
        self.git("add", target)
        self.write(target, "a" * 32)
        real_git = GUID.git_bytes
        def head_tree(root, args):
            return real_git(root, [head if arg == "HEAD" else arg for arg in args])
        index_before = self.git("write-tree")
        with patch.object(GUID, "git_bytes", side_effect=head_tree), contextlib.redirect_stdout(io.StringIO()):
            GUID.write_ref_cache(str(self.root))
        self.assertEqual(json.loads((self.root / GUID.REF_CACHE).read_text())["blobs"], {oid: {"1" * 32: 1}})
        self.assertEqual(index_before, self.git("write-tree"))

    def test_reference_read_failure_propagates_instead_of_skipping(self):
        before = self.git("write-tree").decode().strip()
        target = "client/Assets/test/new.mat"
        self.write(target, "9" * 32)
        self.git("add", target)
        with patch.object(GUID, "read_reference_counts", side_effect=OSError("object unavailable")):
            with self.assertRaisesRegex(OSError, "object unavailable"):
                GUID.gate_staged(str(self.root), base=before)

    def test_batched_package_query_finds_untracked_unicode_and_multiline_guid(self):
        target = "client/Library/PackageCache/中文 new/pkg.meta"
        self.write(target, "5" * 32)
        (self.root / target).write_text("fileFormatVersion: 2\nguid:\n  " + "5" * 32 + "\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("client/Library/\n")
        lookup = GUID.PackageGuidLookup(str(self.root))
        with patch.object(GUID, "build_meta_index", side_effect=AssertionError("不应全扫")):
            lookup.resolve({"5" * 32, "7" * 32})
            self.assertTrue(lookup.contains("5" * 32))
            self.assertFalse(lookup.contains("7" * 32))
        self.write(target, "6" * 32)
        lookup = GUID.PackageGuidLookup(str(self.root))
        lookup.resolve({"5" * 32, "6" * 32})
        self.assertFalse(lookup.contains("5" * 32))
        self.assertTrue(lookup.contains("6" * 32))

    def test_package_query_does_not_accept_importer_reference_as_declaration(self):
        target = "client/Library/PackageCache/pkg/a.meta"
        self.write(target, "5" * 32)
        (self.root / target).write_text("guid: " + "5" * 32 + "\nimporter: {guid: " + "7" * 32 + "}\n")
        lookup = GUID.PackageGuidLookup(str(self.root))
        lookup.resolve({"7" * 32})
        self.assertFalse(lookup.contains("7" * 32))
        self.assertIn("7" * 32, lookup.absent)

    def test_package_query_partial_read_error_falls_back_even_when_git_exits_zero(self):
        self.write("client/Library/PackageCache/pkg/a.meta", "5" * 32)
        lookup = GUID.PackageGuidLookup(str(self.root))
        failed = SimpleNamespace(returncode=0, stdout=b"", stderr=b"error: failed to read a file")
        with patch.object(GUID.subprocess, "run", return_value=failed):
            lookup.resolve({"5" * 32})
        self.assertTrue(lookup.contains("5" * 32))
        self.assertNotIn("5" * 32, lookup.absent)

    def test_package_batch_query_handles_long_paths_and_large_pattern_set(self):
        path = "client/Library/PackageCache/" + "a" * 100 + "/" + "b" * 100 + "/deep/c.meta"
        target = Path(GUID.filesystem_path(self.root / path))
        target.parent.mkdir(parents=True)
        target.write_text("guid: " + "5" * 32 + "\n")
        self.addCleanup(shutil.rmtree, GUID.filesystem_path(self.root / "client/Library"))
        self.assertGreater(len(str(self.root / path)), 260)
        guids = {"5" * 32} | {"%032x" % i for i in range(1100)}
        lookup = GUID.PackageGuidLookup(str(self.root))
        with patch.object(GUID, "build_meta_index", side_effect=AssertionError("长路径不应触发回退")):
            lookup.resolve(guids)
            self.assertTrue(lookup.contains("5" * 32))
            self.assertFalse(lookup.contains("%032x" % 7))

    def test_package_meta_file_symlink_is_not_lost_by_native_search(self):
        self.write("outside/source.meta", "5" * 32)
        linked = self.root / "client/Library/PackageCache/pkg/linked.meta"
        linked.parent.mkdir(parents=True)
        try:
            os.symlink(self.root / "outside/source.meta", linked)
        except OSError as exc:
            self.skipTest("当前系统不允许创建文件符号链接：" + str(exc))
        lookup = GUID.PackageGuidLookup(str(self.root))
        no_native_match = SimpleNamespace(returncode=1, stdout=b"", stderr=b"")
        with patch.object(GUID.subprocess, "run", return_value=no_native_match), \
                patch.object(GUID, "build_meta_index", side_effect=AssertionError("不应漏掉文件符号链接")):
            lookup.resolve({"5" * 32})
            self.assertTrue(lookup.contains("5" * 32))


    def test_executable_meta_and_detection_do_not_mutate_submission(self):
        base = self.git("write-tree").decode().strip()
        self.git("update-index", "--chmod=+x", self.asset)
        self.write("client/Assets/new.mat", "1" * 32)
        self.git("add", "client/Assets/new.mat")
        before = self.git("write-tree")
        def files():
            return {str(p.relative_to(self.root)): p.read_bytes()
                    for p in self.root.rglob("*") if p.is_file()
                    and ".git" not in p.relative_to(self.root).parts}
        original = files()
        self.assertEqual(GUID.gate_staged(str(self.root), base=base), 0)
        self.assertEqual(before, self.git("write-tree"))
        self.assertEqual(original, files())

    def test_git_process_timeout_terminates_real_child(self):
        started = time.monotonic()
        with patch.object(GUID, "GIT_TIMEOUT_SECONDS", 0.2):
            with self.assertRaises(GUID.GitTimeoutError):
                GUID.run_git_process([sys.executable, "-c", "import time; time.sleep(60)"],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertLess(time.monotonic() - started, 5)

    def test_streaming_timeout_and_parser_exception_reap_real_children(self):
        command = [sys.executable, "-c", "import time; print('ready', flush=True); time.sleep(60)"]
        started = time.monotonic()
        with patch.object(GUID, "GIT_TIMEOUT_SECONDS", 0.3):
            with self.assertRaises(GUID.GitTimeoutError):
                with GUID.streaming_git(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
                    list(child.stdout)
        self.assertIsNotNone(child.poll())
        with self.assertRaisesRegex(ValueError, "parse failure"):
            with GUID.streaming_git(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
                self.assertEqual(child.stdout.readline().strip(), b"ready")
                raise ValueError("parse failure")
        self.assertIsNotNone(child.poll())
        self.assertLess(time.monotonic() - started, 5)

    def test_package_timeout_is_not_silently_retried_or_cached_absent(self):
        self.write("client/Library/PackageCache/pkg/a.meta", "5" * 32)
        lookup = GUID.PackageGuidLookup(str(self.root))
        with patch.object(GUID, "run_git_process", side_effect=GUID.GitTimeoutError("timeout")), \
                patch.object(lookup, "build_fallback", side_effect=AssertionError("不应回退全扫")):
            with self.assertRaises(GUID.GitTimeoutError):
                lookup.resolve({"5" * 32})
        self.assertFalse(lookup.absent)

    def test_cache_setup_and_index_timeout_do_not_fall_back_to_full_scan(self):
        with patch.object(GUID, "git_bytes", side_effect=GUID.GitTimeoutError("timeout")):
            with self.assertRaises(GUID.GitTimeoutError):
                GUID.LocalMetaCache(str(self.root))
            with self.assertRaises(GUID.GitTimeoutError):
                GUID.cached_meta_guids(str(self.root), meta_cache=object())

    def test_staged_timeout_reaches_cli_as_distinct_warning_status(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["check_guid_integrity.py", "--staged", "--quiet-ok"]), \
                patch.object(GUID, "repo_root", return_value=str(self.root)), \
                patch.object(GUID, "gate_staged", side_effect=GUID.GitTimeoutError("timeout")), \
                contextlib.redirect_stderr(output):
            self.assertEqual(GUID.cli(), 3)
        self.assertIn("检测超时未完成", output.getvalue())
        self.assertNotIn("检查通过", output.getvalue())

    def test_total_deadline_stops_python_work_and_its_child_process(self):
        marker = self.root / "orphan-must-not-write.txt"
        child_code = "import time; from pathlib import Path; time.sleep(1.5); Path(%r).write_text('orphan')" % str(marker)
        worker_code = "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',%r]); print('worker-started',flush=True); time.sleep(60)" % child_code
        output = io.StringIO()
        started = time.monotonic()
        with contextlib.redirect_stderr(output):
            result = GUID.run_with_deadline([sys.executable, "-c", worker_code], timeout=0.6)
        self.assertEqual(result, 3)
        self.assertLess(time.monotonic() - started, 5)
        self.assertIn("检测总耗时", output.getvalue())
        time.sleep(1.6)
        self.assertFalse(marker.exists(), "超时后不能遗留检测子进程")

    def test_total_deadline_preserves_completed_result(self):
        for status in (0, 1, 2, 3):
            self.assertEqual(GUID.run_with_deadline(
                [sys.executable, "-c", "import sys; sys.exit(%d)" % status], timeout=5), status)

    def test_entrypoint_supervises_checks_but_not_manual_index_generation(self):
        for arguments in (("--staged",), ("--range", "a..b"), ("--range=a..b",)):
            with patch.object(sys, "argv", ["checker.py", *arguments]), \
                    patch.object(GUID, "run_with_deadline", return_value=3) as deadline:
                self.assertEqual(GUID.entrypoint(), 3)
                self.assertEqual(deadline.call_args.args[0],
                                 [sys.executable, "checker.py", "--guid-worker", *arguments])
        for arguments in (("--write-meta-cache",), ("--guid-worker", "--staged")):
            with patch.object(sys, "argv", ["checker.py", *arguments]), \
                    patch.object(GUID, "cli", return_value=0), \
                    patch.object(GUID, "run_with_deadline", side_effect=AssertionError("不能重复启动")):
                self.assertEqual(GUID.entrypoint(), 0)

    def test_missing_sqlite_import_keeps_shared_cache_and_real_detection(self):
        base = self.git("write-tree").decode().strip()
        self.write("client/Assets/new.asset.meta", "8" * 32)
        self.write("client/Assets/new.mat", "8" * 32)
        self.git("add", "client/Assets")
        runner = """
import builtins, runpy, sys
real_import = builtins.__import__
def without_sqlite(name, *args, **kwargs):
    if name in ('sqlite3', '_sqlite3'):
        if sys.argv[4] == 'missing':
            raise ModuleNotFoundError('No module named sqlite3')
        raise OSError('SQLite dynamic library unavailable')
    return real_import(name, *args, **kwargs)
builtins.__import__ = without_sqlite
g = runpy.run_path(sys.argv[1], run_name='guid_without_sqlite')
assert g['sqlite3'] is None
with g['LocalMetaCache'](sys.argv[2]) as cache:
    assert cache.connection is None
    assert cache.blobs, 'Shared JSON must still load without SQLite'
sys.exit(g['gate_staged'](sys.argv[2], base=sys.argv[3]))
"""
        source = str(Path(__file__).with_name("check_guid_integrity.py"))
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        for missing in (False, True):
            if missing:
                self.write("client/Assets/new.mat", "9" * 32)
                self.git("add", "client/Assets/new.mat")
            before = self.git("write-tree")
            for failure in ("missing", "library"):
                with self.subTest(missing=missing, failure=failure):
                    result = subprocess.run([sys.executable, "-c", runner, source,
                                             str(self.root), base, failure],
                                            capture_output=True, env=env, timeout=15)
                    self.assertEqual(result.returncode, int(missing), result.stderr)
                    self.assertEqual(("9" * 32).encode() in result.stderr, missing)
                    self.assertNotIn(b"Traceback", result.stderr)
                    self.assertEqual(before, self.git("write-tree"))
                    self.assertFalse((self.root / ".git/x3-guid-cache-v1.sqlite3").exists())

    def test_real_hook_continues_after_timeout_but_preserves_other_failures(self):
        source = Path(__file__).with_name("pre-commit").read_text(encoding="utf-8")
        function = source[source.index("run_guid_check() {"):source.index("run_proto_gen_check() {")]
        harness = self.root / "hook-test.sh"
        harness.write_text("set -e\nresolve_python() { :; }\n" + function +
                           "\nrun_guid_check || exit 1\nprintf 'NEXT_CHECK_EXECUTED\\n'\n", encoding="utf-8")
        script = self.root / ".githooks/check_guid_integrity.py"
        env = dict(os.environ, ROOT=self.root.as_posix(), PYTHON_CMD=Path(sys.executable).as_posix(),
                   SKIP_GUID_CHECK="")
        bash = "bash"
        if os.name == "nt":
            # Windows 自带 bash.exe 可能是 WSL；hook 必须用 Git for Windows 的 Bash。
            git_path = Path(shutil.which("git")).resolve()
            candidates = [parent / "bin/bash.exe" for parent in git_path.parents]
            bash = str(next(path for path in candidates if path.is_file()))
        before = self.git("write-tree")
        for status in (0, 3, 1, 2):
            script.write_text("import sys\nsys.exit(%d)\n" % status, encoding="utf-8")
            result = subprocess.run([bash, harness.as_posix()], cwd=self.root, env=env,
                                    capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0 if status in (0, 3) else 1,
                             (status, result.stdout, result.stderr))
            self.assertEqual(b"NEXT_CHECK_EXECUTED" in result.stdout, status in (0, 3))
            self.assertEqual("不因此阻止提交" in result.stderr.decode("utf-8"), status == 3)
        self.assertEqual(before, self.git("write-tree"))

    @unittest.skipUnless(os.name == "nt", "Windows junction regression")
    def test_junction_cycle_finishes_without_revisiting_directory(self):
        self.write("client/Library/PackageCache/pkg/a.meta", "5" * 32)
        target = self.root / "client/Library/PackageCache/pkg"
        link = target / "loop"
        command = "New-Item -ItemType Junction -Path '%s' -Target '%s' | Out-Null" % (
            str(link).replace("'", "''"), str(target).replace("'", "''"))
        subprocess.run(["powershell", "-NoProfile", "-Command", command], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        try:
            iterator = GUID.iter_meta_files(str(self.root), "client/Library/PackageCache")
            try:
                rows = list(itertools.islice(iterator, 5))
            finally:
                iterator.close()
            self.assertEqual([p for p, _ in rows], ["client/Library/PackageCache/pkg/a.meta"])
        finally:
            # 仅删除本测试创建的 junction 本身，保留目标目录。
            self.assertEqual(link.parent, target)
            os.rmdir(link)


if __name__ == "__main__":
    unittest.main()
