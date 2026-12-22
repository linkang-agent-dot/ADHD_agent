import concurrent.futures, json, os, ssl, subprocess, sys, time, urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
OUT_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
VID_DIR = os.path.join(OUT_ROOT, "videos")
os.makedirs(VID_DIR, exist_ok=True)

A1 = os.path.join(OUT_ROOT, "A1_rain_window.png")
A2 = os.path.join(OUT_ROOT, "A2_fireside_drenched.png")
A3 = os.path.join(OUT_ROOT, "A3_towel_1.png")
A4 = os.path.join(OUT_ROOT, "A4_cloak_1.png")
A5 = os.path.join(OUT_ROOT, "A5_iced_fail_1.png")
A6 = os.path.join(OUT_ROOT, "A6_mulled_wine_1.png")
A7 = os.path.join(OUT_ROOT, "A7_whisper_1.png")
A7_EAR = os.path.join(OUT_ROOT, "A7_ear_whisper_1.png")

STYLE_LOCK = (
    "STYLE LOCK: Maintain exact grounded AAA dark-fantasy cinematic CG realism, exact silver-haired braided woman identity (F40) and diamond earring, "
    "exact flickering stone hearth fireplace on left, arched rain-streaked blue-night window and oak barrels on right, flickering tallow candle on oak table. "
    "No cartoon drift, no morphing artifacts, no text, no subtitles, no UI overlays."
)
VOICE = "warm, clear, slightly husky young European female voice"

