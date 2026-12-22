"""用纪念卡 face1 生成 256x256 卡片道具小图标（icon_card_image_*），版式照抄一张现役小图标。

为什么：现役卡片小图标是 face1 缩小后微微倾斜（约 2.4°），再叠一圈软阴影。直接拉伸成参考 bbox 会横向变形
约 10%，四角也会被裁掉（2026-12-01 赛米拉卡 1085 实撞）。做法：用 minAreaRect 量参考卡片的中心、尺寸和倾角，
face1 等比缩放后，正、反两个方向各旋转一次，取与参考 alpha 的 IoU 更高的那个；卡外的阴影直接沿用参考图。

用法：
  python x3_memorial_card_icon_from_face.py --face face1.png --ref icon_card_image_97.png --out icon_card_image_new.png
"""
import argparse

import cv2
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--face", required=True)
    ap.add_argument("--ref", required=True, help="现役 icon_card_image_*.png（256x256 RGBA）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--thr", type=int, default=200)
    a = ap.parse_args()

    ref = Image.open(a.ref).convert("RGBA")
    alpha = np.array(ref)[:, :, 3]
    card = alpha > a.thr
    cnts, _ = cv2.findContours(card.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    (cx, cy), (w, h), ang = cv2.minAreaRect(max(cnts, key=cv2.contourArea))
    if w > h:
        w, h = h, w
    tilt = abs(((ang + 45) % 90) - 45)

    face = Image.open(a.face).convert("RGBA")
    s = min(w / face.size[0], h / face.size[1])
    f = face.resize((round(face.size[0] * s), round(face.size[1] * s)), Image.LANCZOS)

    base = np.array(ref)
    base[:, :, 3] = np.where(card, 0, base[:, :, 3])  # 只保留卡外阴影

    best = None
    for deg in (tilt, -tilt):
        rot = f.rotate(deg, resample=Image.BICUBIC, expand=True)
        out = Image.fromarray(base.copy())
        out.alpha_composite(rot, (round(cx - rot.size[0] / 2), round(cy - rot.size[1] / 2)))
        oa = np.array(out)[:, :, 3] > a.thr
        iou = (oa & card).sum() / max(1, (oa | card).sum())
        if best is None or iou > best[0]:
            best = (iou, out, deg)
    best[1].save(a.out)
    print(f"tilt={best[2]:.2f} IoU={best[0]:.3f} size={best[1].size} -> {a.out}")


if __name__ == "__main__":
    main()
