from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageStat


sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
PROJECT = Path(r"C:\x3-project\client")
CLIENT_PATH = PROJECT / "Library" / "PackageCache" / "com.tfw.unity-editor-debug-mcp@139fa9cd2e" / "Skill" / "client.py"
MANIFEST_PATH = ROOT / "data" / "chain_recapture_manifest.json"
PROGRESS_PATH = ROOT / "data" / "chain_recapture_progress.json"
HISTORY_PATH = ROOT / "data" / "chain_recapture_history.jsonl"
SCREENSHOT_DIR = ROOT / "screenshots_chain_real"
TEMP_RELATIVE_DIR = Path("PackCaptureTemp") / "chain_real"
BASE_URL = "http://127.0.0.1:21891"


def load_client() -> Any:
    if not CLIENT_PATH.exists():
        raise FileNotFoundError(CLIENT_PATH)
    spec = importlib.util.spec_from_file_location("editor_debug_mcp_client", CLIENT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import MCP client: {CLIENT_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CLIENT = load_client()


def post(route: str, payload: dict[str, Any], timeout: float = 30.0) -> Any:
    response = CLIENT.http_post(f"{BASE_URL}/{route}", payload, timeout=timeout)
    if not response.get("ok"):
        raise RuntimeError(json.dumps(response.get("error"), ensure_ascii=False))
    return response.get("result")


def invoke(
    type_name: str,
    member: str,
    args: list[Any] | None = None,
    arg_types: list[str] | None = None,
    timeout: float = 30.0,
) -> Any:
    payload: dict[str, Any] = {"type": type_name, "member": member, "kind": "call"}
    if args is not None:
        payload["args"] = args
    if arg_types is not None:
        payload["argTypes"] = arg_types
    return post("invoke", payload, timeout=timeout)


def evaluate(code: str, timeout: float = 30.0) -> Any:
    return post("eval", {"code": code}, timeout=timeout)


def runtime_chain_mode(chain_id: int) -> int:
    value = post(
        "invoke",
        {
            "type": "GameCommon.Cfg.CChainPack",
            "steps": [
                {"member": "I", "kind": "call", "args": [chain_id], "argTypes": ["System.Int32"]},
                {"member": "CustomParameters", "kind": "get"},
                {"member": "GetValue", "kind": "call", "args": [0], "argTypes": ["System.Int32"]},
            ],
        },
    )
    return int(value)


def load_progress() -> dict[str, Any]:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return {"status": "new", "player_id": 0, "captures": {}}


def save_progress(progress: dict[str, Any]) -> None:
    current = load_progress()
    current.update({key: value for key, value in progress.items() if key != "captures"})
    current.setdefault("captures", {}).update(progress.get("captures", {}))
    temp = PROGRESS_PATH.with_suffix(".json.tmp")
    temp.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(PROGRESS_PATH)


def append_history(record: dict[str, Any]) -> None:
    with HISTORY_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def wait_for_chain(chain_id: int, timeout: float = 12.0) -> None:
    deadline = time.time() + timeout
    expression = f'Logic.G.Player.GetMeta("gift").GetGiftInfoByID({chain_id}).ChainCfgID'
    last_error = ""
    while time.time() < deadline:
        try:
            if int(evaluate(expression, timeout=5.0)) == chain_id:
                return
        except Exception as exc:
            last_error = str(exc)
        time.sleep(0.25)
    raise TimeoutError(f"real GiftInfo missing for chain {chain_id}: {last_error}")


def hide_chain_windows(settle_seconds: float = 0.35) -> None:
    invoke("UI.WndMgr", "ClearPushes")
    invoke("UI.MealOrderFixProbe", "HideChainWindows")
    time.sleep(settle_seconds)


def wait_for_png(path: Path, previous_mtime_ns: int = -1, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    previous_size = -1
    stable_count = 0
    while time.time() < deadline:
        if path.exists():
            size = path.stat().st_size
            mtime_ns = path.stat().st_mtime_ns
            if mtime_ns != previous_mtime_ns and size > 0 and size == previous_size:
                stable_count += 1
                if stable_count >= 2:
                    return
            else:
                stable_count = 0
            previous_size = size
        time.sleep(0.12)
    raise TimeoutError(f"screenshot did not stabilize: {path}")


def capture_png(relative_path: Path) -> Path:
    absolute_path = PROJECT / relative_path
    absolute_path.parent.mkdir(parents=True, exist_ok=True)
    previous_mtime_ns = absolute_path.stat().st_mtime_ns if absolute_path.exists() else -1
    invoke(
        "UI.MealOrderFixProbe",
        "Screenshot",
        args=[str(relative_path).replace("\\", "/")],
        arg_types=["System.String"],
    )
    wait_for_png(absolute_path, previous_mtime_ns=previous_mtime_ns)
    return absolute_path


def visual_difference_score(baseline: Path, popup: Path) -> float:
    with Image.open(baseline) as baseline_image, Image.open(popup) as popup_image:
        baseline_small = baseline_image.convert("RGB").resize((270, 480), Image.Resampling.BILINEAR)
        popup_small = popup_image.convert("RGB").resize((270, 480), Image.Resampling.BILINEAR)
        difference = ImageChops.difference(baseline_small, popup_small)
        return round(sum(ImageStat.Stat(difference).mean) / 3, 3)


def compress_png(source: Path, target: Path) -> dict[str, Any]:
    with Image.open(source) as image:
        source_size = image.size
        image = image.convert("RGB")
        if image.width > 720:
            height = round(image.height * 720 / image.width)
            image = image.resize((720, height), Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, format="WEBP", quality=78, method=6)
        output_size = image.size
    return {
        "source_width": source_size[0],
        "source_height": source_size[1],
        "width": output_size[0],
        "height": output_size[1],
        "bytes": target.stat().st_size,
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    }


def capture_one(entry: dict[str, Any], settle_seconds: float) -> dict[str, Any]:
    chain_id = int(entry["chain_id"])
    first_pack_id = int(entry["first_pack_id"])
    relative_png = TEMP_RELATIVE_DIR / f"chain_{chain_id}.png"
    absolute_png = PROJECT / relative_png
    output_webp = SCREENSHOT_DIR / f"chain_{chain_id}.webp"
    started = time.time()
    baseline_relative_png = TEMP_RELATIVE_DIR / "_baseline" / f"chain_{chain_id}_{int(started * 1000)}.png"
    try:
        hide_chain_windows()
        baseline_png = capture_png(baseline_relative_png)
        invoke(
            "UI.MealOrderFixProbe",
            "Gm",
            args=[f"gmopengiftntf {first_pack_id}"],
            arg_types=["System.String"],
        )
        wait_for_chain(chain_id)
        route_result = invoke(
            "UI.MealOrderFixProbe",
            "OpenRealChain",
            args=[chain_id],
            arg_types=["System.Int64"],
        )
        time.sleep(settle_seconds)
        capture_png(relative_png)
        difference_score = visual_difference_score(baseline_png, absolute_png)
        if difference_score < 12.0 and int(entry["mode"]) == 0:
            invoke(
                "UI.UIHelper",
                "OpenChainPackByGiftID",
                args=[chain_id],
                arg_types=["System.Int64"],
            )
            route_result = f"{route_result};fallback=UIHelper.OpenChainPackByGiftID"
            time.sleep(settle_seconds)
            capture_png(relative_png)
            difference_score = visual_difference_score(baseline_png, absolute_png)
        if difference_score < 12.0:
            raise RuntimeError(f"popup visual difference too small: {difference_score}")
        image_info = compress_png(absolute_png, output_webp)
        result = {
            **entry,
            "status": "success",
            "route_result": route_result,
            "image": str(output_webp),
            "temp_png": str(absolute_png),
            "baseline_png": str(baseline_png),
            "visual_difference_score": difference_score,
            "elapsed_seconds": round(time.time() - started, 3),
            "captured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            **image_info,
        }
    except Exception as exc:
        result = {
            **entry,
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "elapsed_seconds": round(time.time() - started, 3),
            "captured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
    finally:
        try:
            hide_chain_windows()
            hide_chain_windows()
        except Exception as cleanup_exc:
            if "result" in locals():
                result["cleanup_warning"] = f"{type(cleanup_exc).__name__}: {cleanup_exc}"
    append_history(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chain-id", type=int, action="append")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--settle", type=float, default=1.8)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--diag-chain-id", type=int)
    args = parser.parse_args()

    if args.diag_chain_id is not None:
        print(json.dumps({
            "chain_id": args.diag_chain_id,
            "runtime_mode": runtime_chain_mode(args.diag_chain_id),
        }, ensure_ascii=False))
        return

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entries = list(manifest["entries"])
    if args.chain_id:
        selected = set(args.chain_id)
        entries = [entry for entry in entries if int(entry["chain_id"]) in selected]
    if args.limit > 0:
        entries = entries[: args.limit]

    player_id = int(evaluate("Logic.G.PlayerID"))
    if player_id <= 0:
        raise RuntimeError("Unity is in Play Mode but no player is logged in")

    progress = load_progress()
    progress["status"] = "running"
    progress["player_id"] = player_id
    progress["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    progress.setdefault("captures", {})
    save_progress(progress)

    success = 0
    failed = 0
    skipped = 0
    for index, entry in enumerate(entries, start=1):
        key = str(entry["chain_id"])
        previous = load_progress().get("captures", {}).get(key)
        if not args.force and previous and previous.get("status") == "success" and Path(previous["image"]).exists():
            skipped += 1
            print(f"[{index}/{len(entries)}] skip chain={key}", flush=True)
            continue
        result = capture_one(entry, args.settle)
        progress = load_progress()
        progress.setdefault("captures", {})[key] = result
        progress["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        save_progress(progress)
        if result["status"] == "success":
            success += 1
            print(
                f"[{index}/{len(entries)}] ok chain={key} mode={entry['mode_name']} "
                f"window={entry['expected_popup_window']} {result['elapsed_seconds']}s",
                flush=True,
            )
        else:
            failed += 1
            print(f"[{index}/{len(entries)}] FAIL chain={key} {result['error']}", flush=True)

    progress = load_progress()
    progress["status"] = "completed" if failed == 0 else "completed_with_failures"
    progress["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    progress["run_summary"] = {"selected": len(entries), "success": success, "failed": failed, "skipped": skipped}
    save_progress(progress)
    print(json.dumps(progress["run_summary"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
