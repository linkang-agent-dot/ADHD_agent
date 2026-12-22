import json, subprocess, sys, os
W = os.path.dirname(os.path.abspath(__file__))
G = r"C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py"
D = r"C:/ADHD_agent/KB/产出-本地化与美术/X3/海妖皮肤/提亚马特_二期_20261016/设计稿_v3_加冕/"
H = D + "03_human_idle_v2.png"; B = D + "04_beast_idle_v2.png"
FF, TT = "首帧图像", "尾帧图像"
def rd(n): return open(os.path.join(W, n), encoding="utf-8").read().strip()
jobs = {
 "0": dict(prompt=rd("p0.txt")+"\n"+rd("locks_beast.txt"), imgs=[B,B], rt=f"{FF},{TT}", dur=5),
 "1": dict(prompt=rd("p1.txt")+"\n"+rd("locks_human.txt"), imgs=[H,H], rt=f"{FF},{TT}", dur=5),
 "2": dict(prompt=rd("p2.txt")+"\n"+rd("locks_human.txt"), imgs=[H,H], rt=f"{FF},{TT}", dur=10),
 "2act": dict(prompt=rd("p2act.txt")+chr(10)+rd("locks_human.txt"), imgs=[H,H], rt=f"{FF},{TT}", dur=5),
 "4": dict(prompt=rd("p4.txt")+chr(10)+rd("locks_human.txt"), imgs=[H,H], rt=f"{FF},{TT}", dur=5),
 "3": dict(prompt=rd("p3.txt")+"\n"+rd("locks_beast.txt"), imgs=[r"C:/ADHD_agent/KB/产出-本地化与美术/X3/海妖皮肤/提亚马特_二期_20261016/视频_v1/_候选/start_beast_entry_a.png", B], rt=f"{FF},{TT}", dur=10),
}
sel = sys.argv[1].split(","); tag = sys.argv[2]; skip = sys.argv[3] == "1"
model = sys.argv[4] if len(sys.argv) > 4 else "seadance"
out = {}
for k in sel:
    j = jobs[k]
    params = dict(prompt=j["prompt"], model=model, ref_types=j["rt"], aspect_ratio="1:1",
                  duration=j["dur"], resolution="1080p", skip_prompt_enhance=skip)
    cmd = [sys.executable, G, "--tool", "generate_video", "--params", json.dumps(params, ensure_ascii=False), "--submit-only"]
    for im in j["imgs"]: cmd += ["--file", "reference_images=" + im]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(k, tag, r.stdout[-800:], r.stderr[-400:])
    out[f"{k}_{tag}"] = r.stdout
json.dump(out, open(os.path.join(W, f"submit_{tag}_{sel[0]}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
