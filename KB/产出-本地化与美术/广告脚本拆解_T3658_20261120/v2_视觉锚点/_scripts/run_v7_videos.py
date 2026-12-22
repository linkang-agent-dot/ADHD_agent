import concurrent.futures
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
V7 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final"
OUT_DIR = os.path.join(V7, "videos")
os.makedirs(OUT_DIR, exist_ok=True)

F01 = os.path.join(V7, "01_v7_隔断窗_深海衣_袖口蓝绿鳞.png")
F02 = os.path.join(V7, "02_v7_隔断窗_旅人凭证.png")
F03B = os.path.join(V7, "03b_v7_隔断窗_空窗绿灯.png")
F04B = os.path.join(V7, "04b_v7_隔断窗_第二人拍玻璃.png")
F02B = os.path.join(V7, "02b_v7_隔断窗_同证惊恐.png")
F03 = os.path.join(V7, "03_v7_船内回眸首帧.png")
F04 = os.path.join(V7, "04_v7_船内海妖化尾帧.png")
F08 = os.path.join(V7, "08_v7_内舱紧闭门.png")
F10 = os.path.join(V7, "10_v7_CREW门开双海妖.png")

STYLE_LOCK = (
    "STYLE LOCK: Maintain exact grounded dark-fantasy cinematic CG realism, weathered oak and rain-streaked ship glass textures, "
    "stormy ocean atmosphere, warm amber lantern light, and exact character identity and deep ocean-teal shell-button coat throughout. "
    "No cartoon drift, no neon glow, no morphing artifacts, no extra text or UI overlays."
)

