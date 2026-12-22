import json, os, ssl, subprocess, sys, time, urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
OUT_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
VID_DIR = os.path.join(OUT_ROOT, "videos")
A8 = os.path.join(OUT_ROOT, "A8_ear_whisper_v2_2.png")
DEST = os.path.join(VID_DIR, "tav_08_whisper_v2.mp4")

VOICE = "warm, clear, slightly husky young European female voice"
PROMPT = (
    "Warm cinematic close-up inside a cozy candlelit medieval tavern fireside booth, keeping the exact framing and facing direction from the first frame. "
    "Wrapped in her burgundy velvet fur-trimmed cloak with ruby brooch, the silver-haired braided woman leans gently closer beside the facing tavern keeper on the right edge of the frame. "
    "Warm orange firelight from the left stone hearth flickers softly across her cheek and silver braids while blue rain streams down the arched tavern window behind them. "
    f"With a gentle, playful, charmed smile, she whispers softly beside his ear in English with clear natural lip-sync ({VOICE}, soft, warm, friendly playful whisper): "
    "\"Forget the guest room... take me to yours.\" "
    "She finishes with a warm, smiling glance as the hearth fire crackles gently and distant midnight rain patters on the window. "
    "STYLE LOCK: Grounded AAA cinematic CG realism, exact F40 identity and diamond earring, no morphing, no text, no subtitles, no UI overlays."
)


def run_grfal(args):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run([sys.executable, CALL_GRFAL] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = (p.stdout or "").strip()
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
    return p.returncode, data, out, (p.stderr or "").strip()


def download_file(url, dest):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=180) as resp:
        with open(dest, "wb") as f:
            f.write(resp.read())


params = {
    "prompt": PROMPT,
    "model": "seadance25",
    "ref_types": "首帧图像",
    "aspect_ratio": "9:16",
    "duration": 5,
    "resolution": "720p",
}
rc, data, out, err = run_grfal([
    "--tool", "generate_video",
    "--params", json.dumps(params, ensure_ascii=False),
    "--file", f"reference_images={A8}",
])
if not data:
    print("SUBMIT_ERR:", rc, out[:400], err[:200], flush=True)
    sys.exit(1)

task_id = data.get("task_id")
print(f"[tav_08_whisper_v2] SUBMITTED task_id={task_id}", flush=True)
result = data.get("result") if data.get("success") and data.get("result") else None
t0 = time.time()
while result is None and task_id:
    if time.time() - t0 > 900:
        print("TIMEOUT", flush=True)
        sys.exit(1)
    time.sleep(8)
    rc2, d2, _, _ = run_grfal(["--check-task", task_id])
    if not d2:
        continue
    status = d2.get("status")
    if (d2.get("success") is True or status == "completed") and d2.get("result"):
        result = d2["result"]
        break
    if status == "failed" or (d2.get("success") is False and status not in ("pending", "running")):
        print("FAILED:", json.dumps(d2, ensure_ascii=False)[:400], flush=True)
        sys.exit(1)

url = result if isinstance(result, str) else (result[0] if isinstance(result, list) and result else (result.get("url") or result.get("video_url") if isinstance(result, dict) else None))
if not url:
    print("NO_URL:", str(result)[:300], flush=True)
    sys.exit(1)
download_file(url, DEST)
print(f"[tav_08_whisper_v2] SAVED {DEST} ({os.path.getsize(DEST)} bytes, {int(time.time()-t0)}s)", flush=True)
