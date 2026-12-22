from __future__ import annotations

import os
from pathlib import Path

import tos


ENV_FILE = Path(r"C:\ADHD_agent\avatar-replace\.env")
for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

client = tos.TosClientV2(
    os.environ["TOS_AK"],
    os.environ["TOS_SK"],
    "tos-cn-beijing.volces.com",
    "cn-beijing",
)
result = client.list_buckets()
for bucket in result.buckets:
    print(f"{bucket.name}\t{bucket.location}\t{bucket.extranet_endpoint}")
