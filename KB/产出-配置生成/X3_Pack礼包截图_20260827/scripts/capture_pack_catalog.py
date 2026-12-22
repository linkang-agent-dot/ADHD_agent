from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image


PROJECT = Path(r"C:\x3-project\client")
ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST_PATH = ROOT / "data" / "pack_master_manifest.json"
PROGRESS_PATH = ROOT / "data" / "capture_progress.json"
HISTORY_PATH = ROOT / "data" / "capture_history.jsonl"
SCREENSHOT_DIR = ROOT / "screenshots"
TEMP_RELATIVE_DIR = Path("PackCaptureTemp") / "batch"
TEMP_DIR = PROJECT / TEMP_RELATIVE_DIR
CLIENT_PATH = PROJECT / "Library" / "PackageCache" / "com.tfw.unity-editor-debug-mcp@139fa9cd2e" / "Skill" / "client.py"
BASE_GIFT_ID = 701003
BASE_URL = "http://127.0.0.1:21891"


def load_client():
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


def invoke(type_name: str, member: str, kind: str = "call", args: list[Any] | None = None, arg_types: list[str] | None = None) -> Any:
    payload: dict[str, Any] = {"type": type_name, "member": member, "kind": kind}
    if args is not None:
        payload["args"] = args
    if arg_types is not None:
        payload["argTypes"] = arg_types
    return post("invoke", payload)


def set_alias_cfg(pack_id: int) -> None:
    post(
        "invoke",
        {
            "type": "UI.WndMgr",
            "steps": [
                {"member": "GetByTypeName", "kind": "call", "args": ["UIPackCommonPop"], "argTypes": ["System.String"]},
                {"member": "Data", "kind": "get"},
                {"member": "GiftInfoData", "kind": "get"},
                {"member": "cfgID", "kind": "set", "args": [pack_id], "argTypes": ["System.Int32"]},
            ],
        },
    )


def get_alias_cfg() -> int:
    return int(
        post(
            "invoke",
            {
                "type": "UI.WndMgr",
                "steps": [
                    {"member": "GetByTypeName", "kind": "call", "args": ["UIPackCommonPop"], "argTypes": ["System.String"]},
                    {"member": "Data", "kind": "get"},
                    {"member": "GiftInfoData", "kind": "get"},
                    {"member": "cfgID", "kind": "get"},
                ],
            },
        )
    )


def hide_top() -> None:
    for window_type in (
        "UIBlackMarketLuckyPack",
        "UIPackFirst",
        "UIPackFirstBGroup",
        "UIPackHeroPromotion",
        "UIPackEmotion",
        "UIMechaStaircasePack",
    ):
        invoke(
            "UI.WndMgr",
            "Hide",
            args=[window_type, True],
            arg_types=["System.String", "System.Boolean"],
        )


def open_routed_pack() -> None:
    invoke("UI.UIHelper", "ShowPackCommon", args=[BASE_GIFT_ID], arg_types=["System.Int64"])


def ensure_anchor() -> None:
    result = invoke(
        "UI.MealOrderFixProbe",
        "OpenPack",
        args=[BASE_GIFT_ID],
        arg_types=["System.Int32"],
    )
    if not isinstance(result, str) or not result.startswith("opened cfg="):
        raise RuntimeError(f"cannot rebuild base pack anchor: {result}")


def request_screenshot(relative_path: Path) -> None:
    value = str(relative_path).replace("\\", "/")
    invoke("UI.MealOrderFixProbe", "Screenshot", args=[value], arg_types=["System.String"])


def wait_for_png(path: Path, timeout: float = 8.0) -> None:
    deadline = time.time() + timeout
    previous_size = -1
    stable = 0
    while time.time() < deadline:
        if path.exists():
            size = path.stat().st_size
            if size > 0 and size == previous_size:
                stable += 1
                if stable >= 2:
                    return
            else:
                stable = 0
            previous_size = size
        time.sleep(0.1)
    raise TimeoutError(f"screenshot did not stabilize: {path}")


def compress_png(source: Path, target: Path) -> dict[str, Any]:
    with Image.open(source) as image:
        source_size = image.size
        image = image.convert("RGB")
        if image.width > 720:
            height = round(image.height * 720 / image.width)
            image = image.resize((720, height), Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, format="WEBP", quality=74, method=6)
        output_size = image.size
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    return {
        "source_width": source_size[0],
        "source_height": source_size[1],
        "width": output_size[0],
        "height": output_size[1],
        "bytes": target.stat().st_size,
        "sha256": digest,
    }


