# -*- coding: utf-8 -*-
"""连续录屏版验收视频：左 = x3_game_rec 真录屏（~30fps），右 = x3_review_video 同款标注面板，按步骤时间点切换。

为什么：x3_review_video 的面板好用但左边是连拍幻灯片（断帧）；x3_game_rec 流畅但没解释。两者合一。

用法（库，在录制脚本里）：
  import x3_review_rec as rr
  m = rr.Marker()                 # 紧跟 rec.start() 之后创建，t=0 对齐录屏开头
  m.mark('打开福箱', '首次打开自动播宣传CG')        # 每步开始时打点
  ...
  rec.stop(); rec.build(raw_dir, raw_mp4)
  rr.compose(raw_mp4, m.steps, out_mp4, title='...', rules=[...])
step 可带 verdict('ok'/'bug'/'warn')、issue。时间线显示每步起始秒数，当前步黄、已过绿。
"""
import os, sys, json, time, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import x3_review_video as rv
from PIL import Image


class Marker:
    def __init__(self):
        self.t0 = time.time()
        self.steps = []

    def mark(self, state, note='', verdict='ok', issue=''):
        self.steps.append({'t': round(time.time() - self.t0, 2), 'state': state, 'note': note, 'verdict': verdict, 'issue': issue})
        print('[%.1fs] %s' % (self.steps[-1]['t'], state), flush=True)


def compose(raw_mp4, steps, out_mp4, title='', rules=()):
    work = tempfile.mkdtemp()
    blank = os.path.join(work, 'blank.png')
    Image.new('RGB', (1080, 1920), rv.BG).save(blank)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw_mp4],
                               capture_output=True, text=True).stdout.strip() or 0)
    spec = {'title': title, 'rules': list(rules), 'steps': [dict(s, shot='blank.png') for s in steps]}
    times = [s['t'] for s in steps]
    lst = os.path.join(work, 'panels.txt')
    with open(lst, 'w', encoding='utf-8') as fp:
        for i, s in enumerate(steps):
            p = os.path.join(work, 'p%03d.png' % i)
            rv.render(spec, work, i, times).save(p)
            end = steps[i + 1]['t'] if i + 1 < len(steps) else max(dur, s['t'] + 1)
            fp.write("file '%s'\nduration %.3f\n" % (os.path.basename(p), max(end - (s['t'] if i else 0), 0.05)))
        fp.write("file 'p%03d.png'\n" % (len(steps) - 1))
    vw = rv.LEFT_W
    vh = round(vw * 1920 / 1080)
    if vh > rv.H:
        vh = rv.H
        vw = round(vh * 1080 / 1920)
    x, y = (rv.LEFT_W - vw) // 2, (rv.H - vh) // 2
    # ☠ 2026-11-09：面板图片流(concat)和录屏在同一个 overlay 里合，overlay 会囤 2000x1740 面板帧，
    # 4 分钟片子在 ~52s 处吃到 12.5GB 后 ENOMEM（全机内存提交逼近上限）。⇒ 两步：先把面板单独编码成 30fps 视频，再叠加。
    panels_mp4 = os.path.join(work, 'panels.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'panels.txt',
                    '-vf', 'fps=30,scale=in_range=auto:out_range=tv,format=yuv420p,setrange=limited',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-threads', '4', panels_mp4], cwd=work, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', panels_mp4, '-i', os.path.abspath(raw_mp4),
                    '-filter_complex', '[1:v]scale=%d:%d:in_range=auto:out_range=tv,format=yuv420p,setrange=limited[v];[0:v][v]overlay=%d:%d:shortest=1,format=yuv420p,setrange=limited' % (vw, vh, x, y),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-crf', '22', '-preset', 'veryfast', '-threads', '4', os.path.abspath(out_mp4)], cwd=work, check=True)
    json.dump(spec, open(os.path.splitext(out_mp4)[0] + '_steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return '%d steps, %.1fs -> %s' % (len(steps), dur, out_mp4)
