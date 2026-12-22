#!/usr/bin/env python3
"""Small filesystem write helpers shared by simple-harness modules."""

import json
import os
import tempfile
from typing import Optional


def _parent_dir(path: str) -> str:
    """Return a usable parent directory for absolute, relative, or bare paths."""
    return os.path.dirname(path) or "."


def write_json_atomic(path: str, payload: dict, mode: Optional[int] = None) -> None:
    """Write JSON via tmp+fsync+replace and remove tmp files on failure."""
    directory = _parent_dir(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.flush()
            try:
                os.fsync(f.fileno())
            except (OSError, AttributeError):
                pass
        if mode is not None:
            try:
                os.chmod(tmp, mode)
            except OSError:
                pass
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def write_json_exclusive(path: str, payload: dict) -> bool:
    """Create a JSON file only if absent, preserving the first writer."""
    directory = _parent_dir(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.flush()
            try:
                os.fsync(f.fileno())
            except (OSError, AttributeError):
                pass
        try:
            os.link(tmp, path)
            return True
        except FileExistsError:
            return False
        except (OSError, AttributeError):
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            try:
                final_fd = os.open(path, flags, 0o644)
            except FileExistsError:
                return False
            try:
                with os.fdopen(final_fd, "w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
                    f.flush()
                    try:
                        os.fsync(f.fileno())
                    except (OSError, AttributeError):
                        pass
            except Exception:
                try:
                    os.remove(path)
                except OSError:
                    pass
                raise
            return True
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def write_text_atomic(path: str, text: str, encoding: str = "utf-8") -> None:
    """Write text via tmp+fsync+replace and remove tmp files on failure."""
    directory = _parent_dir(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding=encoding) as f:
            f.write(text)
            f.flush()
            try:
                os.fsync(f.fileno())
            except (OSError, AttributeError):
                pass
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def cleanup_tmp_files(directory: str, suffix: str = ".tmp") -> int:
    """Remove orphaned temp files from one directory and return the count."""
    if not os.path.isdir(directory):
        return 0
    removed = 0
    for name in os.listdir(directory):
        if not name.endswith(suffix):
            continue
        path = os.path.join(directory, name)
        try:
            os.remove(path)
            removed += 1
        except OSError:
            continue
    return removed
