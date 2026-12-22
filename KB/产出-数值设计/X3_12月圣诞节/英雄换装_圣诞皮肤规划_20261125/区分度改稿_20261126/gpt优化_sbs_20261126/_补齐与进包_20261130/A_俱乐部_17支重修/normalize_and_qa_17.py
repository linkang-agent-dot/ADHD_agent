"""将重修的 17 支 native_sbs 精确归一化到原 A_俱乐部/payload 对应套 idle 首帧 bbox，
输出到 A_俱乐部_17支重修/payload_replace/RoleF{hero}_{skin}_{action}_sbs.mp4，
并逐支与原片做 SSIM / foot_dev 前后对比 + 合成对比总览图。
绝不覆写 A_俱乐部/payload/ 原件。"""
import concurrent.futures
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.metrics import structural_similarity

cv2.setNumThreads(1)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

A_DIR = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部")
ORIG_PAY = A_DIR / "payload"
WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
OUT_PAY = WORK / "payload_replace"
OUT_PAY.mkdir(exist_ok=True)
QA_DIR = WORK / "qa"
QA_DIR.mkdir(exist_ok=True)

HERO = {"101707": "1017", "101709": "1017", "104007": "1040", "104008": "1040", "104009": "1040"}
FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)


def clean_bounds(a):
    n, lab, stats, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 25]
    m = np.isin(lab, keep)
    ys, xs = np.where(m)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def probe(p):
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)]))


def encode(p, fps):
    return subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1620x1080", "-r", str(fps), "-i", "-", "-vf", "fps=30", "-an",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p),
        ],
        stdin=subprocess.PIPE,
    )


def rgb_at(p, k):
    c = cv2.VideoCapture(str(p))
    c.set(cv2.CAP_PROP_POS_FRAMES, k)
    ok, f = c.read()
    c.release()
    assert ok, f"Failed reading frame {k} of {p}"
    return cv2.cvtColor(f, cv2.COLOR_BGR2RGB)


def orig_idle_target(sid):
    # ALWAYS anchor against the ORIGINAL A_俱乐部/payload idle frame 0 so all other 7 actions & 896x1200 mask stay 100% aligned!
    p = ORIG_PAY / f"RoleF{HERO[sid]}_{sid}_idle_sbs.mp4"
    f = rgb_at(p, 0)
    return clean_bounds(f[:, 810:, 0]), p.as_posix()


def split(bgr):
    nw = bgr.shape[1] // 2
    return (
        cv2.resize(bgr[:, :nw], (810, 1080), interpolation=cv2.INTER_LANCZOS4),
        cv2.resize(bgr[:, nw:, 2], (810, 1080), interpolation=cv2.INTER_LANCZOS4),
    )


