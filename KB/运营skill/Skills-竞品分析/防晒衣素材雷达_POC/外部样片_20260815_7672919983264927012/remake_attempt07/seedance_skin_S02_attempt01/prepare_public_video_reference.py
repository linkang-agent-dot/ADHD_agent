from __future__ import annotations

import json
import os
import secrets
from pathlib import Path

import tos


RUN = Path(__file__).resolve().parent
ENV_FILE = Path(r"C:\ADHD_agent\avatar-replace\.env")
for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

bucket = "avatar-replace-media"
endpoint = "tos-cn-beijing.volces.com"
client = tos.TosClientV2(
    os.environ["TOS_AK"], os.environ["TOS_SK"], endpoint, "cn-beijing"
)
video = RUN / "input" / "reference_video_S02.mp4"
object_key = f"seedance-personal/temp/{secrets.token_urlsafe(18)}/reference_video_S02.mp4"
with video.open("rb") as stream:
    client.put_object(
        bucket,
        object_key,
        content=stream,
        content_length=video.stat().st_size,
        content_type="video/mp4",
        acl=tos.enum.ACLType.ACL_Public_Read,
        object_expires=3600,
    )

payload = {
    "bucket": bucket,
    "key": object_key,
    "url": f"https://{bucket}.{endpoint}/{object_key}",
    "object_expires_seconds": 3600,
}
(RUN / "input" / "temporary_public_video_reference.json").write_text(
    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("READY temporary public video URL; object expires in 3600s")
