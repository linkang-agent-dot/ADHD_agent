# -*- coding: utf-8 -*-
"""万圣 iGame 实际排期总览：拉 iGame 活动列表里名字含「万圣」的单（去掉已撤回/已取消），按开始日排，出 HTML 并打开。
用法：python gen_halloween_schedule.py   （只读）"""
import json, ssl, urllib.request, pathlib, datetime, html, os, webbrowser
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"
auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId") or auth.get("clientid"),
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"), "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
rows = []
for pi in range(1, 9):
    j = json.loads(urllib.request.urlopen(urllib.request.Request(HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi, headers=H), timeout=120, context=ctx).read().decode("utf-8", "replace"))
    d = j.get("data") if isinstance(j, dict) else j
    if not d: break
    rows += d
ST = {2: "待审核", 4: "已审待生效", 5: "上线中", 7: "已取消/生效中", 9: "已下线", 14: "部署失败", 19: "已撤回", 6: "取消待审"}
hw = [r for r in rows if "万圣" in (r.get("name") or "") and r.get("status") not in (19,)]
f = lambda ms: datetime.datetime.utcfromtimestamp(ms / 1000) if ms else None
hw.sort(key=lambda r: (r.get("startTime") or 0, r["id"]))
d0 = datetime.datetime(2026, 10, 16); days = 23
trs = []
for r in hw:
    s, e = f(r.get("startTime")), f(r.get("endTime"))
    n = sum(len(g) for g in (r.get("servers") or []))
    cells = ''.join('<td class="%s"></td>' % ('on' if s and e and s.date() <= (d0 + datetime.timedelta(i)).date() <= e.date() else '') for i in range(days))
    trs.append('<tr><td>%s</td><td>%s</td><td>%s</td><td class="st%s">%s</td><td>%s</td><td>%s～%s</td>%s</tr>' % (
        r["id"], r.get("activityConfigId"), html.escape(r.get("name", "")), r.get("status"), ST.get(r.get("status"), r.get("status")), n,
        s.strftime("%m-%d") if s else "-", e.strftime("%m-%d") if e else "-", cells))
head = ''.join('<th>%s</th>' % (d0 + datetime.timedelta(i)).strftime("%m-%d") for i in range(days))
now = datetime.datetime.now().strftime("%m-%d %H:%M")
page = """<!doctype html><html><head><meta charset="utf-8"><title>万圣排期总览</title><style>
body{font-family:"Microsoft YaHei",sans-serif;margin:16px;background:#fff;color:#222}table{border-collapse:collapse;font-size:12px}
td,th{border:1px solid #ddd;padding:3px 5px;white-space:nowrap}th{background:#f3f3f3}td.on{background:#f28c28}
.st2{color:#b36b00}.st4{color:#1565c0}.st5{color:#2e7d32;font-weight:bold}.st9{color:#999}.st14{color:#c62828}
</style></head><body><h2>万圣 iGame 实际排期（%d 张，不含已撤回）</h2><p>数据：iGame 活动列表，%s 拉取；时间 UTC；状态码 iGame 可能不刷新，以实例为准。随宿主自动开的子活动没有单，不在表里。</p>
<table><tr><th>单号</th><th>cfg</th><th>名称</th><th>状态</th><th>服数</th><th>窗口</th>%s</tr>%s</table></body></html>""" % (len(hw), now, head, ''.join(trs))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "万圣排期总览.html")
open(out, "w", encoding="utf-8").write(page)
print(out, len(hw)); webbrowser.open(out)
