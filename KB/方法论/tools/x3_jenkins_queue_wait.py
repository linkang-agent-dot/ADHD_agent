# -*- coding: utf-8 -*-
"""盯一个 Jenkins 队列项直到构建完成，打印结果 + 是否走新配置仓（FLOW=new）。

为什么要它（2026-10-10 实证）：jolt_verify.py 等 build 号有超时，dev_festival 的手动导表常被 dev/qa/master
自动导表插队（当天队列压了约 50 项），脚本超时退出 ≠ 没跑。拿它输出里的「队列项 <id>」交给本工具接着盯。

用法：python x3_jenkins_queue_wait.py <queue_id> [--job X3导配置] [--interval 60] [--max-min 360]
退出码：0=SUCCESS / 2=构建非 SUCCESS / 1=队列被取消或超时
Jenkins 地址与账号复用 test-env-prepare-x3/scripts/jenkins_api.py。
"""
import argparse, os, sys, time
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.expanduser("~/.claude/skills/test-env-prepare-x3/scripts"))
import jenkins_api as J  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queue_id", type=int)
    ap.add_argument("--job", default="X3导配置")
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--max-min", type=int, default=360)
    a = ap.parse_args()
    s = requests.Session(); s.auth = (J.JENKINS_USER, J.JENKINS_PASSWORD); U = J.JENKINS_URL
    deadline = time.time() + a.max_min * 60
    num = None
    while time.time() < deadline:
        try:
            q = s.get(f"{U}/queue/item/{a.queue_id}/api/json", timeout=30).json()
            if q.get("cancelled"):
                print("队列项已取消"); sys.exit(1)
            if q.get("executable"):
                num = q["executable"]["number"]; break
        except Exception as e:
            print("查询失败", e)
        time.sleep(a.interval)
    if not num:
        print("等 build 号超时"); sys.exit(1)
    print("build", num, flush=True)
    while time.time() < deadline:
        b = s.get(f"{U}/job/{a.job}/{num}/api/json?tree=result,building,actions[parameters[name,value]]", timeout=30).json()
        if not b["building"]:
            break
        time.sleep(a.interval)
    p = {x["name"]: x["value"] for act in b["actions"] if act and "parameters" in act for x in act["parameters"]}
    con = s.get(f"{U}/job/{a.job}/{num}/consoleText", timeout=60).text
    print("RESULT", b["result"], "| branch", p.get("branch"), "| config_source", p.get("config_source"),
          "| FLOW=new" if "FLOW=new" in con else "| ⚠️ console 无 FLOW=new")
    for l in con.splitlines():
        if "FLOW=" in l or "GDCONFIG_DIR" in l:
            print("  ", l.strip())
    sys.exit(0 if b["result"] == "SUCCESS" else 2)


if __name__ == "__main__":
    main()