JOBS = [
    {
        "name": "clip_01",
        "duration": 4,
        "refs": [F01],
        "ref_types": "首帧图像",
        "prompt": (
            "First-person stationary viewpoint inside a dark wooden Ark quarantine booth behind a rain-streaked glass barrier. "
            "Rain streams continuously down the glass while stormy ocean waves churn softly in the distant dark fog. "
            "The drenched woman in the deep ocean-teal coat gently finishes sliding silver coins and the damp parchment pass into the brass tray through the bottom slot, "
            "briefly revealing the subtle wet deep-ocean blue-green Siren scales at her sleeve cuff before drawing her hand slightly back. "
            "She shivers slightly in the cold storm, looking up earnestly through the rain-streaked glass pleading to be let aboard, her lips parting softly to speak. "
            "Viewer's dark leather-gloved hands rest tensely in the lower foreground. Smooth steady camera, no cuts. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_02",
        "duration": 4,
        "refs": [F02, F02],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Stationary first-person inspection shot inside the wooden quarantine booth. "
            "The viewer's two worn leather-gloved hands hold the aged parchment boarding pass ('ELARA' with sepia portrait and red conch wax seal) completely rock-steady and clearly legible in the lower foreground with only minimal natural breathing motion. "
            "Behind the rain-streaked glass barrier, rain trickles steadily down the pane and stormy waves roll softly in the background bokeh; "
            "the drenched woman stands calm and still, blinking once and holding steady intense eye contact while waiting for clearance. "
            "Keep the parchment pass, portrait, 'ELARA' text, and wax seal crisp and completely undistorted. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_03_t1",
        "duration": 5,
        "refs": [F01, F03B],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Stationary first-person camera inside the wooden Ark quarantine booth transitioning smoothly from the first frame to the last frame. "
            "The viewer's right leather-gloved hand reaches over to press the vintage brass gate switch on the right side of the oak counter, "
            "and its indicator lamp switches sharply from red to glowing green while the coins and pass are cleared from the brass tray. "
            "Behind the rain-streaked glass barrier, the drenched woman in the deep ocean-teal coat lowers her head in relief, turns left, walks quickly through the warm-lit wooden Ark cabin doorway on the back-left, and pulls the heavy wooden door shut behind her. "
            "By the end, the wooden cabin door is firmly closed, the brass tray is empty, the right switch glows green, and the rain-streaked glass window looks out onto the empty stormy ocean deck. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_03_t2",
        "duration": 5,
        "refs": [F01, F03B],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Fixed first-person camera behind the rain-streaked wooden quarantine barrier, smoothly bridging start frame to end frame. "
            "The viewer's gloved right hand clicks the brass toggle switch on the counter right, flipping the small indicator light from red to green; the brass tray empties. "
            "Outside the wet glass, the woman in the dark ocean-teal shell-button coat turns swiftly to her right (screen left), steps into the warm lantern-lit Ark doorway, and shuts the heavy wooden cabin door completely closed behind her, leaving an empty rainy glass window and stormy sea outside. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_04",
        "duration": 4,
        "refs": [F04B],
        "ref_types": "首帧图像",
        "prompt": (
            "Sudden tense first-person viewpoint inside the wooden Ark quarantine booth. "
            "Outside the rain-streaked glass barrier, the drenched woman in the deep ocean-teal coat slams her right palm desperately against the wet glass pane, "
            "breathing hard in sheer human terror as rainwater splashes around her hand. "
            "Her clean pale left hand (no scales on arm or wrist) urgently shoves the damp parchment pass and coin forward on the brass tray while her eyes dart wildly in panic; "
            "the subtle patch of wet deep-ocean blue-green scales along the side of her neck peeks naturally inside her parted coat collar as she gasps. "
            "Viewer's gloved hands jerk slightly in surprise on the rough oak counter. Stationary camera with tiny handheld jolt on the glass slam. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_05",
        "duration": 4,
        "refs": [F02B, F02B],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Stationary first-person inspection shot inside the wooden quarantine booth. "
            "In the lower foreground, the viewer's leather-gloved hands hold the aged parchment boarding pass ('ELARA' with sepia portrait and red conch wax seal) completely rock-steady and sharp. "
            "Behind the rain-streaked glass barrier, the panicked woman presses both open palms desperately against the wet glass, shouting an urgent terrified warning with trembling jaw and frantic eyes, "
            "while subtle wet deep-ocean blue-green scales remain visible inside her parted collar along her neck (wrists stay completely clean human skin). "
            "Rain streams steadily down the glass. Keep the 'ELARA' pass crisp and undistorted. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_06_07_t1",
        "duration": 6,
        "refs": [F03, F04],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Single unbroken locked-off surveillance-style shot inside the dim timber Ark ship corridor outside the riveted 'CREW ONLY' oak door, smoothly transitioning from start frame to end frame with zero cuts or blackouts. "
            "0-2 seconds: The woman in the wet deep ocean-teal shell-button coat stands facing the 'CREW ONLY' door with her right hand resting on the wood; sensing being watched, she slowly turns her head and shoulders back over her right shoulder toward the camera, initially looking 100% human. "
            "2-6 seconds: As her gaze locks onto the camera, her gentle human expression freezes into a chilling, predatory Siren smirk; her eyes smoothly transform into pale sea-aqua vertical slit pupils, "
            "wet iridescent deep-ocean blue-green and sapphire-teal scales ripple organically across her pale cheek, jawline, and neck alongside dark wet gill slits that subtly flare and breathe, "
            "while her right hand resting on the 'CREW ONLY' wood door seamlessly transforms into a wet blue-green scaled Siren hand with dark translucent webbing and sharp dark claws gripping the oak door. "
            "Exact same camera angle, lighting, lantern glow, and dark coat throughout. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_06_07_t2",
        "duration": 6,
        "refs": [F03, F04],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Continuous seamless single-take dark-fantasy transformation inside the dimly lit wooden Ark corridor beside the riveted 'CREW ONLY' door, strictly matching first frame and last frame. "
            "The woman in the deep ocean-teal maritime coat turns calmly back over her shoulder toward the viewer. "
            "Mid-turn, her human disguise peels away organically: her irises narrow into pale glowing-free sea-aqua vertical slits, a cold knowing smile curves her lips, "
            "wet iridescent ocean-teal fish scales and narrow damp gill slits emerge naturally across her cheek and neck skin, and her right hand pressed against the riveted oak door morphs into a scaled, webbed, clawed Siren hand. "
            "Locked-off dim lantern-lit hallway, subtle swaying lantern shadow, realistic cinema VFX. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_08",
        "duration": 4,
        "refs": [F08],
        "ref_types": "首帧图像",
        "prompt": (
            "Tense first-person POV facing the heavy closed riveted oak cabin door marked 'CREW ONLY' inside the dark wooden ship booth. "
            "The viewer's two worn dark-brown leather-gloved hands are raised defensively in front of the camera, trembling slightly with tension. "
            "The heavy oak door vibrates and rattles twice from a soft, eerie knock from the other side while the brass latch shudders subtly, "
            "and warm amber lantern light flickers dimly across the dark wet wood grain. Tight claustrophobic suspense, no door opening yet. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_09",
        "duration": 4,
        "refs": [F04B],
        "ref_types": "首帧图像",
        "prompt": (
            "Urgent first-person viewpoint back at the rain-streaked ship quarantine glass window. "
            "Outside the wet glass, the drenched woman in the deep ocean-teal coat (clean pale human wrists, subtle wet ocean-teal scales peeking on the side of her neck inside her coat collar) "
            "presses her right hand frantically on the glass, eyes brimming with desperate tears as she begs urgently, glancing fearfully toward the closed wooden cabin door on the left as if warning about the monster inside. "
            "Near the end of the clip, the viewer's right leather-gloved hand moves toward the red brass gate switch on the right counter. Rain streaks steadily down the glass. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_10_t1",
        "duration": 4,
        "refs": [F08, F10],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Chilling single-take horror climax transitioning seamlessly from the closed riveted 'CREW ONLY' oak door to the door pushed wide open. "
            "The viewer's raised leather-gloved hands recoil slightly in shock as the heavy iron latch gives way and the 'CREW ONLY' wooden door slowly swings wide open inward, "
            "pushed from the hallway by a wet iridescent deep-ocean blue-green scaled webbed clawed Siren hand gripping the door edge. "
            "Through the open doorway, warm flickering lantern light reveals BOTH identical Sirens in wet deep ocean-teal shell-button coats standing side-by-side and stepping purposefully forward into the checkpoint booth, "
            "both bearing matching pale sea-aqua vertical slit eyes, wet ocean-teal cheek and neck scales, dark wet gills, and cold terrifying knowing smiles. "
            "Unbroken camera, subtle tense handheld push, dark cinematic horror realism. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_10_t2",
        "duration": 4,
        "refs": [F08, F10],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Unbroken first-person horror reveal bridging start frame (closed 'CREW ONLY' oak door with raised gloved hands) to end frame (open door with twin Sirens entering). "
            "A wet ocean-teal scaled clawed webbed hand wraps around the edge of the riveted 'CREW ONLY' door and pushes it wide open into the booth. "
            "Two identical Sirens wearing matching drenched deep ocean-teal maritime coats step forward together from the dim lantern-lit hallway into the room, "
            "staring straight at the camera with identical cold smiles, pale aqua slit pupils, and wet iridescent blue-green scales glistening on their cheeks and necks. "
            "Viewer's gloved hands pull back in dread. Grounded dark-fantasy cinema realism. " + STYLE_LOCK
        ),
    },
]


def run_grfal(args):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run(
        [sys.executable, CALL_GRFAL] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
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
    with urllib.request.urlopen(req, context=ctx, timeout=180) as resp:
        with open(dest, "wb") as f:
            f.write(resp.read())


def run_one(job):
    name = job["name"]
    dest = os.path.join(OUT_DIR, f"{name}.mp4")
    if os.path.exists(dest) and os.path.getsize(dest) > 50000:
        print(f"[{name}] SKIP already exists ({os.path.getsize(dest)} bytes)", flush=True)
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
        print(f"[{name}] SUBMIT_ERR rc={rc} out={out[:300]} err={err[:300]}", flush=True)
        return name, False, f"submit_err: {out[:200]}"

    task_id = data.get("task_id")
    print(f"[{name}] SUBMITTED task_id={task_id}", flush=True)

    result = data.get("result") if data.get("success") and data.get("result") else None
    t0 = time.time()
    while result is None and task_id:
        if time.time() - t0 > 900:
            print(f"[{name}] TIMEOUT task_id={task_id}", flush=True)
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
        if int(time.time() - t0) % 24 < 9:
            print(f"[{name}] POLL {int(time.time()-t0)}s: {d2.get('progress') or status}", flush=True)

    url = None
    if isinstance(result, str):
        url = result
    elif isinstance(result, list) and result:
        url = result[0]
    elif isinstance(result, dict):
        for k in ("url", "video_url", "result"):
            if isinstance(result.get(k), str):
                url = result[k]
                break
        if not url and isinstance(result.get("urls"), list) and result["urls"]:
            url = result["urls"][0]

    if not url:
        print(f"[{name}] NO_URL: {str(result)[:300]}", flush=True)
        return name, False, "no_url"

    download_file(url, dest)
    sz = os.path.getsize(dest)
    print(f"[{name}] SAVED {dest} ({sz} bytes, {int(time.time()-t0)}s)", flush=True)
    return name, True, dest


def main():
    wanted = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    jobs = [j for j in JOBS if (not wanted or j["name"] in wanted)]
    print(f"Starting {len(jobs)} Seedance 2.5 jobs (max_workers=4)...", flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run_one, j) for j in jobs]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY: {len(ok)}/{len(results)} succeeded, {len(bad)} failed", flush=True)
    for r in bad:
        print("FAILED_JOB:", r, flush=True)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
