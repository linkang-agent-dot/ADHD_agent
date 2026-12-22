# -*- coding: utf-8 -*-
"""验收小工具：gm <cmd...> | shot <name> | ev <expr> | click <x> <y>（DebugUtils client.py 包装）"""
import json, subprocess, sys, os, time
C = r"C:\x3-project\.agents\skills\DebugUtils\scripts\client.py"
SD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
os.makedirs(SD, exist_ok=True)
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")

def run(args):
    r = subprocess.run([sys.executable, C] + args, capture_output=True, text=True, encoding="utf-8", env=ENV)
    return r.stdout.strip() or r.stderr.strip()

def gm(cmd):
    return run(["invoke-chain", "--type", "Singleton`1[[GMDebug.GMDebug, GameMainLogic]]",
                "--steps", "Instance:get", f"DispatchGM:call:{cmd},false"])

if __name__ == "__main__":
    op = sys.argv[1]
    if op == "gm":
        print(gm(" ".join(sys.argv[2:]))[:300])
    elif op == "shot":
        p = os.path.join(SD, sys.argv[2] + ".png")
        print(run(["invoke", "--type", "UnityEngine.ScreenCapture", "--member", "CaptureScreenshot", "--kind", "call", "--args", p])[:200])
        time.sleep(1.5)
        print(p, os.path.exists(p))
    elif op == "clear":
        # 清掉主城上方的奖励/对白/弹窗，直到焦点回到 UIMain（最多 N 轮）
        P = r"C:\x3-project\.agents\skills\DebugUtils\project\probes\ui.py"
        PRI = ["Root/Btn/CollectBtn", "Root/Btn/SureBtn", "Root/Animation/Btn/SureBtn", "Root/BG/Close",
               "Root/Return", "Animation/btn_close", "Root/UIMask", "Root/BtnClose", "Root/Btn/BtnClose", "content/mask"]
        for i in range(int(sys.argv[2]) if len(sys.argv) > 2 else 15):
            o = subprocess.run([sys.executable, P, "ls"], capture_output=True, text=True, encoding="utf-8", env=ENV).stdout
            foc = next((l.split()[1] for l in o.splitlines() if l.startswith("focus:")), "")
            if foc in ("UIMain", ""):
                print("focus", foc); break
            oks = [l.strip()[5:].split("  ")[0].strip() for l in o.splitlines() if l.strip().startswith("[ok]")]
            tgt = next((p for p in PRI if p in oks), None) or next((p for p in oks if p.lower().endswith(("close", "btnclose", "return"))), None)
            print(i, foc, "->", tgt)
            if tgt:
                subprocess.run([sys.executable, P, "do", "--path", tgt, "--window", foc], capture_output=True, env=ENV)
            else:
                subprocess.run([sys.executable, P, "back"], capture_output=True, env=ENV)
            time.sleep(2.5)
    elif op == "ev":
        out = run(["eval", "--code", sys.argv[2]])
        try:
            j = json.loads(out); print(json.dumps(j.get("result"), ensure_ascii=False)[:3000] if j.get("ok") else out[:600])
        except Exception:
            print(out[:600])
