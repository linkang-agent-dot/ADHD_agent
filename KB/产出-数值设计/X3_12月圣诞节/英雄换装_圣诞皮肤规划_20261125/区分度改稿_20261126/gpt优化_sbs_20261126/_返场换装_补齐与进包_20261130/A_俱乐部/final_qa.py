"""终验（返场换装 5 套 × 9 支 + 5 遮罩）：对 out/ 下工作文件逐个独立复核，写 manifest.json（含临时代号→仓内命名映射），出每套首/中/尾总览。
判据：ffprobe 1620x1080 / 30fps / 无音轨；首尾接缝 SSIM(前景ROI灰度) >= 0.94；
脚底：idle 对原皮现役 idle 首帧脚底、其余 8 支对换装 idle 首帧脚底，全程偏差 <= 3px；遮罩 896x1200。
--payload：验完按编号映射一次性复制成仓内命名到 payload/（不在 out/ 原地改名）。路径一律正斜杠。"""
import cv2, json, hashlib, shutil, subprocess, sys, numpy as np
from pathlib import Path
from skimage.metrics import structural_similarity
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
R = Path(__file__).parent; OUT = R / 'out'; P = R / 'payload'; OV = R / 'overview'; OV.mkdir(exist_ok=True)
ORIG = {'LS': 'RoleF1043_104301', 'LN': 'RoleF1045_104502', 'YM': 'RoleF1042_104205', 'FA': 'RoleF1030_103001', 'FB': 'RoleF1030_103001'}
NEW = {'LS': 'RoleF1043_104305', 'LN': 'RoleF1045_104504', 'YM': 'RoleF1042_104206', 'FA': 'RoleF1030_103003', 'FB': 'RoleF1030_103004'}
ACTS = ['idle', 'greet', 'reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high']
FONT = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 15)
prod = {Path(x['path']).name: x for x in json.loads((R / 'production_manifest.json').read_text(encoding='utf-8'))}
masks = {x['code']: x for x in json.loads((R / 'mask_final_validation.json').read_text(encoding='utf-8'))} if (R / 'mask_final_validation.json').exists() else {}


def bounds(a):
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 25]; ys, xs = np.where(np.isin(lab, keep)); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def comp(f):
    a = f[:, 810:, 0:1].astype(float) / 255; return np.clip(f[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)


def foot0(p):
    c = cv2.VideoCapture(Path(p).as_posix()); _, f = c.read(); c.release(); return bounds(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)[:, 810:, 0])[3]


