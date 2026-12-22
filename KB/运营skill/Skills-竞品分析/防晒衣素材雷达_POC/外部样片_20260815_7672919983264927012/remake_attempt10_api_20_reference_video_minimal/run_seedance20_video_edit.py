from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

import requests
import tos


RUN = Path(__file__).resolve().parent
AVATAR_ROOT = Path(r"C:\ADHD_agent\avatar-replace")
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
MODEL = "doubao-seedance-2-0-260128"


def load_personal_env() -> None:
    for line in (AVATAR_ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def image_data_url(path: Path) -> str:
    import base64

    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()


def safe_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    load_personal_env()
    qc_dir = RUN / "qc"
    output_dir = RUN / "output"
    qc_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    video = RUN / "input" / "P02_source_08.83-13.73.mp4"
    product = RUN / "input" / "product_powder_seamless.jpg"
    prompt = (RUN / "input" / "prompt.txt").read_text(encoding="utf-8")
    output = output_dir / "P02_seedance20_standard_reference_video.mp4"

    headers = {"Authorization": f"Bearer {os.environ['ARK_API_KEY']}"}
    models_resp = requests.get(f"{BASE_URL}/models", headers=headers, timeout=60)
    models_resp.raise_for_status()
    seedance_models = []
    for item in models_resp.json().get("data", []):
        if "seedance" in item.get("id", "").lower():
            seedance_models.append(
                {
                    "id": item.get("id"),
                    "owned_by": item.get("owned_by"),
                    "input_modalities": item.get("input_modalities"),
                    "task_types": item.get("task_types"),
                }
            )
    safe_json(qc_dir / "models_seedance.json", seedance_models)
    selected = next((m for m in seedance_models if m["id"] == MODEL), None)
    if selected is None:
        safe_json(
            output_dir / "result.json",
            {"status": "blocked", "stage": "model_preflight", "model": MODEL},
        )
        print(f"MODEL_NOT_AVAILABLE: {MODEL}")
        return 2

    tos_bucket = "avatar-replace-media"
    tos_key = "seedance-personal/temp/20260815/P02_source_08.83-13.73_seedance20_standard_after_open.mp4"
    tos_client = tos.TosClientV2(
        os.environ["TOS_AK"],
        os.environ["TOS_SK"],
        "tos-cn-beijing.volces.com",
        "cn-beijing",
    )
    with video.open("rb") as stream:
        tos_client.put_object(
            tos_bucket,
            tos_key,
            content=stream,
            content_length=video.stat().st_size,
            content_type="video/mp4",
            object_expires=86400,
        )
    signed_video = tos_client.pre_signed_url(
        tos.enum.HttpMethodType.Http_Method_Get,
        tos_bucket,
        tos_key,
        expires=3600,
    ).signed_url

    body = {
        "model": MODEL,
        "content": [
            {"type": "text", "text": prompt},
            {
                "type": "video_url",
                "video_url": {"url": signed_video},
                "role": "reference_video",
            },
            {
                "type": "image_url",
                "image_url": {"url": image_data_url(product)},
                "role": "reference_image",
            },
        ],
        "resolution": "720p",
        "ratio": "9:16",
        "duration": 5,
        "generate_audio": False,
        "watermark": False,
    }
    safe_json(
        qc_dir / "request_sanitized.json",
        {
            **body,
            "content": [
                body["content"][0],
                {
                    "type": "video_url",
                    "video_url": {"url": "[personal TOS signed URL redacted]"},
                    "role": "reference_video",
                },
                {
                    "type": "image_url",
                    "image_url": {"url": "[local image data URL redacted]"},
                    "role": "reference_image",
                },
            ],
            "local_inputs": {"video": str(video), "product": str(product)},
            "personal_tos": {"bucket": tos_bucket, "key": tos_key, "expires_seconds": 86400},
        },
    )

    started = time.time()
    submit = requests.post(
        f"{BASE_URL}/contents/generations/tasks", headers=headers, json=body, timeout=120
    )
    if submit.status_code >= 400:
        result = {
            "status": "failed",
            "stage": "submit",
            "http_status": submit.status_code,
            "request_id": submit.headers.get("x-tt-logid") or submit.headers.get("x-request-id"),
            "response": submit.text[:2000],
            "elapsed_seconds": round(time.time() - started, 1),
            "model": MODEL,
        }
        safe_json(output_dir / "result.json", result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    task_id = submit.json()["id"]
    safe_json(qc_dir / "submit_response.json", {"id": task_id})
    deadline = time.time() + 1200
    last = None
    while time.time() < deadline:
        status_resp = requests.get(
            f"{BASE_URL}/contents/generations/tasks/{task_id}", headers=headers, timeout=60
        )
        status_resp.raise_for_status()
        last = status_resp.json()
        safe_json(qc_dir / "last_task_status.json", last)
        if last.get("status") == "succeeded":
            video_url = last["content"]["video_url"]
            download = requests.get(video_url, timeout=300)
            download.raise_for_status()
            output.write_bytes(download.content)
            probe = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size",
                    "-of",
                    "json",
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            result = {
                "status": "succeeded",
                "task_id": task_id,
                "model": MODEL,
                "elapsed_seconds": round(time.time() - started, 1),
                "usage": last.get("usage"),
                "output": str(output),
                "probe": json.loads(probe.stdout),
            }
            safe_json(output_dir / "result.json", result)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if last.get("status") in {"failed", "cancelled", "expired"}:
            result = {
                "status": "failed",
                "stage": "task",
                "task_id": task_id,
                "model": MODEL,
                "elapsed_seconds": round(time.time() - started, 1),
                "task": last,
            }
            safe_json(output_dir / "result.json", result)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1
        time.sleep(8)

    result = {
        "status": "failed",
        "stage": "poll_timeout",
        "task_id": task_id,
        "model": MODEL,
        "elapsed_seconds": round(time.time() - started, 1),
        "last_task": last,
    }
    safe_json(output_dir / "result.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
