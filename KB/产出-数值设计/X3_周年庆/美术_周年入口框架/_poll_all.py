# -*- coding: utf-8 -*-
r"""把 _tasks.json 里的 13 个任务一次性轮询+下载到 _raw/。

单个任务用 x3-media 的 poll_grfal.py；这里只做「批量 + 汇总」。
poll_grfal.py 自带两个坑的处置（相对 URL 补 host / 完成态无 status 字段），别自己重写判据。
"""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

POLL = r"C:\Users\linkang\.claude\skills\x3-media\scripts\poll_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")


def main():
    tasks = json.load(open(os.path.join(BASE, "_tasks.json"), encoding="utf-8"))
    only = set(sys.argv[1:]) or None
    os.makedirs(RAW, exist_ok=True)
    res = {}
    for name, t in tasks.items():
        if only and name not in only:
            continue
        tid = t.get("task_id")
        if not tid:
            res[name] = "无 task_id"
            continue
        dst = "%s_raw.png" % name
        if os.path.exists(os.path.join(RAW, dst)):
            res[name] = "已存在，跳过"
            continue
        r = subprocess.run([sys.executable, POLL, tid, RAW, dst, "30"],
                           capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        tail = [x for x in out.strip().split("\n") if x.strip()][-1:] or [""]
        res[name] = ("✅ " if r.returncode == 0 else "🔴 rc=%d " % r.returncode) + tail[0][:110]
        print("  %-22s %s" % (name, res[name]), flush=True)
    ok = sum(1 for v in res.values() if v.startswith("✅") or "已存在" in v)
    print("\n完成 %d/%d" % (ok, len(res)))
    return 0 if ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
