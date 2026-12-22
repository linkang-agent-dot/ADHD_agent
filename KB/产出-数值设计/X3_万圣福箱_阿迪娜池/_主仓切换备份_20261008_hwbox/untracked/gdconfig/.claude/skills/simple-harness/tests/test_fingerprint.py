# -*- coding: utf-8 -*-
"""Tests for fingerprint.py"""

import json
import os
import time

import pytest

from fingerprint import (
    compute_fingerprint,
    diff_fingerprints,
    serialize_fingerprint,
    deserialize_fingerprint,
)


def _write(path, content, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if binary else "w"
    with open(path, mode) as f:
        f.write(content)


class TestCompute:
    def test_missing_file_marks_not_exists(self, tmp_path):
        fp = compute_fingerprint(str(tmp_path), ["missing.txt"])
        assert "missing.txt" in fp
        entry = fp["missing.txt"]
        assert entry["exists"] is False
        assert entry["sha256"] is None
        assert entry["error"] is None

    def test_file_produces_sha_and_size(self, tmp_path):
        _write(str(tmp_path / "a.txt"), "hello")
        fp = compute_fingerprint(str(tmp_path), ["a.txt"])
        entry = fp["a.txt"]
        assert entry["exists"] is True
        assert entry["size"] == 5
        assert entry["sha256"] is not None
        assert len(entry["sha256"]) == 64
        assert entry["error"] is None

    def test_directory_expands_to_files(self, tmp_path):
        _write(str(tmp_path / "outdir" / "a.txt"), "1")
        _write(str(tmp_path / "outdir" / "sub" / "b.txt"), "2")
        fp = compute_fingerprint(str(tmp_path), ["outdir"])
        keys = set(fp.keys())
        assert "outdir/a.txt" in keys
        assert "outdir/sub/b.txt" in keys
        # 目录本身不作为条目
        assert "outdir" not in keys

    def test_windows_slash_normalized(self, tmp_path):
        _write(str(tmp_path / "sub" / "a.txt"), "x")
        fp = compute_fingerprint(str(tmp_path), ["sub\\a.txt"])
        # 反斜杠被规范为正斜杠
        assert "sub/a.txt" in fp

    def test_empty_rel_path_skipped(self, tmp_path):
        fp = compute_fingerprint(str(tmp_path), ["", "/", "   "])
        # 纯空白/纯分隔符被跳过；"   " 是非空字符串但被保留
        # 具体策略：空字符串 & 仅分隔符在 strip 后为空 → 跳过
        assert "" not in fp
        assert "/" not in fp


class TestDiff:
    def test_added_detected(self, tmp_path):
        before = compute_fingerprint(str(tmp_path), ["new.txt"])
        _write(str(tmp_path / "new.txt"), "x")
        after = compute_fingerprint(str(tmp_path), ["new.txt"])
        report = diff_fingerprints(before, after)
        assert "new.txt" in report["added"]
        assert report["any_change"] is True

    def test_removed_detected(self, tmp_path):
        _write(str(tmp_path / "gone.txt"), "x")
        before = compute_fingerprint(str(tmp_path), ["gone.txt"])
        os.remove(str(tmp_path / "gone.txt"))
        after = compute_fingerprint(str(tmp_path), ["gone.txt"])
        report = diff_fingerprints(before, after)
        assert "gone.txt" in report["removed"]
        assert report["any_change"] is True

    def test_modified_detected(self, tmp_path):
        _write(str(tmp_path / "f.txt"), "before")
        before = compute_fingerprint(str(tmp_path), ["f.txt"])
        time.sleep(0.01)
        _write(str(tmp_path / "f.txt"), "after!!")
        after = compute_fingerprint(str(tmp_path), ["f.txt"])
        report = diff_fingerprints(before, after)
        assert "f.txt" in report["modified"]
        assert report["any_change"] is True

    def test_unchanged_means_no_change(self, tmp_path):
        _write(str(tmp_path / "stable.txt"), "same")
        before = compute_fingerprint(str(tmp_path), ["stable.txt"])
        after = compute_fingerprint(str(tmp_path), ["stable.txt"])
        report = diff_fingerprints(before, after)
        assert "stable.txt" in report["unchanged"]
        assert report["any_change"] is False
        assert report["change_count"] == 0

    def test_both_missing_ignored(self, tmp_path):
        before = compute_fingerprint(str(tmp_path), ["never.txt"])
        after = compute_fingerprint(str(tmp_path), ["never.txt"])
        report = diff_fingerprints(before, after)
        assert "never.txt" not in report["added"]
        assert "never.txt" not in report["removed"]
        assert "never.txt" not in report["modified"]
        assert report["any_change"] is False


class TestSerialize:
    def test_roundtrip(self, tmp_path):
        _write(str(tmp_path / "a.txt"), "x")
        fp = compute_fingerprint(str(tmp_path), ["a.txt"])
        obj = serialize_fingerprint(fp)
        assert obj["version"] == 1
        # JSON 可序列化
        restored = deserialize_fingerprint(json.loads(json.dumps(obj)))
        assert restored == fp

    def test_version_mismatch_returns_empty(self):
        restored = deserialize_fingerprint({"version": 99, "entries": {"x": {}}})
        assert restored == {}

    def test_malformed_returns_empty(self):
        assert deserialize_fingerprint(None) == {}
        assert deserialize_fingerprint({}) == {}
        assert deserialize_fingerprint({"version": 1, "entries": "not a dict"}) == {}
