"""人物本体外框（去掉细长道具：权杖/细剑/手杖），只给「idle 对齐同英雄现役 idle」这一步用。
alpha>32 → 椭圆核 k 开运算去掉细杆 → 取最大连通域 → 顶/底 = 该域上下沿（只在人物中轴 ±W 列内取顶，避免权杖顶十字抬高人物高）；
水平中心 = 躯干带（人物高 22%~50%）里 alpha 质量的中位数 x。"""
import cv2, numpy as np


def person_box(a, k=9, half_w=110):
    m = (a > 32).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = lab == i
    ys, xs = np.where(m); foot = int(ys.max()); top0 = int(ys.min()); h0 = foot - top0
    band = m[top0 + int(.22 * h0): top0 + int(.50 * h0)]; bx = np.where(band)[1]; cx = float(np.median(bx))
    cols = slice(max(0, int(cx - half_w)), int(cx + half_w)); top = int(np.where(m[:, cols].any(1))[0].min())
    return {'top': top, 'foot': foot, 'height': foot - top + 1, 'cx': cx}
