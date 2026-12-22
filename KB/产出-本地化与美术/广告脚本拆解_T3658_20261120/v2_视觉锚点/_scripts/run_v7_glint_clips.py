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
F04B = os.path.join(V7, "04b_v7_隔断窗_第二人拍玻璃.png")
F02B = os.path.join(V7, "02b_v7_隔断窗_同证惊恐.png")

STYLE_LOCK = (
    "STYLE LOCK: Maintain exact grounded dark-fantasy cinematic CG realism, weathered oak and rain-streaked ship glass textures, "
    "stormy ocean atmosphere, warm amber lantern light, and exact character identity and deep ocean-teal shell-button coat throughout. "
    "No cartoon drift, no neon LED glow, no text, no subtitles, no UI overlays."
)

VOICE_DESC = "young adult woman with a clear, slightly husky natural English voice"

JOBS = [
    {
        "name": "clip_01_glint",
        "duration": 4,
        "refs": [F01],
        "ref_types": "首帧图像",
        "prompt": (
            "Stationary first-person shot inside a dark wooden Ark quarantine booth behind a rain-streaked ship glass barrier. "
            "Storm rain streams down the glass, dark ocean waves churn softly outside. "
            "The drenched woman in the deep ocean-teal coat finishes sliding silver coins and the damp pass into the brass tray, pulling her hand slightly back so the wet deep-ocean blue-green Siren scales at her left wrist cuff are clearly exposed. "
            "KEY VISUAL BEAT (0.8s-1.8s): As her wrist shifts beneath the swaying ship lantern, a vivid, unmistakable, physically-lit bright silver-aqua specular highlight sheen sweeps smoothly across the individual wet blue-green fish scales on her wrist cuff (like bright glistening wet metallic sheen sweeping cleanly across real iridescent scales, making the abnormal scales briefly flash and shimmer brightly to catch the viewer's eye, then settling back to wet dark teal). "
            f"Shivering softly in the rain, she looks straight into the camera through the glass and speaks clearly in English with accurate natural lip-sync ({VOICE_DESC}, shivering and pleading): "
            "\"Please... let me aboard.\" "
            "Natural muffled storm rain, coin clink, and crisp dialogue. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_02_glint",
        "duration": 4,
        "refs": [F02, F02],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Stationary first-person inspection shot inside the wooden quarantine booth. "
            "The viewer's two worn leather-gloved hands hold the aged parchment boarding pass ('ELARA' with sepia portrait and red conch wax seal) completely rock-steady and razor-sharp in the lower foreground. "
            "Behind the rain-streaked glass barrier, the drenched woman stands still holding intense calm eye contact while rain trickles down the glass. "
            "KEY VISUAL BEAT (1.0s-2.2s): As the overhead lantern light sways subtly, a prominent, unmistakable glossy silver-aqua specular light-sweep glides smoothly across the exposed patch of wet blue-green Siren scales peeking from her left sleeve cuff right above the pass — each individual wet scale catching a crisp bright iridescent shimmer flash in sequence across the wrist before fading back to wet dark ocean-teal. "
            "Keep the parchment pass, portrait, 'ELARA' text, and red wax seal 100% crisp and undistorted. Ambient rain and hull creak, no speech. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_04_glint",
        "duration": 4,
        "refs": [F04B],
        "ref_types": "首帧图像",
        "prompt": (
            "Sudden tense first-person viewpoint inside the wooden Ark quarantine booth. "
            "Outside the rain-streaked glass barrier, the drenched woman in the deep ocean-teal coat slams her right palm desperately against the wet glass pane, gasping in raw human terror as rainwater splashes around her hand, while her clean pale human left hand (ZERO scales on arm or wrist) shoves the damp parchment pass and coin onto the brass tray. "
            "KEY VISUAL BEAT (0.8s-2.0s): As she leans forward panting beneath the swaying lantern, a prominent, unmistakable glossy silver-aqua specular light-sweep glides cleanly down the exposed patch of wet blue-green Siren fish scales along the side of her neck inside her parted coat collar — every individual wet scale flashing with a crisp bright iridescent wet sheen in sequence so the abnormal neck scales immediately catch the viewer's eye, then settling back to wet dark teal. "
            "Both wrists and forearms remain 100% clean normal human skin. Natural sharp glass palm slap, panicked gasping breath, rain ambience. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_05_glint",
        "duration": 4,
        "refs": [F02B, F02B],
        "ref_types": "首帧图像,尾帧图像",
        "prompt": (
            "Stationary first-person inspection shot inside the wooden quarantine booth. "
            "Foreground leather-gloved hands hold the aged parchment boarding pass ('ELARA' with portrait and red conch seal) rock-steady and razor-sharp. "
            "Behind the rain-streaked glass barrier, the terrified woman presses both open palms desperately against the wet glass (clean pale human wrists, ZERO scales on wrists), "
            "and urgently shouts in English directly at the viewer with clear panicked lip-sync "
            f"({VOICE_DESC}, breathless and terrified): \"You let the wrong one in!\" "
            "KEY VISUAL BEAT (1.2s-2.3s): As she shouts and shifts her shoulders under the ship lantern, a crisp, noticeable glossy silver-aqua specular light-sweep flashes smoothly across the wet blue-green Siren scales peeking on the side of her neck inside her parted coat collar, making the wet scales glisten brightly in sequence before fading back to wet dark teal. "
            "Keep the 'ELARA' pass completely sharp and undistorted. " + STYLE_LOCK
        ),
    },
    {
        "name": "clip_09_glint",
        "duration": 4,
        "refs": [F04B],
        "ref_types": "首帧图像",
        "prompt": (
            "Urgent first-person viewpoint back at the rain-streaked ship quarantine glass window. "
            "Outside the wet glass, the drenched woman in the deep ocean-teal coat (clean pale human wrists, ZERO scales on arms or wrists) presses her right palm desperately on the glass, glancing fearfully toward the shut wooden cabin door on the left, eyes tearful, "
            f"begging directly at the viewer in English with clear emotional lip-sync ({VOICE_DESC}, desperate and crying): "
            "\"Please—she's not me!\" "
            "KEY VISUAL BEAT (1.4s-2.5s): Right as she pleads and tilts her neck beneath the swaying lantern light, a prominent, unmistakable bright silver-aqua specular light-sweep glides smoothly down the wet blue-green Siren scales peeking along the side of her neck inside her parted coat collar — catching a vivid, crisp iridescent wet sheen flash across the scales right before the viewer's right gloved hand moves toward the red brass gate switch. "
            "Heavy storm rain ambience, raw emotional speech. " + STYLE_LOCK
        ),
    },
]


def run_grfal(args):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run(
        [sys.executable, CALL_GRFAL] + args,
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
    )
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
    dest = os.path.join(OUT_DIR, f"{name}.mp4")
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
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        results = list(ex.map(run_one, JOBS))
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"GLINT SUMMARY: {len(ok)}/{len(results)} succeeded", flush=True)
    for r in bad:
        print("FAILED_GLINT:", r, flush=True)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
