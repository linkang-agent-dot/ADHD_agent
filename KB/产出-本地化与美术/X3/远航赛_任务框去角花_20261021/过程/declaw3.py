"""去方框四角装饰角花 v3（远航赛任务底板/详情面板用）。
边框（离边 < FE 像素）= 同侧边中段干净条斜角拼接；边框以内被角花压住的区域（R×R 内）= 本行底色（该行中段中位数，滤掉细水印线），保留纵向渐变。
用法：python declaw3.py <in.png> <out.png> <边框实宽FE> <角花范围R>"""
import sys
import numpy as np
from PIL import Image, ImageOps


def fix_tl(img, FE, R):
    W, H = img.size
    arr = np.array(img); src = arr.copy()
    base = np.median(src[:, W // 4: W * 3 // 4, :], axis=1)
    tx, ly = W // 2, H // 2
    for y in range(R):
        for x in range(R):
            if x < FE or y < FE:
                if y < FE and (y <= x or x >= FE):
                    arr[y, x] = src[y, tx + x - R // 2]
                else:
                    arr[y, x] = src[ly + y - R // 2, x]
            else:
                arr[y, x] = base[y]
    return Image.fromarray(arr)


def declaw(path, out, FE, R):
    im = Image.open(path).convert('RGBA')
    for f in (lambda i: i, ImageOps.mirror, ImageOps.flip, lambda i: ImageOps.flip(ImageOps.mirror(i))):
        im = f(fix_tl(f(im), FE, R))
    im.save(out)


if __name__ == '__main__':
    declaw(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
