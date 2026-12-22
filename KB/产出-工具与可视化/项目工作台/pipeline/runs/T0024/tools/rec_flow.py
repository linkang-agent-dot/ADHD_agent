# -*- coding: utf-8 -*-
"""rec_flow.py <name> <title> <steps.json>  —— 录一条流程 MP4（右栏只写步骤与现象，不写结论）"""
import sys, os, json, time, subprocess
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_game_rec as rec, x3_review_rec as rr, w3
RUN = r"C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024"
GM = r"C:\ADHD_agent\KB\方法论\tools\x3_gm.py"
name, title, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
raw_dir = os.path.join(RUN, "rec_raw", name); raw_mp4 = os.path.join(RUN, "rec_raw", name + "_raw.mp4")
out = os.path.join(RUN, "shots", name + ".mp4"); log = []
def act(s):
    d = s.get("do")
    if d == "click": r = w3.run(["do", "--path", s["path"]] + (["--window", s["win"]] if s.get("win") else []), w3.P)
    elif d == "gm": r = subprocess.run([sys.executable, GM, "--sid", "3080", "--wait", "4", s["cmd"]], capture_output=True, text=True, encoding="utf-8").stdout
    elif d == "cgm": r = w3.run(["invoke-chain", "--type", "Singleton`1[[GMDebug.GMDebug, GameMainLogic]]", "--steps", "Instance:get", "DispatchGM:call:%s,false" % s["cmd"]])
    elif d == "open": r = w3.run(["invoke", "--type", "UI.UIHelper", "--member", "OpenActivityPanel", "--kind", "call", "--args", str(s["iid"]), "false", "--arg-types", "System.Int64", "System.Boolean"])
    elif d == "back": r = w3.run(["back"], w3.P)
    elif d == "hide": r = w3.hide(s["w"])
    elif d == "closepops": r = str(w3.closepops(s.get("keep", [])))
    elif d == "shot": r = str(w3.shot(os.path.join(RUN, "shots", s["name"] + ".png")))
    else: r = ""
    return (r or "")[:300]
try:
    print(rec.start(raw_dir, fps=30, width=540))
    m = rr.Marker()
    for s in spec:
        if s.get("state"): m.mark(s["state"], s.get("note", ""), verdict=None)
        r = act(s); log.append({"t": m.steps[-1]["t"] if m.steps else 0, "step": s, "ret": r})
        time.sleep(s.get("wait", 2.5))
finally:
    print(rec.stop())
print(rec.build(raw_dir, raw_mp4, fps=30))
print(rr.compose(raw_mp4, m.steps, out, title=title, rules=["右栏只记步骤与现象，结论见报告 unity_w3.md", "环境：Editor + 本地服 3080 · df c9c843af6e6"]))
json.dump(log, open(os.path.join(RUN, "rec_raw", name + "_actlog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
