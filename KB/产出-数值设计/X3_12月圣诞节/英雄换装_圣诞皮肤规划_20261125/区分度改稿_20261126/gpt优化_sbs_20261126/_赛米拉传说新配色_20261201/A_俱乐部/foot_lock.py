"""脚底锁定后处理（11-30）：伸手类动作 seadance 会整体下沉/上抬 6~13px（人物前倾或踮脚），鞋窗相位稳定化纠不回。
做法：逐帧量鞋底（alpha 最低点，连通域>=25px），dy = 参考脚底 - 本帧脚底，5 帧中值平滑，整帧（左 RGB + 右 alpha）纵向平移。
只用于鞋底就是最低点的套（FA/FB/LS）；LN/YM 拖尾裙摆会低于鞋底，不能用。
原文件先拷到 batch_qa/prelock/ 备份，再原位覆盖 out/。路径一律正斜杠。
用法：python foot_lock.py FA touch_hand_high [LS touch_hand_high ...]"""
import cv2, json, shutil, subprocess, sys, numpy as np
from pathlib import Path
R = Path(__file__).parent; OUT = R / 'out'; BK = R / 'batch_qa' / 'prelock'; BK.mkdir(parents=True, exist_ok=True)


def foot(a):
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 25]; ys, _ = np.where(np.isin(lab, keep)); return int(ys.max())


args = sys.argv[1:]; log = []
for code, act in zip(args[::2], args[1::2]):
    p = OUT / f'{code}_{act}_sbs.mp4'; ref_p = OUT / f'{code}_idle_sbs.mp4'
    c = cv2.VideoCapture(ref_p.as_posix()); _, f = c.read(); c.release(); ref = foot(f[:, 810:, 0])
    c = cv2.VideoCapture(p.as_posix()); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    c.release(); raw = [ref - foot(f[:, 810:, 0]) for f in fr]
    dy = [int(round(np.median(raw[max(0, k - 2):k + 3]))) for k in range(len(raw))]; dy[0] = dy[-1] = 0
    bk = BK / p.name
    if not bk.exists(): shutil.copy2(p, bk)
    tmp = p.with_suffix('.lock.mp4')
    wr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1620x1080', '-r', '30', '-i', '-', '-an',
                          '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp.as_posix()], stdin=subprocess.PIPE)
    for f, d in zip(fr, dy):
        o = np.zeros_like(f)
        if d >= 0: o[d:] = f[:1080 - d]
        else: o[:1080 + d] = f[-d:]
        wr.stdin.write(o.tobytes())
    wr.stdin.close(); assert wr.wait() == 0; tmp.replace(p)
    log.append({'file': p.as_posix(), 'backup': bk.as_posix(), 'ref_foot_y': ref, 'raw_dev_range': [min(raw), max(raw)], 'applied_dy_range': [min(dy), max(dy)]})
    print(code, act, 'raw dy', min(raw), max(raw), 'applied', min(dy), max(dy))
lp = R / 'foot_lock_log.json'; old = json.loads(lp.read_text(encoding='utf-8')) if lp.exists() else []
lp.write_text(json.dumps(old + log, ensure_ascii=False, indent=2), encoding='utf-8')
