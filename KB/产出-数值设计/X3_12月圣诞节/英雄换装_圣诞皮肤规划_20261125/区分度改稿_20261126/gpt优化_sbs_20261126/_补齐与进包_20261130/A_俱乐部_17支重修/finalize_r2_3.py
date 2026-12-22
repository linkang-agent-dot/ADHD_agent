import json
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
sys.path.insert(0, str(WORK))
import normalize_and_qa_17 as mod


def main():
    r2_sbs = json.loads((WORK / "r2" / "r2_sbs_results.json").read_text(encoding="utf-8"))
    man = json.loads((WORK / "rework_17_manifest.json").read_text(encoding="utf-8"))
    old_by_key = {x["key"]: x for x in man["items"]}

    for k in ["104009_greet", "104009_reject", "104009_touch_hand_high"]:
        r = mod.normalize_one((k, r2_sbs[k]["local_path"]))
        prev = old_by_key[k]
        r["old_ssim"] = prev["old_ssim"]
        r["old_foot_dev"] = prev["old_foot_dev"]
        old_by_key[k] = r
        print(
            f"R2 {k}: ssim {r['old_ssim']} -> {r['seam_ssim']} | "
            f"foot_dev {r['old_foot_dev']} -> {r['foot_dev']} | PASS={r['all_pass']}",
            flush=True,
        )

    items = [old_by_key[k] for k in sorted(old_by_key)]
    sheet = Image.new("RGB", (260 + 540, len(items) * 240 + 34), "#f2eee6")
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "17 Reworked Club Videos Final QA (first | middle | last)", font=mod.FONT, fill="#111")
    for i, r in enumerate(items):
        y = 34 + i * 240
        if r["key"] == "101707_greet":
            p = Path(r["path"])
            c = cv2.VideoCapture(str(p))
            n = int(c.get(cv2.CAP_PROP_FRAME_COUNT))
            c.release()
            fr = [mod.rgb_at(p, 0), mod.rgb_at(p, n // 2), mod.rgb_at(p, n - 1)]
            st = Image.new("RGB", (540, 240), "#f2eee6")
            for idx_i, im in enumerate(fr):
                a = im[:, 810:, 0:1].astype(float) / 255.0
                comp = np.clip(im[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)
                st.paste(Image.fromarray(comp).resize((180, 240), Image.Resampling.LANCZOS), (idx_i * 180, 0))
            st.save(r["strip"], quality=90)
        sheet.paste(Image.open(r["strip"]), (260, y))
        d.text((8, y + 40), r["key"], font=mod.FONT, fill="#111")
        d.text((8, y + 70), f"SSIM: {r['old_ssim']} -> {r['seam_ssim']:.4f}", font=mod.FONT, fill="#070" if r["pass"]["seam_ssim>=0.94"] else "#c00")
        d.text((8, y + 95), f"Foot: {r['old_foot_dev']} -> {r['foot_dev']}px", font=mod.FONT, fill="#070" if r["pass"]["foot_dev<=3"] else "#c00")
        d.text((8, y + 125), "PASS" if r["all_pass"] else "FAIL", font=mod.FONT, fill="#070" if r["all_pass"] else "#c00")

    qa_sheet = WORK / "qa" / "rework_17_final_qa_sheet.jpg"
    sheet.save(qa_sheet, quality=90)

    summary = {
        "total": len(items),
        "passed": sum(1 for r in items if r["all_pass"]),
        "failed": [r["key"] for r in items if not r["all_pass"]],
        "items": items,
    }
    (WORK / "rework_17_manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"FINAL SUMMARY: {summary['passed']}/{summary['total']} PASS | fails={summary['failed']}", flush=True)


if __name__ == "__main__":
    main()
