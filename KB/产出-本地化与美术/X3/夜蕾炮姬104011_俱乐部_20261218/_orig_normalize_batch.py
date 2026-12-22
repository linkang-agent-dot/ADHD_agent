"""照抄 101703 normalize_batch.py：整支一次固定仿射 + 鞋部相位相关稳定；差异只在目标：
目标人物高/脚底Y/水平中心 = 同套已复制 idle 首帧的 alpha 外框（不是 101703 的固定 951/1004）。输出 payload/RoleF{hero}_{skin}_{action}_sbs.mp4。
用法：python normalize_batch.py                    处理 batch_plan 里 sbs 成功且该动作还没成片的；
      python normalize_batch.py --redo SID ACT REV  指定某版本重做/替换"""
import cv2, numpy as np, json, subprocess, hashlib, sys
from pathlib import Path
from skimage.metrics import structural_similarity
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
R = Path(__file__).parent; S = Path('C:/Users/linkang/.claude/skills/x3-media'); PAY = R / 'payload'; QA = R / 'batch_qa'; QA.mkdir(exist_ok=True)
HERO = {'102803': '1028', '103407': '1034'}
import sys as _s; _s.path.insert(0, str(Path(__file__).parent)); from person_box import person_box
FONT = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 16)


def clean_bounds(a):
    n, lab, stats, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 25]; m = np.isin(lab, keep); ys, xs = np.where(m)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def probe(p): return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)]))


def encode(p, fps):
    return subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1620x1080', '-r', str(fps), '-i', '-', '-vf', 'fps=30', '-an',
                             '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(p)], stdin=subprocess.PIPE)


def rgb_at(p, k):
    c = cv2.VideoCapture(str(p)); c.set(cv2.CAP_PROP_POS_FRAMES, k); ok, f = c.read(); c.release(); assert ok; return cv2.cvtColor(f, cv2.COLOR_BGR2RGB)


# 传说皮没有现成 idle：它自己的 idle 对齐同英雄至尊默认 idle（人物高/脚底/水平中心），其余 8 支再对齐它自己的 idle
# 12-11：两款新皮都没有同英雄至尊皮 → idle 对齐同英雄现役俱乐部 idle（从 origin/dev_festival 取到 ref_idle/）。
# 新皮手持权杖/细剑、参照皮手持手杖/无，整框会被道具带偏 → 这一步用 person_box（去细长道具后的人物本体：高、脚底、躯干中心）对齐。
IDLE_REF = {'102803': R / 'ref_idle' / 'RoleF1028_102802_idle_sbs.mp4', '103407': R / 'ref_idle' / 'RoleF1034_103402_idle_sbs.mp4'}
TIGHT_SHOE = {}  # 需要时填，如 {'102803': 80}（长外裙进鞋窗 → phase_sane=False）


def idle_target(sid, act=None):
    p = IDLE_REF[sid] if (act == 'idle' and sid in IDLE_REF) else PAY / f'RoleF{HERO[sid]}_{sid}_idle_sbs.mp4'
    f = rgb_at(p, 0); return clean_bounds(f[:, 810:, 0]), Path(p).as_posix()


def split(bgr):
    nw = bgr.shape[1] // 2
    return (cv2.resize(bgr[:, :nw], (810, 1080), interpolation=cv2.INTER_LANCZOS4),
            cv2.resize(bgr[:, nw:, 2], (810, 1080), interpolation=cv2.INTER_LANCZOS4))


