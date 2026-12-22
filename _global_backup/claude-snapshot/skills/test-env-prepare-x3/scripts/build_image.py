# -*- coding: utf-8 -*-
"""给任意分支打 X3 服务器镜像 t4f.io/x3/gameserver:<分支>（内网 kadmin workflow 1295 Debug / 1345 Release），并等到出结果。

    python build_image.py --branch dev_festival_11            # 触发 + 等结束
    python build_image.py --branch dev_festival_11 --release  # Release 版
    python build_image.py --status                            # 只看最近 10 条构建

打完再 `python deploy_beta.py --server <sid> --tag <分支> [--center no]`。
☠ 分支名带 '/' 必挂（Dockerfile sed 分隔符 / docker tag 非法），见 memory reference_x3_kadmin_deploy.md 末节。
"""
import argparse, json, sys, time, urllib.request

BASE = "https://api-kadmin-inner.tap4fun.com"
KEY = "bcd84309-6f93-11f1-acba-0242ac1f0003"
WF = {"debug": 1295, "release": 1345}


def post(path, body):
    body = dict(body, accessKey=KEY)
    r = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), method="POST",
                               headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=60).read().decode("utf-8"))


def history(wf_id, limit=10):
    return post("/api/workflow-key/history", {"workflowId": wf_id, "page": 1, "limit": limit})["info"]["list"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch")
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--no-wait", action="store_true")
    a = ap.parse_args()
    wf_id = WF["release" if a.release else "debug"]
    if a.status or not a.branch:
        for h in history(wf_id):
            print(h["workflowExecuteHistoryId"], h["sign"], h["status"], h["commitId"][:11])
        return
    if "/" in a.branch:
        sys.exit("分支名含 '/'，镜像必挂；换个不带 '/' 的分支名")
    name = [w["name"] for w in post("/api/workflow-key/query", {"page": 1, "limit": 200})["info"]["list"]
            if w["id"] == wf_id][0]
    res = post("/api/workflow-key/execute", {"name": [name], "srcType": "branch", "srcTarget": a.branch,
                                             "executeParams": "", "executeImages": ""})
    hid = res["info"]["nameStatus"][0]["workflowExecuteHistoryId"]
    print("queued history", hid, flush=True)
    if a.no_wait:
        return
    while True:
        time.sleep(30)
        h = [x for x in history(wf_id, 20) if x["workflowExecuteHistoryId"] == hid]
        if not h:
            continue
        h = h[0]
        if h["status"] not in ("executing", "init", "waiting"):
            t = h["tasks"][0] if h["tasks"] else {}
            print(h["status"], h["sign"], h["commitId"], t.get("additionalInformation", ""), t.get("errorMessage", "")[:500])
            sys.exit(0 if h["status"] == "success" else 1)


if __name__ == "__main__":
    main()
