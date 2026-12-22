import json, subprocess, sys, os, time, urllib.request, re
G = r"C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py"
OUT = r"C:/ADHD_agent/KB/产出-本地化与美术/X3/海妖皮肤/提亚马特_二期_20261016/视频_v1/_候选"
os.makedirs(OUT, exist_ok=True)
tasks = dict(a.split("=") for a in sys.argv[1:])
done = {}
t0 = time.time()
while len(done) < len(tasks) and time.time() - t0 < 3600:
    for name, tid in tasks.items():
        if name in done: continue
        r = subprocess.run([sys.executable, G, "--check-task", tid], capture_output=True, text=True, encoding="utf-8", errors="replace")
        s = r.stdout
        try: j = json.loads(s[s.index("{"):])
        except Exception: continue
        res = j.get("result")
        if j.get("success") and res:
            url = res if isinstance(res, str) else (res[0] if isinstance(res, list) else json.dumps(res))
            m = re.search(r"https?://\S+?\.mp4", url if isinstance(url, str) else "")
            url = m.group(0) if m else url
            dst = os.path.join(OUT, f"cand_{name}.mp4")
            urllib.request.urlretrieve(url, dst)
            done[name] = dst; print("DONE", name, tid, url, flush=True)
        elif j.get("status") == "failed" or (j.get("success") is False and j.get("error")):
            done[name] = "FAILED"; print("FAIL", name, tid, s[-600:], flush=True)
    time.sleep(30)
print(json.dumps(done, ensure_ascii=False, indent=1))
