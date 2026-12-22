# -*- coding: utf-8 -*-
"""iGame 活动单查询/诊断（prod）。查状态 + 逐服部署结果 + 失败错误码。
用法:
  python query-activity.py 14792 14824        # 按 id 查
  python query-activity.py --name 大富翁W2     # 按名字模糊查
  python query-activity.py --cfg 102805       # 按 cfg 查
  加 --raw 打印完整 JSON
status 码: 17提交 · 2待审核 · 4已审待生效 · 5上线中 · 7生效中 · 8下线待批 · 14部署失败 · 19已撤回
"""
import json, ssl, urllib.request, io, sys, pathlib, datetime, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"
STATUS = {17: "提交", 2: "待审核", 4: "已审待生效", 5: "上线中", 7: "生效中",
          8: "下线待批", 14: "部署失败", 19: "已撤回"}
args = sys.argv[1:]
RAW = "--raw" in args; args = [a for a in args if a != "--raw"]
ids = [a for a in args if a.isdigit()]
kw = args[args.index("--name") + 1] if "--name" in args else None
cfg = args[args.index("--cfg") + 1] if "--cfg" in args else None

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
     "clientid": auth.get("clientId") or auth.get("clientid"),
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"),
     "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
r = urllib.request.urlopen(urllib.request.Request(
    HOST + "/ark/activity/list?pageIndex=1&pageSize=300", headers=H), timeout=120, context=ctx)
rows = json.loads(r.read().decode("utf-8", "replace")).get("data") or []
f = lambda m: datetime.datetime.utcfromtimestamp(m / 1000).strftime("%Y-%m-%d %H:%M") if m else "-"

hit = [a for a in rows if (ids and str(a.get("id")) in ids)
       or (kw and kw in str(a.get("name", "")))
       or (cfg and str(a.get("activityConfigId")) == cfg)]
if not hit:
    print("没命中（注意只取最近 300 条）"); sys.exit(1)
for a in hit:
    st = a.get("status")
    print("id=%-6s cfg=%-8s status=%-3s(%s) 服数=%-3d %s ~ %s  %s" % (
        a.get("id"), a.get("activityConfigId"), st, STATUS.get(st, "?"),
        sum(len(g) for g in a.get("servers") or []), f(a.get("startTime")), f(a.get("endTime")), a.get("name")))
    # 逐服部署结果（部署失败时这里才有诊断价值）
    for resp in a.get("responses") or []:
        try:
            det = json.loads(resp.get("data") or "[]")
        except Exception:
            continue
        if not isinstance(det, list) or not det:
            continue
        c = collections.Counter((d.get("deploy"), d.get("deployMsg")) for d in det if isinstance(d, dict))
        for (dep, msg), n in c.items():
            print("     部署结果 %-8s deployMsg=%-10s × %d 服" % (dep, msg, n))
        bad = [d["serverId"] for d in det if isinstance(d, dict) and d.get("deploy") == "failed"]
        if bad and len(bad) < len(det):
            print("     失败服: %s" % ",".join(bad))
    if RAW:
        print(json.dumps(a, ensure_ascii=False, indent=1))
