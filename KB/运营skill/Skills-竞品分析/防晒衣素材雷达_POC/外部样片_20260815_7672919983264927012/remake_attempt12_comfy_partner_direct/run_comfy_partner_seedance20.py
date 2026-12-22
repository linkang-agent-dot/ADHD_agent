"""Direct personal Comfy Partner API test for Seedance 2.0 Fast.

This is a thin client derived from ComfyUI's official open-source Partner Node
implementation. It talks only to https://api.comfy.org and ByteDance endpoints
proxied by that service. It never calls GRFal, x3-media, Morphix, or a company
endpoint.

Official implementation references (checked 2026-08-16):
- https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_api_nodes/nodes_bytedance.py
- https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_api_nodes/util/upload_helpers.py
- https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_api_nodes/util/_helpers.py

Usage:
  python run_comfy_partner_seedance20.py --dry-run
  set COMFY_API_KEY=<personal-key>
  python run_comfy_partner_seedance20.py --execute --confirm-third-party-upload
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests


ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
QC_DIR = ROOT / "qc"

VIDEO_PATH = INPUT_DIR / "reference_motion_ai_5s.mp4"
IMAGE_PATH = INPUT_DIR / "product_front_powder.jpg"
PROMPT_PATH = INPUT_DIR / "prompt.txt"

API_BASE = "https://api.comfy.org"
MODEL_ID = "dreamina-seedance-2-0-fast-260128"
OUTPUT_PATH = OUTPUT_DIR / "P02_comfy_seedance20fast_edit_5s.mp4"

POLL_INTERVAL_SECONDS = 9
MAX_POLL_SECONDS = 30 * 60


class ComfyPartnerError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_inputs() -> None:
    missing = [str(path) for path in (VIDEO_PATH, IMAGE_PATH, PROMPT_PATH) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing input files:\n" + "\n".join(missing))


def api_key() -> str:
    key = os.environ.get("COMFY_API_KEY") or os.environ.get("COMFY_CLOUD_API_KEY")
    if not key:
        raise ComfyPartnerError(
            "Missing COMFY_API_KEY. Create a personal key at "
            "https://platform.comfy.org/profile/api-keys and set it only in this shell."
        )
    return key


def comfy_headers(key: str) -> dict[str, str]:
    # Mirrors current official ComfyUI Partner Node headers.
    return {
        "X-API-KEY": key,
        "Comfy-Env": "local-git",
        "Comfy-Usage-Source": "codex-personal-direct",
        "Comfy-Core-Version": "0.33.0",
    }


def parse_json_response(response: requests.Response, label: str) -> dict[str, Any]:
    if response.ok:
        try:
            data = response.json()
        except ValueError as exc:
            raise ComfyPartnerError(f"{label}: expected JSON, got HTTP {response.status_code}") from exc
        if not isinstance(data, dict):
            raise ComfyPartnerError(f"{label}: expected object response")
        return data

    body = response.text[:2000]
    raise ComfyPartnerError(f"{label}: HTTP {response.status_code}: {body}")


def comfy_request(
    method: str,
    path: str,
    key: str,
    *,
    payload: dict[str, Any] | None = None,
    timeout: int = 120,
) -> tuple[dict[str, Any], requests.Response]:
    response = requests.request(
        method,
        API_BASE + path,
        headers=comfy_headers(key),
        json=payload,
        timeout=timeout,
    )
    return parse_json_response(response, f"{method} {path}"), response


def upload_file(path: Path, key: str) -> str:
    content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    storage, _ = comfy_request(
        "POST",
        "/customers/storage",
        key,
        payload={"file_name": path.name, "content_type": content_type},
    )
    upload_url = storage.get("upload_url")
    download_url = storage.get("download_url")
    if not isinstance(upload_url, str) or not isinstance(download_url, str):
        raise ComfyPartnerError("Comfy storage response is missing upload_url/download_url")

    with path.open("rb") as handle:
        response = requests.put(
            upload_url,
            headers={"Content-Type": content_type},
            data=handle,
            timeout=600,
        )
    if not response.ok:
        raise ComfyPartnerError(f"Upload {path.name}: HTTP {response.status_code}: {response.text[:1000]}")
    return download_url


def create_virtual_asset(path: Path, asset_type: str, key: str) -> str:
    public_download_url = upload_file(path, key)
    created, _ = comfy_request(
        "POST",
        "/proxy/seedance/virtual-library/assets",
        key,
        payload={
            "url": public_download_url,
            "hash": sha256_file(path),
            "asset_type": asset_type,
        },
    )
    asset_id = created.get("asset_id")
    if not isinstance(asset_id, str) or not asset_id:
        raise ComfyPartnerError(f"Create {asset_type} asset returned no asset_id")

    deadline = time.monotonic() + MAX_POLL_SECONDS
    while time.monotonic() < deadline:
        status, _ = comfy_request("GET", f"/proxy/seedance/assets/{asset_id}", key)
        state = status.get("status")
        if state == "Active":
            return f"asset://{asset_id}"
        if state == "Failed":
            raise ComfyPartnerError(f"{asset_type} asset failed: {json.dumps(status, ensure_ascii=False)}")
        print(f"{asset_type} asset {state or 'processing'}...", flush=True)
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {asset_type} asset {asset_id}")


def task_payload(prompt: str, image_asset: str, video_asset: str) -> dict[str, Any]:
    return {
        "model": MODEL_ID,
        "content": [
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": image_asset},
                "role": "reference_image",
            },
            {
                "type": "video_url",
                "video_url": {"url": video_asset},
                "role": "reference_video",
            },
        ],
        "generate_audio": False,
        "resolution": "720p",
        # Edit tasks inherit duration and ratio from the input video.
        "ratio": "adaptive",
        "duration": -1,
        "seed": 0,
        "watermark": False,
        "omni_reference_task_type": "edit",
    }


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def sanitized_preview(prompt: str) -> dict[str, Any]:
    return task_payload(prompt, "asset://IMAGE_ASSET_AFTER_UPLOAD", "asset://VIDEO_ASSET_AFTER_UPLOAD")


def execute() -> None:
    require_inputs()
    key = api_key()
    prompt = PROMPT_PATH.read_text(encoding="utf-8").strip()

    print("Uploading product reference to personal Comfy storage...", flush=True)
    image_asset = create_virtual_asset(IMAGE_PATH, "Image", key)
    print("Uploading AI motion reference to personal Comfy storage...", flush=True)
    video_asset = create_virtual_asset(VIDEO_PATH, "Video", key)

    payload = task_payload(prompt, image_asset, video_asset)
    write_json(QC_DIR / "request_sanitized.json", sanitized_preview(prompt))
    created, _ = comfy_request(
        "POST",
        "/proxy/byteplus/api/v3/contents/generations/tasks",
        key,
        payload=payload,
    )
    task_id = created.get("id")
    if not isinstance(task_id, str) or not task_id:
        raise ComfyPartnerError("Seedance task creation returned no id")
    print(f"Task submitted: {task_id}", flush=True)

    deadline = time.monotonic() + MAX_POLL_SECONDS
    final: dict[str, Any] | None = None
    while time.monotonic() < deadline:
        status, _ = comfy_request(
            "GET",
            f"/proxy/byteplus-seedance2/api/v3/contents/generations/tasks/{task_id}",
            key,
        )
        state = status.get("status")
        print(f"Task status: {state}", flush=True)
        if state == "succeeded":
            final = status
            break
        if state in {"failed", "cancelled"}:
            safe_result = {
                "id": status.get("id"),
                "model": status.get("model"),
                "status": state,
                "error": status.get("error"),
                "usage": status.get("usage"),
            }
            write_json(OUTPUT_DIR / "result.json", safe_result)
            raise ComfyPartnerError(json.dumps(safe_result, ensure_ascii=False))
        time.sleep(POLL_INTERVAL_SECONDS)

    if final is None:
        raise TimeoutError(f"Timed out waiting for Seedance task {task_id}")

    video_url = ((final.get("content") or {}).get("video_url"))
    if not isinstance(video_url, str) or not video_url:
        raise ComfyPartnerError("Succeeded task returned no content.video_url")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with requests.get(video_url, stream=True, timeout=600) as response:
        response.raise_for_status()
        with OUTPUT_PATH.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)

    safe_result = {
        "id": final.get("id"),
        "model": final.get("model"),
        "status": final.get("status"),
        "usage": final.get("usage"),
        "output_file": str(OUTPUT_PATH),
        "output_sha256": sha256_file(OUTPUT_PATH),
    }
    write_json(OUTPUT_DIR / "result.json", safe_result)
    print(f"Downloaded: {OUTPUT_PATH}", flush=True)


def dry_run() -> None:
    require_inputs()
    prompt = PROMPT_PATH.read_text(encoding="utf-8").strip()
    preview = sanitized_preview(prompt)
    write_json(QC_DIR / "request_preview.json", preview)
    summary = {
        "provider": API_BASE,
        "model": MODEL_ID,
        "task_type": "edit",
        "video": {
            "path": str(VIDEO_PATH),
            "bytes": VIDEO_PATH.stat().st_size,
            "sha256": sha256_file(VIDEO_PATH),
        },
        "image": {
            "path": str(IMAGE_PATH),
            "bytes": IMAGE_PATH.stat().st_size,
            "sha256": sha256_file(IMAGE_PATH),
        },
        "request_preview": str(QC_DIR / "request_preview.json"),
        "network_calls": 0,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument(
        "--confirm-third-party-upload",
        action="store_true",
        help="Required with --execute: confirms upload of the prepared AI video and product image to Comfy.",
    )
    args = parser.parse_args()

    try:
        if args.dry_run:
            dry_run()
            return 0
        if not args.confirm_third_party_upload:
            parser.error("--execute requires --confirm-third-party-upload")
        execute()
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
