"""礼包视频首尾帧：同一背景上，首帧=104006 现役立绘，尾帧=新配色立绘，两者像素对位（同一仿射）。1080x1920。"""
import os, json, numpy as np, cv2
from PIL import Image, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
bg = Image.open(B + '/_work/raw/ELB_backdrop_r1.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
AF = np.array(json.load(open(B + '/ELB/ELB_2D_qa.json', encoding='utf-8'))['F']['master_to_F_affine'])
PH, FOOT, CX = 1480, 1770, 540                      # 人物高 / 脚底 y / 水平中心（1080x1920）
s = PH / 1412.0                                      # 立绘坐标 → 画布
T_F = np.array([[s, 0, CX - 511 * s], [0, s, FOOT - 1489 * s]])   # 立绘外框 x63..959 中心 511，脚底 1489
def place(rgba, A):
    p = rgba.astype(np.float32); p[..., :3] *= p[..., 3:4] / 255
    o = cv2.warpAffine(p, A.astype(np.float32), (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return np.clip(o, 0, 255)
old = place(np.array(Image.open(B + '/_现役参考/Role_F_40_Skin06.png').convert('RGBA')), T_F)
A_new = (np.vstack([T_F, [0, 0, 1]]) @ np.vstack([AF, [0, 0, 1]]))[:2]
new = place(np.array(Image.open(B + '/ELB/ELB_master_rgba_1536x2048.png')), A_new)
def comp(fg, name):
    base = np.array(bg).astype(np.float32)
    # 脚下软阴影
    sh = np.zeros((1920, 1080), np.float32); cv2.ellipse(sh, (CX + 40, FOOT + 6), (250, 26), 0, 0, 360, 1, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 18) * 0.55
    base *= (1 - sh[..., None])
    a = fg[..., 3:4] / 255
    out = fg[..., :3] + base * (1 - a)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'{B}/_work/video/{name}')
comp(old, 'ELB_pack_first_104006.png'); comp(new, 'ELB_pack_last_iceblue.png')
