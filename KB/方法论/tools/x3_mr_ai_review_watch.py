# -*- coding: utf-8 -*-
"""盯 X3 MR 上 pf-robot 的「AI 代码审查报告」（同一份会推到钉钉），新出现就打一行，供 leader Monitor 当事件流。
用法：python -X utf8 x3_mr_ai_review_watch.py [--author linkang] [--interval 60] [--since 2026-11-04T11:00:00+08:00] [--once]
- 只看 author 的 opened MR（任意目标分支），只报 pf-robot 的新评论；「✅ 无问题」报一行 OK，有问题报文件/行号/问题概要。
- 状态存 ~/.x3-mr-ai-review-watch.json（已报 note id），重启不重复报。
为什么：用户 11-04 要 leader 盯钉钉 kadmin/AI 审查并让对应窗口返工；钉钉群历史拉不到（dws 无 history），GitLab notes 是同源且可增量拉。
注意：AI 审查会误报（11-04 !4997「Price 均 0.99」是看错列），返工前 leader 先核实。"""
import argparse, json, os, re, sys, time, urllib.request, urllib.parse
API = "https://git.tap4fun.com/api/v4"; PROJ = urllib.parse.quote("x3/x3-project", safe="")
STATE = os.path.expanduser("~/.x3-mr-ai-review-watch.json")

def get(path):
    req = urllib.request.Request(API + path, headers={"PRIVATE-TOKEN": os.environ["GITLAB_TAP4FUN_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def summarize(body):
    if "无问题" in body[:200]:
        return "OK 无问题"
    items = []
    for m in re.finditer(r"文件[^`]*`([^`]+)`.*?行号[^`]*`([^`]+)`.*?问题概要[*：:\s]*([^\n]+)", body, re.S):
        items.append(f"{m.group(1).split('/')[-1]}:{m.group(2)} {m.group(3).strip()[:120]}")
    return "问题 " + (" || ".join(items) if items else re.sub(r"\s+", " ", body)[:300])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--author", default="linkang"); ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--since", default=None); ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    try:  # 11-14 盘满把 state 截成 0 字节→启动即崩；坏了当空集（靠 --since 防重放）
        seen = set(json.load(open(STATE, encoding="utf-8"))) if os.path.exists(STATE) else set()
    except ValueError:
        seen = set()
    first = not seen and a.since is None
    while True:
        try:
            mrs = get(f"/projects/{PROJ}/merge_requests?state=opened&author_username={a.author}&per_page=100")
            for mr in mrs:
                notes = get(f"/projects/{PROJ}/merge_requests/{mr['iid']}/notes?per_page=50&sort=desc")
                for n in notes:
                    if n.get("system") or n["author"]["username"] != "pf-robot" or "AI 代码审查报告" not in n["body"]:
                        continue
                    if n["id"] in seen or (a.since and n["created_at"] < a.since):
                        continue
                    seen.add(n["id"])
                    if not first:
                        print(f"!{mr['iid']} [{mr['source_branch']}] {n['created_at'][11:16]} {summarize(n['body'])}", flush=True)
            with open(STATE + ".tmp", "w", encoding="utf-8") as f:
                json.dump(sorted(seen), f)
            os.replace(STATE + ".tmp", STATE)
            first = False
        except Exception as e:  # 网络抖动不退出
            print(f"WATCH-ERR {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        if a.once:
            break
        time.sleep(a.interval)

if __name__ == "__main__":
    main()