def production(rec):
    sid = rec['skin']; act = rec['action']; hero = HERO[sid]; native = Path(rec['native_path'])
    out = PAY / f'RoleF{hero}_{sid}_{act}_sbs.mp4'; qadir = QA / sid / act / rec['revision']; qadir.mkdir(parents=True, exist_ok=True)
    tb, idle_path = idle_target(sid, act); th = tb[3] - tb[1] + 1; tcx = (tb[0] + tb[2]) / 2
    cap = cv2.VideoCapture(str(native)); fps = cap.get(cv2.CAP_PROP_FPS); ok, bgr = cap.read(); assert ok
    _, firstA = split(bgr); box = clean_bounds(firstA); height = box[3] - box[1] + 1; scale = th / height; cx = (box[0] + box[2]) / 2
    M = np.array([[scale, 0, tcx - scale * cx], [0, scale, tb[3] - scale * box[3]]], np.float32); person = None
    if act == 'idle' and sid in IDLE_REF:  # 对齐参照皮的人物本体（不含道具）
        rp = person_box(rgb_at(IDLE_REF[sid], 0)[:, 810:, 0]); sp = person_box(firstA); scale = rp['height'] / sp['height']
        M = np.array([[scale, 0, rp['cx'] - scale * sp['cx']], [0, scale, rp['foot'] - scale * sp['foot']]], np.float32)
        person = {'ref': rp, 'src': sp, 'scale': scale}; tb = list(tb); tb[3] = rp['foot']
    # 鞋部窗口：目标脚底上方 ~100 行，以脚部 alpha 水平中心取 200 宽（101703 是写死坐标，这里按姿势自适应）
    aa0 = cv2.warpAffine(firstA, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=0); fy = tb[3]
    xs = np.where(aa0[max(0, fy - 30):fy + 1].max(0) > 32)[0]; fx = int((xs.min() + xs.max()) / 2) if len(xs) else 405
    WW, WH = 200, 105; x0 = int(np.clip(fx - 100, 0, 610)); y0 = int(np.clip(fy - 95, 0, 1080 - 105))
    if sid in TIGHT_SHOE:  # 大摆裙：默认窗口会吃到摆动的裙摆 → 相位判不可信不纠正；只框露在裙摆下的鞋
        WW = int(xs.max() - xs.min() + 60) // 2 * 2; WH = TIGHT_SHOE[sid]; x0 = int(np.clip(xs.min() - 30, 0, 810 - WW)); y0 = int(np.clip(fy - WH + 25, 0, 1080 - WH))
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0); phase_track = []; ref = None; window = cv2.createHanningWindow((WW, WH), cv2.CV_32F)
    while True:
        ok, bgr = cap.read()
        if not ok: break
        L, _ = split(bgr); cc = cv2.warpAffine(L, M, (810, 1080), flags=cv2.INTER_LANCZOS4)
        g = cv2.cvtColor(cc, cv2.COLOR_BGR2GRAY)[y0:y0 + WH, x0:x0 + WW].astype(np.float32)
        if ref is None: ref = g.copy()
        (dx, dy), resp = cv2.phaseCorrelate(ref.copy(), g.copy(), window); phase_track.append([float(dx), float(dy), float(resp)])
    sane = all(abs(q[0]) < 15 and abs(q[1]) < 15 for q in phase_track)
    active = sane and (max(abs(q[0]) for q in phase_track) > 1.5 or max(abs(q[1]) for q in phase_track) > 1.5)
    med = lambda i, k: -round(float(np.median([q[i] for q in phase_track[max(0, k - 2):min(len(phase_track), k + 3)]])))
    cy = [med(1, k) for k in range(len(phase_track))] if active else [0] * len(phase_track)
    cxl = [med(0, k) for k in range(len(phase_track))] if active else [0] * len(phase_track)
    cy[0] = cy[-1] = 0; cxl[0] = cxl[-1] = 0
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0); wr = encode(out, round(fps)); frames = 0
    while True:
        ok, bgr = cap.read()
        if not ok: break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB); nw = rgb.shape[1] // 2
        L = cv2.resize(rgb[:, :nw], (810, 1080), interpolation=cv2.INTER_LANCZOS4); A = cv2.resize(rgb[:, nw:, 0], (810, 1080), interpolation=cv2.INTER_LANCZOS4)
        L0 = cv2.warpAffine(L, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0)); A0 = cv2.warpAffine(A, M, (810, 1080), flags=cv2.INTER_LANCZOS4, borderValue=0)
        dy = cy[frames]; dx = cxl[frames]; L = np.zeros_like(L0); A = np.zeros_like(A0)
        lo = max(0, dy); hi = min(1080, 1080 + dy); xl = max(0, dx); xh = min(810, 810 + dx)
        L[lo:hi, xl:xh] = L0[lo - dy:hi - dy, xl - dx:xh - dx]; A[lo:hi, xl:xh] = A0[lo - dy:hi - dy, xl - dx:xh - dx]
        wr.stdin.write(np.concatenate([L, np.repeat(A[:, :, None], 3, axis=2)], axis=1).tobytes()); frames += 1
    cap.release(); wr.stdin.close(); assert wr.wait() == 0
    input_frames = frames; stats = []; cap = cv2.VideoCapture(str(out))
    while True:
        ok, bgr = cap.read()
        if not ok: break
        b = clean_bounds(bgr[:, 810:, 2]); stats.append({'bounds': b, 'height': b[3] - b[1] + 1, 'foot_y': b[3]})
    cap.release(); frames = len(stats)
    p = probe(out); vs = p['streams'][0]; dec = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'null', '-'], capture_output=True)
    first = rgb_at(out, 0); last = rgb_at(out, frames - 1); L0 = first[:, :810]; L1 = last[:, :810]; A0 = first[:, 810:, 0]; A1 = last[:, 810:, 0]
    u = (np.maximum(A0, A1) > 32); ys, xs = np.where(u); roi = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    ssim = float(structural_similarity(cv2.cvtColor(L0, cv2.COLOR_RGB2GRAY)[roi], cv2.cvtColor(L1, cv2.COLOR_RGB2GRAY)[roi], data_range=255))
    mae = float(np.abs(L0.astype(float) - L1.astype(float))[u].mean())
    contact = Image.new('RGB', (990, 486), '#e9e3d6'); d = ImageDraw.Draw(contact)
    d.text((5, 4), f'{sid} {act} {rec["revision"]} / first-middle-last  ssim={ssim:.3f}', font=FONT, fill='#222')
    for n, k in enumerate([0, frames // 2, frames - 1]):
        im = rgb_at(out, k); a = im[:, 810:, 0].astype(float) / 255
        comp = np.clip(im[:, :810].astype(float) * a[:, :, None] + np.array([185, 154, 120]) * (1 - a[:, :, None]), 0, 255).astype(np.uint8)
        contact.paste(Image.fromarray(comp).resize((330, 440), Image.Resampling.LANCZOS), (n * 330, 46)); d.text((n * 330 + 5, 25), f'{k / 30:.2f}s', font=FONT, fill='#222')
    contact.save(qadir / 'first_middle_last.jpg', quality=92)
    fys = [x['foot_y'] for x in stats]; dev = max(abs(y - tb[3]) for y in fys)
    result = {**rec, 'hero': hero, 'path': str(out), 'sha256': hashlib.sha256(out.read_bytes()).hexdigest(), 'frames': frames, 'duration': p['format']['duration'],
              'width': vs['width'], 'height': vs['height'], 'r_frame_rate': vs['r_frame_rate'], 'audio_streams': sum(1 for x in p['streams'] if x['codec_type'] == 'audio'),
              'decode_ok': dec.returncode == 0 and not dec.stderr, 'source_input_frames': input_frames, 'source_fps': fps, 'source_first_bbox': box, 'fixed_affine': M.tolist(),
              'idle_reference': idle_path, 'idle_first_bbox': tb, 'person_align': person, 'shoe_window': [x0, y0, WW, WH], 'phase_sane': sane, 'source_shoe_phase_track': phase_track,
              'max_vertical_correction_pixels': max(abs(y) for y in cy), 'max_horizontal_correction_pixels': max(abs(x) for x in cxl),
              'first_frame_bounds': stats[0]['bounds'], 'height_range': [min(x['height'] for x in stats), max(x['height'] for x in stats)],
              'foot_y_range': [min(fys), max(fys)], 'idle_foot_y': tb[3], 'foot_y_max_dev_vs_idle': dev,
              'seam': {'foreground_roi_ssim': ssim, 'foreground_union_rgb_mae_0_255': mae}, 'contact_sheet': str(qadir / 'first_middle_last.jpg')}
    (qadir / 'metrics.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8'); return result


if __name__ == '__main__':
    plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); mp = R / 'production_manifest.json'
    skins = None  # --skins a,b  --manifest xxx.json：并行分片跑（每片写自己的 manifest，最后 merge_manifest 合并），避免多进程抢写同一文件
    if '--skins' in sys.argv: skins = sys.argv[sys.argv.index('--skins') + 1].split(',')
    if '--manifest' in sys.argv: mp = R / sys.argv[sys.argv.index('--manifest') + 1]
    main_done = json.loads((R / 'production_manifest.json').read_text(encoding='utf-8')) if (R / 'production_manifest.json').exists() else []
    done = json.loads(mp.read_text(encoding='utf-8')) if mp.exists() else []; redo = None
    if '--redo' in sys.argv: i = sys.argv.index('--redo'); redo = tuple(sys.argv[i + 1:i + 4])
    order = sorted(plan['processing_tasks'], key=lambda x: (x['action'] != 'idle'))
    for x in order:
        if x['stage'] != 'sbs': continue
        if x['action'] != 'idle' and x['skin'] in IDLE_REF and not (PAY / f"RoleF{HERO[x['skin']]}_{x['skin']}_idle_sbs.mp4").exists(): continue
        if skins and x['skin'] not in skins: continue
        if x['skin'] == '103407' and not x['revision'][0] in 'fe': continue  # 12-11 旧踮脚锚点作废，只认 f1 起的平站版
        if '--after' in sys.argv and x['task_id'] < sys.argv[sys.argv.index('--after') + 1]: continue
        if redo is None and any((a['skin'], a['action']) == (x['skin'], x['action']) for a in main_done): continue
        key = (x['skin'], x['action'], x['revision'])
        if redo is not None and key != redo: continue
        if redo is None and any((a['skin'], a['action']) == key[:2] for a in done): continue
        t = json.loads((S / 'state/tasks' / (x['task_id'] + '.json')).read_text(encoding='utf-8'))
        if t['status'] != 'success': continue
        r = production({**x, 'native_path': t['result']['saved_to'][0]})
        done = [a for a in done if (a['skin'], a['action']) != key[:2]] + [r]
        mp.write_text(json.dumps(done, ensure_ascii=False, indent=2), encoding='utf-8')
        print(*key, round(r['seam']['foreground_roi_ssim'], 4), r['foot_y_range'], r['idle_foot_y'], flush=True)
