"""x3_mr_wait_review_merge.py --iid <N> --sha <head sha> [--project-id 2859] [--minutes 90]
Poll MR: when pf-robot posts a review newer than the last pushed commit and it says no issues,
merge with sha lock.
☠ Pushing to an open MR does NOT re-trigger pf-robot; run `gitlab_mr.py close` + `reopen` after the push so a fresh review appears. Otherwise stop and report. Exit 0=merged, 2=review found issues, 3=timeout, 4=state changed."""
import json, os, sys, time, urllib.request, datetime, argparse

sys.stdout.reconfigure(encoding="utf-8")
TOKEN = os.environ["GITLAB_TAP4FUN_TOKEN"]
ap = argparse.ArgumentParser(); ap.add_argument("--iid", required=True); ap.add_argument("--sha", required=True)
ap.add_argument("--project-id", default="2859"); ap.add_argument("--minutes", type=int, default=90)
ap.add_argument("--keep-source", action="store_true", help="合并后保留源分支（长线分支如 feature/blackfriday-202611 必加）")
A = ap.parse_args()
BASE = "https://git.tap4fun.com/api/v4/projects/%s/merge_requests/%s" % (A.project_id, A.iid)
EXPECT_SHA = A.sha


def call(url, method="GET", data=None):
    req = urllib.request.Request(url, method=method, headers={"PRIVATE-TOKEN": TOKEN, "Content-Type": "application/json"},
                                 data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def log(*a):
    print(datetime.datetime.now().strftime("%H:%M:%S"), *a, flush=True)


deadline = time.time() + A.minutes * 60
while time.time() < deadline:
    try:
        mr = call(BASE)
        if mr["state"] != "opened":
            log("MR state =", mr["state"]); sys.exit(4)
        if mr["sha"] != EXPECT_SHA:
            log("head sha changed:", mr["sha"]); sys.exit(4)
        notes = call(BASE + "/notes?sort=asc&per_page=100")
        commit_note = max((n for n in notes if n["system"] and EXPECT_SHA[:8] in n["body"]), key=lambda n: n["created_at"], default=None)
        since = commit_note["created_at"] if commit_note else "0"
        reviews = [n for n in notes if n["author"]["username"] == "pf-robot" and "AI 代码审查报告" in n["body"] and n["created_at"] > since]
        if reviews:
            body = reviews[-1]["body"]
            head = body.split("---")[0]
            log("review:", head.replace("\n", " ")[:300])
            if "无问题" not in head:
                log("REVIEW HAS ISSUES, not merging"); print(body[:3000]); sys.exit(2)
            if mr["merge_status"] != "can_be_merged":
                log("merge_status =", mr["merge_status"], "- waiting"); time.sleep(60); continue
            res = call(BASE + "/merge", "PUT", {"sha": EXPECT_SHA, "should_remove_source_branch": not A.keep_source, "squash": False})
            log("MERGED state=", res.get("state"), "merge_commit=", res.get("merge_commit_sha"), "merged_at=", res.get("merged_at"))
            sys.exit(0 if res.get("state") == "merged" else 4)
        log("waiting for pf-robot review (since", since, ")")
    except Exception as e:
        log("error:", repr(e)[:200])
    time.sleep(60)
log("TIMEOUT"); sys.exit(3)
