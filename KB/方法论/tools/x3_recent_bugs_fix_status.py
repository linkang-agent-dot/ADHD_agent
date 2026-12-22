"""近 N 天 X3NEW 缺陷单 + 各分支是否已有修复提交（leader 查「线上还有没有 BUG」用）。

用法: python -X utf8 x3_recent_bugs_fix_status.py [--days 3] [--branches origin/master origin/dev origin/dev_festival]
- Jira 认证同 memory reference_jira.md（linkang + API token，环境变量 JIRA_TOKEN 优先）。
- 按 commit message 里的 X3NEW-<号> grep 判定「有修复提交」；有提交≠线上已生效（还要热更/DLC，另查）。
- 只读：git fetch + Jira GET。
"""
import argparse, os, subprocess, requests

REPO = r"C:\x3-project"
TOKEN = os.environ.get("JIRA_TOKEN", "DXaUieFe4s2cgObnlH5RxSEX1GFvdx1NMm2NfI")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--branches", nargs="*", default=["origin/master", "origin/dev", "origin/dev_festival"])
    a = ap.parse_args()
    subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin"] + [b.split("/", 1)[1] for b in a.branches], check=False)
    jql = f"project=X3NEW AND created>=-{a.days}d ORDER BY created DESC"
    r = requests.get("https://jira.tap4fun.com/rest/api/2/search",
                     params={"jql": jql, "maxResults": 200,
                             "fields": "summary,status,assignee,created,customfield_10205,issuetype"},
                     auth=("linkang", TOKEN), timeout=30).json()
    print("单号\t创建\t状态\t经办\t级别\t" + "\t".join(b.split("/")[-1] for b in a.branches) + "\t标题")
    for i in r.get("issues", []):
        f = i["fields"]
        lv = f.get("customfield_10205")
        lv = lv.get("value", "") if isinstance(lv, dict) else (lv or "")
        if f["issuetype"]["name"] not in ("缺陷/故障", "Bug") and not lv:
            continue
        cnt = []
        for b in a.branches:
            out = subprocess.run(["git", "-C", REPO, "log", "--oneline", f"--grep={i['key']}\\b", "-E", b],
                                 capture_output=True, text=True, encoding="utf-8").stdout
            cnt.append(str(len([x for x in out.splitlines() if x.strip()])))
        print("\t".join([i["key"], f["created"][5:16], f["status"]["name"],
                         (f["assignee"] or {}).get("displayName", ""), lv] + cnt + [f["summary"][:60]]))


if __name__ == "__main__":
    main()
