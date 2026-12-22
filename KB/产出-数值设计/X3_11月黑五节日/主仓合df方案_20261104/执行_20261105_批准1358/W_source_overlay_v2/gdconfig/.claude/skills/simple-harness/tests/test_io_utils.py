"""Direct tests for shared simple-harness filesystem helpers."""

import json
import os

import pytest

import io_utils
from io_utils import (
    cleanup_tmp_files,
    write_json_atomic,
    write_json_exclusive,
    write_text_atomic,
)


def _read_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def test_write_json_exclusive_preserves_first_writer(tmp_path):
    path = str(tmp_path / "stop.json")

    assert write_json_exclusive(path, {"winner": 1}) is True
    assert write_json_exclusive(path, {"winner": 2}) is False

    assert _read_json(path) == {"winner": 1}


def test_write_json_exclusive_uses_o_excl_fallback_when_link_fails(tmp_path, monkeypatch):
    path = str(tmp_path / "fallback.json")

    def fail_link(_src, _dst):
        raise OSError("link unavailable")

    monkeypatch.setattr(io_utils.os, "link", fail_link)

    assert write_json_exclusive(path, {"winner": "fallback"}) is True
    assert write_json_exclusive(path, {"winner": "late"}) is False

    assert _read_json(path) == {"winner": "fallback"}


def test_write_json_atomic_removes_tmp_on_dump_failure(tmp_path, monkeypatch):
    path = str(tmp_path / "broken.json")

    def fail_dump(*_args, **_kwargs):
        raise TypeError("not json serializable")

    monkeypatch.setattr(io_utils.json, "dump", fail_dump)

    with pytest.raises(TypeError):
        write_json_atomic(path, {"bad": object()})

    assert not os.path.exists(path)
    assert list(tmp_path.glob("*.tmp")) == []


def test_write_text_atomic_removes_tmp_on_write_failure(tmp_path, monkeypatch):
    path = str(tmp_path / "broken.txt")

    def fail_replace(_src, _dst):
        raise OSError("disk full")

    monkeypatch.setattr(io_utils.os, "replace", fail_replace)

    with pytest.raises(OSError):
        write_text_atomic(path, "content")

    assert not os.path.exists(path)
    assert list(tmp_path.glob("*.tmp")) == []


def test_write_json_atomic_creates_parent_and_applies_mode(tmp_path, monkeypatch):
    path = str(tmp_path / "nested" / "state.json")
    chmod_calls = []

    def fake_chmod(chmod_path, mode):
        chmod_calls.append((chmod_path, mode))

    monkeypatch.setattr(io_utils.os, "chmod", fake_chmod)

    write_json_atomic(path, {"ok": True}, mode=0o644)

    assert _read_json(path) == {"ok": True}
    assert chmod_calls
    assert chmod_calls[-1][1] == 0o644
    assert chmod_calls[-1][0] != path


def test_write_functions_accept_bare_filename_paths(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    write_json_atomic("plain.json", {"ok": True})
    assert _read_json("plain.json") == {"ok": True}

    assert write_json_exclusive("exclusive.json", {"first": True}) is True
    assert write_json_exclusive("exclusive.json", {"first": False}) is False
    assert _read_json("exclusive.json") == {"first": True}

    write_text_atomic("plain.txt", "hello")
    with open("plain.txt", "r", encoding="utf-8") as f:
        assert f.read() == "hello"


def test_cleanup_tmp_files_missing_dir_returns_zero(tmp_path):
    assert cleanup_tmp_files(str(tmp_path / "missing")) == 0


def test_cleanup_tmp_files_removes_only_tmp_files(tmp_path):
    (tmp_path / "a.tmp").write_text("tmp", encoding="utf-8")
    (tmp_path / "b.txt").write_text("keep", encoding="utf-8")

    assert cleanup_tmp_files(str(tmp_path)) == 1

    assert not (tmp_path / "a.tmp").exists()
    assert (tmp_path / "b.txt").exists()


def test_cleanup_tmp_files_custom_suffix(tmp_path):
    (tmp_path / "a.partial").write_text("tmp", encoding="utf-8")
    (tmp_path / "b.tmp").write_text("keep", encoding="utf-8")

    assert cleanup_tmp_files(str(tmp_path), suffix=".partial") == 1

    assert not (tmp_path / "a.partial").exists()
    assert (tmp_path / "b.tmp").exists()


def test_cleanup_tmp_files_ignores_remove_errors(tmp_path, monkeypatch):
    doomed = tmp_path / "doomed.tmp"
    doomed.write_text("tmp", encoding="utf-8")

    def same_path(a, b):
        return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))

    def fail_remove(path):
        if same_path(path, doomed):
            raise OSError("permission denied")
        os.remove(path)

    monkeypatch.setattr(io_utils.os, "remove", fail_remove)

    assert cleanup_tmp_files(str(tmp_path)) == 0
    assert doomed.exists()
