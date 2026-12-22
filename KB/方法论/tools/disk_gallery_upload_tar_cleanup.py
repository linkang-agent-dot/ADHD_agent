"""Delete only the exact62 uploaded tar archives approved by leader16:45.

Each archive must still match its recorded SHA and a current PASS online
delivery receipt. Other8 archives and all metadata/evidence stay untouched.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import disk_cleanup as engine
from disk_ffmpeg_hardlink_dedupe import locked, digest
from disk_specialist_approved_cleanup import processes

SOURCE = Path(r"D:\gamelab_cache\skin_gallery_storage_20261120\E停写_本窗目录与待批清理_20261120.json")
ARCHIVES = Path(r"E:\KB_归档\竞品图库_已上传tar_20261120")
METADATA = Path(r"E:\KB_归档\竞品图库_元数据分片_20261120")
OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def file_sha(p):
    with p.open("rb") as f:
        return digest(f)


def free():
    return {d: round(shutil.disk_usage(d+":\\").free/2**30, 4) for d in "CDE"}


def preserve_snapshot(selected):
    result = {}
    stack = [METADATA, ARCHIVES]
    while stack:
        base = stack.pop()
        for e in os.scandir(base):
            p = Path(e.path)
            if p in selected:
                continue
            s = e.stat(follow_symlinks=False)
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                s = p.lstat()
                result[str(p)] = ["reparse", s.st_ino, os.readlink(p)]
            elif e.is_dir(follow_symlinks=False):
                stack.append(p)
            else:
                s = p.lstat()  # real NTFS ID; DirEntry cache reports zero IDs
                result[str(p)] = [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_nlink]
    return result


def matching_fields(obj, path, sha, trail="$"):
    found = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(value, str) and len(value) > 3 and value[1:3] in (":\\", ":/"):
                if engine.norm(value) == engine.norm(path) and any(isinstance(v, str) and v.lower() == sha for v in obj.values()):
                    found.append(trail + "." + key)
            found += matching_fields(value, path, sha, trail + "." + key)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            found += matching_fields(value, path, sha, trail + "[" + str(i) + "]")
    return found


def receipt_proofs(row, actual_sha):
    found = []
    seen = set()
    for proof in row["accepted_receipts"]:
        p = Path(proof["accepted_receipt"])
        if str(p) in seen:
            continue
        seen.add(str(p))
        if engine.norm(proof["recorded_archive_path"]) != engine.norm(row["path"]):
            raise ValueError("source recorded path mismatch")
        if proof["recorded_sha256"].lower() != actual_sha:
            raise ValueError("current archive SHA differs from approved source list")
        raw = p.read_bytes()
        data = json.loads(raw.decode("utf-8-sig"))
        fields = matching_fields(data, row["path"], actual_sha)
        if data.get("result") != "PASS" or not fields:
            raise ValueError("online PASS receipt no longer binds this archive SHA: " + str(p))
        found.append({"path": str(p), "sha256": hashlib.sha256(raw).hexdigest(),
                      "result": "PASS", "binding_fields": fields, "url": data.get("url")})
    if not found:
        raise ValueError("no current PASS archive binding")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    data = read(SOURCE)
    chosen = [r for r in data["archives"] if r["accepted_receipts"]]
    other = [r for r in data["archives"] if not r["accepted_receipts"]]
    assert len(chosen) == data["approved_archive_candidate_count"] == 62
    assert len(other) == 8 and len({r["path"] for r in chosen}) == 62
    selected = {Path(r["path"]) for r in chosen}
    for root in [ARCHIVES, METADATA, *ARCHIVES.parents, *METADATA.parents]:
        assert not root.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT, str(root)
    for p in selected:
        assert p.parent == ARCHIVES and (p.name.endswith(".tar.gz") or p.suffix == ".tar")
        assert p.resolve() == p.absolute()
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    output = OUT / ("已批上传TAR62_" + stamp + ".json")
    snapshot_file = OUT / ("上传TAR62_保留文件快照_" + stamp + ".json")
    before = preserve_snapshot(selected)
    snapshot_file.write_text(json.dumps(before, ensure_ascii=False, indent=1), encoding="utf-8")
    kept_sha = {r["path"]: file_sha(Path(r["path"])) for r in other}
    result = {"at": dt.datetime.now().astimezone().isoformat(), "execute": a.execute,
              "authority": "LEADER_DISPATCH2026-11-20 16:45 explicitly approves exact62 completed upload tars",
              "source": str(SOURCE), "source_sha256": file_sha(SOURCE), "before_free_GiB": free(),
              "preserved_snapshot": str(snapshot_file), "other8_sha256": kept_sha,
              "items": [], "released_data_bytes": 0}
    procs = processes()
    for n, row in enumerate(chosen):
        item = {"path": row["path"], "status": "checking"}
        result["items"].append(item)
        try:
            p = Path(row["path"])
            if n and n % 15 == 0:
                procs = processes()
            occupied = [{"pid": pid, "name": name} for pid, name, cmd in procs if engine.norm(p) in cmd]
            if occupied:
                raise ValueError("archive referenced by process: " + str(occupied))
            assert p.parent == ARCHIVES and p.resolve() == p.absolute()
            with locked(p, True) as f:
                s = p.lstat()
                assert not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                assert s.st_size == row["bytes"]
                actual_sha = digest(f)
                proofs = receipt_proofs(row, actual_sha)
            # Close our read probe before Windows deletion, then verify no race.
            current = p.lstat()
            assert (current.st_ino, current.st_size, current.st_mtime_ns) == (s.st_ino, s.st_size, s.st_mtime_ns)
            item.update(sha256=actual_sha, bytes=s.st_size, inode=s.st_ino, nlink=s.st_nlink, receipts=proofs)
            item["status"] = "verified_dry_run"
            if a.execute:
                # One exact approved file; never recurse into archive contents.
                p.unlink()
                assert not p.exists()
                item["status"] = "deleted"
                item["released_data_bytes"] = s.st_size if current.st_nlink == 1 else 0
                result["released_data_bytes"] += item["released_data_bytes"]
        except Exception as e:
            item.update(status="preserved_failed_check", reason=str(e))
        result["after_free_GiB"] = free()
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(str(n+1) + "/62 " + Path(row["path"]).name + " " + item["status"], flush=True)
    after = preserve_snapshot(selected)
    assert after == before, "metadata/evidence or retained archives changed"
    assert kept_sha == {r["path"]: file_sha(Path(r["path"])) for r in other}, "retained8 archive SHA changed"
    result.update(protected_check="PASS", preserved_files_or_links=len(before), kept_archives=8,
                  deleted_count=sum(r["status"] == "deleted" for r in result["items"]), after_free_GiB=free())
    result["released_GiB"] = round(result["released_data_bytes"]/2**30, 4)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"receipt": str(output), "deleted": result["deleted_count"], "released_GiB": result["released_GiB"],
                      "preserved_files_or_links": len(before), "kept_archives": 8, "free_GiB": result["after_free_GiB"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
