"""Read-only OAP refund intake. Never deploys, runs GM, or writes game config.

Usage: python -X utf8 collect_readonly.py --out <evidence-directory>
Snapshots fetched remote refs, selected beta application metadata, build history,
and exact source blobs. Credentials and application configuration are excluded.
"""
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
skill = Path.home() / ".claude/skills/test-env-prepare-x3/scripts"

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def git(*cmd, check=True):
    r = subprocess.run(["git", "-C", str(repo), *cmd], capture_output=True)
    if check and r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace"))
    return r

def save_json(name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

branches = ("dev_festival_11", "dev_festival")
source_paths = (
    "gdconfig/tsv/Pack__OapTopUp.tsv",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupRevoke.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupDeliver.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.Refund.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.cs",
    "server/GameServer.Hotfix/PlayerMeta/PayMeta.GoldBrick.cs",
    "client/Assets/Scripts/CSShared/Game/DataModel/PayData.cs",
    "client/Assets/Scripts/CSShared/Common/Mail/MailConst.cs",
)
result = {"queried_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "branches": {}, "blobs": []}
for branch in branches:
    sha = git("rev-parse", "origin/" + branch).stdout.decode().strip()
    result["branches"][branch] = sha
    for path in source_paths:
        r = git("show", f"{sha}:{path}", check=False)
        if r.returncode:
            result["blobs"].append({"branch": branch, "path": path, "exists": False})
            continue
        filename = branch + "__" + Path(path).name
        (out / filename).write_bytes(r.stdout)
        result["blobs"].append({"branch": branch, "path": path, "file": filename,
                                "sha256": hashlib.sha256(r.stdout).hexdigest()})
        if path.endswith("Pack__OapTopUp.tsv"):
            rows = [line.split("\t") for line in r.stdout.decode("utf-8-sig").splitlines()]
            header = rows[5]
            tiers = [dict(zip(header, row)) for row in rows[6:] if row and row[0].isdigit() and 131 <= int(row[0]) <= 142]
            save_json(branch + "__12tiers.json", sorted(tiers, key=lambda row: int(row["Threshold"])))
    for path, ids, column in (
        ("gdconfig/tsv/Reward__Reward.tsv", set(range(8260011, 8260023)), 1),
        ("gdconfig/tsv/Mail__MailTemplate.tsv", {3000019, 3000020, 3000021}, 0),
    ):
        raw = git("show", f"{sha}:{path}").stdout.decode("utf-8-sig")
        selected = []
        for line in raw.splitlines():
            cells = line.split("\t")
            if len(cells) > column and cells[column].isdigit() and int(cells[column]) in ids:
                selected.append(line)
        save_json(branch + "__" + Path(path).stem + "_selected.json", {"source": path, "source_commit": sha, "rows": selected})

kadmin = module("kadmin_api", skill / "kadmin_api.py")
apps = kadmin.query_app(name=["default_PlayService_510", "default_MapService_511", "default_CenterService_65", "default_PlayService_500"])
allowed = {"ID", "Id", "Name", "Status", "LastDeployTag", "LastDeployTime", "ConfigStatus",
           "ApplicationDeployHistoryId", "LastDeployHistoryId", "Image", "ImageName", "HostName", "HostIP"}
result["beta_response_status"] = {k: apps[k] for k in ("code", "message", "status") if k in apps}
result["beta_app_field_names"] = sorted({key for app in apps.get("info", {}).get("list", []) for key in app})
result["beta_apps"] = [{k: v for k, v in app.items() if k in allowed} for app in apps.get("info", {}).get("list", [])]
for app in result["beta_apps"]:
    tag = app.get("LastDeployTag", "")
    if len(tag) == 40 and all(c in "0123456789abcdef" for c in tag):
        app["git_commit"] = git("log", "-1", "--format=%H %cI %s", tag).stdout.decode().strip()
        app["contains_fix_commits"] = {}
        for fix in ("06ffd0a7324", "0f5d813a33f"):
            app["contains_fix_commits"][fix] = git("merge-base", "--is-ancestor", fix, tag, check=False).returncode == 0
        path = "server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupRevoke.cs"
        app["revoke_source_exists_at_tag"] = git("cat-file", "-e", f"{tag}:{path}", check=False).returncode == 0

build = module("oap_build_image", skill / "build_image.py")
hist = build.history(1295, 100)
build_allowed = {"workflowExecuteHistoryId", "sign", "status", "commitId", "createdAt", "updatedAt", "startTime", "endTime"}
result["build_history"] = [{k: v for k, v in item.items() if k in build_allowed} for item in hist]
tags = {app.get("LastDeployTag") for app in result["beta_apps"]}
result["matching_builds"] = [item for item in result["build_history"] if item.get("commitId") in tags]
hotfix = kadmin.workflow_history(workflow_id=1236, limit=5)
result["beta510_hotfix_history"] = []
for h in hotfix.get("info", {}).get("list", []):
    record = {k: h[k] for k in ("workflowExecuteHistoryId", "name", "status", "sign", "commitId") if k in h}
    record["tasks"] = [{k: t[k] for k in ("name", "executeResult", "createdAt", "updatedAt") if k in t} for t in h.get("tasks", [])]
    result["beta510_hotfix_history"].append(record)
save_json("readonly_snapshot.json", result)
print(json.dumps({"evidence": str(out), "queried_utc": result["queried_utc"], "branches": result["branches"], "beta_apps": result["beta_apps"], "matching_builds": result["matching_builds"], "latest_hotfix": result["beta510_hotfix_history"][:1]}, ensure_ascii=False, indent=2))
