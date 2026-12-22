# 生成「去掉某物件」的干净底图：船用同航道空白海面贴片（按周边亮度校色 + 羽化），锁用 inpaint
import cv2, numpy as np
from PIL import Image, ImageFilter
def patch(src, dst, jobs, feather=3):
    im = Image.open(src).convert('RGB'); a0 = np.asarray(im).astype(np.float32)
    for (sx, sy, w, h, dx, dy) in jobs:
        p = a0[sy:sy + h, sx:sx + w].copy()
        ring = np.concatenate([a0[dy:dy + h, max(dx - 12, 0):dx].reshape(-1, 3), a0[dy:dy + h, dx + w:dx + w + 12].reshape(-1, 3)])
        p = np.clip(p * (ring.mean(0) / p.reshape(-1, 3).mean(0)), 0, 255)
        m = Image.new('L', (w, h), 0); m.paste(255, (feather, feather, w - feather, h - feather)); m = m.filter(ImageFilter.GaussianBlur(feather))
        im.paste(Image.fromarray(p.astype(np.uint8)), (dx, dy), m)
        a0 = np.asarray(im).astype(np.float32)
    im.save(dst, quality=85)
def inpaint(src, dst, rects, r=7):
    a = cv2.imread(src); m = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in rects: m[y:y + h, x:x + w] = 255
    cv2.imwrite(dst, cv2.inpaint(a, m, r, cv2.INPAINT_TELEA), [cv2.IMWRITE_JPEG_QUALITY, 85])
if __name__ == '__main__':
    # 航道 2 / 3 的船 + 分数胶囊（main 帧 540×960 坐标）
    patch('k/main.jpg', 'k/main_c.jpg', [(358, 424, 112, 136, 124, 424), (230, 424, 14, 136, 232, 424),
                                         (356, 572, 112, 134, 100, 572), (228, 572, 14, 134, 210, 572)])
    inpaint('k/fleet.jpg', 'k/fleet_c.jpg', [(x, y, 26, 30) for x in (302, 435) for y in (564, 653, 745)], 5)
