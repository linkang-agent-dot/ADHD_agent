# -*- coding: utf-8 -*-
"""
给 UGUI 界面挑「能自由拉伸的九宫格底板」——按亮度排序 + 拉成真实面板尺寸出联系表，看着选。

为什么要它：只看文件名和 spriteBorder 参数挑底板，必然翻车。
2026-09-21 纪念卡预览实证：按 border(36,36,36,36) 挑中 `img_ledger_bg_taizhangliebiao3`，
参数完美，但它是**台账列表的米白底**，套进暗金界面直接毁掉整页调性。
KB 早有铁律「复用旧资源必须开图看」（memory feedback_reuse_asset_open_and_look），
这脚本就是把「开图看」做成一步到位：亮度先粗筛，再把候选按九宫格拉到真实尺寸、
放在界面同款底色上拼一张图，肉眼一眼定。

用法：
  python ui_panel_picker.py --root <Spirits目录> --dirs CommonNew Common CommonIcons \
      --max-lum 100 --size 300x380 --bg 100B0807 --out panel_candidates.png

判据：
  · 只收四边 spriteBorder 都 > 0 的（三边为 0 的横竖一拉就糊）
  · 亮度 = 不透明像素的加权平均，暗金界面挑 < 100，浅色界面反过来
  · 联系表的底色要跟目标界面一致，否则「在白底上好看」会骗人
"""
import argparse, pathlib, re
from PIL import Image

BORDER = re.compile(r"spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)\}")


def scan(root: pathlib.Path, dirs, max_lum):
    out = []
    for d in dirs:
        for meta in (root / d).glob("*.png.meta"):
            text = meta.read_text(encoding="utf-8", errors="ignore")
            m = BORDER.search(text)
            if not m or min(float(v) for v in m.groups()) <= 0:
                continue                      # 四边都有 border 才是能随便拉的九宫格
            png = pathlib.Path(str(meta)[:-5])
            if not png.exists():
                continue
            try:
                im = Image.open(png).convert("RGBA")
            except Exception:
                continue
            px = [q for q in im.resize((32, 32)).getdata() if q[3] > 40]
            if not px:
                continue
            lum = sum(0.299 * q[0] + 0.587 * q[1] + 0.114 * q[2] for q in px) / len(px)
            # ☠ 四边透明度必查：border 若切在一条透明带上，九宫格拉伸后那一边永远补不满，
            #   调多大尺寸都没用（2026-09-21 img_cm_bg_2：1080x140 横幅底，顶部 14px 全透明、
            #   top border 正好 14 → 面板顶部恒空一条）。
            w, h = im.size
            edge_alpha = min(im.getpixel((w // 2, 1))[3], im.getpixel((w // 2, h - 2))[3],
                             im.getpixel((1, h // 2))[3], im.getpixel((w - 2, h // 2))[3])
            if lum <= max_lum:
                out.append((lum, png, tuple(int(float(v)) for v in m.groups()), edge_alpha))
    out.sort(key=lambda x: x[0])
    return out


def nine_slice(im, border, w, h):
    """简化九宫格拉伸：四角原样，四边与中心拉伸。只为出预览，不求像素级还原。"""
    iw, ih = im.size
    b = max(1, min(border, iw // 2 - 1, ih // 2 - 1))
    out = Image.new("RGBA", (w, h))
    src = [(0, 0, b, b), (b, 0, iw - b, b), (iw - b, 0, iw, b),
           (0, b, b, ih - b), (b, b, iw - b, ih - b), (iw - b, b, iw, ih - b),
           (0, ih - b, b, ih), (b, ih - b, iw - b, ih), (iw - b, ih - b, iw, ih)]
    dst = [(0, 0, b, b), (b, 0, w - b, b), (w - b, 0, w, b),
           (0, b, b, h - b), (b, b, w - b, h - b), (w - b, b, w, h - b),
           (0, h - b, b, h), (b, h - b, w - b, h), (w - b, h - b, w, h)]
    for s, d in zip(src, dst):
        tw, th = max(1, d[2] - d[0]), max(1, d[3] - d[1])
        out.paste(im.crop(s).resize((tw, th)), d[:2])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Spirits 根目录")
    ap.add_argument("--dirs", nargs="+", default=["CommonNew", "Common", "CommonIcons"])
    ap.add_argument("--max-lum", type=float, default=100.0, help="亮度上限，暗色界面取 100 左右")
    ap.add_argument("--size", default="300x380", help="预览面板尺寸 WxH")
    ap.add_argument("--bg", default="0B0807", help="联系表底色（目标界面同款）")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--out", default="panel_candidates.png")
    a = ap.parse_args()

    w, h = (int(x) for x in a.size.lower().split("x"))
    bg = tuple(int(a.bg[i:i + 2], 16) for i in (0, 2, 4))
    rows = scan(pathlib.Path(a.root), a.dirs, a.max_lum)[: a.top]
    if not rows:
        raise SystemExit("没有符合条件的九宫格底板，放宽 --max-lum 再试")

    pad = 24
    sheet = Image.new("RGB", ((w + pad) * len(rows) + pad, h + pad * 2), bg)
    for i, (lum, png, border, edge_alpha) in enumerate(rows):
        panel = nine_slice(Image.open(png).convert("RGBA"), min(border), w, h)
        sheet.paste(panel, ((w + pad) * i + pad, pad), panel)
        warn = "  ⚠ 边缘透明(拉伸后补不满)" if edge_alpha < 200 else ""
        print(f"{i + 1}. 亮度{lum:6.1f}  border={border}  {png.name}{warn}")
    sheet.save(a.out)
    print("\n联系表 ->", a.out, "（按上面的编号对位挑）")


if __name__ == "__main__":
    main()
