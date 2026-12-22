from __future__ import annotations

import json
import os
from pathlib import Path

import tos


RUN = Path(__file__).resolve().parent
ENV_FILE = Path(r"C:\ADHD_agent\avatar-replace\.env")
for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

bucket = "avatar-replace-media"
client = tos.TosClientV2(
    os.environ["TOS_AK"],
    os.environ["TOS_SK"],
    "tos-cn-beijing.volces.com",
    "cn-beijing",
)

files = {
    "video_url": (
        RUN / "input" / "reference_video_S02.mp4",
        "seedance-personal/temp/20260815/S02_reference_video_05-09.mp4",
        "video/mp4",
    ),
    "product_url": (
        RUN / "input" / "reference_product_powder_seamless.jpg",
        "seedance-personal/temp/20260815/S02_reference_product_powder_seamless.jpg",
        "image/jpeg",
    ),
}

result: dict[str, str] = {}
for field, (path, object_key, content_type) in files.items():
    with path.open("rb") as stream:
        client.put_object(
            bucket,
            object_key,
            content=stream,
            content_length=path.stat().st_size,
            content_type=content_type,
            object_expires=86400,
        )
    signed = client.pre_signed_url(
        tos.enum.HttpMethodType.Http_Method_Get,
        bucket,
        object_key,
        expires=3600,
    )
    result[field] = signed.signed_url

(RUN / "input" / "private_browser_reference_urls.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("READY video_url+product_url expires=3600s objects_expire=86400s")