def flatten_variants(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for group_index, group in enumerate(manifest["groups"], start=1):
        for variant in group["variants"]:
            result.append(
                {
                    "group_index": group_index,
                    "group_key": group["group_key"],
                    "family_name": group["family_name"],
                    "pack_type": group["pack_type"],
                    "ui_type": group["ui_type"],
                    "tier_count": group["tier_count"],
                    "variant_index": variant["variant_index"],
                    "representative_id": variant["representative_id"],
                    "variant_pack_ids": variant["pack_ids"],
                }
            )
    return result


def load_progress() -> dict[str, Any]:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return {"status": "new", "captures": {}}


def save_progress(progress: dict[str, Any]) -> None:
    temp = PROGRESS_PATH.with_suffix(".json.tmp")
    temp.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(PROGRESS_PATH)


def append_history(record: dict[str, Any]) -> None:
    with HISTORY_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def capture_one(entry: dict[str, Any], settle_seconds: float) -> dict[str, Any]:
    pack_id = int(entry["representative_id"])
    relative_png = TEMP_RELATIVE_DIR / f"pack_{pack_id}.png"
    absolute_png = PROJECT / relative_png
    output_webp = SCREENSHOT_DIR / f"pack_{pack_id}.webp"
    started = time.time()
    restored = False
    try:
        hide_top()
        ensure_anchor()
        set_alias_cfg(pack_id)
        if get_alias_cfg() != pack_id:
            raise RuntimeError(f"alias readback mismatch for {pack_id}")
        open_routed_pack()
        time.sleep(settle_seconds)
        request_screenshot(relative_png)
        wait_for_png(absolute_png)
        image_info = compress_png(absolute_png, output_webp)
        set_alias_cfg(BASE_GIFT_ID)
        restored = get_alias_cfg() == BASE_GIFT_ID
        if not restored:
            raise RuntimeError("base cfg restore verification failed")
        return {
            **entry,
            "status": "success",
            "image": str(output_webp),
            "temp_png": str(absolute_png),
            "elapsed_seconds": round(time.time() - started, 3),
            "captured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            **image_info,
        }
    except Exception as exc:
        if not restored:
            try:
                set_alias_cfg(BASE_GIFT_ID)
                restored = get_alias_cfg() == BASE_GIFT_ID
            except Exception:
                restored = False
        return {
            **entry,
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "base_restored": restored,
            "elapsed_seconds": round(time.time() - started, 3),
            "captured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }


def main() -> int:
    raise RuntimeError(
        "DEPRECATED: cfgID alias capture can omit extraInfo/activityId/ChainCfgID. "
        "Audit existing images only; use a real PackType-specific runtime route for recapture."
    )
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="仅处理本次尚未成功的前 N 张；0=全量")
    parser.add_argument("--settle", type=float, default=0.8, help="打开 UI 后等待秒数")
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entries = flatten_variants(manifest)
    progress = load_progress()
    captures = progress.setdefault("captures", {})
    pending = []
    for entry in entries:
        key = str(entry["representative_id"])
        prior = captures.get(key)
        if prior and prior.get("status") == "success" and Path(prior["image"]).exists():
            continue
        if prior and prior.get("status") == "failed" and not args.retry_failed:
            continue
        pending.append(entry)
    if args.limit > 0:
        pending = pending[: args.limit]

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    progress.update(
        {
            "status": "running",
            "master_sha": manifest["master_sha"],
            "total_variants": len(entries),
            "started_or_resumed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
    )
    save_progress(progress)

    print(json.dumps({"total": len(entries), "pending_this_run": len(pending), "settle": args.settle}, ensure_ascii=False), flush=True)
    for run_index, entry in enumerate(pending, start=1):
        record = capture_one(entry, args.settle)
        key = str(entry["representative_id"])
        captures[key] = record
        append_history(record)
        success_count = sum(1 for value in captures.values() if value.get("status") == "success")
        failed_count = sum(1 for value in captures.values() if value.get("status") == "failed")
        progress["success_count"] = success_count
        progress["failed_count"] = failed_count
        progress["last_pack_id"] = entry["representative_id"]
        save_progress(progress)
        print(
            f"[{run_index}/{len(pending)}] pack={entry['representative_id']} {record['status']} "
            f"ok={success_count} failed={failed_count} elapsed={record['elapsed_seconds']}s",
            flush=True,
        )
        if record["status"] == "failed" and record.get("base_restored") is False:
            progress["status"] = "stopped_anchor_lost"
            save_progress(progress)
            print("STOP: base GiftInfo anchor was not restored; resume only after recovery", flush=True)
            break

    remaining = len(entries) - sum(1 for value in captures.values() if value.get("status") == "success")
    progress["status"] = "complete" if remaining == 0 else "partial"
    progress["remaining_count"] = remaining
    progress["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    save_progress(progress)
    print(json.dumps({"status": progress["status"], "success": progress.get("success_count", 0), "failed": progress.get("failed_count", 0), "remaining": remaining}, ensure_ascii=False), flush=True)
    return 0 if progress.get("failed_count", 0) == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
