# -*- coding: utf-8 -*-
"""X3 纪念卡「道具小图标」从大卡面派生（256×256 RGBA 透明底 + 斜置 + 软阴影）

为什么要有这个工具：
  纪念卡有两套图 —— 大卡面(680×1024，金框已烤进图) 和道具小图标(256×256 透明底斜置卡片)。
  换卡/加卡时**大卡面换了、小图标经常忘换**（2026-08-24 实证：MemorialCard 84 大卡面已从
  「鎏金魅影」改成周年「月下定心」，但 DK_icon_card_image_84 还是马戏那张紫发魔术师；
  新卡 87 更省事直接把 1.19MB 大卡面当小图标用了）。
  小图标是**确定性派生**（同一个倾斜模板套不同卡面），不需要 AI 生成，跑这个脚本即可。

模板几何来源：从现网 icon_card_image_83 / 84 反解出的卡片四角（两张几何完全一致，
  说明历史上就是同一个模板换图做的）：TL(60,21) TR(213,32) BR(205,241) BL(51,237)
  → 卡片 ≈153×216、顺时针倾斜 ≈4.1°。

用法：
  python x3_card_item_icon_derive.py --out <目录> \
      --job 84=<大卡面png> --job 85=<大卡面png> --job 87=<大卡面png>
  # 大卡面常见位置：
  #   client/Assets/Res/UI/Spirits/MemorialCard/img_card_image_<N>.png
  #   client/Assets/Resources/MemorialCardUpgrade/<Hero>/<hero>_t2_face1.png
  # 产出：<目录>/icon_card_image_<N>.png（+ 一张 _对比预览.png）

落库：产出的 png 需要注册到 client 的 Path_Item.asset（namespace 是 Item 不是 Activity，
  别混）；Item 行的 DK_Icon(col20) 填 DK_icon_card_image_<N>。见 memory reference_x3_client_resources。
"""
import argparse, os, sys
from PIL import Image, ImageFilter
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

# 模板四角（256×256 画布内），TL TR BR BL
QUAD = [(60, 21), (213, 32), (205, 241), (51, 237)]


def perspective_coeffs(src_quad, dst_quad):
    """求 PIL PERSPECTIVE 系数（输出坐标 -> 输入坐标）"""
    A, B = [], []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, dtype=float), np.array(B, dtype=float)).tolist()


def derive(src_path, quad=QUAD, size=256, shadow=True):
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    c = perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], quad)
    warped = im.transform((size, size), Image.PERSPECTIVE, c, Image.BICUBIC)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        sh.putalpha(warped.getchannel("A").point(lambda v: int(v * 0.55)))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), (3, 4))
    canvas.alpha_composite(warped)
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--job", action="append", required=True,
                    help="格式 <卡ID>=<大卡面png路径>，可重复")
    ap.add_argument("--ref", default=None, help="可选：现网某张 icon_card_image_*.png，拼进对比预览做风格基准")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tiles = []
    if args.ref and os.path.exists(args.ref):
        tiles.append((os.path.basename(args.ref) + "(基准)", Image.open(args.ref).convert("RGBA")))
    for job in args.job:
        cid, src = job.split("=", 1)
        img = derive(src)
        p = os.path.join(args.out, "icon_card_image_%s.png" % cid)
        img.save(p)
        a = img.getchannel("A")
        ok = img.size == (256, 256) and img.mode == "RGBA" and a.getextrema()[0] == 0
        print("%-26s %s %s alpha%s %s" % (os.path.basename(p), img.size, img.mode,
                                          a.getextrema(), "OK" if ok else "✗规格不符"))
        tiles.append(("card %s" % cid, img))

    if tiles:
        cv = Image.new("RGBA", (256 * len(tiles), 256), (40, 40, 50, 255))
        for i, (_, img) in enumerate(tiles):
            cv.alpha_composite(img, (i * 256, 0))
        pv = os.path.join(args.out, "_纪念卡道具图标_对比预览.png")
        cv.convert("RGB").save(pv)
        print("预览:", pv)


if __name__ == "__main__":
    main()
