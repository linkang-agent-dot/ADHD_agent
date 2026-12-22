"""v2.3d：礼包专区 5 屏横幅描述（Top/txt_desc）改字：「核心道具 ×2，每档本期限购 1」→「黑五专享！限时礼包双倍奖励！」。
不重跑 AI：在 *_fixed.png 上把原描述的白字像素做掩膜 inpaint 掉，再用同字号的白字 + 深色描边写新文案。领券页不动。
描述行位置按每张图实测（白字行检测）："""
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
C = ROOT / 'candidates_v23c'
NEW = '黑五专享！限时礼包双倍奖励！'
# (y0, y1, x0)：原描述行的上下沿与起点（1152×2048 返图实测）
POS = {'S1': (312, 341, 46), 'S2': (306, 335, 43), 'S3': (318, 348, 37), 'S5': (337, 365, 53), 'S6': (320, 348, 49)}
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

for k, (y0, y1, x0) in POS.items():
    src = C / k / f'{k}_fixed.png'
    rgb = np.array(Image.open(src).convert('RGB'))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    # 原描述只有约 420px 宽，右侧多出来的亮像素是横幅光效，不动
    X1 = min(x0 + 440, rgb.shape[1] - 1)
    box = rgb[y0 - 4:y1 + 5, x0 - 6:X1]
    txt = (box.min(2) > 185).astype(np.uint8) * 255          # 白字
    dark = (box.max(2) < 70).astype(np.uint8) * 255          # 描边
    m = cv2.dilate(cv2.bitwise_or(txt, cv2.dilate(dark, np.ones((2, 2), np.uint8)) & cv2.dilate(txt, np.ones((7, 7), np.uint8))), np.ones((5, 5), np.uint8))
    mask = np.zeros(rgb.shape[:2], np.uint8); mask[y0 - 4:y1 + 5, x0 - 6:X1] = m
    bgr = cv2.inpaint(bgr, mask, 7, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    size = round((y1 - y0) * 0.95)
    f = ImageFont.truetype(FONT, size)
    ImageDraw.Draw(im).text((x0, (y0 + y1) // 2), NEW, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(25, 20, 30), anchor='lm')
    im.save(C / k / f'{k}_fixed_desc.png')
    print('ok', k, size)
