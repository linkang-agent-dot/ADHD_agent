"""Submit exactly the user-approved W2 proposals, with durable receipts and per-order readback.

Default is preflight only. --submit-approved is required for the explicitly authorized production action.
Never retries an uncertain POST, approves orders, cancels orders, or changes configuration.
"""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from collect_readonly import get, HEADERS

sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"真提交_20261119"
OUT.mkdir(exist_ok=True)
STATE=OUT/"submission_state.json"
SESSION="01a1f1a8-9113-7120-acd3-c9bf2246cb81"
AUTH=json.loads((ROOT/"submission_authorization.json").read_text(encoding="utf-8"))
PREFLIGHT=json.loads((ROOT/"提交前合服核查_20261119/preflight_result.json").read_text(encoding="utf-8"))
PAYLOADS=json.loads((ROOT/"W2_候选14单_未批准提交.json").read_text(encoding="utf-8"))
EXPECTED={"103740","103741","102816","102269","108502","102278","106031","103016","150501","102817","102277","106150","106112","103745"}
assert AUTH["submit_14_authorized"] and PREFLIGHT["safe_to_proceed_to_submit"]
assert dt.datetime.now(dt.UTC)-dt.datetime.fromisoformat(PREFLIGHT["checked_utc"])<dt.timedelta(hours=1)
assert len(PAYLOADS)==14 and {p["activityConfigId"] for p in PAYLOADS}==EXPECTED
priority=[str(c) for c in AUTH["priority_first"]]
PAYLOADS.sort(key=lambda p:priority.index(p["activityConfigId"]) if p["activityConfigId"] in priority else 4)
servers=set(PREFLIGHT["selected_servers"])
assert len(servers)==82
for p in PAYLOADS:
    assert len(p["servers"])==1 and len(p["servers"][0])==82 and set(p["servers"][0])==servers
    assert p["previewTime"]==p["endShowTime"]==0 and "id" not in p
    if p["activityConfigId"] in ("106031","150501"):
        assert p["acrossServer"]==p["acrossServerRank"]==1
    else:
        assert p["acrossServer"]==p["acrossServerRank"]==0
    if p["activityConfigId"] in ("103740","103741"):
        assert p["startTime"]==1795219200000 and p["endTime"]==1796169599000

state=json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"authority":AUTH["authority"],"orders":[],"started_utc":dt.datetime.now(dt.UTC).isoformat()}
def save():
    state["updated_utc"]=dt.datetime.now(dt.UTC).isoformat()
    tmp=STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(STATE)

def report(message,status="已提交"):
    subprocess.run(["python","-X","utf8",r"C:\ADHD_agent\CodexDispatch\dispatch.py","report","--session",SESSION,"--status",status,"--msg",message],check=True,encoding="utf-8")

def conflict(p,rows,own_id=None):
    hits=[]
    for a in rows:
        if own_id is not None and str(a.get("id"))==str(own_id):
            continue
        if str(a.get("activityConfigId"))!=p["activityConfigId"]:
            continue
        inter=servers & {str(s) for g in (a.get("servers") or []) for s in g}
        if not inter:
            continue
        overlaps=p["startTime"]<=a.get("endTime",0) and a.get("startTime",0)<=p["endTime"]
        if a.get("status") in (8,11,14) or (overlaps and a.get("status") in (2,4,5,7,9,17)):
            hits.append({"id":a["id"],"cfg":p["activityConfigId"],"status":a["status"],"server_overlap":len(inter)})
    return hits

dropdown=get("/ark/game_info/brief_maps")
assert servers<={str(r["id"]) for r in dropdown["data"]}
(OUT/"submit_dropdown.json").write_text(json.dumps(dropdown,ensure_ascii=False,indent=2),encoding="utf-8")
all_orders=[]
for page in range(1,15):
    batch=get(f"/ark/activity/list?pageIndex={page}&pageSize=300")["data"]
    assert isinstance(batch,list)
    all_orders.extend(batch)
    if len(batch)<300:
        break
else:
    raise RuntimeError("Pagination cap reached")
