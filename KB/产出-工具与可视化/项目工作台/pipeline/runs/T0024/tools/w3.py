# -*- coding: utf-8 -*-
"""T0024 巡检小工具：closepops | ls | open <iid> | shot <path> | ev <expr> | click <path> [window]"""
import json, subprocess, sys, os, time, re
C = r"C:\x3-project\.agents\skills\DebugUtils\scripts\client.py"
P = r"C:\x3-project\.agents\skills\DebugUtils\project\probes\ui.py"
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
KEEP = {"UIMain", "UIHUDMapWidgets", "UIGMButton", "UITopResourcePanel", "UIResourceFly", "UIGuide"}
def run(args, exe=C):
    r = subprocess.run([sys.executable, exe] + args, capture_output=True, text=True, encoding="utf-8", env=ENV)
    return (r.stdout or "").strip() or (r.stderr or "").strip()
def ls():
    return run(["ls"], P)
def wins():
    o = ls(); line = next((l for l in o.splitlines() if l.startswith("windows:")), "")
    return [re.sub(r"\(.*?\)\*?$", "", w.strip()) for w in line[8:].split(">") if w.strip()], o
def hide(n):
    return run(["invoke", "--type", "UI.WndMgr", "--member", "Hide", "--kind", "call", "--args", json.dumps(n), "false", "--arg-types", "System.String", "System.Boolean"])
def closepops(keep_extra=()):
    keep = KEEP | set(keep_extra)
    for i in range(8):
        run(["invoke", "--type", "UI.WndMgr", "--member", "ClearPushes", "--kind", "call"])
        ws, _ = wins()
        tgt = [w for w in ws if w not in keep]
        if not tgt: return ws
        for w in tgt: hide(w)
        time.sleep(1.5)
    return wins()[0]
def ev(code):
    return run(["eval", "--code", code])
def shot(p):
    if os.path.exists(p): os.remove(p)
    run(["invoke", "--type", "UnityEngine.ScreenCapture", "--member", "CaptureScreenshot", "--kind", "call", "--args", p])
    for _ in range(20):
        time.sleep(0.5)
        if os.path.exists(p) and os.path.getsize(p) > 0: return p
    return None
if __name__ == "__main__":
    op = sys.argv[1]
    if op == "closepops": print(closepops(sys.argv[2:]))
    elif op == "ls": print(ls())
    elif op == "open":
        print(run(["invoke", "--type", "UI.UIHelper", "--member", "OpenActivityPanel", "--kind", "call", "--args", sys.argv[2], "false", "--arg-types", "System.Int64", "System.Boolean"])[:400])
    elif op == "shot": print(shot(sys.argv[2]))
    elif op == "ev": print(ev(sys.argv[2])[:3000])
    elif op == "hide": print(hide(sys.argv[2])[:300])
    elif op == "click":
        a = ["do", "--path", sys.argv[2]] + (["--window", sys.argv[3]] if len(sys.argv) > 3 else [])
        print(run(a, P)[:600])
