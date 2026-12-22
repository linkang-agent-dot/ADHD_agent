import concurrent.futures
import importlib.util
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

os.environ.pop("GRFAL_COOKIE", None)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
POLL_MOD_PATH = Path(r"C:\Users\linkang\.agents\skills\x3-media\scripts\poll_grfal.py")
spec = importlib.util.spec_from_file_location("pg", POLL_MOD_PATH)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)
pg.GRFAL = CALL_GRFAL

WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
MATTE_DIR = WORK / "matte"
SBS_DIR = WORK / "native_sbs"
MATTE_DIR.mkdir(exist_ok=True)
SBS_DIR.mkdir(exist_ok=True)


def call_tool(tool, params):
    cmd = [sys.executable, CALL_GRFAL, "--tool", tool, "--params", json.dumps(params, ensure_ascii=False)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(p.stdout)
    except Exception:
        return {"success": False, "raw": p.stdout[:300], "stderr": p.stderr[:300]}


def download(url, dst: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        dst.write_bytes(r.read())


def run_stage(stage_name, tool_name, items, make_params_fn, out_dir: Path, suffix: str):
    """items: dict[key -> input_url]"""
    tasks_file = WORK / f"{stage_name}_tasks.json"
    res_file = WORK / f"{stage_name}_results.json"
    tasks = json.loads(tasks_file.read_text(encoding="utf-8")) if tasks_file.exists() else {}
    results = json.loads(res_file.read_text(encoding="utf-8")) if res_file.exists() else {}

    todo = [(k, url) for k, url in items.items() if not (tasks.get(k, {}).get("success") and tasks.get(k, {}).get("task_id"))]
    print(f"[{stage_name}] submit {len(todo)}/{len(items)} tasks via {tool_name}", flush=True)

    def submit_one(pair):
        k, url = pair
        return k, call_tool(tool_name, make_params_fn(url))

    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for fut in concurrent.futures.as_completed([ex.submit(submit_one, p) for p in todo]):
                k, d = fut.result()
                tasks[k] = d
                print(f"  [{stage_name}] SUBMIT {k}: ok={d.get('success')} tid={d.get('task_id')} err={d.get('error')}", flush=True)
                tasks_file.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")

    # Poll until all done
    for rnd in range(1, 121):
        pending = []
        for k in items:
            if results.get(k, {}).get("status") == "success" and Path(results[k]["local_path"]).exists():
                continue
            tid = tasks.get(k, {}).get("task_id")
            if not tid:
                results[k] = {"status": "no_tid"}
                continue
            try:
                d = pg.check(tid)
            except Exception as e:
                pending.append((k, str(e)))
                continue
            st = str(d.get("status", "")).lower()
            if pg.is_done(d):
                us = pg.urls_of(d)
                if us:
                    url = us[0]
                    dst = out_dir / f"{k}{suffix}"
                    download(url, dst)
                    results[k] = {"status": "success", "task_id": tid, "url": url, "local_path": dst.as_posix()}
                    print(f"  [{stage_name} R{rnd}] DONE {k} -> {dst.name} ({dst.stat().st_size // 1024} KB)", flush=True)
                else:
                    results[k] = {"status": "no_url", "task_id": tid, "detail": d}
                    print(f"  [{stage_name} R{rnd}] NO_URL {k}: {str(d)[:200]}", flush=True)
            elif st in ("failed", "error", "cancelled"):
                results[k] = {"status": "failed", "task_id": tid, "detail": d}
                print(f"  [{stage_name} R{rnd}] FAIL {k}: {str(d)[:200]}", flush=True)
            else:
                pending.append((k, st or "running"))
        res_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        ok = sum(1 for k in items if results.get(k, {}).get("status") == "success")
        print(f"[{stage_name} R{rnd} {time.strftime('%H:%M:%S')}] ok={ok}/{len(items)} pending={len(pending)}", flush=True)
        if not pending:
            break
        time.sleep(20)
    return results


def main():
    # Pass approved keys via command line or default to all successful raw keys in raw_results_r1.json
    raw_res = json.loads((WORK / "raw_results_r1.json").read_text(encoding="utf-8"))
    if len(sys.argv) > 1:
        keys = sys.argv[1:]
    else:
        keys = sorted(k for k, v in raw_res.items() if v.get("status") == "success" and v.get("url"))

    raw_urls = {k: raw_res[k]["url"] for k in keys}
    matte_res = run_stage("matte", "video_remove_background", raw_urls, lambda u: {"video_path": u}, MATTE_DIR, "_alpha.webm")
    matte_urls = {k: matte_res[k]["url"] for k in keys if matte_res.get(k, {}).get("status") == "success"}
    sbs_res = run_stage("sbs", "export_sbs_video", matte_urls, lambda u: {"input_videos": [u], "quality": 18}, SBS_DIR, "_native_sbs.mp4")
    ok = sum(1 for k in keys if sbs_res.get(k, {}).get("status") == "success")
    print(f"ALL MATTE+SBS DONE: {ok}/{len(keys)} success", flush=True)


if __name__ == "__main__":
    main()
