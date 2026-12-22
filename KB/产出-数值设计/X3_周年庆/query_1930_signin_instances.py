import json
import pathlib
import time
import urllib.request

AUTH = pathlib.Path(r"C:\Users\linkang\.igame-auth.json")
BASE = "https://webgw-cn.tap4fun.com/ark/gm-operate"
ORIGIN = "https://igame.tap4fun.com"
SERVER = "1930"
PLAYER = "1738316"
CFG = "101408"

auth = json.loads(AUTH.read_text(encoding="utf-8"))
token = auth["token"]
client_id = auth["clientId"]
headers = {
    "accept": "*/*",
    "authorization": f"Bearer {token}",
    "clientid": client_id,
    "content-type": "application/json",
    "gameid": "1090",
    "regionid": "201",
    "origin": ORIGIN,
    "referer": ORIGIN + "/",
}

inner = {
    "serverIds": SERVER,
    "cmd": "printserveractivitybycfgid",
    "playerIds": PLAYER,
    "args": [CFG],
}
payload = {"operateType": 3, "gmCommand": [json.dumps(inner, ensure_ascii=False)]}
req = urllib.request.Request(
    BASE + "/add",
    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
    headers=headers,
    method="POST",
)
with urllib.request.urlopen(req, timeout=30) as resp:
    submitted = json.loads(resp.read().decode("utf-8", "replace"))
print("SUBMITTED", json.dumps(submitted, ensure_ascii=False))
op_data = submitted.get("data") or {}
op_id = op_data.get("id")
if not op_id:
    raise SystemExit(0)

detail_req = urllib.request.Request(BASE + f"/detail?id={op_id}", headers=headers, method="GET")
for _ in range(10):
    with urllib.request.urlopen(detail_req, timeout=30) as resp:
        detail = json.loads(resp.read().decode("utf-8", "replace"))
    data = detail.get("data") or {}
    print("DETAIL", json.dumps({
        "id": data.get("id"),
        "status": data.get("status"),
        "contents": data.get("contents"),
    }, ensure_ascii=False))
    if data.get("contents"):
        break
    time.sleep(2)
