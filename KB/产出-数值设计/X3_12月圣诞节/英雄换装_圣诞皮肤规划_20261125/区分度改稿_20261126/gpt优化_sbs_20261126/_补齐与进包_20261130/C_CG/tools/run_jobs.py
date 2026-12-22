"""顺序单进程跑 GRFal 任务（一次一个，同步等待），下载结果到 job.out_dir。
用法: python run_jobs.py <jobs.json>   jobs=[{name,tool,params,files:{key:[paths]},out_dir,timeout}]
已有 out_dir/<name>_done.json 的任务跳过（不重复生成）。"""
import json, os, re, subprocess, sys, time, urllib.request, ssl
CALL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)
def dl(url, dst):
    ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=300, context=ctx) as r, open(dst, "wb") as f:
                f.write(r.read()); return True
        except Exception as e:
            log(f"  download retry {i}: {e}"); time.sleep(5)
    return False
jobs = json.load(open(sys.argv[1], encoding="utf-8"))
for j in jobs:
    od = j["out_dir"]; os.makedirs(od, exist_ok=True)
    done = os.path.join(od, j["name"] + "_done.json")
    if os.path.exists(done):
        log(f"skip {j['name']}"); continue
    cmd = [sys.executable, CALL, "--tool", j["tool"], "--params", json.dumps(j["params"], ensure_ascii=False),
           "--sync", "--timeout", str(j.get("timeout", 1200)), "--no-auth-interactive"]
    for k, ps in j.get("files", {}).items():
        for p in ps: cmd += ["--file", f"{k}={p}"]
    so = os.path.join(od, j["name"] + "_stdout.txt")
    t0 = time.time()
    if os.path.exists(so) and '"success": true' in open(so, encoding="utf-8").read():
        log(f"recover {j['name']} from saved stdout (no regeneration)")
        out = open(so, encoding="utf-8").read().split("---stderr---")[0]
    else:
        log(f"start {j['name']}")
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = r.stdout
        open(so, "w", encoding="utf-8").write(out + "\n---stderr---\n" + r.stderr[-4000:])
    urls = []
    for u in re.findall(r'https?://[^\s"\'\\]+', out):
        if re.search(r'\.(png|jpg|jpeg|webp|mp4|wav|mp3|m4a)(\?|$)', u, re.I) and u not in urls: urls.append(u)
    saved = []
    for i, u in enumerate(urls):
        ext = re.search(r'\.(png|jpg|jpeg|webp|mp4|wav|mp3|m4a)(\?|$)', u, re.I).group(1).lower()
        dst = os.path.join(od, f"{j['name']}_{i+1}.{ext}")
        if dl(u, dst): saved.append(dst)
    log(f"end {j['name']} {time.time()-t0:.0f}s saved={len(saved)}")
    if saved:
        json.dump({"name": j["name"], "urls": urls, "saved": saved, "params": j["params"], "files": j.get("files", {}),
                   "secs": round(time.time()-t0)}, open(done, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        log("  FAILED: " + out[-800:].replace("\n", " "))
log("ALL DONE")
