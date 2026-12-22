"""W2 proposal evidence collector. GET requests and git reads only; never submits."""
import ast
import csv
import datetime as dt
import io
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parent
REPO = Path(r"C:\x3-project")
HOME = Path.home()
AUTH = json.loads((HOME / ".igame-auth.json").read_text(encoding="utf-8"))
assert str(AUTH.get("gameId")) == "1090", "Expected X3 auth; do not change shared auth"
HEADERS = {"authorization": "Bearer " + AUTH["token"], "clientid": AUTH["clientId"],
           "gameid": "1090", "regionid": str(AUTH.get("regionId", "201")),
           "origin": "https://igame.tap4fun.com", "referer": "https://igame.tap4fun.com/"}

def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def get(path):
    assert path.startswith("/ark/")
    request = urllib.request.Request("https://webgw-cn.tap4fun.com" + path, headers=HEADERS, method="GET")
    with urllib.request.urlopen(request, timeout=50) as response:
        result = json.loads(response.read().decode("utf-8"))
    assert isinstance(result, dict) and result.get("success") is True, str(result)[:250]
    return result

def git(*args):
    return subprocess.check_output(["git", "-C", str(REPO), *args]).decode("utf-8-sig")

def table(ref, name):
    raw = git("show", f"{ref}:gdconfig/tsv/{name}.tsv")
    (OUT / f'{ref.split("/")[-1]}_{name}.tsv').write_text(raw, encoding="utf-8", newline="")
    rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
    return [dict(zip(rows[5], row)) for row in rows[6:] if row and row[0].isdigit()]

def main():
    dropdown = get("/ark/game_info/brief_maps")
    write("dropdown_raw.json", dropdown)
    servers = dropdown["data"]
    assert isinstance(servers, list) and servers and isinstance(servers[0], dict)
    selectable = {str(row["id"]) for row in servers}
    orders = []
    pages = []
    for page in range(1, 15):
        result = get(f"/ark/activity/list?pageIndex={page}&pageSize=300")
        batch = result["data"]
        assert isinstance(batch, list), "Unexpected pagination shape"
        write(f"orders_page{page}.json", result)
        pages.append({"page": page, "rows": len(batch)})
        orders.extend(batch)
        if len(batch) < 300:
            break
    else:
        raise RuntimeError("Pagination cap reached")
    assert len({row["id"] for row in orders}) == len(orders), "Repeated page data"
    write("orders_all.json", orders)
    old_script = HOME / ".claude/skills/igame-x3-activity-deploy/deploy_blackfriday_w1_20261113.py"
    tree = ast.parse(old_script.read_text(encoding="utf-8-sig"))
    node = next(n.value for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "S93" for t in n.targets))
    baseline = ast.literal_eval(node.func.value).split(",")
    assert len(baseline) == 93
    refs = {}
    tables = {}
    for ref in ("origin/master", "origin/dev", "origin/dev_festival"):
        refs[ref] = git("rev-parse", ref).strip()
        tables[ref] = {name: table(ref, name) for name in ("ActvOnline__ActvOnline", "ActvOnline__ActvGroupSchedule", "Server__Server")}
    master_servers = {row["ID"]: row for row in tables["origin/master"]["Server__Server"]}
    merge_key = next((key for key in next(iter(master_servers.values())) if key == "MergeTo"), None)
    assert merge_key
    kept = [s for s in baseline if s in selectable and s in master_servers and not master_servers[s][merge_key].strip()]
    removed = [{"id": s, "selectable": s in selectable, "mergeTo": master_servers.get(s, {}).get(merge_key, "unknown")} for s in baseline if s not in kept]
    write("source_snapshot.json", {"collected_utc": dt.datetime.now(dt.UTC).isoformat(), "refs": refs, "pages": pages,
                                    "dropdown_count": len(selectable), "baseline": baseline, "servers": kept, "removed": removed})
    write("tables.json", tables)
    print(json.dumps({"dropdown": len(selectable), "orders": len(orders), "pages": pages, "servers": len(kept), "removed": removed, "refs": refs}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
