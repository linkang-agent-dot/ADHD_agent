# -*- coding: utf-8 -*-
"""新 BUG 钉钉通知（纯脚本，不调 LLM，零 token）。

每次运行：查 Jira 里「分配给我、未完成」的缺陷单，和上次快照比，
新出现的（新建 or 新转给我）用钉钉机器人单聊推给自己。首次运行只建快照不推。

用法:
  python jira_new_bug_dingtalk.py            # 正常跑（计划任务调用）
  python jira_new_bug_dingtalk.py --dry      # 只打印不发、不写快照
  python jira_new_bug_dingtalk.py --reseed   # 重建快照（不推）
依赖: ~/.jira-auth.json {"user","token"}；钉钉 CLI dws.exe（v1.0.x，已 `dws auth login --device` 登录）。
计划任务: X3NewBugDingTalk（工作日 9:00-21:00 每 30 分钟），见 memory reference_background_scheduled_tasks。
"""
import json, pathlib, subprocess, sys, datetime, io
import requests, urllib3
urllib3.disable_warnings()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HOME = pathlib.Path.home()
STATE = HOME / ".jira-new-bug-state.json"
LOG = HOME / ".jira-new-bug.log"
DWS = str(HOME / "bin" / "dws.exe")
ROBOT = "dingjmwomovvvles2xfc"
DING_USER = "6469094858846336"          # 林康 钉钉 userId（dws contact user get-self）
JQL = ("assignee=linkang AND statusCategory != Done AND project in (X3NEW, X2) "
       "ORDER BY created DESC")
BUG_TYPES = {"缺陷/故障", "BUG", "Bug"}
DRY, RESEED = "--dry" in sys.argv, "--reseed" in sys.argv


def log(msg):
    line = "%s %s" % (datetime.datetime.now().strftime("%m-%d %H:%M"), msg)
    print(line)
    if not DRY:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def fetch():
    a = json.loads((HOME / ".jira-auth.json").read_text(encoding="utf-8"))
    r = requests.get("https://jira.tap4fun.com/rest/api/2/search", auth=(a["user"], a["token"]), verify=False,
                     timeout=60, params={"jql": JQL, "maxResults": 300,
                                         "fields": "summary,status,issuetype,customfield_10205,created,reporter"})
    r.raise_for_status()
    out = {}
    for i in r.json()["issues"]:
        f = i["fields"]
        # JQL 里按中文 issuetype 过滤会报错，客户端筛（见 memory reference_jira）
        if f["issuetype"]["name"] not in BUG_TYPES and not f.get("customfield_10205"):
            continue
        out[i["key"]] = {"summary": f["summary"], "level": (f.get("customfield_10205") or {}).get("value") or "-",
                         "status": f["status"]["name"], "created": f["created"][:16].replace("T", " "),
                         "reporter": (f.get("reporter") or {}).get("displayName", "")}
    return out


def send(new):
    lines = ["**你有 %d 个新 BUG**" % len(new), ""]
    for k, v in new:
        lines.append("- **[%s](https://jira.tap4fun.com/browse/%s)** · %s级 · %s · 报告人 %s  \n  %s"
                     % (k, k, v["level"], v["status"], v["reporter"], v["summary"][:80]))
    text = "\n".join(lines)
    if DRY:
        print(text); return True
    p = subprocess.run([DWS, "chat", "message", "send-by-bot", "--robot-code", ROBOT, "--users", DING_USER,
                        "--title", "新 BUG ×%d" % len(new), "--text", text, "--format", "json"],
                       capture_output=True, timeout=120)
    ok = p.returncode == 0 and b'"success": true' in p.stdout
    if not ok:
        log("钉钉发送失败: %s %s" % (p.stdout[-300:], p.stderr[-300:]))
    return ok


def main():
    cur = fetch()
    if RESEED or not STATE.exists():
        if not DRY:
            STATE.write_text(json.dumps(sorted(cur), ensure_ascii=False), encoding="utf-8")
        log("建快照 %d 单（不推送）" % len(cur)); return
    seen = set(json.loads(STATE.read_text(encoding="utf-8")))
    new = sorted(((k, v) for k, v in cur.items() if k not in seen), key=lambda kv: kv[1]["created"], reverse=True)
    if new and not send(new):
        return  # 发失败不更新快照，下次重试
    if not DRY:
        # 快照 = 本次仍开着的单；已关的单移出，重新打开/再转给我会再提醒一次
        STATE.write_text(json.dumps(sorted(cur), ensure_ascii=False), encoding="utf-8")
    log("开着 %d 单，新 %d 单%s" % (len(cur), len(new), ("：" + ",".join(k for k, _ in new)) if new else ""))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log("运行失败: %r" % e)
        sys.exit(1)
