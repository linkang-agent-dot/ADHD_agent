import importlib.util
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.environ.pop("GRFAL_COOKIE", None)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

POLL_MOD_PATH = Path(r"C:\Users\linkang\.agents\skills\x3-media\scripts\poll_grfal.py")
spec = importlib.util.spec_from_file_location("pg", POLL_MOD_PATH)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)
pg.GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"

WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
RAW_DIR = WORK / "raw"
RAW_DIR.mkdir(exist_ok=True)
QA_DIR = WORK / "qa"
QA_DIR.mkdir(exist_ok=True)
TASKS_JSON = WORK / "raw_tasks_r1.json"
STATUS_JSON = WORK / "raw_results_r1.json"

FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)


def download(url, dst: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        dst.write_bytes(r.read())


def build_review_sheets(results):
    keys = sorted(results.keys())
    tw, th = 162, 216
    row_h = th + 24
    sheet = Image.new("RGB", (200 + 5 * tw, len(keys) * row_h + 30), "#1e2028")
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 6), "17 Rework RAW Videos (0% | 25% | 50% | 75% | 100%) - Check: no extra hand, pose returns", font=FONT, fill="#eee")

    fw, fh = 150, 150
    frow_h = fh + 22
    fsheet = Image.new("RGB", (200 + 5 * fw, len(keys) * frow_h + 30), "#1e2028")
    fdraw = ImageDraw.Draw(fsheet)
    fdraw.text((10, 6), "17 Rework RAW Face Close-ups (Check: eyes open, consistent face, no extra hand)", font=FONT, fill="#eee")

    for i, k in enumerate(keys):
        info = results[k]
        y = 30 + i * row_h
        fy = 30 + i * frow_h
        draw.text((8, y + 70), k, font=FONT, fill="#ffd966")
        fdraw.text((8, fy + 55), k, font=FONT, fill="#ffd966")
        mp4 = info.get("local_path")
        if not mp4 or not Path(mp4).exists():
            draw.text((8, y + 95), f"FAIL: {info.get('status')}", font=FONT, fill="#ff6666")
            continue
        cap = cv2.VideoCapture(mp4)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        idxs = [0, max(0, n // 4), max(0, n // 2), max(0, (3 * n) // 4), max(0, n - 1)]
        for j, idx in enumerate(idxs):
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, bgr = cap.read()
            if not ok:
                continue
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(rgb)
            sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (200 + j * tw, y + 20))
            H, W = rgb.shape[:2]
            cx = W // 2
            crop = im.crop((int(cx - W * 0.22), int(H * 0.03), int(cx + W * 0.22), int(H * 0.36)))
            fsheet.paste(crop.resize((fw, fh), Image.Resampling.LANCZOS), (200 + j * fw, fy + 18))
        cap.release()
        draw.text((8, y + 95), f"{n}f OK", font=FONT, fill="#77dd77")

    p1 = QA_DIR / "raw_review_17_overview.jpg"
    p2 = QA_DIR / "raw_review_17_faces.jpg"
    sheet.save(p1, quality=88)
    fsheet.save(p2, quality=88)
    print(f"Saved QA sheets: {p1} and {p2}", flush=True)


def main():
    tasks = json.loads(TASKS_JSON.read_text(encoding="utf-8"))
    results = {}
    if STATUS_JSON.exists():
        old = json.loads(STATUS_JSON.read_text(encoding="utf-8"))
        for k, v in old.items():
            if v.get("status") == "success" and v.get("local_path") and Path(v["local_path"]).exists():
                results[k] = v

    for rnd in range(1, 91):
        pending = []
        for k, t in tasks.items():
            if k in results and results[k].get("done"):
                continue
            tid = t.get("task_id")
            if not tid:
                results[k] = {"done": True, "status": "no_tid"}
                continue
            try:
                d = pg.check(tid)
            except Exception as e:
                pending.append((k, f"err:{e}"))
                continue
            st = str(d.get("status", "")).lower()
            if pg.is_done(d):
                us = pg.urls_of(d)
                if us:
                    url = us[0]
                    dst = RAW_DIR / f"{k}_raw.mp4"
                    download(url, dst)
                    results[k] = {
                        "done": True, "status": "success", "task_id": tid,
                        "url": url, "local_path": dst.as_posix(),
                        "skin": t["skin"], "action": t["action"],
                    }
                    print(f"[R{rnd}] DONE {k} -> {dst.name} ({dst.stat().st_size//1024} KB)", flush=True)
                else:
                    results[k] = {"done": True, "status": "no_url", "task_id": tid, "detail": d, "skin": t["skin"], "action": t["action"]}
                    print(f"[R{rnd}] NO_URL {k}: {str(d)[:200]}", flush=True)
            elif st in ("failed", "error", "cancelled"):
                results[k] = {"done": True, "status": "failed", "task_id": tid, "detail": d, "skin": t["skin"], "action": t["action"]}
                print(f"[R{rnd}] FAIL {k}: {str(d)[:200]}", flush=True)
            else:
                pending.append((k, st or "running"))
        STATUS_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[R{rnd} {time.strftime('%H:%M:%S')}] done={len(results)}/{len(tasks)} pending={len(pending)}", flush=True)
        if not pending:
            break
        time.sleep(25)

    build_review_sheets(results)
    ok = sum(1 for v in results.values() if v.get("status") == "success")
    print(f"ALL RAW FINISHED: {ok}/{len(tasks)} success", flush=True)


if __name__ == "__main__":
    main()
