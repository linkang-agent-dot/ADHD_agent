"""Reserve ActivityConst.TriggerType in the canonical x3-docs registry, then read back.

Uses the same file API and optimistic last_commit_id guard as the verified
small-random-wheel reservation. No x3-project source or branch is modified.
"""
import argparse
import base64
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import winreg

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--constant", required=True)
ap.add_argument("--meaning", required=True)
ap.add_argument("--issue", required=True)
ap.add_argument("--branch", required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--repo", type=Path, default=Path("C:/x3-project"))
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
assert re.fullmatch(r"TRIGGER_TYPE_[A-Z_]+", a.constant)
assert not any("|" in s or "\n" in s for s in [a.meaning, a.issue, a.branch])
token = os.environ.get("GITLAB_TAP4FUN_TOKEN")
if not token:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
        token = winreg.QueryValueEx(key, "GITLAB_TAP4FUN_TOKEN")[0]
url = "https://git.tap4fun.com/api/v4/projects/3645/repository/files/" + urllib.parse.quote(
    "通用/编号分配登记/活动类型-ActivityConst.TriggerType.md", safe="")


def request(method, suffix="", payload=None):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url + suffix, method=method, data=data,
        headers={"PRIVATE-TOKEN": token, "Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.load(response)


a.out.mkdir(parents=True, exist_ok=True)
for attempt in range(3):
    current = request("GET", "?ref=master")
    text = base64.b64decode(current["content"]).decode("utf-8-sig")
    existing = next((line for line in text.splitlines() if re.match(
        r"^\|\s*\d+\s*\|\s*" + re.escape(a.constant) + r"\s*\|", line)), None)
    if existing:
        row = existing
        value = int(existing.split("|")[1])
        break
    value = max(map(int, re.findall(r"^\|\s*(\d+)\s*\|", text, re.M))) + 1
    for branch in ["dev_festival", "dev", "master"]:
        result = subprocess.run(["git", "-C", str(a.repo), "show", "origin/" + branch +
            ":client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs"], capture_output=True,
            text=True, encoding="utf-8", errors="replace", check=True)
        collisions = re.findall(r"const\s+int\s+(TRIGGER_TYPE_\w+)\s*=\s*" + str(value) + r"\s*;", result.stdout)
        if collisions:
            raise RuntimeError("Registry candidate already used in " + branch + ": " + repr(collisions))
    row = f"| {value} | {a.constant} | {a.meaning} | {a.issue} | {a.branch} | linkang（Codex代登记）/{datetime.now():%Y-%m-%d} |"
    (a.out / "reservation_proposal.json").write_text(json.dumps({"value": value, "row": row,
        "last_commit_id": current["last_commit_id"]}, ensure_ascii=False, indent=2), encoding="utf-8")
    if not a.apply:
        print(json.dumps({"apply": False, "value": value, "row": row}, ensure_ascii=False))
        sys.exit(0)
    try:
        request("PUT", payload={"branch": "master", "content": text.rstrip() + "\n" + row + "\n",
            "last_commit_id": current["last_commit_id"],
            "commit_message": f"{a.issue} reserve monster monopoly activity type {value}"})
        break
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        if error.code != 400 or "changed" not in body.lower() or attempt == 2:
            raise RuntimeError(f"Registry write HTTP {error.code}: {body[:400]}") from error
back = request("GET", "?ref=master")
assert row in base64.b64decode(back["content"]).decode("utf-8-sig")
receipt = {"value": value, "constant": a.constant, "row": row,
    "last_commit_id": back["last_commit_id"], "readback_verified": True,
    "registry_url": "https://git.tap4fun.com/x3/x3-docs/-/blob/master/通用/编号分配登记/活动类型-ActivityConst.TriggerType.md"}
(a.out / "registry_reservation_verified.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(receipt, ensure_ascii=False))
