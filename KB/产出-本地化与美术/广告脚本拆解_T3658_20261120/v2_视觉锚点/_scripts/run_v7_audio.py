import concurrent.futures
import json
import os
import ssl
import subprocess
import sys
import urllib.request

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
V7 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final"
OUT_DIR = os.path.join(V7, "audio")
os.makedirs(OUT_DIR, exist_ok=True)

# 1 consistent English female voice (ElevenLabs Charlotte) across all 5 lines
VO_JOBS = [
    ("vo_01_plead", "[shivering, soft, pleading] Please... let me aboard."),
    ("vo_02_warn", "[breathless, terrified, urgent] You let the wrong one in!"),
    ("vo_03_door", "[calm, soft, gentle whisper] Don't let her in."),
    ("vo_04_beg", "[desperate, crying, frantic] Please—she's not me!"),
    ("vo_05_siren", "[cold, slow, chillingly sweet whisper] Thank you, Captain."),
]

SFX_JOBS = [
    ("sfx_rain_ocean_bed", "Heavy midnight storm rain pelting thick wooden ship glass window, creaking old timber hull, distant stormy ocean waves, atmospheric dark sea ambience", 30.0, True),
    ("sfx_glass_slam_sting", "Sharp wet human palm slamming hard onto thick glass window pane accompanied by a sudden tense dark horror sub-bass impact sting", 2.5, False),
    ("sfx_siren_morph", "Eerie underwater deep-sea sub-bass drone resonance with subtle wet slippery fish scales shifting and damp cold sinister breathing, dark cinematic sound design", 6.0, False),
    ("sfx_door_knock", "Two slow hollow muffled knocks on a thick heavy oak ship cabin door followed by a rattling iron latch", 2.5, False),
    ("sfx_door_open_boom", "Heavy thick riveted wooden cabin door slowly creaking wide open followed by a dramatic deep cinematic horror bass boom failure impact", 4.0, False),
    ("sfx_latch_unlock", "Heavy mechanical brass switch click followed by a solid iron ship door latch clanking open and heavy wooden door closing shut", 3.5, False),
    ("sfx_verify_chime", "Subtle medieval antique brass bell confirmation chime, short clean positive UI feedback sound", 1.5, False),
    ("sfx_alert_alarm", "Low urgent metallic ship warning klaxon pulse with tense dark heartbeat thump, short dramatic alert", 2.5, False),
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
    with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
        with open(dest, "wb") as f:
            f.write(resp.read())


def extract_url(data):
    if not isinstance(data, dict):
        return None
    res = data.get("result")
    if isinstance(res, str):
        return res
    if isinstance(res, list) and res and isinstance(res[0], str):
        return res[0]
    if isinstance(res, dict):
        for k in ("url", "audio_url", "result"):
            if isinstance(res.get(k), str):
                return res[k]
        if isinstance(res.get("urls"), list) and res["urls"]:
            return res["urls"][0]
    return None


def gen_vo(item):
    name, text = item
    dest = os.path.join(OUT_DIR, f"{name}.mp3")
    if os.path.exists(dest) and os.path.getsize(dest) > 2000:
        print(f"[{name}] SKIP exists", flush=True)
        return name, True, dest
    params = {
        "text": text,
        "model": "elevenlabs",
        "voice": "Charlotte",
    }
    rc, data, out, err = run_grfal(["--tool", "text_to_speech", "--params", json.dumps(params, ensure_ascii=False)])
    url = extract_url(data)
    if not url:
        print(f"[{name}] FAILED rc={rc} data={str(data)[:300]} out={out[:200]}", flush=True)
        return name, False, out[:200]
    ext = ".wav" if url.split("?")[0].lower().endswith(".wav") else ".mp3"
    dest = os.path.join(OUT_DIR, f"{name}{ext}")
    download_file(url, dest)
    print(f"[{name}] SAVED {dest} ({os.path.getsize(dest)} bytes)", flush=True)
    return name, True, dest


def gen_sfx(item):
    name, text, dur, loop = item
    dest = os.path.join(OUT_DIR, f"{name}.mp3")
    if os.path.exists(dest) and os.path.getsize(dest) > 2000:
        print(f"[{name}] SKIP exists", flush=True)
        return name, True, dest
    params = {
        "text": text,
        "duration_seconds": dur,
        "prompt_influence": 0.45,
        "loop": loop,
        "model": "elevenlabs",
    }
    rc, data, out, err = run_grfal(["--tool", "generate_sound_effect", "--params", json.dumps(params, ensure_ascii=False)])
    url = extract_url(data)
    if not url:
        print(f"[{name}] FAILED rc={rc} data={str(data)[:300]} out={out[:200]}", flush=True)
        return name, False, out[:200]
    ext = ".wav" if url.split("?")[0].lower().endswith(".wav") else ".mp3"
    dest = os.path.join(OUT_DIR, f"{name}{ext}")
    download_file(url, dest)
    print(f"[{name}] SAVED {dest} ({os.path.getsize(dest)} bytes)", flush=True)
    return name, True, dest


def main():
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(gen_vo, x) for x in VO_JOBS] + [ex.submit(gen_sfx, x) for x in SFX_JOBS]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    ok = [r for r in results if r[1]]
    bad = [r for r in results if not r[1]]
    print(f"AUDIO SUMMARY: {len(ok)}/{len(results)} succeeded, {len(bad)} failed", flush=True)
    for r in bad:
        print("FAILED_AUDIO:", r, flush=True)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
