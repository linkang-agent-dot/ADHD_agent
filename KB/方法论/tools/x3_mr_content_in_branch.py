r"""X3：合进 A 分支的 MR，B 分支有没有（按内容判，不只按提交）。
例：「到 master 的 MR 里哪些 dev 没有」= python x3_mr_content_in_branch.py --target master --check dev --since 2026-10-01
判法：①MR 合并提交是 B 的祖先 = 有；②否则逐行比 MR 新增行是否出现在 B 同名文件里（节日改动常是两边各提一份 MR，提交号不同但内容相同）。
结果：ancestor / content-in-B（内容都在）/ partial（部分行不在，可能 B 后来又改过，要人看）/ missing（全不在）。
需要 GITLAB_TAP4FUN_TOKEN 环境变量；本地仓 C:\x3-project 会先 fetch 两个分支。
"""
import argparse, collections, json, os, subprocess, requests, urllib3
urllib3.disable_warnings()
ap = argparse.ArgumentParser()
ap.add_argument("--target", default="master"); ap.add_argument("--check", default="dev")
ap.add_argument("--since", required=True, help="合并时间下限 YYYY-MM-DD")
ap.add_argument("--repo", default=r"C:\x3-project"); ap.add_argument("--project", default="2859")
ap.add_argument("--grep", default="", help="只看标题含这些词的 MR，逗号分隔（如 万圣,节日,皮肤）")
a = ap.parse_args()
R = a.repo
def git(*x):
    p = subprocess.run(["git", "-C", R] + list(x), capture_output=True)
    return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None
subprocess.run(["git", "-C", R, "fetch", "-q", "origin", a.target, a.check], capture_output=True)
H = {"PRIVATE-TOKEN": os.environ["GITLAB_TAP4FUN_TOKEN"]}
B = "https://git.tap4fun.com/api/v4/projects/%s/merge_requests" % a.project
mrs = []
for p in range(1, 20):
    r = requests.get(B, headers=H, verify=False, params={"target_branch": a.target, "state": "merged", "per_page": 100,
                     "page": p, "updated_after": a.since + "T00:00:00Z", "order_by": "updated_at"}).json()
    if not isinstance(r, list) or not r: break
    mrs += [m for m in r if (m.get("merged_at") or "") >= a.since]
words = [w for w in a.grep.split(",") if w]
if words: mrs = [m for m in mrs if any(w in m["title"] for w in words)]
cache = {}
def lines_in(path):
    if path not in cache:
        t = git("show", "origin/%s:%s" % (a.check, path))
        cache[path] = None if t is None else set(l.rstrip("\r") for l in t.split("\n"))
    return cache[path]
stat = collections.Counter()
for m in sorted(mrs, key=lambda m: m["merged_at"]):
    sha = m.get("merge_commit_sha") or m.get("squash_commit_sha") or m.get("sha")
    if not sha or git("cat-file", "-e", sha) is None:
        st, tot, miss, files = "no-commit", 0, 0, []
    elif subprocess.run(["git", "-C", R, "merge-base", "--is-ancestor", sha, "origin/" + a.check]).returncode == 0:
        st, tot, miss, files = "ancestor", 0, 0, []
    else:
        base = git("rev-list", "--parents", "-n1", sha).split()[1]   # 合并提交按第一父算 MR 带来的改动
        tot = miss = 0; mc = collections.Counter(); cur = None
        for l in (git("diff", "--no-color", "-U0", base, sha) or "").split("\n"):
            if l.startswith("+++ "):
                cur = l[6:] if l.startswith("+++ b/") else None; continue
            if cur and l.startswith("+") and l[1:].strip():
                tot += 1; dl = lines_in(cur)
                if dl is None or l[1:].rstrip("\r") not in dl: miss += 1; mc[cur] += 1
        st = "content-in-" + a.check if tot and not miss else ("empty" if not tot else ("partial" if miss < tot else "missing"))
        files = mc.most_common(4)
    stat[st] += 1
    if st != "ancestor":
        print("%-16s !%d %s %s miss %d/%d | %s" % (st, m["iid"], m["merged_at"][5:16], m["author"]["username"], miss, tot, m["title"][:80]))
        for f, c in files: print("      %d  %s" % (c, f))
print(dict(stat))
