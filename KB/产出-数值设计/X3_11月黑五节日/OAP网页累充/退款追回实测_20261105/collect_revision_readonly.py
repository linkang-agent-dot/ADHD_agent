"""Capture normal-branch evidence for OAP plan v2. Read-only, no environment actions."""
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
args = ap.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
repo = Path("C:/x3-project")

def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if check and r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace"))
    return r

paths = [
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupRevoke.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupDeliver.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.GoldBrick.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.Refund.cs",
    "client/Assets/Scripts/CSShared/Game/DataModel/PayData.cs",
    "gdconfig/tsv/Pack__OapTopUp.tsv",
    "gdconfig/tsv/Pack__GoldPrice.tsv",
]
result = {"queried_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "branches": {}, "blobs": []}
for branch in ("dev", "master", "qa"):
    sha = git("rev-parse", f"origin/{branch}").stdout.decode().strip()
    checks = {fix: git("merge-base", "--is-ancestor", fix, sha, check=False).returncode == 0
              for fix in ("06ffd0a7324", "0f5d813a33f", "73c086554db")}
    result["branches"][branch] = {"sha": sha, "ancestry": checks}
    for path in paths:
        r = git("show", f"{sha}:{path}", check=False)
        entry = {"branch": branch, "path": path, "exists": r.returncode == 0}
        if r.returncode == 0:
            filename = branch + "__" + Path(path).name
            (out / filename).write_bytes(r.stdout)
            entry.update(file=filename, sha256=hashlib.sha256(r.stdout).hexdigest())
        result["blobs"].append(entry)

src = Path.home() / ".claude/skills/test-env-prepare-x3/scripts/kadmin_api.py"
spec = importlib.util.spec_from_file_location("kadmin_ro", src)
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)
apps = k.query_app(name=["default_PlayService_510", "default_MapService_511"])
result["beta_apps"] = []
for app in apps.get("info", {}).get("list", []):
    item = {key: app.get(key) for key in ("Name", "LastDeployTag", "LastDeployTime", "Status", "BaseApplicationId", "LastOperation")}
    containers = app.get("Config", {}).get("containerConfig", [])
    if isinstance(containers, dict):
        containers = [containers]
    item["configured_image"] = [{key: container.get(key) for key in ("image",)} for container in containers]
    item["ApplicationImages"] = app.get("ApplicationImages")
    item["top_level_field_names"] = list(app)
    result["beta_apps"].append(item)
workflows = k.query_workflow(page=1, limit=200)
result["beta510_workflows"] = [{key: w.get(key) for key in ("id", "name", "lastExecuteTime", "activeStatus")}
                              for w in workflows.get("info", {}).get("list", []) if "510" in w.get("name", "")]
history = k.workflow_history(workflow_id=1236, limit=5)
result["beta510_hotfix_history"] = []
for h in history.get("info", {}).get("list", []):
    item = {key: h.get(key) for key in ("workflowExecuteHistoryId", "name", "status", "commitId", "sign")}
    item["tasks"] = [{key: task.get(key) for key in ("name", "executeResult", "createdAt", "updatedAt")} for task in h.get("tasks", [])]
    result["beta510_hotfix_history"].append(item)
(out / "branch_and_beta_snapshot.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"out": str(out), "branches": result["branches"], "beta_apps": [{key: app[key] for key in ("Name", "LastDeployTag", "configured_image")} for app in result["beta_apps"]]}, ensure_ascii=False, indent=2))
