"""阿迪娜弹弹乐机台后处理：4:5 绿幕出图 → 等比缩放回原版尺寸（裁掉左右补边）→ 自身绿幕抠轮廓 + 去绿溢。
用法: python post_machine.py <AI图> <原版机台png> <补边像素> <输出png>
结构底图 = 原版机台左右各补 pad 像素绿幕凑成 4:5（普通 1024→1042 pad=9；福利关 802→812 pad=5）。"""
import sys
import numpy as np
from PIL import Image, ImageFilter


def main(src, ref, pad, out):
    pad = int(pad)
    r = Image.open(ref); W, H = r.size
    ai = Image.open(src).convert('RGB').resize((W + 2 * pad, H), Image.LANCZOS).crop((pad, 0, pad + W, H))
    a = np.asarray(ai).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    green = np.clip((G - np.maximum(R, B) - 25) / 50, 0, 1)        # 绿幕程度 0~1
    alpha = 1 - green
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))).astype(np.float32) / 255
    # 去绿溢：G 不许高于 max(R,B)
    a[..., 1] = np.minimum(G, np.maximum(R, B) + 6)
    rgba = np.dstack([a, alpha * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(out)
    print('saved', out, (W, H), 'opaque %.1f%%' % (100 * (alpha > 0.5).mean()))


if __name__ == '__main__':
    main(*sys.argv[1:5])
