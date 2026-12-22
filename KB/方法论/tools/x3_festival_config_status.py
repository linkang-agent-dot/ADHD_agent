# -*- coding: utf-8 -*-
"""X3 节日配置进度快照：某节日入口组（ActvGroup）在目标分支上已合了哪些活动 + 还在路上的 MR / 分支。
用途：排期 vs 实际配置对照（「配好了哪些、还缺哪些」）的取数底。只读。
用法：
  python x3_festival_config_status.py --group 149 --kw 万圣 [--branch dev_festival] [--since 2026-10-08]
输出：⑤组内仍挂旧节日 DK（--stale，默认 anniv）的图标/背景＝美术待出；①组内活动行（AO / ActvType / TC / 行名）②名字含关键字但没挂该组的行（常见漏挂组）
     ③目标分支上开着的 MR ④自 --since 起有提交、未合进目标分支、提交说明含关键字的远端分支
依赖：C:/x3-project 仓（先自动 fetch 目标分支），环境变量 GITLAB_TAP4FUN_TOKEN（查 MR）。
"""
import argparse, subprocess, json, os, sys, io, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser()
ap.add_argument("--group", required=True); ap.add_argument("--kw", required=True)
ap.add_argument("--branch", default="dev_festival"); ap.add_argument("--since", default="")
ap.add_argument("--repo", default="C:/x3-project")
ap.add_argument("--stale", default="anniv", help="上一个节日 DK 的关键字，挂着它的图 = 要出新美术")
a = ap.parse_args()
def git(*args):
    return subprocess.run(["git", "-C", a.repo, *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
subprocess.run(["git", "-C", a.repo, "fetch", "-q", "origin", a.branch], capture_output=True)
ref = "origin/" + a.branch
print("== %s tip: %s" % (ref, git("log", "-1", "--format=%h %ci", ref).strip()))
rows = [l.split("\t") for l in git("show", ref + ":gdconfig/tsv/ActvOnline__ActvOnline.tsv").split("\n")[6:] if l.strip()]
grp = [r for r in rows if len(r) > 38 and r[38] == a.group]
print("\n① 挂在组 %s 的活动 %d 行（AO / ActvType / TC / 行名）" % (a.group, len(grp)))
for r in sorted(grp, key=lambda r: int(r[0]) if r[0].isdigit() else 0):
    print("  %s\t%s\t%s\t%s" % (r[0], r[5], r[7], r[1][:80]))
miss = [r for r in rows if len(r) > 38 and a.kw in r[1] and r[38] != a.group]
print("\n② 名字含「%s」但没挂组 %s：%d 行" % (a.kw, a.group, len(miss)))
for r in miss:
    print("  %s\t%s\t组=%s\t%s" % (r[0], r[5], r[38] or "空", r[1][:80]))
print("\n⑤ 组内还挂着「%s」旧节日图的位置（= 美术待出 / 待换 DK）" % a.stale)
for r in sorted(grp, key=lambda r: int(r[0]) if r[0].isdigit() else 0):
    old = [c for c in (r[21], r[22]) if a.stale.lower() in c.lower()]
    if old:
        print("  %s\t%s\t%s" % (r[0], " / ".join(old), r[1][:60]))
tok = os.environ.get("GITLAB_TAP4FUN_TOKEN")
print("\n③ %s 上开着的 MR" % a.branch)
if tok:
    url = "https://git.tap4fun.com/api/v4/projects/2859/merge_requests?state=opened&per_page=100&target_branch=" + a.branch
    for m in json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"PRIVATE-TOKEN": tok}), timeout=60)):
        print("  !%s %s | %s | %s" % (m["iid"], m["source_branch"], m["title"][:90], m["updated_at"][:16]))
else:
    print("  （没有 GITLAB_TAP4FUN_TOKEN，跳过）")
print("\n④ 未合进 %s 且提交说明含「%s」的远端分支" % (a.branch, a.kw))
for line in git("for-each-ref", "--sort=-committerdate", "--format=%(refname:short) %(committerdate:short)", "refs/remotes/origin").split("\n")[:150]:
    if not line.strip(): continue
    br, d = line.split()
    if a.since and d < a.since: break
    n = git("rev-list", "--count", ref + ".." + br).strip()
    if n in ("", "0"): continue
    msgs = git("log", "--format=%s", ref + ".." + br, "-20")
    if a.kw in msgs:
        print("  %s %s +%s | %s" % (d, br, n, msgs.split("\n")[0][:90]))
