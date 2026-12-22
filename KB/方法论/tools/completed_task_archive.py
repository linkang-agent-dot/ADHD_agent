"""Lossless cold archive of explicitly completed task folders; default preview.

Never archives a Git working tree, an active folder, or redirected content.
All file bytes are verified from the ZIP before the original folder is removed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import time
import zipfile
import disk_space_guard as g


def inventory(path):
    files, empty, latest = {}, [], 0
    def fail(exc):
        raise exc
    for root, dirs, names in os.walk(path, followlinks=False, onerror=fail):
        for name in list(dirs) + names:
            p = Path(root, name)
            s = p.lstat()
            if name == ".git" or s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("Git/reparse content: " + str(p))
        if not dirs and not names:
            empty.append(Path(root).relative_to(path).as_posix())
        for name in names:
            p = Path(root, name)
            s = p.stat()
            latest = max(latest, s.st_mtime)
            files[p.relative_to(path).as_posix()] = {"bytes": s.st_size, "mtime_ns": s.st_mtime_ns}
    return files, empty, latest


def archive_one(path, archive_root, registered, execute=False, min_age_hours=168):
    path, archive_root = Path(path), Path(archive_root)
    if not path.is_dir():
        return {"path": str(path), "status": "absent"}
    assert norm_root(path) and g.norm(path.resolve(strict=True)) == g.norm(path.absolute())
    if any(g.inside(path, w) or g.inside(w, path) for w in registered):
        return {"path": str(path), "status": "kept", "reason": "Git worktree overlap"}
    if g.inside(archive_root, path):
        raise ValueError("Archive destination inside source")
    if g.occupied(path, g.processes()):
        return {"path": str(path), "status": "kept", "reason": "Running process"}
    files, empty, latest = inventory(path)
    assert "_cleanup_recovery_manifest.json" not in files, "Reserved manifest name already exists"
    if latest > time.time() - min_age_hours * 3600:
        return {"path": str(path), "status": "kept", "reason": "Written within retention period"}
    total = sum(x["bytes"] for x in files.values())
    result = {"path": str(path), "status": "preview", "bytes": total, "files": len(files)}
    if not execute:
        return result
    if shutil.disk_usage(path.anchor).free < total + 256 * 2**20:
        return {**result, "status": "kept", "reason": "Archive headroom insufficient"}
    archive_root.mkdir(parents=True, exist_ok=True)
    archive = archive_root / (path.name + ".zip")
    assert not archive.exists(), "Do not overwrite a prior recovery archive"
    partial = archive.with_suffix(".zip.inprogress")
    assert not partial.exists(), "Leave incomplete archives for review"
    with zipfile.ZipFile(partial, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as z:
        for rel, entry in files.items():
            h = hashlib.sha256()
            with (path / rel).open("rb") as src, z.open(rel, "w", force_zip64=True) as dest:
                while block := src.read(1024 * 1024):
                    h.update(block)
                    dest.write(block)
            entry["sha256"] = h.hexdigest()
        for rel in empty:
            if rel != ".":
                z.writestr(rel.rstrip("/") + "/", b"")
        z.writestr("_cleanup_recovery_manifest.json", json.dumps({"source": str(path), "files": files, "empty": empty}, ensure_ascii=False))
    with zipfile.ZipFile(partial) as z:
        for rel, entry in files.items():
            h = hashlib.sha256()
            with z.open(rel) as stream:
                while block := stream.read(1024 * 1024):
                    h.update(block)
            assert h.hexdigest() == entry["sha256"], "Archive verification failed"
    now_files, now_empty, _ = inventory(path)
    assert set(now_files) == set(files) and set(now_empty) == set(empty), "Source entries changed"
    for rel, entry in now_files.items():
        assert entry["bytes"] == files[rel]["bytes"] and entry["mtime_ns"] == files[rel]["mtime_ns"], "Source changed"
    assert not g.occupied(path, g.processes()), "Folder became active"
    assert g.norm(path.resolve(strict=True)) == g.norm(path.absolute()) and norm_root(path)
    partial.rename(archive)
    receipt = {**result, "status": "archive_verified", "archive": str(archive), "archive_bytes": archive.stat().st_size,
               "verified_files": len(files), "source_files": files}
    receipt_path = archive.with_suffix(".receipt.json")
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        shutil.rmtree(path)
        receipt["status"] = "archived_removed" if not path.exists() else "partial"
    except OSError as exc:
        receipt.update(status="partial", error=str(exc))
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    return {k: v for k, v in receipt.items() if k != "source_files"}


def norm_root(path):
    return path.parent == Path(path.anchor) and path.name.lower().startswith(("x3", "blackgold", "fishing"))


def cleanup(policy, registered, execute=False):
    paths = set(policy.get("completed_task_roots", []))
    # Future folders require an explicit task-completion marker, not an age guess.
    for drive in policy["drives"]:
        for p in Path(drive + "/").iterdir():
            if p.is_dir() and norm_root(p) and (p / ".cleanup-complete.json").is_file():
                try:
                    marker = json.loads((p / ".cleanup-complete.json").read_text(encoding="utf-8"))
                    if marker.get("status") == "complete":
                        paths.add(str(p))
                except (OSError, ValueError):
                    pass
    results = []
    for value in sorted(paths):
        p = Path(value)
        if not p.exists():
            continue
        destination = Path(policy["recovery_roots"][p.drive.upper()]).parent / "CompletedTaskArchive"
        try:
            result = archive_one(p, destination, registered, execute, policy.get("completed_task_age_hours", 168))
        except Exception as exc:
            result = {"path": str(p), "status": "kept", "reason": str(exc)}
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--policy", default=str(Path(__file__).with_name("disk_space_guard_policy.json")))
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args()
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8"))
    registered = [x["worktree"] for x in g.registrations(policy["repo"])]
    results = cleanup(policy, registered, args.execute)
    output = Path(policy["report_root"]) / ("completed-tasks-run.json" if args.execute else "completed-tasks-preview.json")
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