JOBS = [
    {
        "name": "tav_01",
        "duration": 4,
        "refs": [A1],
        "ref_types": "首帧图像",
        "prompt": (
            "Stationary first-person POV from inside a dark medieval tavern looking through a rain-streaked diamond-pane leaded glass door into a torrential midnight storm. "
            "Rain streams down the wet glass while the drenched silver-haired woman outside taps her palm urgently against the glass, glancing fearfully once over her shoulder at the dark stormy cobblestone street, "
            f"then pleading directly into the camera in English with crisp natural lip-sync ({VOICE}, shivering and urgent): "
            "\"Please... open the door!\" "
            "Natural heavy pouring storm rain, knuckles tapping wet glass, warm candle flickering gently inside foreground. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_02",
        "duration": 4,
        "refs": [A2],
        "ref_types": "首帧图像",
        "prompt": (
            "Intimate stationary first-person POV inside a quiet late-night medieval tavern fireside booth. "
            "Crackling orange firelight from the left stone hearth flickers warmly across the drenched silver-haired woman sitting opposite across the candlelit oak table while blue rain pours down the arched tavern window behind her. "
            "Hugging her wet arms and shivering softly from the cold rain, she exhales a tiny shiver and speaks softly in English with natural lip-sync "
            f"({VOICE}, soft, breathless, slightly shivering): \"I'm completely drenched.\" "
            "Warm cozy crackling fireplace audio, muffled storm rain outside the leaded glass, gentle tallow candle flicker. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_03",
        "duration": 5,
        "refs": [A2, A3],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Smooth unbroken locked-off first-person shot inside the candlelit medieval tavern fireside booth transitioning seamlessly from first frame to last frame. "
            "A thick soft cream-white woven linen tavern towel is draped gently around the drenched silver-haired woman's shoulders as she lifts a corner of the warm cloth to pat and dry her damp silver hair beside the crackling stone hearth. "
            "Her shivering melts away into a gentle closed-eye smile of deep comfort as she sighs softly in English with natural lip-sync "
            f"({VOICE}, warm, deeply relieved and pleased): \"Ooh... you're good.\" "
            "Cozy fireplace crackle, soft linen fabric rustle, muted rain on the arched tavern window. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_04",
        "duration": 5,
        "refs": [A3, A4],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Smooth unbroken locked-off first-person shot inside the candlelit medieval tavern fireside booth transitioning seamlessly from first frame to last frame. "
            "As the linen towel is replaced by a plush deep-burgundy velvet medieval cloak with soft brown fur collar trim wrapped snugly around her shoulders, her silver hair is softly dried and her cheeks glow warm and rosy in the crackling orange hearth firelight. "
            "She holds the cozy fur collar gently near her collarbone, looks straight at the viewer with a radiant, playful teasing smile and speaks warmly in English with crisp lip-sync "
            f"({VOICE}, cozy, warm, softly teasing chuckle): \"Ahh, so warm... caught you.\" "
            "Soft velvet rustle, crackling stone hearth fire, distant midnight rain. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_05",
        "duration": 5,
        "refs": [A4, A5],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Smooth locked-off first-person shot inside the medieval tavern fireside booth bridging first frame to last frame. "
            "Wrapped in her burgundy fur-trimmed cloak, the silver-haired woman smiles politely asking in English: \"Something warm to drink, please?\" "
            "Then a hand places a cold frosted metal mug with ice cubes onto the wooden table in front of her. "
            "She looks down at the chilly drink with a funny, lighthearted pouting frown and playful sigh in English "
            f"({VOICE}, humorous lighthearted tone): \"Hey, that's freezing!\" "
            "Gentle fireplace crackle, soft cup clink on wood table. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_06",
        "duration": 5,
        "refs": [A5, A6],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Smooth unbroken locked-off first-person shot inside the candlelit medieval tavern fireside booth transitioning seamlessly from first frame to last frame. "
            "The frosted cold tankard is quickly swapped out as a warm hand from the lower-right presents an ornate antique brass goblet of hot spiced mulled wine with curling wisps of warm white steam rising in the golden firelight. "
            "Her cute pouting frown instantly melts into delight as she wraps both delicate hands warmly around the steaming goblet and smiles forgivingly in English with natural lip-sync "
            f"({VOICE}, soft, charmed, warm forgiving smile): \"Okay... you're forgiven.\" "
            "Gentle clink of brass goblet, cozy crackling hearth fire, muffled rain outside. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_07",
        "duration": 5,
        "refs": [A6, A7],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Smooth unbroken intimate first-person shot inside the candlelit medieval tavern fireside booth transitioning seamlessly from first frame to last frame. "
            "She gently sets the steaming brass goblet of mulled wine down beside the flickering tallow candle on the oak table, then wrapped in her warm fur-trimmed burgundy velvet cloak, leans smoothly forward closer across the table toward the viewer. "
            "Golden firelight from the left stone hearth dances warmly across her face and sparkling eyes as she gives an affectionate, captivating smile and speaks softly in English with crisp lip-sync "
            f"({VOICE}, soft, warm, intimate playful whisper): \"Forget the guest room... take me to yours.\" "
            "Crackling stone fireplace, soft muffled rain on the arched tavern window, warm cinematic intimacy. " + STYLE_LOCK
        ),
    },
    {
        "name": "tav_07_ear",
        "duration": 5,
        "refs": [A7_EAR],
        "ref_types": "首帧图像",
        "prompt": (
            "Intimate cinematic close-up inside the warm candlelit medieval tavern fireside booth. "
            "Wrapped snugly in her burgundy velvet fur-trimmed cloak, the silver-haired braided woman leans smoothly a touch closer beside the medieval tavern keeper's ear in the right foreground, "
            "her sparkling eyes glancing gently toward him as crackling orange firelight from the left stone hearth flickers softly across her cheek and hair while blue rain streams down the arched tavern window behind her. "
            f"She whispers warmly and softly right beside his ear in English with clear natural lip-sync ({VOICE}, soft, gentle, warm intimate whisper): "
            "\"Forget the guest room... take me to yours.\" "
            "She finishes with a tiny charmed, knowing smile as the hearth fire crackles gently and distant midnight rain patters on the window. " + STYLE_LOCK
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
        rc2, d2, out2, err2 = run_grfal(["--check-task", task_id])
        if not d2:
            continue
        status = d2.get("status")
        if d2.get("success") is True and d2.get("result"):
            result = d2["result"]
            break
        if status == "completed" and d2.get("result"):
            result = d2["result"]
            break
        if status == "failed" or (d2.get("success") is False and status not in ("pending", "running")):
            msg = json.dumps(d2, ensure_ascii=False)[:400]
            print(f"[{name}] FAILED: {msg}", flush=True)
            return name, False, msg
    url = result if isinstance(result, str) else (result[0] if isinstance(result, list) and result else None)
    if not url and isinstance(result, dict):
        url = result.get("url") or result.get("video_url") or result.get("result")
    if not url:
        return name, False, f"no_url: {str(result)[:200]}"
    download_file(url, dest)
    print(f"[{name}] SAVED {dest} ({os.path.getsize(dest)} bytes, {int(time.time()-t0)}s)", flush=True)
    return name, True, dest


def main():
    wanted = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    jobs = [j for j in JOBS if (not wanted or j["name"] in wanted)]
    print(f"Starting {len(jobs)} Seedance 2.5 Tavern-A jobs (max_workers=4)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_one, jobs))
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"TAVERN_A VIDEO SUMMARY: {len(ok)}/{len(results)} succeeded", flush=True)
    for r in bad:
        print("FAILED_TAV:", r, flush=True)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
