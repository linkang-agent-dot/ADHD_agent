# -*- coding: utf-8 -*-
"""单独分支建镜像链：跟着已排队的 X3导配置 队列项跑完 → 触发 x3-server_rebuild(<分支>, Debug) → 等结束。只触发构建，不部署。
用法：python feature_branch_build_chain.py <X3导配置队列项id> <分支名>   （2026-10-23 dev_festival_11 首用）
成功后再 deploy_beta.py --server N --tag <分支>；6 月实测 rebuild 推 game-server-bin 曾被 LFS hook 拒（无镜像）。"""
import json, time, base64, urllib.request, urllib.parse, sys
URL = "http://172.20.110.29:8080"
AUTH = "Basic " + base64.b64encode(b"admin:Adminpwd99").decode()


def req(path, data=None):
    r = urllib.request.Request(URL + path, data=data, headers={"Authorization": AUTH}, method="POST" if data is not None else "GET")
    resp = urllib.request.urlopen(r, timeout=60)
    body = resp.read()
    return resp, (json.loads(body) if body and body[:1] in b"{[" else body)


def wait_queue(qid):
    while True:
        _, q = req("/queue/item/%d/api/json" % qid)
        if q.get("cancelled"):
            print("queue cancelled", flush=True); sys.exit(1)
        ex = q.get("executable")
        if ex:
            return ex["number"]
        time.sleep(30)


def wait_build(job, num):
    while True:
        _, b = req("/job/%s/%d/api/json?tree=result,building,duration" % (urllib.parse.quote(job), num))
        if not b.get("building"):
            return b.get("result")
        time.sleep(30)


job1 = "X3导配置"
n1 = wait_queue(int(sys.argv[1]))
print("导配置 build #%d started" % n1, flush=True)
r1 = wait_build(job1, n1)
print("导配置 #%d result=%s" % (n1, r1), flush=True)
if r1 not in ("SUCCESS", "UNSTABLE"):
    sys.exit(2)
job2 = "x3-server_rebuild"
resp, _ = req("/job/%s/buildWithParameters?%s" % (job2, urllib.parse.urlencode({"branch": sys.argv[2], "publish": "Debug"})), data=b"")
loc = resp.headers.get("Location", "")
qid2 = int(loc.rstrip("/").split("/")[-1])
print("rebuild queued item %d" % qid2, flush=True)
n2 = wait_queue(qid2)
print("rebuild build #%d started" % n2, flush=True)
r2 = wait_build(job2, n2)
print("rebuild #%d result=%s" % (n2, r2), flush=True)
