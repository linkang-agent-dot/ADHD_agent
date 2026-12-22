"""第 3 步前置：把立绘（原画或重画底座后的 _fit 图）垫纯黑底、补成 3:4 画布 1152x1536，作为 seadance25 首帧。

用法: python prep_input.py <workdir> [--base]
  不带 --base：用 job.src.texture（原画），输出 input/first_frame.png + input/layout.json
  带 --base   ：用 job.base.fit.out（重画底座并对齐后的图），输出 input/first_frame_base.png + input/layout_base.json
立绘 1024x1204 放在画布 (64, 232)，上方多留空间给上飘的孢子/萤火。layout 记录映射关系，提取与预览都靠它。
"""
import argparse
import json

import numpy as np
from PIL import Image

from _common import CANVAS_H, CANVAS_OFF_X, CANVAS_OFF_Y, CANVAS_W, load_job, rel, rpath


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--base", action="store_true")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    if a.base:
        fit = (job.get("base") or {}).get("fit") or {}
        if not fit.get("out"):
            raise SystemExit("job.base.fit.out 为空：先跑 fit_base.py")
        src, tag = rpath(fit["out"]), "_base"
    else:
        src, tag = rpath(job["src"]["texture"]), ""
    im = np.asarray(Image.open(src).convert("RGBA"), np.float32) / 255.0
    h, w = im.shape[:2]
    if w + CANVAS_OFF_X > CANVAS_W or h + CANVAS_OFF_Y > CANVAS_H:
        raise SystemExit(f"立绘 {w}x{h} 放不进 {CANVAS_W}x{CANVAS_H} 画布（偏移 {CANVAS_OFF_X},{CANVAS_OFF_Y}），先缩到 1024x1204 以内")
    canvas = np.zeros((CANVAS_H, CANVAS_W, 3), np.float32)
    canvas[CANVAS_OFF_Y:CANVAS_OFF_Y + h, CANVAS_OFF_X:CANVAS_OFF_X + w] = im[..., :3] * im[..., 3:4]   # 垫黑 = 预乘
    (wd / "input").mkdir(exist_ok=True)
    out = wd / "input" / f"first_frame{tag}.png"
    Image.fromarray((canvas * 255 + 0.5).astype(np.uint8)).save(out)
    layout = {"src": rel(src), "src_w": w, "src_h": h, "canvas_w": CANVAS_W, "canvas_h": CANVAS_H,
              "off_x": CANVAS_OFF_X, "off_y": CANVAS_OFF_Y, "first_frame": rel(out)}
    (wd / "input" / f"layout{tag}.json").write_text(json.dumps(layout, indent=2), encoding="utf-8")
    print("OK", out, layout)


if __name__ == "__main__":
    main()