(OUT/"orders_before_submit.json").write_text(json.dumps(all_orders,ensure_ascii=False,indent=2),encoding="utf-8")
for p in PAYLOADS:
    own=next((r for r in state["orders"] if r["cfg"]==p["activityConfigId"]),None)
    assert not own or own.get("id"),"Uncertain previous POST; reconcile before rerunning"
    assert not conflict(p,all_orders,own.get("id") if own else None),conflict(p,all_orders,own.get("id") if own else None)
print(f'PREFLIGHT PASS: {len(all_orders)} orders, 14 approved payloads, 82 servers, first {priority}',flush=True)
if "--submit-approved" not in sys.argv:
    print("Preflight only; production POST not called.")
    sys.exit(0)

for index,p in enumerate(PAYLOADS,1):
    cfg=p["activityConfigId"]
    row=next((r for r in state["orders"] if r["cfg"]==cfg),None)
    if row and row.get("verified"):
        print(f'SKIP already verified cfg={cfg} id={row["id"]}',flush=True)
        continue
    if row:
        raise RuntimeError(f"Unverified previous POST cfg={cfg}; reconcile detail before continuing")
    latest=get("/ark/activity/list?pageIndex=1&pageSize=300")["data"]
    assert isinstance(latest,list) and not conflict(p,latest),conflict(p,latest)
    row={"index":index,"cfg":cfg,"payload":p,"post_attempt_utc":dt.datetime.now(dt.UTC).isoformat(),"id":None,"verified":False}
    state["orders"].append(row)
    save()
    print(f'POST [{index}/14] cfg={cfg}',flush=True)
    request=urllib.request.Request("https://webgw-cn.tap4fun.com/ark/activity/submit",headers={**HEADERS,"content-type":"application/json"},
                                   data=json.dumps([p],ensure_ascii=False).encode("utf-8"),method="POST")
    try:
        with urllib.request.urlopen(request,timeout=50) as response:
            result=json.loads(response.read().decode("utf-8"))
        row["post_response"]=result
        save()
        assert result.get("success") is True,result
        ids=result.get("data")
        assert isinstance(ids,list) and len(ids)==1 and str(ids[0]).isdigit(),"Unexpected submit return; reconcile before continuing"
        row["id"]=ids[0]
        save()
        detail=get(f'/ark/activity/{ids[0]}/detail')
        row["detail_response"]=detail
        save()
        got=detail["data"]
        assert isinstance(got,dict) and str(got["id"])==str(ids[0])
        for key in ("activityConfigId","startTime","endTime","acrossServer","acrossServerRank","previewTime","endShowTime"):
            assert str(got[key])==str(p[key]),(key,got[key],p[key])
        assert len(got["servers"])==1 and len(got["servers"][0])==82 and {str(s) for s in got["servers"][0]}==servers
        assert got["status"] in (2,4,5,7,9,17),got["status"]
        row.update({"status":got["status"],"server_count":82,"verified":True,"verified_utc":dt.datetime.now(dt.UTC).isoformat()})
        save()
        print(f'READBACK PASS [{index}/14] cfg={cfg} id={row["id"]} status={row["status"]} servers=82',flush=True)
        report(f'W2真提交 {index}/14：AO{cfg} 单号{row["id"]}，逐单GET回读status={row["status"]}、窗口/82服/ac/rk完全一致；证据={STATE}；待审核状态不当已上线。')
    except Exception as error:
        row["error"]=str(error)
        save()
        report(f'W2真提交在cfg={cfg}停止：{error}；已知id={row.get("id")}，禁止自动重发；证据={STATE}',"阻塞")
        raise
    time.sleep(.2)

assert len(state["orders"])==14 and all(r["verified"] for r in state["orders"])
state["completed_utc"]=dt.datetime.now(dt.UTC).isoformat()
save()
AUTH["new_activities_submitted_by_this_session"]=[{"cfg":r["cfg"],"id":r["id"],"status":r["status"]} for r in state["orders"]]
AUTH["next_step"]="3: add 14 bargain score whitelist rows; local ExportTable exit0; df and dev MRs. Then Christmas v1.0 updates."
(ROOT/"submission_authorization.json").write_text(json.dumps(AUTH,ensure_ascii=False,indent=2),encoding="utf-8")
print("ALL 14 SUBMITTED AND READ BACK",flush=True)
