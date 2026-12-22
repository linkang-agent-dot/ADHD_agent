"""Bounded Windows guard for three locally verified runaway signatures.

No general-purpose high-CPU killer. Default invocation is preview only.
"""
from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import psutil

ROOT = Path(r"C:\ADHD_agent\HostProcessGuard")
HOME = Path(r"C:\Users\linkang")
UVX = HOME / ".local/bin/uvx.exe"
PYTHON = r"C:\Python314\python.exe"
FIND = r"C:\Program Files\Git\usr\bin\find.exe"
CREATE_NO_WINDOW = 0x08000000


def utc():
    return datetime.now(timezone.utc).isoformat()


def native_processes():
    """Toolhelp lists names/parents in one snapshot, without 600 CIM calls."""
    class Entry(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD),
                    ("pid", wintypes.DWORD), ("heap", ctypes.c_size_t),
                    ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                    ("ppid", wintypes.DWORD), ("priority", wintypes.LONG),
                    ("flags", wintypes.DWORD), ("exe", wintypes.WCHAR * 260)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    k.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    k.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = k.CreateToolhelp32Snapshot(2, 0)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    result = {}
    try:
        e = Entry()
        e.size = ctypes.sizeof(e)
        ok = k.Process32FirstW(handle, ctypes.byref(e))
        while ok:
            result[e.pid] = {"name": e.exe.lower(), "ppid": e.ppid}
            ok = k.Process32NextW(handle, ctypes.byref(e))
    finally:
        k.CloseHandle(handle)
    return result


