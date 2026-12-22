# -*- coding: utf-8 -*-
"""船长头像框绿幕抠图：外圈背景 + 中心头像孔都是绿（孔不和画布边连通，所以去「面积 >2000 的强绿连通块」而非只去边缘连通）。
用法：在本目录跑 python cut_frame.py → 候选/*_full.png、*_256.png + 新旧对比_船长头像框.png
"""
import glob
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

os.makedirs('候选', exist_ok=True)
for raw in sorted(glob.glob(os.path.join('raw', 'captain_frame_raw*.png'))):
    im = np.asarray(Image.open(raw).convert('RGB')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gr = g - np.maximum(r, b)
    strong = gr > 60
    lab, n = ndimage.label(strong)
    sizes = ndimage.sum(strong, lab, range(1, n + 1))
    bg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 2000])
    near = ndimage.binary_dilation(bg, iterations=3) & ~bg
    a = np.ones(gr.shape, np.float32)
    a[bg] = 0
    soft = np.clip(1 - (gr - 10) / 50.0, 0, 1)
    a[near] = soft[near]
    band = ndimage.binary_dilation(bg, iterations=6) & ~bg
    g2 = np.where(band, np.minimum(g, np.maximum(r, b)), g)
    out = Image.fromarray(np.dstack([r, g2, b, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    H, W = a.shape
    s = min(H, W)
    out = out.crop(((W - s) // 2, (H - s) // 2, (W - s) // 2 + s, (H - s) // 2 + s))
    name = os.path.splitext(os.path.basename(raw))[0]
    out.save(os.path.join('候选', name + '_full.png'))
    out.resize((256, 256), Image.LANCZOS).save(os.path.join('候选', name + '_256.png'))
    print(name, 'ok')

AF = r'C:/x3-project/client/Assets/Res/UI/Spirits/Personalise/AvatarFrame/'
ims = [Image.open(AF + 'Img_Player_AvatarFrame_regatta_captain.png'),
       Image.open(os.path.join('候选', 'captain_frame_raw_256.png')),
       Image.open(os.path.join('候选', 'captain_frame_raw_alt1_256.png')),
       Image.open(AF + 'Img_Player_AvatarFrame_winemaking01.png')]
c = Image.new('RGBA', (4 * 276 + 20, 296), (40, 44, 60, 255))
for i, im in enumerate(ims):
    tile = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    ImageDraw.Draw(tile).ellipse((50, 50, 206, 206), fill=(150, 170, 200, 255))  # 模拟头像
    tile.alpha_composite(im.convert('RGBA').resize((256, 256)))
    c.alpha_composite(tile, (20 + i * 276, 20))
c.convert('RGB').save('新旧对比_船长头像框.png')
print('sheet ok')
