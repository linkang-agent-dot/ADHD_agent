# -*- coding: utf-8 -*-
"""X3 iGame 活动单查询：按单号区间或名称关键字列出 status / 窗口。
用法：
  python igame_activity_list.py --ids 15042-15070
  python igame_activity_list.py --kw 周年 [--exclude R2]
status 码：2=待审核 4=已审核待生效 5=上线中 7=生效中 8=下线申请待审批 14=部署失败 19=已撤回（9/10 未确认，疑似下线相关）
认证读 ~/.igame-auth.json（与 igame-x3-activity-deploy 同源）。只读。"""
import json, ssl, urllib.request, pathlib, sys, io, datetime, argparse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ap = argparse.ArgumentParser()
ap.add_argument("--ids"); ap.add_argument("--kw"); ap.add_argument("--exclude"); ap.add_argument("--pages", type=int, default=8)
a = ap.parse_args()
if not (a.ids or a.kw): ap.error("--ids 或 --kw 至少给一个")
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"
auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId") or auth.get("clientid"),
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"), "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
rows = []
for pi in range(1, a.pages + 1):
    j = json.loads(urllib.request.urlopen(urllib.request.Request(HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi, headers=H), timeout=120, context=ctx).read().decode("utf-8", "replace"))
    d = j.get("data") if isinstance(j, dict) else j
    if not d: break
    rows += d
lo = hi = None
if a.ids:
    lo, hi = (int(x) for x in a.ids.split("-")) if "-" in a.ids else (int(a.ids),) * 2
def keep(r):
    n = r.get("name") or ""
    if lo is not None and not (lo <= int(r["id"]) <= hi): return False
    if a.kw and a.kw not in n: return False
    if a.exclude and a.exclude in n: return False
    return True
f = lambda ms: datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M") if ms else "-"
sel = sorted(filter(keep, rows), key=lambda r: int(r["id"]))
for r in sel:
    print(r["id"], r.get("activityConfigId"), "status=%s" % r.get("status"), f(r.get("startTime", 0)), "~", f(r.get("endTime", 0)), r.get("name"))
print("共 %d 条（扫描 %d 条）" % (len(sel), len(rows)))
