"""30-minute guard: preapproved auto-tier and20:08 finished Unity build caches.

No messages/network calls, no raw-frame deletion, no worktree operations.
The existing cleanup engine rechecks every candidate before executing.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import psutil

HERE = Path(__file__).parent
OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
SESSION = "01a1f7eb-1d55-7731-937f-cadfe60351f4"
REPORT = Path(r"C:\ADHD_agent\CodexDispatch\reports") / (SESSION + ".md")
LIMITS = {"C": 5, "D": 10, "E": 15}


def free():
    return {d: round(shutil.disk_usage(d + ":\\").free / 2**30, 4) for d in "CDE"}


def write_report(msg):
    with REPORT.open("a", encoding="utf-8") as f:
        f.write("- " + dt.datetime.now().astimezone().isoformat(timespec="seconds") +
                " [30分钟巡检] " + msg + "\n")


def blockers():
    found = []
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if p.pid == os.getpid() or "python" not in (p.info["name"] or "").lower():
                continue
            cmd = " ".join(p.info["cmdline"] or [])
            if any(n in cmd for n in ("disk_cleanup.py", "disk_space_guard.py", "disk_auto_purge.py",
                                      "disk_specialist_approved_cleanup.py", "disk_gallery_raw_cleanup.py",
                                      "disk_gallery_native_frames_cleanup.py", "disk_ffmpeg_hardlink_dedupe.py",
                                      "disk_dcity_cache_cleanup.py", "disk_gallery_upload_tar_cleanup.py",
                                      "disk_render_emergency_cleanup.py", "disk_lwnova_ffmpeg_dedupe.py",
                                      "disk_ss_collab_ffmpeg_dedupe.py", "disk_approved_archives_cleanup.py",
                                      "disk_render_build_cache_cleanup.py", "disk_idle_render_migrate.py",
                                      "disk_render_live_bound_cleanup.py", "disk_lw_shared_tools_cleanup.py",
                                      "disk_render_closed_d_cleanup.py", "disk_closed_render_ffmpeg_dedupe.py",
                                      "disk_online_frame_link_copies_cleanup.py", "disk_space_repair_20261123.py")):
                found.append({"pid": p.pid, "name": p.info["name"]})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--observe-only", action="store_true")
    args = ap.parse_args()
    start = dt.datetime.now().astimezone()
    state = {"at": start.isoformat(), "session": SESSION, "before": free(),
             "limits_GiB": LIMITS, "observe_only": args.observe_only}
    state["low_before"] = [d for d, n in LIMITS.items() if state["before"][d] < n]
    state["critical_before_below_5GiB"] = [d for d, n in state["before"].items() if n < 5]
    if state["critical_before_below_5GiB"]:
        write_report("【紧急<5GiB】" + "/".join(state["critical_before_below_5GiB"]) +
                     "；清理前立即报告 C/D/E=" + str(state["before"]))
    state["cleanup"] = "not_needed"
    if state["low_before"] and not args.observe_only:
        state["other_cleanup_processes"] = blockers()
        if state["other_cleanup_processes"]:
            state["cleanup"] = "skipped_other_cleanup_running"
        else:
            log = OUT / ("specialist_auto_" + start.strftime("%Y%m%d_%H%M%S") + ".log")
            cmd = [sys.executable, "-X", "utf8", str(HERE / "disk_cleanup.py"),
                   "--rules", str(HERE / "disk_cleanup_specialist_rules.py"), "auto", "--execute"]
            try:
                with log.open("w", encoding="utf-8") as f:
                    result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT,
                                            timeout=900, creationflags=subprocess.CREATE_NO_WINDOW)
                state.update(cleanup="executed", cleanup_exit=result.returncode, cleanup_log=str(log))
                latest = OUT / "auto_run_latest.json"
                if latest.is_file() and latest.stat().st_mtime >= start.timestamp():
                    copy = OUT / ("specialist_auto_" + start.strftime("%Y%m%d_%H%M%S") + ".json")
                    shutil.copy2(latest, copy)
                    state["cleanup_receipt"] = str(copy)
            except Exception as e:
                state.update(cleanup="failed", error=str(e), cleanup_log=str(log))
    #20:08 user approval: only closed, >=30min-idle render Unity caches.
    # Keep the broad root protections; the helper makes an exact cache-only
    # invocation-local exception, validates project processes and source files.
    state["render_build_cache_runs"] = []
    if not args.observe_only and state["cleanup"] != "skipped_other_cleanup_running":
        for drive in ("D", "E"):
            if free()[drive] >= LIMITS[drive]:
                continue
            busy = blockers()
            if busy:
                state["render_build_cache_runs"].append({"drive": drive, "status": "skipped_other_cleanup_running", "processes": busy})
                break
            cache_out = Path(r"D:\CodexEvidence\DiskCleanup_01a1f7eb")
            cache_out.mkdir(parents=True, exist_ok=True)
            cache_log = cache_out / ("guard_build_cache_" + drive + "_" + start.strftime("%Y%m%d_%H%M%S") + ".log")
            cache_cmd = [sys.executable, "-X", "utf8", str(HERE / "disk_render_build_cache_cleanup.py"), "--drive", drive, "--execute"]
            try:
                with cache_log.open("w", encoding="utf-8") as f:
                    cache_run = subprocess.run(cache_cmd, stdout=f, stderr=subprocess.STDOUT, timeout=900, creationflags=subprocess.CREATE_NO_WINDOW)
                state["render_build_cache_runs"].append({"drive": drive, "exit": cache_run.returncode, "log": str(cache_log)})
            except Exception as e:
                state["render_build_cache_runs"].append({"drive": drive, "error": str(e), "log": str(cache_log)})
    state["after"] = free()
    state["low_after"] = [d for d, n in LIMITS.items() if state["after"][d] < n]
    state["critical_after_below_5GiB"] = [d for d, n in state["after"].items() if n < 5]
    state["status"] = "need_more_authorized_space" if state["low_after"] else "within_targets"
    state["net_change_GiB"] = {d: round(state["after"][d] - state["before"][d], 4) for d in "CDE"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "specialist_guard_latest.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT / "specialist_guard_history.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(state, ensure_ascii=False) + "\n")
    write_report("C/D/E=" + "/".join(str(state["after"][d]) for d in "CDE") +
                 " GiB；动作=" + state["cleanup"] + "；状态=" + state["status"] +
                 "；净变化(含并发写入)=" + str(state["net_change_GiB"]) +
                 "；证据=KB/_自动流水/磁盘清理/统一入口/specialist_guard_latest.json")
    print(json.dumps(state, ensure_ascii=False))
    cache_failed = any(r.get("exit", 0) != 0 or "error" in r for r in state["render_build_cache_runs"])
    return 0 if state.get("cleanup_exit", 0) == 0 and state["cleanup"] != "failed" and not cache_failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
