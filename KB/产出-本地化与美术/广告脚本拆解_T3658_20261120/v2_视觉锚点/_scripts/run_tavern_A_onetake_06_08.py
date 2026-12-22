import json, os, ssl, subprocess, sys, time, urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
OUT_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
VID_DIR = os.path.join(OUT_ROOT, "videos")

A6 = os.path.join(OUT_ROOT, "A6_mulled_wine_1.png")
A8 = os.path.join(OUT_ROOT, "A8_ear_whisper_v2_2.png")
DEST = os.path.join(VID_DIR, "tav_06_08_one_take.mp4")

VOICE = "expressive, warm, lively young European female voice"
PROMPT = (
    "One single continuous unbroken cinematic shot inside the warm candlelit medieval tavern fireside booth smoothly bridging first frame to last frame with zero cuts. "
    "First, wrapping both hands eagerly around the ornate steaming brass goblet of hot spiced mulled wine, the silver-haired braided woman's eyes sparkle with huge delight and a radiant happy smile! "
    "She lifts the steaming goblet happily, enjoys the warm spiced aroma and takes a delighted sip while laughing softly in English "
    f"({VOICE}, thrilled, bright joyful relief): \"Mmm, hot wine! Okay... you're forgiven.\" "
    "Then, in one fluid uninterrupted motion as the camera pushes smoothly closer, she sets the brass goblet gently onto the oak table and leans warmly forward all the way across toward the facing tavern keeper on the right edge of the frame, "
    "giving his cheek a sweet brief affectionate peck before whispering softly right beside his ear with a sparkling playful smile "
    f"({VOICE}, soft, warm, charmed playful whisper): \"Forget the guest room... take me to yours.\" "
    "Warm crackling stone fireplace on the left, arched rain-streaked blue-night tavern window softly blurred behind them, flickering tallow candle, cozy romantic medieval tavern glow. "
    "STYLE LOCK: Grounded AAA cinematic CG realism, exact F40 identity, silver braids, diamond earring, burgundy fur-trimmed cloak and ruby brooch, no morphing, no text, no subtitles, no UI overlays."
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


# Try duration=8 first (ideal for hot wine reaction + continuous lean-in cheek kiss & whisper), fallback to 10 or 5
task_id = None
data = None
for dur in (8, 10, 5):
    params = {
        "prompt": PROMPT,
        "model": "seadance25",
        "ref_types": "首帧图像,尾帧图像",
        "aspect_ratio": "9:16",
        "duration": dur,
        "resolution": "720p",
    }
    rc, d, out, err = run_grfal([
        "--tool", "generate_video",
        "--params", json.dumps(params, ensure_ascii=False),
        "--file", f"reference_images={A6}",
        "--file", f"reference_images={A8}",
    ])
    if d and (d.get("task_id") or d.get("success")):
        data = d
        task_id = d.get("task_id")
        print(f"[tav_06_08_one_take] SUBMITTED dur={dur}s task_id={task_id}", flush=True)
        break
    print(f"[tav_06_08_one_take] dur={dur} rejected: {out[:250]}", flush=True)

if not data:
    sys.exit(1)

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
print(f"[tav_06_08_one_take] SAVED {DEST} ({os.path.getsize(DEST)} bytes, {int(time.time()-t0)}s)", flush=True)
