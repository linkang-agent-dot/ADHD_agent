r"""查某条分支（如正式包分支 audit-YYYY-MM-DD / master / dev）有没有包含指定 MR 或提交的**内容**。

为什么要按内容查：df 上合的 MR 经常是另开「合集 MR」搬进 dev 的，提交号对不上，
用 compare 判断会显示「缺」，其实内容已经进去了（11-19 黑五 audit 分支实测）。
判法：先看提交是不是祖先；不是的话，逐个文件比 blob；blob 不同的 tsv，再看 MR 的新增行是否都在、删除行是否都已不在。

用法：
  python -X utf8 x3_branch_has_mr_content.py audit-2026-11-18 --mr 5844 5848 5856 --sha 62cc9503b9f
需要环境变量 GITLAB_TAP4FUN_TOKEN。项目 2859（x3-project）。
"""
import argparse, json, os, urllib.parse, urllib.request

API = "https://git.tap4fun.com/api/v4/projects/2859/"


def g(u, raw=False):
    r = urllib.request.Request(API + u, headers={"PRIVATE-TOKEN": os.environ["GITLAB_TAP4FUN_TOKEN"]})
    d = urllib.request.urlopen(r, timeout=180).read()
    return d.decode("utf-8") if raw else json.loads(d)


def q(s):
    return urllib.parse.quote(s, safe="")


def blob(path, ref):
    try:
        return g(f"repository/files/{q(path)}?ref={q(ref)}")["blob_id"]
    except Exception:
        return None


def check(branch, label, sha, changes):
    missing = len(g(f"repository/compare?from={q(branch)}&to={sha}&straight=true")["commits"])
    if missing == 0:
        print(f"✅ {label}: 提交已是 {branch} 的祖先")
        return
    bad = []
    for c in changes:
        p = c["new_path"]
        src = blob(p, sha)
        if src is not None and src == blob(p, branch):
            continue
        if p.endswith(".tsv") and c.get("diff"):
            lines = c["diff"].splitlines()
            add = [l[1:] for l in lines if l.startswith("+") and not l.startswith("+++")]
            rem = [l[1:] for l in lines if l.startswith("-") and not l.startswith("---")]
            have = set(g(f"repository/files/{q(p)}/raw?ref={q(branch)}", raw=True).splitlines())
            if all(a in have for a in add) and not any(r in have for r in rem if r not in add):
                continue
        bad.append(p)
    if bad:
        print(f"❌ {label}: 提交不在 {branch}，且以下文件内容对不上：")
        for p in bad:
            print("   -", p)
    else:
        print(f"✅ {label}: 提交号不在 {branch}，但内容逐文件一致（多半是经合集 MR 搬进去的）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("branch")
    ap.add_argument("--mr", nargs="*", type=int, default=[])
    ap.add_argument("--sha", nargs="*", default=[])
    a = ap.parse_args()
    for i in a.mr:
        m = g(f"merge_requests/{i}")
        sha = m.get("merge_commit_sha") or m.get("squash_commit_sha") or m["sha"]
        check(a.branch, f"!{i} {m['title'][:40]}", sha, g(f"merge_requests/{i}/changes")["changes"])
    for s in a.sha:
        check(a.branch, s, s, g(f"repository/commits/{s}/diff"))


if __name__ == "__main__":
    main()