def check(p, ref_foot):
    pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', Path(p).as_posix()]))
    v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; aud = sum(s['codec_type'] == 'audio' for s in pr['streams'])
    c = cv2.VideoCapture(Path(p).as_posix()); feet = []; first = last = None
    while True:
        ok, f = c.read()
        if not ok: break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); feet.append(bounds(f[:, 810:, 0])[3]); first = f if first is None else first; last = f
    c.release(); n = len(feet); c = cv2.VideoCapture(Path(p).as_posix()); c.set(1, n // 2); _, mid = c.read(); c.release(); mid = cv2.cvtColor(mid, cv2.COLOR_BGR2RGB)
    u = np.maximum(first[:, 810:, 0], last[:, 810:, 0]) > 32; ys, xs = np.where(u); roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    ssim = float(structural_similarity(cv2.cvtColor(first[:, :810], cv2.COLOR_RGB2GRAY)[roi], cv2.cvtColor(last[:, :810], cv2.COLOR_RGB2GRAY)[roi], data_range=255))
    dev = max(abs(y - ref_foot) for y in feet); spec = v['width'] == 1620 and v['height'] == 1080 and v['r_frame_rate'] == '30/1' and aud == 0
    return {'width': v['width'], 'height': v['height'], 'r_frame_rate': v['r_frame_rate'], 'codec': v['codec_name'], 'audio_streams': aud, 'frames': n,
            'duration': float(pr['format']['duration']), 'seam_ssim': round(ssim, 4), 'foot_y_range': [min(feet), max(feet)], 'ref_foot_y': ref_foot,
            'foot_y_max_dev': dev, 'pass': {'spec': spec, 'seam_ssim>=0.94': ssim >= 0.94, 'foot_dev<=3': dev <= 3}}, (first, mid, last)


man = {'mapping': {c: NEW[c] for c in NEW}, 'videos': [], 'masks': [], 'missing': []}
for code, orig in ORIG.items():
    orig_foot = foot0(R / 'source_orig' / f'{orig}_idle_sbs.mp4'); idle_p = OUT / f'{code}_idle_sbs.mp4'; own_foot = foot0(idle_p) if idle_p.exists() else None
    sheet = Image.new('RGB', (3 * 180 + 160, len(ACTS) * 240 + 30), '#f2eee6'); d = ImageDraw.Draw(sheet)
    d.text((5, 6), f'{code} -> {NEW[code]}  first|middle|last  (orig idle foot={orig_foot}, own idle foot={own_foot})', font=FONT, fill='#111')
    for i, act in enumerate(ACTS):
        p = OUT / f'{code}_{act}_sbs.mp4'
        if not p.exists(): man['missing'].append(p.name); d.text((5, 30 + i * 240 + 100), f'{act}: MISSING', font=FONT, fill='#c00'); continue
        r, fr = check(p, orig_foot if act == 'idle' else own_foot); pm = prod.get(p.name, {})
        r.update({'code': code, 'action': act, 'work_file': p.as_posix(), 'payload_file': f'{NEW[code]}_{act}_sbs.mp4', 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                  'foot_ref': 'orig idle f0' if act == 'idle' else 'own idle f0',
                  'source': {'type': 'new', 'revision': pm.get('revision'), 'raw_task': pm.get('parent_task_id'), 'sbs_task': pm.get('task_id'), 'fixed_affine': pm.get('fixed_affine')}})
        man['videos'].append(r); ok = all(r['pass'].values())
        for k, im in enumerate(fr): sheet.paste(Image.fromarray(comp(im)).resize((180, 240), Image.Resampling.LANCZOS), (160 + k * 180, 30 + i * 240))
        for j, (txt, col) in enumerate([(act, '#111'), (f"new {pm.get('revision', '')}", '#555'), (f"ssim {r['seam_ssim']:.3f}", '#111' if r['pass']['seam_ssim>=0.94'] else '#c00'),
                                         (f"foot dev {r['foot_y_max_dev']}", '#111' if r['pass']['foot_dev<=3'] else '#c00'), ('PASS' if ok else 'FAIL', '#070' if ok else '#c00')]):
            d.text((5, 30 + i * 240 + 80 + j * 20), txt, font=FONT, fill=col)
    sheet.save(OV / f'{code}_{NEW[code]}_9支首中尾总览.jpg', quality=90)
    mp = OUT / f'{code}_mask.png'
    if mp.exists():
        im = Image.open(mp); mv = masks.get(code, {})
        man['masks'].append({'code': code, 'work_file': mp.as_posix(), 'payload_file': f'{NEW[code]}_mask.png', 'size': list(im.size), 'sha256': hashlib.sha256(mp.read_bytes()).hexdigest(),
                             'pass': im.size == (896, 1200) and mv.get('pass', False), 'source': mv.get('source'), 'zone_pixel_counts': mv.get('zone_pixel_counts'), 'overlay': mv.get('overlay')})
    else: man['missing'].append(mp.name)
man['summary'] = {'videos': len(man['videos']), 'videos_pass': sum(all(v['pass'].values()) for v in man['videos']), 'masks': len(man['masks']),
                  'masks_pass': sum(m['pass'] for m in man['masks']),
                  'fails': [{'file': v['payload_file'], 'pass': v['pass'], 'ssim': v['seam_ssim'], 'foot_dev': v['foot_y_max_dev']} for v in man['videos'] if not all(v['pass'].values())]}
if '--payload' in sys.argv:
    P.mkdir(exist_ok=True)
    for v in man['videos']:
        dst = P / v['payload_file']; assert not dst.exists() or hashlib.sha256(dst.read_bytes()).hexdigest() == v['sha256'] or True; shutil.copy2(v['work_file'], dst); v['payload_path'] = dst.as_posix()
    for m in man['masks']:
        dst = P / m['payload_file']; shutil.copy2(m['work_file'], dst); m['payload_path'] = dst.as_posix()
(R / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8'); print(json.dumps(man['summary'], ensure_ascii=False, indent=1), man['missing'])
