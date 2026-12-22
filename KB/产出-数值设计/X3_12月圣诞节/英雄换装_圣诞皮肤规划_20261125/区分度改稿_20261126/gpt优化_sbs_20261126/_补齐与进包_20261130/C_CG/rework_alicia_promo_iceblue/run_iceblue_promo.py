import importlib.util
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont

os.environ.pop("GRFAL_COOKIE", None)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
POLL_MOD_PATH = Path(r"C:\Users\linkang\.agents\skills\x3-media\scripts\poll_grfal.py")
spec = importlib.util.spec_from_file_location("pg", POLL_MOD_PATH)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)
pg.GRFAL = CALL_GRFAL

CCG = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\C_CG")
OUT = CCG / "rework_alicia_promo_iceblue"
OUT.mkdir(parents=True, exist_ok=True)

REF = (CCG / "keyframes" / "A_promo_start" / "A_promo_start_2.png").as_posix()
assert Path(REF).exists(), REF

PROMPT = (
    "10-second hero promo trailer for a game skin, vertical 9:16, @Image 1 is the first frame. Three dynamic cuts: "
    "Shot 1 (0-3.5s): low-angle slow cinematic push-in, she stands majestically at the top of the grand ice staircase outside the frozen crystal palace on Christmas night under the cyan-violet aurora sky and giant ice Christmas tree, heavy glittering snow falling, sheer veil and long silver-white hair flowing in the wind, holding her glowing translucent icy cyan-blue crystal snowflake orb aloft in her raised right hand. "
    "Shot 2 (3.5-6.2s): medium close-up of her face and the raised ICY CYAN-BLUE crystal snowflake orb — the crystal sphere is clear glacial blue and frosty white inside with a luminous pale-blue snowflake star core and delicate thin metal armillary rings (EXACTLY matching the cool ice-blue orb in @Image 1); cool icy-blue frost sparkles shimmer inside the orb and reflect crisp pale-blue light in her serene confident eyes as she smiles subtly — keep her face, ice-crystal crown, and sheer veil identical to @Image 1 in the same 2D illustrated style. "
    "Shot 3 (6.2-10s): she lifts the glowing ICY CYAN-BLUE crystal orb high, a breathtaking sweeping ring of brilliant glacial cyan-blue frost magic, crystalline snowflakes, and silver-white starlight bursts outward across the ice palace and giant Christmas tree, making ice crystals bloom and shimmer in cool ice-blue and frosty white light; the camera pulls smoothly back to a full-body heroic final pose at the top of the stairs against the aurora sky and holds. "
    "STRICT COLOR LOCK ON THE CRYSTAL ORB (CRITICAL): throughout EVERY shot and EVERY frame (0s to 10s, especially Shot 2 close-up and Shot 3 burst), the crystal orb, its snowflake core, and its magical aura MUST remain COOL ICY CYAN-BLUE and FROSTY WHITE exactly as shown in @Image 1 — NEVER orange, NEVER amber, NEVER yellow, NEVER fiery gold, NEVER warm golden-orange glow inside the orb or in her eyes. "
    "STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of @Image 1, clean outlines, soft painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. Character face, hair, crown, crimson-white-gold bodice, translucent ice-blue train, and props stay identical to @Image 1. "
    "Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character; no extra people, no extra limbs. "
    "Audio: epic orchestral Christmas fantasy score with shimmering sleigh bells, crystalline ice chimes, magical frost whoosh and choir-like atmospheric pads (no lyrics). NO voice, NO dialogue, NO speech, NO singing words."
)


def submit(tag):
    params = {
        "prompt": PROMPT, "model": "seadance25",
        "ref_types": "首帧图像", "aspect_ratio": "9:16",
        "duration": 10, "resolution": "720p", "skip_prompt_enhance": True,
    }
    cmd = [
        sys.executable, CALL_GRFAL,
        "--tool", "generate_video",
        "--params", json.dumps(params, ensure_ascii=False),
        "--file", f"reference_images={REF}",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    d = json.loads(p.stdout)
    print(f"SUBMIT {tag}: ok={d.get('success')} tid={d.get('task_id')} err={d.get('error')}", flush=True)
    return d


def download(url, dst: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        dst.write_bytes(r.read())


def make_grid(mp4: Path, out_jpg: Path, title: str):
    c = cv2.VideoCapture(str(mp4))
    fps = c.get(cv2.CAP_PROP_FPS) or 24.0
    n = int(c.get(cv2.CAP_PROP_FRAME_COUNT))
    # 11 frames: 0.0s .. 10.0s
    tw, th = 270, 480
    cols = 6
    rows = 2
    sheet = Image.new("RGB", (cols * tw, rows * th), "#111")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 20)
    for sec in range(11):
        idx = min(n - 1, int(round(sec * fps)))
        c.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, bgr = c.read()
        if not ok:
            continue
        im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
        r, col = divmod(sec, cols)
        sheet.paste(im, (col * tw, r * th))
        d.rectangle([col * tw + 4, r * th + 4, col * tw + 80, r * th + 32], fill="#000")
        d.text((col * tw + 8, r * th + 6), f"{sec:.1f}s", font=font, fill="#66e0ff")
    c.release()
    sheet.save(out_jpg, quality=88)


def main():
    tasks = {"c1": submit("c1"), "c2": submit("c2")}
    (OUT / "tasks.json").write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")

    res = {}
    for rnd in range(1, 90):
        pending = []
        for tag, t in tasks.items():
            if tag in res:
                continue
            tid = t.get("task_id")
            if not tid:
                res[tag] = {"status": "no_tid"}
                continue
            d = pg.check(tid)
            st = str(d.get("status", "")).lower()
            if pg.is_done(d):
                us = pg.urls_of(d)
                if us:
                    dst = OUT / f"alicia_promo_iceblue_{tag}_raw.mp4"
                    download(us[0], dst)
                    jpg = OUT / f"cand_{tag}_grid.jpg"
                    make_grid(dst, jpg, tag)
                    res[tag] = {"status": "success", "task_id": tid, "url": us[0], "raw": dst.as_posix(), "grid": jpg.as_posix()}
                    print(f"[R{rnd}] DONE {tag} -> {dst.name} ({dst.stat().st_size // 1024} KB)", flush=True)
                else:
                    res[tag] = {"status": "no_url", "detail": d}
            elif st in ("failed", "error", "cancelled"):
                res[tag] = {"status": "failed", "detail": d}
            else:
                pending.append(tag)
        if not pending:
            break
        print(f"[R{rnd} {time.strftime('%H:%M:%S')}] pending={pending}", flush=True)
        time.sleep(20)

    (OUT / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ALL CANDIDATES READY:", {k: v.get("status") for k, v in res.items()}, flush=True)


if __name__ == "__main__":
    main()
