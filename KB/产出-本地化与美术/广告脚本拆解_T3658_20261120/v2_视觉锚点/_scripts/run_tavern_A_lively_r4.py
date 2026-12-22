import concurrent.futures, json, os, ssl, subprocess, sys, time, urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
OUT_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
VID_DIR = os.path.join(OUT_ROOT, "videos")

A2 = os.path.join(OUT_ROOT, "A2_fireside_drenched.png")
A3 = os.path.join(OUT_ROOT, "A3_towel_1.png")
A4 = os.path.join(OUT_ROOT, "A4_cloak_1.png")
A5 = os.path.join(OUT_ROOT, "A5_iced_fail_1.png")
A6 = os.path.join(OUT_ROOT, "A6_mulled_wine_1.png")

STYLE_LOCK = (
    "STYLE LOCK: Maintain exact grounded AAA medieval-fantasy cinematic CG realism, exact silver-haired braided woman identity (F40) and diamond earring, "
    "exact warm crackling orange stone hearth fireplace on left, arched rain-streaked blue-night tavern window and oak barrels on right, flickering tallow candle on oak table. "
    "Big lively cinematic facial acting and natural energetic body movement! No morphing artifacts, no text, no subtitles, no UI overlays."
)
VOICE = "expressive, warm, lively young European female voice"

JOBS = [
    {
        "name": "tav_03_lively",
        "duration": 5,
        "refs": [A2, A3],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Lively expressive first-person shot inside the warm candlelit medieval tavern fireside booth bridging first frame to last frame. "
            "As a thick fluffy cream-white linen tavern towel is handed in from the foreground, the shivering drenched silver-haired woman's eyes light up wide with huge joyful surprise and a big radiant smile! "
            "She eagerly catches the towel with both hands, lifts it enthusiastically up over her wet silver hair, and vigorously rubs and ruffles her hair side-to-side drying herself energetically while laughing brightly with huge relief! "
            f"She exclaims happily in English with lively natural lip-sync ({VOICE}, excited, joyful, enthusiastic laugh): \"Oh yes! Thank you—you're amazing!\" "
            "Energetic towel rustling, joyful laugh, cozy crackling fireplace, muffled rain outside. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_04_lively",
        "duration": 5,
        "refs": [A3, A4],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Lively expressive first-person shot inside the warm candlelit medieval tavern fireside booth bridging first frame to last frame. "
            "As the plush deep-burgundy velvet medieval cloak with thick soft brown fur collar wraps warmly around her shoulders, her face bursts into sheer delight! "
            "She enthusiastically pulls the cozy fur collar tight around her shoulders, hugs herself happily with an ecstatic relieved shiver of warmth, tilts her head back smiling widely with eyes sparkling in the golden firelight, then beams straight at the viewer with a playful joyful grin! "
            f"She says excitedly in English with lively natural lip-sync ({VOICE}, delighted, cozy, bright cheerful warmth): \"Ahh, so warm! Oh, you're the best!\" "
            "Cozy velvet fabric swish, warm crackling stone hearth fire, distant rain. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_05_stormout",
        "duration": 5,
        "refs": [A4],
        "ref_types": "首帧图像",
        "prompt": (
            "Dramatic comedic first-person shot inside the warm candlelit medieval tavern fireside booth starting from the first frame. "
            "First, wrapped in her burgundy fur-trimmed cloak with a completely empty oak table in front of her (no mug yet), the silver-haired woman clasps her hands eagerly and smiles brightly asking in English: \"Something hot to drink, please?\" "
            "Then a hand quickly slides a heavily frosted metal tankard overflowing with ice cubes onto the table in front of her. "
            "Her jaw drops wide in hilarious shock and indignation—her brows furrow dramatically as she exclaims angrily in English "
            f"({VOICE}, dramatic, comical outrage, exasperated): \"Are you kidding?! That's freezing!\" "
            "In a dramatic comedic huff, she pushes herself right up off the leather booth bench, stands up briskly in her burgundy fur cloak, whips around away from the table with an angry glare, and marches swiftly toward the wooden tavern door in the back-right to storm out! "
            "Loud clink of icy tankard on wood, scraping chair/bench sound, dramatic footsteps heading for the door, crackling fireplace. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_06_lively",
        "duration": 5,
        "refs": [A5, A6],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Lively expressive first-person shot inside the warm candlelit medieval tavern fireside booth bridging first frame to last frame. "
            "Starting from her annoyed puffed-cheek frown, the frosted cold mug is swiftly swapped out as a warm hand presents an ornate antique brass goblet of hot spiced mulled wine with rich curling white steam rising in the firelight. "
            "Her frown instantly explodes into huge wide-eyed delight and a beaming happy smile! She eagerly reaches forward grabbing the warm steaming goblet with both hands, lifts it close to enjoy the spiced steam with a big joyful sigh, and grins warmly straight at the viewer! "
            f"She exclaims delightedly in English with lively natural lip-sync ({VOICE}, thrilled, bright joyful relief, warm chuckle): \"Mmm, hot wine! Okay... you're forgiven!\" "
            "Crisp brass goblet clink, cozy crackling hearth fire, warm cheerful reaction. " + STYLE_LOCK
        ),
    },
]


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


def run_one(job):
    name = job["name"]
    dest = os.path.join(VID_DIR, f"{name}.mp4")
    if os.path.exists(dest) and os.path.getsize(dest) > 50000:
        print(f"[{name}] SKIP exists", flush=True)
        return name, True, dest
    params = {
        "prompt": job["prompt"],
        "model": "seadance25",
        "ref_types": job["ref_types"],
        "aspect_ratio": "9:16",
        "duration": job["duration"],
        "resolution": "720p",
    }
    cmd = ["--tool", "generate_video", "--params", json.dumps(params, ensure_ascii=False)]
    for r in job["refs"]:
        cmd += ["--file", f"reference_images={r}"]
    rc, data, out, err = run_grfal(cmd)
    if not data:
        print(f"[{name}] SUBMIT_ERR rc={rc} out={out[:300]}", flush=True)
        return name, False, out[:200]
    task_id = data.get("task_id")
    print(f"[{name}] SUBMITTED task_id={task_id}", flush=True)
    result = data.get("result") if data.get("success") and data.get("result") else None
    t0 = time.time()
    while result is None and task_id:
        if time.time() - t0 > 900:
            return name, False, "timeout"
        time.sleep(8)
        rc2, d2, _, _ = run_grfal(["--check-task", task_id])
        if not d2:
            continue
        status = d2.get("status")
        if (d2.get("success") is True or status == "completed") and d2.get("result"):
            result = d2["result"]
            break
        if status == "failed" or (d2.get("success") is False and status not in ("pending", "running")):
            msg = json.dumps(d2, ensure_ascii=False)[:400]
            print(f"[{name}] FAILED: {msg}", flush=True)
            return name, False, msg
    url = result if isinstance(result, str) else (result[0] if isinstance(result, list) and result else (result.get("url") or result.get("video_url") if isinstance(result, dict) else None))
    if not url:
        return name, False, f"no_url: {str(result)[:200]}"
    download_file(url, dest)
    print(f"[{name}] SAVED {dest} ({os.path.getsize(dest)} bytes, {int(time.time()-t0)}s)", flush=True)
    return name, True, dest


if __name__ == "__main__":
    print("Starting 4 parallel Round-4 Lively Acting + Storm-Out Seedance 2.5 jobs...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_one, JOBS))
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"ROUND4 SUMMARY: {len(ok)}/{len(results)} succeeded", flush=True)
    for r in bad:
        print("FAILED_R4:", r, flush=True)
    sys.exit(0 if not bad else 1)
