import argparse, json, os, subprocess, sys, time, urllib.request, ssl

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"

def run_grfal(args):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run([sys.executable, CALL_GRFAL] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    # Find last JSON object in stdout
    data = None
    idx = out.find("{")
    if idx != -1:
        try:
            data = json.loads(out[idx:])
        except Exception:
            for line in reversed(out.splitlines()):
                line = line.strip()
                if line.startswith("{"):
                    try:
                        data = json.loads(line)
                        break
                    except Exception:
                        pass
    return p.returncode, data, out, err

def download_file(url, dest):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
        with open(dest, "wb") as f:
            f.write(resp.read())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini")
    ap.add_argument("--num", type=int, default=2)
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    params = {
        "prompt": args.prompt,
        "model": args.model,
        "num_images": args.num,
        "aspect_ratio": args.aspect,
    }
    cmd = ["--tool", "generate_image", "--params", json.dumps(params, ensure_ascii=False)]
    for r in args.ref:
        cmd += ["--file", f"reference_images={r}"]

    rc, data, out, err = run_grfal(cmd)
    if not data:
        print("SUBMIT_PARSE_ERROR", rc, out[:500], err[:500], flush=True)
        sys.exit(1)

    task_id = data.get("task_id")
    print(f"SUBMITTED model={args.model} task_id={task_id}", flush=True)

    # Check if already completed inline
    result = data.get("result") if data.get("success") and data.get("result") else None
    t0 = time.time()
    while result is None and task_id:
        if time.time() - t0 > args.timeout:
            print(f"TIMEOUT task_id={task_id}", flush=True)
            sys.exit(2)
        time.sleep(5)
        rc2, d2, out2, err2 = run_grfal(["--check-task", task_id])
        if not d2:
            print("POLL_WARN", out2[:200], flush=True)
            continue
        status = d2.get("status")
        if d2.get("success") is True and d2.get("result"):
            result = d2["result"]
            break
        if status == "completed" and d2.get("result"):
            result = d2["result"]
            break
        if status == "failed" or (d2.get("success") is False and status not in ("pending", "running")):
            print("FAILED", json.dumps(d2, ensure_ascii=False)[:500], flush=True)
            sys.exit(3)
        prog = d2.get("progress") or status or "waiting"
        print(f"POLL {int(time.time()-t0)}s: {prog}", flush=True)

    urls = []
    if isinstance(result, list):
        urls = [u for u in result if isinstance(u, str)]
    elif isinstance(result, dict):
        for k in ("urls", "images", "result"):
            v = result.get(k)
            if isinstance(v, list):
                urls.extend([u for u in v if isinstance(u, str)])
            elif isinstance(v, str):
                urls.append(v)
    elif isinstance(result, str):
        urls = [result]

    if not urls:
        print("NO_URLS", json.dumps(result, ensure_ascii=False)[:500], flush=True)
        sys.exit(4)

    saved = []
    for i, u in enumerate(urls, 1):
        ext = ".png"
        low = u.split("?")[0].lower()
        if low.endswith(".jpg") or low.endswith(".jpeg"):
            ext = ".jpg"
        elif low.endswith(".webp"):
            ext = ".webp"
        dest = os.path.join(args.out_dir, f"{args.prefix}_{i}{ext}")
        download_file(u, dest)
        saved.append(dest)
        print(f"SAVED {dest} ({os.path.getsize(dest)} bytes)", flush=True)

    print("DONE_JSON:" + json.dumps({"task_id": task_id, "saved": saved}, ensure_ascii=False), flush=True)

if __name__ == "__main__":
    main()