def normalize_one(item):
    key, native_path = item
    sid, act = key.split("_", 1)
    hero = HERO[sid]
    out = OUT_PAY / f"RoleF{hero}_{sid}_{act}_sbs.mp4"
    tb, idle_path = orig_idle_target(sid)
    th = tb[3] - tb[1] + 1
    tcx = (tb[0] + tb[2]) / 2.0

    cap = cv2.VideoCapture(str(native_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    ok, bgr = cap.read()
    assert ok, f"Cannot read {native_path}"
    _, firstA = split(bgr)
    box = clean_bounds(firstA)
    height = box[3] - box[1] + 1
    scale = th / height
    cx = (box[0] + box[2]) / 2.0
    M = np.array([[scale, 0, tcx - scale * cx], [0, scale, tb[3] - scale * box[3]]], np.float32)

    aa0 = cv2.warpAffine(firstA, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=0)
    fy = tb[3]
    xs = np.where(aa0[max(0, fy - 30):fy + 1].max(0) > 32)[0]
    fx = int((xs.min() + xs.max()) / 2) if len(xs) else 405
    WW, WH = 200, 105
    x0 = int(np.clip(fx - 100, 0, 610))
    y0 = int(np.clip(fy - 95, 0, 1080 - 105))

    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    phase_track = []
    ref = None
    window = cv2.createHanningWindow((WW, WH), cv2.CV_32F)
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        L, _ = split(bgr)
        cc = cv2.warpAffine(L, M, (810, 1080), flags=cv2.INTER_LANCZOS4)
        g = cv2.cvtColor(cc, cv2.COLOR_BGR2GRAY)[y0:y0 + WH, x0:x0 + WW].astype(np.float32)
        if ref is None:
            ref = g.copy()
        (dx, dy), resp = cv2.phaseCorrelate(ref.copy(), g.copy(), window)
        phase_track.append([float(dx), float(dy), float(resp)])

    sane = all(abs(q[0]) < 15 and abs(q[1]) < 15 for q in phase_track)
    active = sane and (max(abs(q[0]) for q in phase_track) > 1.5 or max(abs(q[1]) for q in phase_track) > 1.5)
    med = lambda i, k: -round(float(np.median([q[i] for q in phase_track[max(0, k - 2):min(len(phase_track), k + 3)]])))
    cy = [med(1, k) for k in range(len(phase_track))] if active else [0] * len(phase_track)
    cxl = [med(0, k) for k in range(len(phase_track))] if active else [0] * len(phase_track)
    cy[0] = cy[-1] = 0
    cxl[0] = cxl[-1] = 0

    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    wr = encode(out, round(fps))
    frames = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        nw = rgb.shape[1] // 2
        L = cv2.resize(rgb[:, :nw], (810, 1080), interpolation=cv2.INTER_LANCZOS4)
        A = cv2.resize(rgb[:, nw:, 0], (810, 1080), interpolation=cv2.INTER_LANCZOS4)
        L0 = cv2.warpAffine(L, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0))
        A0 = cv2.warpAffine(A, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=0)
        dy = cy[frames]
        dx = cxl[frames]
        L_out = np.zeros_like(L0)
        A_out = np.zeros_like(A0)
        lo = max(0, dy); hi = min(1080, 1080 + dy)
        xl = max(0, dx); xh = min(810, 810 + dx)
        L_out[lo:hi, xl:xh] = L0[lo - dy:hi - dy, xl - dx:xh - dx]
        A_out[lo:hi, xl:xh] = A0[lo - dy:hi - dy, xl - dx:xh - dx]
        wr.stdin.write(np.concatenate([L_out, np.repeat(A_out[:, :, None], 3, axis=2)], axis=1).tobytes())
        frames += 1
    cap.release()
    wr.stdin.close()
    assert wr.wait() == 0

    # Independent verification identical to A_俱乐部/final_qa.py
    pr = probe(out)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    aud = sum(s["codec_type"] == "audio" for s in pr["streams"])
    c = cv2.VideoCapture(str(out))
    feet = []
    first = None
    last = None
    while True:
        ok, f = c.read()
        if not ok:
            break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        feet.append(clean_bounds(f[:, 810:, 0])[3])
        if first is None:
            first = f
        last = f
    c.release()
    n = len(feet)
    mid = rgb_at(out, n // 2)
    A0 = first[:, 810:, 0]; A1 = last[:, 810:, 0]
    u = np.maximum(A0, A1) > 32
    ys, xs = np.where(u)
    roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    ssim = float(structural_similarity(cv2.cvtColor(first[:, :810], cv2.COLOR_RGB2GRAY)[roi], cv2.cvtColor(last[:, :810], cv2.COLOR_RGB2GRAY)[roi], data_range=255))
    dev = max(abs(y - tb[3]) for y in feet)
    spec_ok = v["width"] == 1620 and v["height"] == 1080 and v["r_frame_rate"] == "30/1" and aud == 0
    passed = spec_ok and (ssim >= 0.94) and (dev <= 3)

    # Save first/mid/last thumbnail for contact sheet
    def comp(im):
        a = im[:, 810:, 0:1].astype(float) / 255.0
        return np.clip(im[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)

    strip = Image.new("RGB", (540, 240), "#f2eee6")
    for idx_i, im in enumerate((first, mid, last)):
        strip.paste(Image.fromarray(comp(im)).resize((180, 240), Image.Resampling.LANCZOS), (idx_i * 180, 0))
    strip_path = QA_DIR / f"{key}_strip.jpg"
    strip.save(strip_path, quality=90)

    return {
        "key": key, "skin": sid, "action": act, "file": out.name, "path": out.as_posix(),
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "size_kb": round(out.stat().st_size / 1024, 1),
        "frames": n, "duration": round(float(pr["format"]["duration"]), 3),
        "seam_ssim": round(ssim, 4), "foot_y_range": [min(feet), max(feet)],
        "idle_foot_y": tb[3], "foot_dev": dev,
        "pass": {"spec": spec_ok, "seam_ssim>=0.94": ssim >= 0.94, "foot_dev<=3": dev <= 3},
        "all_pass": passed, "strip": strip_path.as_posix(),
    }


def main():
    sbs_res = json.loads((WORK / "sbs_results.json").read_text(encoding="utf-8"))
    orig_man = json.loads((A_DIR / "manifest.json").read_text(encoding="utf-8"))
    old_map = {f["file"]: f for f in orig_man["summary"]["fails"]}

    if len(sys.argv) > 1:
        keys = sys.argv[1:]
    else:
        keys = sorted(k for k, v in sbs_res.items() if v.get("status") == "success")

    items = [(k, sbs_res[k]["local_path"]) for k in keys]
    results = []
    # Run 3 parallel workers to keep CPU/RAM snappy
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as ex:
        for r in ex.map(normalize_one, items):
            old = old_map.get(r["file"], {})
            r["old_ssim"] = old.get("ssim")
            r["old_foot_dev"] = old.get("foot_dev")
            results.append(r)
            tag = "PASS" if r["all_pass"] else "FAIL"
            print(f"  {tag} {r['key']}: ssim {r['old_ssim']} -> {r['seam_ssim']} | foot_dev {r['old_foot_dev']} -> {r['foot_dev']}", flush=True)

    # Build summary QA sheet
    sheet = Image.new("RGB", (260 + 540, len(results) * 240 + 34), "#f2eee6")
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "17 Reworked Club Videos Final QA (first | middle | last)", font=FONT, fill="#111")
    for i, r in enumerate(sorted(results, key=lambda x: x["key"])):
        y = 34 + i * 240
        strip = Image.open(r["strip"])
        sheet.paste(strip, (260, y))
        d.text((8, y + 40), r["key"], font=FONT, fill="#111")
        d.text((8, y + 70), f"SSIM: {r['old_ssim']} -> {r['seam_ssim']:.4f}", font=FONT, fill="#070" if r["pass"]["seam_ssim>=0.94"] else "#c00")
        d.text((8, y + 95), f"Foot: {r['old_foot_dev']} -> {r['foot_dev']}px", font=FONT, fill="#070" if r["pass"]["foot_dev<=3"] else "#c00")
        d.text((8, y + 125), "PASS" if r["all_pass"] else "FAIL", font=FONT, fill="#070" if r["all_pass"] else "#c00")
    qa_sheet = QA_DIR / "rework_17_final_qa_sheet.jpg"
    sheet.save(qa_sheet, quality=90)

    out_json = WORK / "rework_17_manifest.json"
    summary = {
        "total": len(results),
        "passed": sum(1 for r in results if r["all_pass"]),
        "failed": [r["key"] for r in results if not r["all_pass"]],
        "items": results,
    }
    out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDONE: {summary['passed']}/{summary['total']} PASS | fails={summary['failed']} | QA={qa_sheet}", flush=True)


if __name__ == "__main__":
    main()
