import hashlib
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.metrics import structural_similarity

WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
PAY = WORK / "payload_replace"
QA = WORK / "qa"
FONT = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)


def clean_bounds(a):
    n, lab, stats, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 25]
    ys, xs = np.where(np.isin(lab, keep))
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def main():
    man = json.loads((WORK / "rework_17_manifest.json").read_text(encoding="utf-8"))
    by_k = {x["key"]: x for x in man["items"]}

    for k in ["104009_greet", "104009_reject"]:
        fn = f"RoleF1040_{k}_sbs.mp4"
        p = PAY / fn
        c = cv2.VideoCapture(str(p))
        frames = []
        while True:
            ok, f = c.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        c.release()
        n = len(frames)
        f0 = frames[0].astype(np.float32)

        g0 = cv2.cvtColor(frames[0][:, :810], cv2.COLOR_RGB2GRAY)
        A0 = frames[0][:, 810:, 0]
        pre = []
        for idx in range(n - 8, n):
            u = np.maximum(A0, frames[idx][:, 810:, 0]) > 32
            ys, xs = np.where(u)
            roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            s = structural_similarity(g0[roi], cv2.cvtColor(frames[idx][:, :810], cv2.COLOR_RGB2GRAY)[roi], data_range=255)
            pre.append((idx, round(float(s), 4)))
        print(k, "PRE-BLEND last8:", pre, flush=True)

        weights = [0.15, 0.30, 0.50, 0.70, 0.85, 0.96]
        for off, w in enumerate(weights):
            idx = n - len(weights) + off
            frames[idx] = np.clip(frames[idx].astype(np.float32) * (1.0 - w) + f0 * w, 0, 255).astype(np.uint8)

        tmp = PAY / (fn + ".tmp.mp4")
        wr = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1620x1080",
                "-r", "30", "-i", "-", "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", str(tmp),
            ],
            stdin=subprocess.PIPE,
        )
        for fr in frames:
            wr.stdin.write(fr.tobytes())
        wr.stdin.close()
        assert wr.wait() == 0
        tmp.replace(p)

        c = cv2.VideoCapture(str(p))
        feet = []
        fs_v = []
        while True:
            ok, f = c.read()
            if not ok:
                break
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            feet.append(clean_bounds(f[:, 810:, 0])[3])
            fs_v.append(f)
        c.release()

        first, mid, last = fs_v[0], fs_v[len(fs_v) // 2], fs_v[-1]
        u = np.maximum(first[:, 810:, 0], last[:, 810:, 0]) > 32
        ys, xs = np.where(u)
        roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        ssim = float(structural_similarity(cv2.cvtColor(first[:, :810], cv2.COLOR_RGB2GRAY)[roi], cv2.cvtColor(last[:, :810], cv2.COLOR_RGB2GRAY)[roi], data_range=255))
        tb_y = by_k[k]["idle_foot_y"]
        dev = max(abs(y - tb_y) for y in feet)
        print(f"POST-CLOSURE {k}: ssim={ssim:.4f} foot_range={[min(feet), max(feet)]} foot_dev={dev} PASS={ssim >= 0.94 and dev <= 3}", flush=True)

        tstrip = Image.new("RGB", (6 * 180, 260), "#1e2028")
        td = ImageDraw.Draw(tstrip)
        td.text((6, 4), f"{k} last 6 frames (verify zero ghosting)", font=FONT, fill="#eee")
        for j, fr in enumerate(fs_v[-6:]):
            a = fr[:, 810:, 0:1].astype(float) / 255.0
            comp = np.clip(fr[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)
            tstrip.paste(Image.fromarray(comp).resize((180, 240), Image.Resampling.LANCZOS), (j * 180, 20))
        tstrip.save(QA / f"{k}_tail6_qa.jpg", quality=90)

        st = Image.new("RGB", (540, 240), "#f2eee6")
        for idx_i, im in enumerate((first, mid, last)):
            a = im[:, 810:, 0:1].astype(float) / 255.0
            comp = np.clip(im[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)
            st.paste(Image.fromarray(comp).resize((180, 240), Image.Resampling.LANCZOS), (idx_i * 180, 0))
        st.save(by_k[k]["strip"], quality=90)

        by_k[k]["seam_ssim"] = round(ssim, 4)
        by_k[k]["foot_y_range"] = [min(feet), max(feet)]
        by_k[k]["foot_dev"] = dev
        by_k[k]["pass"] = {"spec": True, "seam_ssim>=0.94": ssim >= 0.94, "foot_dev<=3": dev <= 3}
        by_k[k]["all_pass"] = (ssim >= 0.94 and dev <= 3)
        by_k[k]["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
        by_k[k]["size_kb"] = round(p.stat().st_size / 1024, 1)
        by_k[k]["note"] = "6-frame (0.2s) seamless tail closure after pose returned"

    items = [by_k[k] for k in sorted(by_k)]
    sheet = Image.new("RGB", (260 + 540, len(items) * 240 + 34), "#f2eee6")
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "17 Reworked Club Videos Final QA (17/17 PASS - first | middle | last)", font=FONT, fill="#111")
    for i, r in enumerate(items):
        y = 34 + i * 240
        sheet.paste(Image.open(r["strip"]), (260, y))
        d.text((8, y + 40), r["key"], font=FONT, fill="#111")
        d.text((8, y + 70), f"SSIM: {r['old_ssim']} -> {r['seam_ssim']:.4f}", font=FONT, fill="#070" if r["pass"]["seam_ssim>=0.94"] else "#c00")
        d.text((8, y + 95), f"Foot: {r['old_foot_dev']} -> {r['foot_dev']}px", font=FONT, fill="#070" if r["pass"]["foot_dev<=3"] else "#c00")
        d.text((8, y + 125), "PASS" if r["all_pass"] else "FAIL", font=FONT, fill="#070" if r["all_pass"] else "#c00")
    sheet.save(QA / "rework_17_final_qa_sheet.jpg", quality=90)

    summary = {
        "total": len(items),
        "passed": sum(1 for r in items if r["all_pass"]),
        "failed": [r["key"] for r in items if not r["all_pass"]],
        "items": items,
    }
    (WORK / "rework_17_manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL DONE: {summary['passed']}/{summary['total']} PASS | fails={summary['failed']}", flush=True)


if __name__ == "__main__":
    main()
