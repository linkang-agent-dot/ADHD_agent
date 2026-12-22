"""终验：对 payload/ 下 54 支 + 6 张遮罩逐个独立复核（不信前面脚本的结论），写 manifest.json，出每套首/中/尾总览图。
判据：ffprobe 1620x1080 / 30fps / 无音轨；首尾接缝 SSIM(前景ROI灰度) >= 0.94；全程脚底Y 与同套 idle 首帧脚底差 <= 3px；遮罩 896x1200。"""
import cv2, json, hashlib, subprocess, numpy as np
from pathlib import Path
from skimage.metrics import structural_similarity
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
R = Path(__file__).parent; P = R / 'payload'; O = R / 'overview'; O.mkdir(exist_ok=True)
HERO = {'102803': '1028', '103407': '1034'}
ACTS = ['idle', 'greet', 'reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high']
FONT = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 15)
copy_log = {}  # 本批 18 支全部新做，无复制
prod = {Path(x['path']).name: x for x in json.loads((R / 'production_manifest.json').read_text(encoding='utf-8'))} if (R / 'production_manifest.json').exists() else {}
_plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); _pt = {x['task_id']: x for x in _plan['processing_tasks']}
S = Path('C:/Users/linkang/.claude/skills/x3-media/state/tasks')


def chain(sbs_tid):
    m = _pt[sbs_tid]['parent_task_id']; r = _pt[m]['parent_task_id']
    g = lambda t: (json.loads((S / f'{t}.json').read_text(encoding='utf-8'))['params'].get('_grfal_task_id'))
    return {'raw_task': r, 'raw_grfal': g(r), 'matte_task': m, 'matte_grfal': g(m), 'sbs_task': sbs_tid, 'sbs_grfal': g(sbs_tid)}


masks = {Path(x['path']).name: x for x in json.loads((R / 'mask_final_validation.json').read_text(encoding='utf-8'))}


def bounds(a):
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 25]; ys, xs = np.where(np.isin(lab, keep))
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def comp(f):
    a = f[:, 810:, 0:1].astype(float) / 255
    return np.clip(f[:, :810] * a + np.array([185, 154, 120]) * (1 - a), 0, 255).astype(np.uint8)


