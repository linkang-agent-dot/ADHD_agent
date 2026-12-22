# -*- coding: utf-8 -*-
"""gitlab_mr.py -- GitLab MR 建/改/查，**中文标题描述一次过**（不再撞 500）

背景：`curl --data-urlencode` 在 Windows 控制台发中文，编码链路不可控 → 服务端 hook
解析挂 → 返 `500 Internal Server Error`。这不是 GitLab 拒中文，也不是权限/参数问题。
2026-07-07 已定案（workflow_x3_protected_branch_mr §「500 根因终审」），但 2026-09-08
又有人（我）绕了 6 次、还误判成「MR 端点挂了 / 非 ASCII 触发 500」。本工具把正确姿势固化下来：

    JSON body 按 UTF-8 bytes 发送 + Content-Type: application/json; charset=utf-8

用法：
  # 建 MR（中文标题描述随便写）
  python gitlab_mr.py create --project x3 --source feature/xxx --target qa \
      --title "X3NEW-修某某" --desc-file d.md [--remove-source]

  # 改已开 MR 的标题/描述（补中文说明用这个）
  python gitlab_mr.py update --project x3 --iid 2071 --title "..." --desc-file d.md

  # 查 MR（含 has_conflicts / detailed_merge_status）
  python gitlab_mr.py show --project x3 --iid 2065
  python gitlab_mr.py list --project x3 [--source feature/xxx] [--state opened]

  # 关/重开 MR（「合并出问题」/详情页 500 时先 close 再 reopen；仍冲突就基于最新目标分支重提）
  python gitlab_mr.py close  --project x3 --iid 2699
  python gitlab_mr.py reopen --project x3 --iid 2699

project 可填别名 x3 / gdconfig，或直接填数字 id。

☠ 注意
  - **只用数字 project id 走 API**（别名在本文件里映射）。URL 编码路径 `x3%2Fx3-project`
    也能用，但没必要多一层不确定性。
  - token 取环境变量 `GITLAB_TAP4FUN_TOKEN`。
  - `--desc-file` 读 UTF-8 文件，比命令行传多行中文可靠得多，优先用它。
  - 建 MR 前先确认源分支干净：`git diff --stat <target> <source>` 只应有你的改动。
    若 diff 里混进 `ProtoGen/*.bytes` / `AllTableDataMd5.txt` / `VersionControl.cs`，
    说明分支误带了别人的 merge 提交 —— 重建分支只 cherry-pick 真改动，别去解冲突
    （那些是导表产物，一律不手合）。
"""
import argparse
import io
import json
import os
import sys
import urllib.error
import urllib.request

PROJECTS = {"x3": 2859, "x3-project": 2859, "gdconfig": 4454, "config": 4454}
API = "https://git.tap4fun.com/api/v4"


def _pid(v):
    if str(v).isdigit():
        return int(v)
    if v in PROJECTS:
        return PROJECTS[v]
    sys.exit("未知 project: %s（可用别名 %s，或直接给数字 id）"
             % (v, "/".join(sorted(set(PROJECTS)))))


def _token():
    t = os.environ.get("GITLAB_TAP4FUN_TOKEN")
    if not t:
        sys.exit("缺环境变量 GITLAB_TAP4FUN_TOKEN")
    return t


def _req(method, url, payload=None):
    """核心：UTF-8 bytes + charset=utf-8。别改成 form-data。"""
    data = None
    headers = {"PRIVATE-TOKEN": _token()}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        sys.exit("HTTP %s: %s" % (e.code, body[:300]))


def _desc(args):
    if getattr(args, "desc_file", None):
        with io.open(args.desc_file, encoding="utf-8") as f:
            return f.read()
    return getattr(args, "desc", None)


def _show(m):
    print("MR  !%s" % m["iid"])
    print("URL %s" % m["web_url"])
    print("    %s -> %s" % (m["source_branch"], m["target_branch"]))
    print("    state=%s | merge=%s | conflicts=%s"
          % (m["state"], m.get("detailed_merge_status") or m.get("merge_status"),
             m.get("has_conflicts")))
    print("    title: %s" % m["title"])


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("create", "update", "show", "list", "close", "reopen"):
        p = sub.add_parser(name)
        p.add_argument("--project", default="x3")
        if name in ("create", "update"):
            p.add_argument("--title")
            p.add_argument("--desc")
            p.add_argument("--desc-file")
        if name == "create":
            p.add_argument("--source", required=True)
            p.add_argument("--target", required=True)
            p.add_argument("--remove-source", action="store_true")
        if name in ("update", "show", "close", "reopen"):
            p.add_argument("--iid", required=True)
        if name == "list":
            p.add_argument("--source")
            p.add_argument("--state", default="opened")

    a = ap.parse_args()
    pid = _pid(a.project)
    base = "%s/projects/%d/merge_requests" % (API, pid)

    if a.cmd == "create":
        payload = {"source_branch": a.source, "target_branch": a.target}
        if a.title:
            payload["title"] = a.title
        d = _desc(a)
        if d:
            payload["description"] = d
        if a.remove_source:
            payload["remove_source_branch"] = True
        _show(_req("POST", base, payload))

    elif a.cmd == "update":
        payload = {}
        if a.title:
            payload["title"] = a.title
        d = _desc(a)
        if d:
            payload["description"] = d
        if not payload:
            sys.exit("update 至少要给 --title 或 --desc/--desc-file")
        _show(_req("PUT", "%s/%s" % (base, a.iid), payload))

    elif a.cmd in ("close", "reopen"):
        # MR 合并检查卡死时单条 GET 也会 500；close 一次通常就能刷出真实 has_conflicts
        _show(_req("PUT", "%s/%s" % (base, a.iid), {"state_event": a.cmd}))

    elif a.cmd == "show":
        _show(_req("GET", "%s/%s" % (base, a.iid)))

    else:
        url = "%s?state=%s&per_page=100" % (base, a.state)
        if a.source:
            url += "&source_branch=%s" % a.source
        rows = _req("GET", url)
        print("共 %d 个" % len(rows))
        for m in rows:
            print("  !%-5s %-45s -> %-15s %s"
                  % (m["iid"], m["source_branch"][:45], m["target_branch"],
                     m.get("detailed_merge_status") or m.get("merge_status")))


if __name__ == "__main__":
    main()
