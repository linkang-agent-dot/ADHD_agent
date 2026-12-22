"""Run one approved beta510 GM and persist the actual gateway detail plus log evidence.
This helper does not assume success from submission. Args are passed as a JSON array.
"""
import argparse
import datetime as dt
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--player", type=int, required=True)
ap.add_argument("--cmd", required=True)
ap.add_argument("--args-json", default="[]")
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
gm_args = json.loads(a.args_json)
assert isinstance(gm_args, list) and all(isinstance(x, str) for x in gm_args)
a.out.mkdir(parents=True, exist_ok=True)
assert not (a.out / "gm_detail.json").exists(), "Never overwrite prior evidence"
spec = importlib.util.spec_from_file_location("gm_execute", Path.home() / ".claude/skills/test-env-prepare-x3/scripts/gm_execute.py")
gm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gm)
token, client = gm.load_auth(str(Path.home() / ".igame-credentials.json"))
headers = gm.make_headers(token, client, "beta")
started = dt.datetime.now(dt.timezone.utc)
gm_id = gm.submit_gm("beta", headers, a.cmd, gm_args, "510", str(a.player))
assert gm_id > 0, "GM submission failed"
detail = gm.query_result("beta", headers, gm_id)
record = {"env": "beta", "server": 510, "player": a.player, "cmd": a.cmd, "args": gm_args,
          "gm_id": gm_id, "started_utc": started.isoformat(), "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "detail": detail}
(a.out / "gm_detail.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
query = '{env="beta", type="app/v1", serverid="510"} |~ "OapTopup|OnRefundProductNtf|HandleOapRefund|GMOap|oaptopup|refundsimulate|gmResult"'
cmd = ["logcli", "query", "--addr=http://47.254.84.111:3100", "--org-id=1090-x3-9a0d24f0",
       "--from=" + (started - dt.timedelta(seconds=2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "--to=" + dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "--limit=1000", query]
r = subprocess.run(cmd, capture_output=True, timeout=45)
(a.out / "server_logs.stdout.txt").write_bytes(r.stdout)
(a.out / "server_logs.stderr.txt").write_bytes(r.stderr)
record["log_query_exit"] = r.returncode
print(json.dumps(record, ensure_ascii=False))