def system_ticks():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    values = [wintypes.FILETIME() for _ in range(3)]
    if not k.GetSystemTimes(*(ctypes.byref(v) for v in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [(v.dwHighDateTime << 32) | v.dwLowDateTime for v in values]


def system_percent(a, b):
    idle, kernel, user = [y - x for x, y in zip(a, b)]
    return round(100 * (1 - idle / (kernel + user)), 1) if kernel + user else 0


def norm(path):
    return os.path.normcase(os.path.abspath(path))


def orphan(p):
    """Access denied means unknown, not orphan; PID reuse counts as gone."""
    try:
        parent = psutil.Process(p.ppid())
        return parent.create_time() > p.create_time()
    except psutil.NoSuchProcess:
        return True
    except psutil.AccessDenied:
        return None


def inspect(p, owner):
    if p.username().casefold() != owner.casefold():
        return None
    exe, argv = p.exe(), p.cmdline()
    is_find = norm(exe) == norm(FIND) and len(argv) == 4 and argv[1] == "/" and argv[2] in ("-name", "-path") and "call_grfal.py" in argv[3]
    is_stdin = norm(exe) == norm(PYTHON) and len(argv) >= 2 and argv[-1] == "-" and "-c" not in argv and "-m" not in argv
    if not (is_find or is_stdin):
        return None
    created = p.create_time()
    return {"pid": p.pid, "created": created, "exe": exe, "argv": argv,
            "owner": owner, "kind": "find" if is_find else "stdin_python",
            "age": time.time() - created, "orphan": orphan(p)}


def counters(p):
    t = p.cpu_times()
    io = p.io_counters()._asdict()
    return {"cpu": t.user + t.system, "io": io,
            "handles": p.num_handles(), "at": time.monotonic()}


def add_rates(f, a, b):
    elapsed = b["at"] - a["at"]
    f.update(cpu=100 * (b["cpu"] - a["cpu"]) / elapsed / psutil.cpu_count(),
             handles=b["handles"], read_total=b["io"]["read_bytes"],
             write_total=b["io"]["write_bytes"],
             read_rate=(b["io"]["read_bytes"] - a["io"]["read_bytes"]) / elapsed,
             write_rate=(b["io"]["write_bytes"] - a["io"]["write_bytes"]) / elapsed,
             io_stalled=all(b["io"][key] == value for key, value in a["io"].items()))
    return f


def stack(pid):
    # Offline only: a missing dependency can only suppress cleanup, never install.
    r = subprocess.run([str(UVX), "--offline", "py-spy", "dump", "--pid", str(pid),
                        "--json", "--locals", "--nonblocking"],
                       capture_output=True, timeout=12, creationflags=CREATE_NO_WINDOW)
    if r.returncode:
        raise RuntimeError("stack unavailable (py-spy exit %d)" % r.returncode)
    return json.loads(r.stdout.decode("utf-8-sig"))


def classify_stack(traces):
    for thread in traces:
        if not thread.get("active") or not thread.get("owns_gil"):
            continue
        frames = thread.get("frames", [])
        paths = " ".join(x.get("filename", "").replace("\\", "/").lower() for x in frames)
        names = " ".join(x.get("name", "") for x in frames)
        if "/_pyrepl/" in paths and "traceback" in paths and any(n in names for n in ("showtraceback", "_excepthook")):
            return "interactive_traceback", None
        for frame in frames:
            if frame.get("name") == "raw" and frame.get("filename") == "<stdin>":
                loc = {x["name"]: x.get("repr", "").strip("\"'") for x in frame.get("locals", [])}
                if loc.get("t") == "i18n/Text__Text" and loc.get("ref"):
                    return "text_reload", loc["ref"]
    return None, None


def source_proof(created):
    """Match the actual launch record to the exact verified expensive loop."""
    day = datetime.fromtimestamp(created).strftime("%Y/%m/%d")
    root = HOME / ".codex/sessions" / day
    if not root.is_dir():
        return None
    for path in root.glob("*.jsonl"):
        stat = path.stat()
        if stat.st_mtime < created - 45:
            continue
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if "raw(" not in line or "Text__Text" not in line:
                    continue
                try:
                    d = json.loads(line)
                    timestamp = datetime.fromisoformat(d.get("timestamp", "").replace("Z", "+00:00")).timestamp()
                except (ValueError, TypeError):
                    continue
                if not 0 <= created - timestamp <= 45:
                    continue
                payload = d.get("payload", {})
                if payload.get("type") != "custom_tool_call":
                    continue
                text = payload.get("input", "")
                compact = "".join(text.split())
                if "forkinx['Key'].split('|'):" in compact and "tuple(x.get(l,'')forlinraw('i18n/Text__Text')[0][3:19])" in compact:
                    return {"session": path.name, "launch_utc": d["timestamp"],
                            "source_sha256": hashlib.sha256(text.encode()).hexdigest()}
    return None


def rule(f):
    """Pure policy: no rule based only on CPU, age, or orphan status."""
    if f["kind"] == "find":
        if f["age"] >= 900 and f["orphan"] is True and f["cpu"] >= 1 and f["handles"] >= 100_000 and f["io_stalled"]:
            return "orphan_root_find_handle_leak", 2
    if f["kind"] == "stdin_python" and f["age"] >= 900 and f["cpu"] >= 1:
        if f.get("stack_kind") == "interactive_traceback" and f["write_rate"] >= 64 * 1024:
            return "python_interactive_error_flood", 3
        if (f["age"] >= 7200 and f["orphan"] is True and f["read_total"] >= 50 * 1024**3
                and f["read_rate"] >= 1024**2 and f["write_total"] == 0
                and f.get("stack_kind") == "text_reload" and f.get("source_proof")):
            return "orphan_verified_text_reload_loop", 3
    return None, 0


def hit(previous, reason, now, ref=None):
    continuous = (previous.get("reason") == reason and previous.get("ref") == ref
                  and 240 <= now - previous.get("at", 0) <= 900)
    return {"reason": reason, "count": previous.get("count", 0) + 1 if continuous else 1,
            "at": now, "ref": ref}


def terminate_checked(f):
    p = psutil.Process(f["pid"])
    # Windows psutil kill opens a handle and checks identity; do not invoke taskkill /T.
    if abs(p.create_time() - f["created"]) > 0.01 or norm(p.exe()) != norm(f["exe"]) or p.cmdline() != f["argv"] or p.username().casefold() != f["owner"].casefold():
        raise RuntimeError("identity changed; termination refused")
    p.kill()
    try:
        p.wait(timeout=5)
        return "terminated_verified"
    except psutil.TimeoutExpired:
        return "termination_requested_pending_exit"


def atomic_json(path, data):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temp, path)


def scan(apply=False, sample_seconds=2):
    ROOT.mkdir(parents=True, exist_ok=True)
    started, wall = time.monotonic(), time.time()
    report = {"utc": utc(), "apply": apply, "items": [], "errors": []}
    previous = {}
    if (ROOT / "state.json").exists():
        previous = json.loads((ROOT / "state.json").read_text(encoding="utf-8"))
    owner = psutil.Process().username()
    candidates, state = [], {}
    a_system = system_ticks()
    for pid, row in native_processes().items():
        if row["name"] not in ("find.exe", "python.exe") or pid == os.getpid():
            continue
        try:
            p = psutil.Process(pid)
            f = inspect(p, owner)
            if f is not None and f["age"] >= 900:
                candidates.append((p, f, counters(p)))
        except (psutil.Error, OSError):
            continue
    time.sleep(sample_seconds)
    for p, f, before in candidates:
        try:
            if p.create_time() != f["created"]:
                continue
            add_rates(f, before, counters(p))
            key = "%d:%.6f" % (p.pid, f["created"])
            if f["kind"] == "stdin_python" and f["cpu"] >= 1 and (f["write_rate"] >= 64 * 1024 or (f["orphan"] is True and f["read_total"] >= 50 * 1024**3)):
                f["stack_kind"], f["ref"] = classify_stack(stack(p.pid))
                if f["stack_kind"] == "text_reload":
                    cached = previous.get(key, {}).get("proof")
                    f["source_proof"] = cached or source_proof(f["created"])
            reason, needed = rule(f)
            if not reason:
                if f["cpu"] >= 2:
                    report["items"].append({"pid": p.pid, "action": "observe_only", "cpu": round(f["cpu"], 2), "kind": f["kind"]})
                continue
            current = hit(previous.get(key, {}), reason, wall, f.get("ref"))
            if f.get("source_proof"):
                current["proof"] = f["source_proof"]
            state[key] = current
            item = {"pid": p.pid, "created": f["created"], "reason": reason,
                    "hits": current["count"], "required": needed, "cpu": round(f["cpu"], 2),
                    "handles": f["handles"], "read_rate": int(f["read_rate"]), "write_rate": int(f["write_rate"]),
                    "action": "waiting_consecutive_scans"}
            if current["count"] >= needed:
                if not apply:
                    item["action"] = "would_terminate"
                else:
                    # Re-read current identity, orphan condition and stack immediately before acting.
                    fresh = inspect(p, owner)
                    if fresh is None or (reason != "python_interactive_error_flood" and fresh["orphan"] is not True):
                        raise RuntimeError("safety condition changed")
                    if f["kind"] == "stdin_python" and classify_stack(stack(p.pid)) != (f["stack_kind"], f.get("ref")):
                        raise RuntimeError("stack changed; skipped")
                    item["action"] = terminate_checked(f)
                    state.pop(key, None)
            report["items"].append(item)
        except psutil.NoSuchProcess:
            continue
        except Exception as exc:
            report["errors"].append({"pid": p.pid, "error": str(exc)[:250]})
    report["cpu_sample_percent"] = system_percent(a_system, system_ticks())
    report["elapsed_seconds"] = round(time.monotonic() - started, 2)
    if apply:
        atomic_json(ROOT / "state.json", state)
        atomic_json(ROOT / "latest.json", report)
        with (ROOT / ("events_" + datetime.now().strftime("%Y%m") + ".jsonl")).open("a", encoding="utf-8") as log:
            log.write(json.dumps(report, ensure_ascii=False) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="enable verified narrow cleanup; otherwise preview")
    args = parser.parse_args()
    import msvcrt
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "guard.lock").open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return 0
        try:
            result = scan(args.apply)
            if sys.stdout is not None:
                print(json.dumps(result, ensure_ascii=False))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        ROOT.mkdir(parents=True, exist_ok=True)
        atomic_json(ROOT / "last_error.json", {"utc": utc(), "error": str(error)[:500]})
        raise
