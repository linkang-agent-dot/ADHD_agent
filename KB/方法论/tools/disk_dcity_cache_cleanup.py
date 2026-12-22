"""Only the two D-city-FX caches explicitly approved by the user at16:43.

No other media, native frames, project source or immutable pool is deleted.
Uses the existing junction-safe deletion engine with an invocation-local scope.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import shutil
import stat
import time
import disk_cleanup as engine
from disk_specialist_approved_cleanup import processes

ROOT = Path(r"E:\CompetitorRender\DCityFX_01a1f788_20261120")
PROJECT = ROOT / "UnityProjectR1"
TARGETS = [PROJECT / "Library", PROJECT / ".gradle"]
OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")


def free():
    return {d: round(shutil.disk_usage(d+":\\").free/2**30, 4) for d in "CDE"}


def protected_snapshot():
    result = {}
    stack = [ROOT]
    while stack:
        base = stack.pop()
        for p in base.iterdir():
            if any(p == t or p.is_relative_to(t) for t in TARGETS):
                continue
            s = p.lstat()
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise RuntimeError("Unexpected preserved reparse point: " + str(p))
            if p.is_dir():
                stack.append(p)
            else:
                result[str(p)] = [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_nlink]
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    output = OUT / ("DCityFX_两个缓存_用户已批_" + stamp + ".json")
    for p in [ROOT, PROJECT, *ROOT.parents]:
        if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise RuntimeError("Root/ancestor is a junction: " + str(p))
    before = protected_snapshot()
    saved = OUT / ("DCityFX_缓存外保留文件_" + stamp + ".json")
    saved.write_text(json.dumps(before, ensure_ascii=False, indent=1), encoding="utf-8")
    result = {"at": dt.datetime.now().astimezone().isoformat(), "execute": a.execute,
              "authorization": "User answered 批准清理两个缓存 to exact Library/.gradle question in thread01a1f7eb",
              "before_free_GiB": free(), "protected_snapshot": str(saved), "items": [], "log": []}
    # The global guard keeps all CompetitorRender protected. Only this local
    # exact-two-path operation may override that ancestor, never its siblings.
    R = engine.load_rules(str(Path(__file__).with_name("disk_cleanup_specialist_rules.py")))
    R.PROTECT = dict(R.PROTECT)
    R.PROTECT["never_touch"] = [p for p in R.PROTECT["never_touch"] if engine.norm(p) != engine.norm(r"E:\CompetitorRender")]
    R.DELETE_ALLOWED_ROOTS = [str(PROJECT) + "\\"]
    for p in TARGETS:
        assert p.absolute() in TARGETS and p.resolve() == p.absolute()
        engine.check_deletable(str(p), R)
        if not p.exists():
            result["items"].append({"path": str(p), "status": "already_absent"})
            continue
        occupied = [{"pid": pid, "name": name} for pid, name, text in processes()
                    if engine.norm(PROJECT) in text]
        if occupied:
            raise RuntimeError("Project currently occupied: " + str(occupied))
        m = engine.walk_meta(str(p))
        if m["errors"] or m["gits"] or m["reparse"] or time.time() - m["newest"] < 1800:
            raise RuntimeError("Cache changed, linked, contains Git, or has inventory errors: " + str(p))
        # Check real Path.lstat IDs, not Windows DirEntry placeholder IDs.
        ids = {}
        for base, dirs, files in __import__("os").walk(p, followlinks=False):
            for name in files:
                s = (Path(base) / name).lstat()
                assert s.st_ino and s.st_nlink == 1
                ids[(s.st_dev, s.st_ino)] = s.st_size
        item = {"path": str(p), "files": m["files"], "logical_bytes": m["bytes"],
                "reclaimable_data_bytes": sum(ids.values()), "status": "dry_run"}
        result["items"].append(item)
        if a.execute:
            engine.safe_delete(str(p), R, result["log"])
            assert not p.exists()
            item["status"] = "deleted"
        item["after_free_GiB"] = free()
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    after = protected_snapshot()
    assert after == before, "Files outside the two approved caches changed"
    result.update(protected_files_unchanged=len(before), protected_check="PASS", after_free_GiB=free(),
                  released_data_bytes=sum(r.get("reclaimable_data_bytes", 0) for r in result["items"] if r["status"] == "deleted"))
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"receipt": str(output), "released_GiB": round(result["released_data_bytes"]/2**30, 4),
                      "preserved_files_unchanged": len(before), "free_GiB": result["after_free_GiB"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
