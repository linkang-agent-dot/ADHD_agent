"""Verify the actual release branch by content, without modifying the shared checkout."""
import csv
import datetime as dt
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
BRANCH = "audit-2026-11-18"
REF = "origin/" + BRANCH

def git(*args):
    return subprocess.check_output(["git","-C",r"C:\x3-project",*args]).decode("utf-8-sig")

def get_table(name):
    text = git("show",f"{REF}:gdconfig/tsv/{name}.tsv")
    (ROOT/("audit_"+name+".tsv")).write_text(text,encoding="utf-8",newline="")
    rows = list(csv.reader(io.StringIO(text),delimiter="\t"))
    return rows[5], {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()}

remote = git("ls-remote","origin","refs/heads/"+BRANCH).split()[0]
local = git("rev-parse",REF).strip()
assert remote == local
header, ao = get_table("ActvOnline__ActvOnline")
_, groups = get_table("ActvOnline__ActvGroupSchedule")
_, servers = get_table("Server__Server")
trigger = git("show",REF+":server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs")
bargain = git("show",REF+":server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.ServerRechargeBargain.cs")
snap = json.loads((ROOT/"source_snapshot.json").read_text(encoding="utf-8"))
checks = {
    "skip_all_activity_recycle":"IsActivityCloseRecycleReason" in trigger and "if (IsActivityCloseRecycleReason(reason))" in trigger,
    "bargain_paid_recovery":"paidRecovery" in bargain,
    "double_coupon_recycle":all(ao[cfg]["ItemRecycle"]=="3740000,2100" for cfg in ("103740","103741")),
    "discount_coupon_103745":ao["103745"]["IsOn"]=="1" and ao["103745"]["TimeController"]=="0",
    "coupon_rebate_column":"CouponRebate" in header,
    "coupon_rebate_value":ao["103745"]["CouponRebate"],
    "servers_82_unmerged":all(not servers[s]["MergeTo"] for s in snap["servers"]),
}
assert all(v is True for k,v in checks.items() if k!="coupon_rebate_value")
assert checks["coupon_rebate_value"]=="1,10"
ids = {"103740","103741","102816","102269","108502","102278","106031","103016","150501","102817","102277","106150","106112","103745"}
assert all(ao[cfg]["IsOn"]=="1" and ao[cfg]["TimeController"]=="0" for cfg in ids)
result = {"checked_utc":dt.datetime.now(dt.UTC).isoformat(),"branch":BRANCH,"remote_sha":remote,"checks":checks,
          "activities":{cfg:ao[cfg] for cfg in sorted(ids)},
          "groups":[row for row in groups.values() if row["MainActvID"] in ("102816","102817","108502")],
          "authority":"leader linkang-3f instruction 2026-11-19 10:56: actual release branch; HTML schedule confirmed"}
(ROOT/"audit_release_evidence.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"branch":BRANCH,"sha":remote,"checks":checks},ensure_ascii=False,indent=2))
