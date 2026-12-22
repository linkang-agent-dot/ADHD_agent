# -*- coding: utf-8 -*-
"""实机录屏声画同步核对：
  画面 → 录屏每帧与该语种成片逐帧比（64x114 灰度），得「这一帧在播成片第几秒」；
  声音 → 录屏音轨与该句配音 ogg 互相关，得「录屏第几秒开始出这句声」；
  两者一合 = 出声时成片播到第几秒，对比 json langT.t（设计出声时刻）。差 = 实机声画偏差（+ 声音晚）。
用法: python av_check.py <录屏mp4> <steps.json> <skin> <hero>"""
import sys, json, subprocess, io
import numpy as np

mp4, steps_p, skin, hero = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
REPO = r'C:\x3-project\client\Assets\Res'
W, H = 64, 114
steps = json.load(io.open(steps_p, encoding='utf-8'))
tl = json.load(io.open(r'%s\Audio\HeroClubQte\%s\RoleF%s_%s_interact_intimate_qte.json' % (REPO, skin, hero, skin), encoding='utf-8'))


import cv2
# 录屏(540x960)里成片的位置：成片 720 宽缩成 0.93×540=502 宽，左上角在录屏 (19,24)（11-17 用 matchTemplate 在星璃 en 帧上测）。
# 只比中间一块（避开边框/按钮/字幕/QTE 提示）：录屏 y200:600, x150:400 ↔ 缩放后成片 y176:576, x131:381；再缩 1/4 比。
# 艾琳娜(104703)量得缩放 0.92、匹配点 (129,155) ⇒ 第 5、6、7 个参数可覆盖：缩放 匹配点x 匹配点y
_sc, _mx, _my = (float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0.93, 131, 176)
SC = _sc * 540 / 720
RY, RX = (200, 600), (150, 400)
SY, SX = (_my, _my + 400), (_mx, _mx + 250)


def _read(p, ss=None, to=None, src=False):
    cap = cv2.VideoCapture(p); out = []
    if ss is not None:
        cap.set(cv2.CAP_PROP_POS_MSEC, ss * 1000)
    while True:
        if ss is not None and cap.get(cv2.CAP_PROP_POS_MSEC) > to * 1000:
            break
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if src:
            g = cv2.resize(g, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA)[SY[0]:SY[1], SX[0]:SX[1]]
        else:
            g = g[RY[0]:RY[1], RX[0]:RX[1]]
        out.append(cv2.resize(g, (g.shape[1] // 4, g.shape[0] // 4), interpolation=cv2.INTER_AREA).astype(np.float32))
    return np.array(out)


def frames(p, ss=None, to=None, src=False):
    return _read(p, ss, to, src)


def audio(p, ss=None, to=None):
    a = ['ffmpeg', '-v', 'error']
    if ss is not None:
        a += ['-ss', '%.3f' % ss, '-t', '%.3f' % (to - ss)]
    raw = subprocess.run(a + ['-i', p, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)


langs = []
for i, (t, x) in enumerate(steps):
    if 'layer3:' in x:
        lg = next(y for _, y in reversed(steps[:i]) if 'switching' in y).split('switching ')[1].strip()
        end = next(tt for tt, y in steps[i:] if 'QTE' in y and ('finished' in y or 'Stopped' in y or 'TIMEOUT' in y))
        langs.append((lg, t, end))
res = []
for lg, t0, t1 in langs:
    src = frames(r'%s\Video\HeroClubVideo\RoleF%s_%s_interact_intimate_qte_%s.mp4' % (REPO, hero, skin, lg), src=True)
    rec = frames(mp4, t0, t1)
    # 录屏是整个 GameView（成片铺满竖屏），直接整帧比；每帧找最像的成片帧
    d = np.array([np.abs(src - f).mean((1, 2)) for f in rec])  # [rec, src]
    best = d.argmin(1); conf = d.min(1)
    vt = best / 24.0
    ra = audio(mp4, t0, t1)
    for ln in tl['lines']:
        lt = next(z for z in ln['langT'] if z['lang'] == lg)
        v = audio(r'%s\Audio\HeroClubQte\%s\voice\%s\line_%02d.ogg' % (REPO, skin, lg, ln['id']))
        v = v[: int(8000 * min(1.0, len(v) / 8000))]  # 取前 1s 做模板
        # 只在成片播到 [t-1.5, t+1.5] 的录屏区间里找
        idx = np.where((np.abs(vt - lt['t']) < 1.5) & (conf < 12))[0]
        if len(idx) < 5:
            res.append((lg, ln['id'], 'no video match')); continue
        a0, a1 = int(idx[0] / 24 * 8000), int((idx[-1] / 24 + 1.2) * 8000)
        seg = ra[a0:a1]
        if len(seg) <= len(v):
            res.append((lg, ln['id'], 'short audio')); continue
        cc = np.correlate(seg - seg.mean(), v - v.mean(), 'valid')
        nrm = np.sqrt(np.convolve((seg - seg.mean()) ** 2, np.ones(len(v)), 'valid')) * np.linalg.norm(v - v.mean()) + 1e-9
        r = cc / nrm; k = int(r.argmax())
        t_rec = (a0 + k) / 8000.0  # 相对 t0 的秒
        fi = t_rec * 24
        f_lo = int(np.floor(fi)); f_hi = min(f_lo + 1, len(vt) - 1)
        v_at = vt[f_lo] + (vt[f_hi] - vt[f_lo]) * (fi - f_lo)
        res.append((lg, ln['id'], {'langT_t': lt['t'], 'video_t_at_voice': round(float(v_at), 3), 'offset_s': round(float(v_at - lt['t']), 3),
                                   'xcorr': round(float(r.max()), 2), 'rec_s': round(t0 + t_rec, 2), 'frame_conf': round(float(conf[f_lo]), 1)}))
for r in res:
    print(r)
json.dump(res, io.open(mp4 + '.avcheck.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
