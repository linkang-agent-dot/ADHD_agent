"""俱乐部互动边框（img_heroclub_*_interact_frame_bg）贴边体检：四条边是否贴满画布、实心边带有多宽。

用法：
  python x3_heroclub_frame_edge_check.py <png 或 目录> [...]
  目录时扫其中所有 *interact_frame_bg*.png。
  python x3_heroclub_frame_edge_check.py <目录> --table <out.json>
  生成「视频内缩表」（按皮肤 ID；贴边边框不入表＝内缩 0），另出同名 .cs.txt 静态字典片段。
  新皮肤加边框后跑一次、把结果更新进代码常量。俱乐部 InteractLayer 与互动预览小窗共用。

输出每张：尺寸、不透明 bbox、四条边第 0 行/列与第 10 行/列的不透明率、四边「从外往里连续 ≥99% 不透明」的实心带宽度。
判据：四条边第 0 行/列不透明率都 ≥ 99% 才算贴边（PASS）；否则 FAIL＝层视频会从该边露出。

为什么（2026-11-10）：现役俱乐部层互动是 Root/Cg 下 VideoRoot（ScaleAndCrop）与 FrameOverlay 同尺寸叠放，
不漏视频全靠边框图贴满画布四边（夜玫瑰 104203 第 0 行 100% 不透明）。11 月艾琳娜 104703 / 星璃 104404
边框上下各空 ~45–50px 透明，上线后层视频会从上下沿露出。旧 verify 只看内区透明率，抓不到这个。
"""
import glob
import os
import sys

import numpy as np
from PIL import Image


def band(rows):
    """rows: 从外往里的每行/列不透明率序列 → 连续 ≥0.99 的条数"""
    n = 0
    for v in rows:
        if v >= 0.99:
            n += 1
        else:
            break
    return n


def check(path):
    a = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 128
    h, w = a.shape
    ys, xs = np.where(a)
    rows = a.mean(axis=1)
    cols = a.mean(axis=0)
    edge0 = {"top": rows[0], "bottom": rows[-1], "left": cols[0], "right": cols[-1]}
    edge10 = {"top": rows[10], "bottom": rows[-11], "left": cols[10], "right": cols[-11]}
    bands = {"top": band(rows), "bottom": band(rows[::-1]), "left": band(cols), "right": band(cols[::-1])}
    ok = all(v >= 0.99 for v in edge0.values())
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    print(f"{'PASS' if ok else 'FAIL'}  {os.path.basename(path)}  {w}x{h}  bbox={bbox}")
    print("      edge0  " + "  ".join(f"{k}={v:.2f}" for k, v in edge0.items()))
    print("      edge10 " + "  ".join(f"{k}={v:.2f}" for k, v in edge10.items()))
    print("      solid band px " + "  ".join(f"{k}={v}" for k, v in bands.items()))
    return ok


def covered_rect(a):
    """四条边各 ≥99% 被边框不透明像素盖住的最大矩形（l,t,r,b，含端点）。
    整张画布四边已 ≥99% 不透明（贴边边框）⇒ 直接返回全画布＝内缩 0。"""
    h, w = a.shape
    if min(a[0].mean(), a[-1].mean(), a[:, 0].mean(), a[:, -1].mean()) >= 0.99:
        return (0, 0, w - 1, h - 1)
    best = None
    for l in range(0, w // 6, 2):
        for r in range(w - 1, w - w // 6, -2):
            for t in range(0, h // 4, 3):
                if a[t, l:r + 1].mean() < 0.99:
                    continue
                for b in range(h - 1, h - h // 4, -3):
                    if a[b, l:r + 1].mean() < 0.99:
                        continue
                    if a[t:b + 1, l].mean() < 0.99 or a[t:b + 1, r].mean() < 0.99:
                        continue
                    area = (r - l) * (b - t)
                    if best is None or area > best[0]:
                        best = (area, l, t, r, b)
                    break
    if best is None:
        raise SystemExit("找不到四边都被边框盖住的内框矩形")
    return best[1:]


def make_table(files, out_json):
    """生成「视频内缩表」：key＝皮肤 ID（文件名里的 6 位数字），value＝四边内缩占画布比例 [左, 上, 右, 下]。
    贴边边框内缩全 0，不写入表（代码查不到＝内缩 0）。同时输出同名 .cs 片段（静态字典常量）。"""
    import json
    import re
    table = {}
    for f in files:
        m = re.search(r"_(\d{6})_interact_frame_bg", os.path.basename(f))
        if not m:
            continue
        a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3] > 128
        h, w = a.shape
        l, t, r, b = covered_rect(a)
        ins = [round(l / w, 4), round(t / h, 4), round((w - 1 - r) / w, 4), round((h - 1 - b) / h, 4)]
        print(f"{m.group(1)}  rect=({l},{t},{r},{b})  inset={ins}")
        if any(ins):
            table[m.group(1)] = ins
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(table, fh, ensure_ascii=False, indent=2)
    cs = os.path.splitext(out_json)[0] + ".cs.txt"
    lines = ["// 由 x3_heroclub_frame_edge_check.py --table 生成，勿手改。值＝视频相对容器四边内缩比例（左,上,右,下）。",
             "private static readonly Dictionary<int, Vector4> InteractVideoInsetBySkin = new()", "{"]
    for k, v in sorted(table.items()):
        lines.append(f"    [{k}] = new Vector4({v[0]}f, {v[1]}f, {v[2]}f, {v[3]}f),")
    lines.append("};")
    with open(cs, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"\n{len(files)} files, {len(table)} 需内缩 → {out_json} / {cs}")


def main():
    args = sys.argv[1:]
    out = None
    if "--table" in args:
        i = args.index("--table")
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    files = []
    for arg in args:
        if os.path.isdir(arg):
            files += sorted(glob.glob(os.path.join(arg, "*interact_frame_bg*.png")))
        else:
            files.append(arg)
    if out:
        make_table(files, out)
        return
    bad = [f for f in files if not check(f)]
    print(f"\n{len(files)} files, {len(bad)} FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
