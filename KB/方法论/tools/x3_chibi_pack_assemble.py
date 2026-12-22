# -*- coding: utf-8 -*-
"""把 x3_chibi_sprite_from_video.py 切出来的多个动作，统一成「同一画布尺寸」的 Unity 交付包。

来历：2026-10-21 克里斯塔尔家园动作（KB\\产出-交互原型\\X3_家园人物动作_克里斯塔尔_20261021\\）。
上游切帧脚本每个动作各裁各的框、锚点各不相同；QLobby 的 QChibiAnimData 建议所有动作同画布，
本脚本做这一步：
  - 所有站姿动作（锚点＝脚底）锚点放在画布同一个点；坐姿（锚点＝臀部落座点）放在同一 x、
    让它的最低点和站姿脚底差不多高（pivotPx 照实写进 JSON，Unity 按 pivot 对齐即可）
  - 输出 frames\\<clip>\\<clip>_NN.png（透明、同尺寸）+ chibi.json（QChibiAnimData 格式）
  - 预览：每个动作透明 GIF + 所有动作并排对照 PNG / GIF（棋盘底，红十字＝pivot）

用法：
  python x3_chibi_pack_assemble.py --work 04_切帧工作 --out . --id kr_blackswan \
      --clip idle:idle:8:1 --clip walk:walk_front:14.77:1 --clip walk_back:walk_back:12.8:1 \
      --clip sit:sit:8:1 --clip react:react:12:0:idle --display-figure-h 270
  --clip 格式＝<JSON里的name>:<切帧prefix名(也是输出子目录名)>:<fps>:<loop 1/0>[:<next>]
  坐姿类动作用 --hip-clips sit 声明（默认 sit,sleep）。
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os

from PIL import Image, ImageDraw


def checker(w, h, s=12):
    im = Image.new("RGBA", (w, h), (205, 205, 205, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=(238, 238, 238, 255))
    return im


def save_gif(frames, path, dur_ms):
    """透明 GIF：alpha<128 当透明。"""
    pal = []
    for f in frames:
        p = f.convert("RGBA")
        bg = Image.new("RGBA", p.size, (0, 255, 0, 0))
        q = Image.alpha_composite(bg, p)
        a = p.split()[3].point(lambda v: 255 if v >= 128 else 0)
        rgb = q.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT)
        rgb.paste(255, mask=Image.eval(a, lambda v: 255 - v))
        rgb.info["transparency"] = 255
        pal.append(rgb)
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=dur_ms, loop=0,
                transparency=255, disposal=2, optimize=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="切帧脚本输出目录（含 <prefix>.json 与 <prefix>_frames/）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--clip", action="append", required=True)
    ap.add_argument("--hip-clips", default="sit,sleep")
    ap.add_argument("--margin", type=int, default=4)
    ap.add_argument("--display-figure-h", type=float, default=270,
                    help="站立人物在大厅里想显示多高(px)，用来换算 displayHeightPx（画布显示高）")
    a = ap.parse_args()
    hip = set(a.hip_clips.split(","))

    clips = []
    for c in a.clip:
        p = c.split(":")
        name, pref, fps, loop = p[0], p[1], float(p[2]), p[3] == "1"
        nxt = p[4] if len(p) > 4 else None
        meta = json.load(open(os.path.join(a.work, pref + ".json"), encoding="utf-8"))
        files = sorted(glob.glob(os.path.join(a.work, pref + "_frames", "*.png")))
        clips.append(dict(name=name, pref=pref, fps=fps, loop=loop, next=nxt, meta=meta, files=files,
                          ax=meta["anchor"]["x"], ay=meta["anchor"]["y"], w=meta["frameW"], h=meta["frameH"],
                          hip=pref in hip or name in hip))

    m = a.margin
    left = max(c["ax"] for c in clips) + m
    right = max(c["w"] - c["ax"] for c in clips) + m
    stand = [c for c in clips if not c["hip"]]
    up = max(c["ay"] for c in stand) + m
    down = max(c["h"] - c["ay"] for c in stand) + m
    W = int(math.ceil(left + right)); W += W % 2
    px = left
    py = up
    H = int(math.ceil(up + down))
    # 坐姿：底边和站姿画布底对齐（坐的人脚也落在地面附近），不够高就加画布
    for c in clips:
        if c["hip"]:
            need_up = c["ay"] + m
            c["py"] = max(need_up, (up + down) - (c["h"] - c["ay"]) - m)
            H = max(H, int(math.ceil(c["py"] + (c["h"] - c["ay"]) + m)))
        else:
            c["py"] = py
    H += H % 2
    print(f"[canvas] {W}x{H}  站姿 pivot=({px:.1f},{py:.1f})")

    fdir = os.path.join(a.out, "frames")
    pdir = os.path.join(a.out, "03_预览")
    os.makedirs(pdir, exist_ok=True)
    out_clips, rendered = [], {}
    for c in clips:
        d = os.path.join(fdir, c["pref"])
        os.makedirs(d, exist_ok=True)
        for old in glob.glob(os.path.join(d, "*.png")):
            os.remove(old)
        ox, oy = round(px - c["ax"]), round(c["py"] - c["ay"])
        frames = []
        for i, f in enumerate(c["files"]):
            cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            cv.paste(Image.open(f).convert("RGBA"), (ox, oy))
            cv.save(os.path.join(d, f"{c['pref']}_{i:02d}.png"), optimize=True)
            frames.append(cv)
        rendered[c["name"]] = frames
        piv = [round(ox + c["ax"], 1), round(oy + c["ay"], 1)]
        c["pivot"] = piv
        e = {"name": c["name"], "fps": round(c["fps"], 2), "loop": c["loop"], "dir": c["pref"], "pivotPx": piv}
        if c["next"]:
            e["next"] = c["next"]
        out_clips.append(e)
        save_gif(frames, os.path.join(pdir, f"{c['pref']}.gif"), int(round(1000 / c["fps"])))
        print(f"[clip] {c['name']:<10} {len(frames):>2} 帧 {c['fps']:.1f}fps pivot={piv}")

    # 头顶偏移：idle 首帧不透明最上沿
    idle = rendered.get("idle") or next(iter(rendered.values()))
    bb = idle[0].split()[3].point(lambda v: 255 if v > 128 else 0).getbbox()
    stand_fig_h = py - bb[1]
    disp = round(H * a.display_figure_h / stand_fig_h, 1)
    data = {"id": a.id, "displayHeightPx": disp, "headOffsetPx": [0, round(stand_fig_h + 10, 1)], "clips": out_clips}
    with open(os.path.join(a.out, "chibi.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[json] displayHeightPx={disp}（站立人物 {stand_fig_h:.0f}px → 显示 {a.display_figure_h}px）")

    # 并排对照：同一时间轴，按最长动作循环；棋盘底 + pivot 红十字 + 地面线
    names = [c["name"] for c in clips]
    tick = 12.0  # 对照 GIF 统一 12 帧/秒的时间轴，每个动作按自己的 fps 取帧（速度是真实的）
    n = int(max(len(rendered[c["name"]]) / c["fps"] for c in clips) * tick)
    lab = 18
    sheet_frames = []
    for tt in range(n):
        S = Image.new("RGBA", (W * len(names), H + lab), (255, 255, 255, 255))
        d = ImageDraw.Draw(S)
        for j, c in enumerate(clips):
            fr = rendered[c["name"]]
            ck = checker(W, H)
            k = int(tt / tick * c["fps"])
            k = k % len(fr) if c["loop"] else min(k, len(fr) - 1)
            ck.alpha_composite(fr[k])
            S.paste(ck, (j * W, lab))
            x, y = j * W + c["pivot"][0], lab + c["pivot"][1]
            d.line([x - 5, y, x + 5, y], fill=(255, 0, 0, 255), width=2)
            d.line([x, y - 5, x, y + 5], fill=(255, 0, 0, 255), width=2)
            d.text((j * W + 3, 3), c["name"], fill=(0, 0, 0, 255))
        sheet_frames.append(S)
    sheet_frames[0].convert("RGB").save(os.path.join(pdir, "全部动作并排对照.png"))
    dur = int(round(1000 / tick))
    q = [f.convert("RGB").quantize(colors=255) for f in sheet_frames]
    q[0].save(os.path.join(pdir, "全部动作并排对照.gif"), save_all=True, append_images=q[1:], duration=dur, loop=0)
    print("[preview] done")


if __name__ == "__main__":
    main()
