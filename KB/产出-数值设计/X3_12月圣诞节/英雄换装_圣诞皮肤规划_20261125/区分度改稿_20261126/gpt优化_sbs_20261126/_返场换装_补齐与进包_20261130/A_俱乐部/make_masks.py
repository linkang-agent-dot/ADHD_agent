"""返场换装 5 张点击遮罩 896x1200（红=头 绿=身 蓝=手 黑=忽略）。
做法：换装严锁原皮姿势，idle 又按原皮 idle 外框归一化 → 直接继承原皮现役遮罩（source_orig/{orig}_mask.png）的分区，
再用换装自己的 idle 首帧 alpha 裁剪（人物外的像素清零），保证和换装 idle 首帧对齐；按 Unity 导入（多数投票降采样到 R8）模拟验三区都在。
叠图：遮罩叠在换装真实 idle 首帧上（mask_final_qa/{code}_mask896_on_real_idle.png），另出原皮遮罩叠原皮 idle 作对照。路径一律正斜杠。"""
import cv2, json, hashlib, numpy as np
from scipy.ndimage import distance_transform_edt
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).parent; OUT = R / 'out'; O = R / 'mask_final_qa'; O.mkdir(exist_ok=True)
ORIG = {'LS': 'RoleF1043_104301', 'LN': 'RoleF1045_104502', 'YM': 'RoleF1042_104205', 'FA': 'RoleF1030_103001', 'FB': 'RoleF1030_103001'}
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)


def first(p):
    c = cv2.VideoCapture(Path(p).as_posix()); ok, f = c.read(); c.release(); assert ok, p; return cv2.cvtColor(f, cv2.COLOR_BGR2RGB)


def overlay(rgb, mask12):
    A = rgb[:, 810:, 0].astype(float) / 255
    comp = np.clip(rgb[:, :810] * A[:, :, None] + np.array([185, 154, 120]) * (1 - A[:, :, None]), 0, 255).astype(np.uint8)
    comp12 = cv2.resize(comp, (896, 1200), interpolation=cv2.INTER_LANCZOS4); ov = comp12.copy(); sel = np.any(mask12 > 0, axis=2)
    ov[sel] = (comp12[sel] * .55 + mask12[sel] * .45).astype(np.uint8); return ov


man = []; tiles = []
for code, orig in ORIG.items():
    om = np.array(Image.open(R / 'source_orig' / f'{orig}_mask.png').convert('RGB')); assert om.shape[:2] == (1200, 896)
    idle = OUT / f'{code}_idle_sbs.mp4'; rgb = first(idle); A = rgb[:, 810:, 0]
    sup = cv2.resize(A, (896, 1200), interpolation=cv2.INTER_NEAREST)
    full = om.copy(); full[sup <= 32] = 0
    # 换装轮廓比原皮略宽（如 YM 下摆/袖口新加的毛边）→ 人物内但原遮罩没覆盖的像素按最近分区补齐，避免边缘点了没反应
    gap = (sup > 32) & ~np.any(full > 32, axis=2); filled = int(gap.sum())
    if filled:
        _, (iy, ix) = distance_transform_edt(~np.any(full > 32, axis=2), return_indices=True); full[gap] = full[iy[gap], ix[gap]]
    path = OUT / f'{code}_mask.png'; Image.fromarray(full).save(path)
    labels = np.where(full[:, :, 0] > 32, 64, np.where(full[:, :, 2] > 32, 255, np.where(full[:, :, 1] > 32, 128, 0))).astype(np.uint8)
    counts = {str(v): int((labels == v).sum()) for v in [0, 64, 128, 255]}
    orig_counts = {str(v): int((np.where(om[:, :, 0] > 32, 64, np.where(om[:, :, 2] > 32, 255, np.where(om[:, :, 1] > 32, 128, 0))) == v).sum()) for v in [64, 128, 255]}
    th = 512; tw = round(896 * 512 / 1200); imp = np.zeros((th, tw), np.uint8)
    for y in range(th):
        sy0 = y * 1200 // th; sy1 = max(sy0 + 1, (y + 1) * 1200 // th)
        for x in range(tw):
            sx0 = x * 896 // tw; sx1 = max(sx0 + 1, (x + 1) * 896 // tw); b = labels[sy0:sy1, sx0:sx1]
            h = int((b == 64).sum()); bo = int((b == 128).sum()); ha = int((b == 255).sum())
            imp[y, x] = 0 if h + bo + ha == 0 else 255 if ha >= h and ha >= bo else 64 if h >= bo else 128
    survive = {str(v): int((imp == v).sum()) for v in [64, 128, 255]}
    ok = all(counts[str(v)] > 100 for v in [64, 128, 255]) and all(survive[k] > 20 for k in survive)
    ov_new = overlay(rgb, full); Image.fromarray(ov_new).save(O / f'{code}_mask896_on_real_idle.png')
    ov_old = overlay(first(R / 'source_orig' / f'{orig}_idle_sbs.mp4'), om)
    t = Image.new('RGB', (896 * 2, 1240), 'white'); t.paste(Image.fromarray(ov_old), (0, 40)); t.paste(Image.fromarray(ov_new), (896, 40))
    d = ImageDraw.Draw(t); d.text((6, 8), f'{orig} orig mask on orig idle', font=F, fill='black'); d.text((902, 8), f'{code} mask on {code} idle (896x1200)', font=F, fill='black')
    t.save(O / f'{code}_orig_vs_new.jpg', quality=88); tiles.append(cv2.resize(ov_new, (336, 450)))
    man.append({'code': code, 'path': path.as_posix(), 'size': [896, 1200], 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'idle': idle.as_posix(),
                'source': f'inherit source_orig/{orig}_mask.png zones, clipped by {code} idle first-frame alpha', 'zone_pixel_counts': counts, 'filled_from_nearest_zone_px': filled,
                'orig_zone_pixel_counts': orig_counts, 'r8_import_survive': survive, 'pass': ok, 'overlay': (O / f'{code}_mask896_on_real_idle.png').as_posix()})
Image.fromarray(np.concatenate(tiles, 1)).save(O / 'all5_mask_on_real_idle.jpg', quality=90)
(R / 'mask_final_validation.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps([{k: x[k] for k in ['code', 'zone_pixel_counts', 'orig_zone_pixel_counts', 'pass']} for x in man]))