def check(p, idle_foot):
    pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)]))
    v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; aud = sum(s['codec_type'] == 'audio' for s in pr['streams'])
    c = cv2.VideoCapture(str(p)); frames = []; feet = []
    while True:
        ok, f = c.read()
        if not ok: break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); feet.append(bounds(f[:, 810:, 0])[3]); frames.append(f) if len(frames) < 1 else None; last = f
    c.release(); n = len(feet)
    c = cv2.VideoCapture(str(p)); c.set(1, n // 2); _, mid = c.read(); c.release(); mid = cv2.cvtColor(mid, cv2.COLOR_BGR2RGB)
    first = frames[0]; A0 = first[:, 810:, 0]; A1 = last[:, 810:, 0]; u = np.maximum(A0, A1) > 32; ys, xs = np.where(u)
    roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    ssim = float(structural_similarity(cv2.cvtColor(first[:, :810], cv2.COLOR_RGB2GRAY)[roi], cv2.cvtColor(last[:, :810], cv2.COLOR_RGB2GRAY)[roi], data_range=255))
    dev = max(abs(y - idle_foot) for y in feet) if idle_foot is not None else 0
    spec_ok = v['width'] == 1620 and v['height'] == 1080 and v['r_frame_rate'] == '30/1' and aud == 0 and v['codec_name'] == 'h264' and v.get('profile') == 'High' and v.get('level') == 40 and v.get('pix_fmt') == 'yuv420p'
    return {'width': v['width'], 'height': v['height'], 'r_frame_rate': v['r_frame_rate'], 'codec': v['codec_name'], 'pix_fmt': v.get('pix_fmt'), 'profile': v.get('profile'), 'level': v.get('level'), 'audio_streams': aud,
            'frames': n, 'duration': float(pr['format']['duration']), 'seam_ssim': round(ssim, 4), 'foot_y_first': feet[0], 'foot_y_range': [min(feet), max(feet)],
            'idle_foot_y': idle_foot, 'foot_y_max_dev_vs_idle': dev,
            'pass': {'spec': spec_ok, 'seam_ssim>=0.94': ssim >= 0.94, 'foot_dev<=3': dev <= 3}}, (first, mid, last)


man = {'generated': __import__('datetime').datetime.now().isoformat(timespec='seconds'), 'videos': [], 'masks': [], 'missing': []}
for sid, hero in HERO.items():
    idle = P / f'RoleF{hero}_{sid}_idle_sbs.mp4'; c = cv2.VideoCapture(str(idle)); _, f = c.read(); c.release()
    idle_foot = bounds(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)[:, 810:, 0])[3]
    sheet = Image.new('RGB', (3 * 180 + 150, len(ACTS) * 240 + 30), '#f2eee6'); d = ImageDraw.Draw(sheet)
    d.text((5, 6), f'RoleF{hero}_{sid}  first | middle | last   (idle foot_y={idle_foot})', font=FONT, fill='#111')
    for i, act in enumerate(ACTS):
        name = f'RoleF{hero}_{sid}_{act}_sbs.mp4'; p = P / name
        if not p.exists(): man['missing'].append(name); d.text((5, 30 + i * 240 + 100), f'{act}: MISSING', font=FONT, fill='#c00'); continue
        r, fr = check(p, idle_foot)
        src = copy_log.get(name); pm = prod.get(name)
        r.update({'file': name, 'path': str(p), 'skin': sid, 'hero': hero, 'action': act, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                  'source': ({'type': 'copied', 'from': src['src'], 'old_skin': src['old_skin']} if src else
                             {'type': 'new', 'revision': pm['revision'] if pm else None, **(chain(pm['task_id']) if pm else {}), 'fixed_affine': pm.get('fixed_affine') if pm else None, 'person_align': pm.get('person_align') if pm else None})})
        man['videos'].append(r)
        ok = all(r['pass'].values())
        for k, im in enumerate(fr): sheet.paste(Image.fromarray(comp(im)).resize((180, 240), Image.Resampling.LANCZOS), (150 + k * 180, 30 + i * 240))
        d.text((5, 30 + i * 240 + 80), act, font=FONT, fill='#111')
        d.text((5, 30 + i * 240 + 100), f"{'copied' if src else 'new ' + (pm['revision'] if pm else '')}", font=FONT, fill='#555')
        d.text((5, 30 + i * 240 + 120), f"ssim {r['seam_ssim']:.3f}", font=FONT, fill='#111' if r['pass']['seam_ssim>=0.94'] else '#c00')
        d.text((5, 30 + i * 240 + 140), f"foot dev {r['foot_y_max_dev_vs_idle']}", font=FONT, fill='#111' if r['pass']['foot_dev<=3'] else '#c00')
        d.text((5, 30 + i * 240 + 160), 'PASS' if ok else 'FAIL', font=FONT, fill='#070' if ok else '#c00')
    sheet.save(O / f'RoleF{hero}_{sid}_9支首中尾总览.jpg', quality=90)
    mp = P / f'RoleF{hero}_{sid}_mask.png'
    if mp.exists():
        im = Image.open(mp); mv = masks.get(mp.name, {})
        man['masks'].append({'file': mp.name, 'path': str(mp), 'size': list(im.size), 'mode': im.mode, 'sha256': hashlib.sha256(mp.read_bytes()).hexdigest(),
                             'pass': im.size == (896, 1200) and im.mode == 'RGB', 'source': 'new: zones drawn on this batch real idle first frame',
                             'zone_pixel_counts': mv.get('zone_pixel_counts'), 'overlay': mv.get('overlay')})
    else: man['missing'].append(mp.name)
man['summary'] = {'videos': len(man['videos']), 'videos_pass': sum(all(v['pass'].values()) for v in man['videos']),
                  'copied': sum(v['source']['type'] == 'copied' for v in man['videos']), 'new': sum(v['source']['type'] == 'new' for v in man['videos']),
                  'masks': len(man['masks']), 'masks_pass': sum(m['pass'] for m in man['masks']),
                  'fails': [{'file': v['file'], 'pass': v['pass'], 'ssim': v['seam_ssim'], 'foot_dev': v['foot_y_max_dev_vs_idle']} for v in man['videos'] if not all(v['pass'].values())]}
(R / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8'); print(json.dumps(man['summary'], ensure_ascii=False, indent=1), man['missing'])
