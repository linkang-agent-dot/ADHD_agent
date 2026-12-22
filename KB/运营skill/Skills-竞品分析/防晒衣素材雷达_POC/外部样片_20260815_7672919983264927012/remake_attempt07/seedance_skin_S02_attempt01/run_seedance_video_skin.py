from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import tos


RUN = Path(__file__).resolve().parent
AVATAR_ROOT = Path(r"C:\ADHD_agent\avatar-replace")
sys.path.insert(0, str(AVATAR_ROOT))

for line in (AVATAR_ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

from core.config import load_config
from core.providers.volc import VolcProvider


cfg = load_config(AVATAR_ROOT / "config.yaml", require_key=True)
provider = VolcProvider(cfg.ark)
video = RUN / "input" / "reference_video_S02.mp4"
product = RUN / "input" / "reference_product_powder_seamless.jpg"
prompt = (RUN / "input" / "prompt.txt").read_text(encoding="utf-8")
output = RUN / "output" / "S02_seedance_video_skin_attempt01.mp4"
output.parent.mkdir(parents=True, exist_ok=True)

tos_bucket = "avatar-replace-media"
tos_key = "seedance-personal/temp/20260815/S02_reference_video_05-09.mp4"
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
)

content = [
    {"type": "text", "text": prompt},
    {
        "type": "video_url",
        "video_url": {"url": signed_video.signed_url},
        "role": "reference_video",
    },
    {
        "type": "image_url",
        "image_url": {"url": provider._data_url(product)},
        "role": "reference_image",
    },
]
body = {
    "model": cfg.ark.video_model,
    "content": content,
    "resolution": "720p",
    "ratio": "9:16",
    "duration": 4,
    "generate_audio": False,
    "watermark": False,
}

meta: dict[str, object] = {}
started = time.time()
record: dict[str, object] = {
    "provider": "personal_volc_ark",
    "base_url": cfg.ark.base_url,
    "model": cfg.ark.video_model,
    "reference_video": str(video),
    "reference_image": str(product),
    "temporary_tos_bucket": tos_bucket,
    "temporary_tos_key": tos_key,
    "temporary_tos_object_expires_seconds": 86400,
    "duration_requested": 4,
}
try:
    provider._submit_and_poll(body, output, meta_out=meta)
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height:format=duration,size",
            "-of",
            "json",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    record.update(
        {
            "status": "succeeded",
            "elapsed_seconds": round(time.time() - started, 1),
            "task_id": meta.get("task_id"),
            "usage": meta.get("usage"),
            "model_returned": meta.get("model_ret"),
            "output": str(output),
            "probe": json.loads(probe.stdout),
        }
    )
except Exception as exc:
    record.update(
        {
            "status": "failed",
            "elapsed_seconds": round(time.time() - started, 1),
            "error_type": type(exc).__name__,
            "error": str(exc),
        }
    )
finally:
    (RUN / "output" / "result.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )

print(json.dumps(record, ensure_ascii=False, indent=2))
if record["status"] != "succeeded":
    raise SystemExit(1)
