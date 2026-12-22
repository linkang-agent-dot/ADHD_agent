# -*- coding: utf-8 -*-
"""第2层耳语（浪漫版，待合入）：源文件规格 + 低码率内嵌预览 + 关键帧。输出 D:/AminaRes/l2/ 与 l2.json。"""
import json, os, subprocess
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110'
RC = r'D:\KB_录屏过程稿\阿米娜第2层_20261113\romance_codex'
DESK = r'C:\Users\linkang\Desktop\阿米娜声音审听_手机\一条成片_20261113'
OUT = 'D:/AminaRes/l2'
os.makedirs(OUT, exist_ok=True)
V = {  # key: (源, 预览方式)  full=360p 有声 / mute=360p 无声 / lang=360p 有声 / none=只关键帧
    'review_v11': (DESK + r'\阿米娜_中文完整版_浪漫版_v1.1.mp4', 'full'),
    'clean_4parts': (RC + r'\clean_4parts.mp4', 'none'),
    'L1': (K + r'\第2层R6制作\一条成片\L1.mp4', 'mute'),
    'L2r': (RC + r'\L2r.mp4', 'mute'),
    'L3': (RC + r'\L3.mp4', 'mute'),
    'L4r': (RC + r'\L4r.mp4', 'mute'),
    'L1_EN': (K + r'\第2层R6制作\一条成片\L1_EN.mp4', 'lang'),
    'L1_RU': (K + r'\第2层R6制作\一条成片\L1_RU.mp4', 'lang'),
    'L1_DE': (K + r'\第2层R6制作\一条成片\L1_DE.mp4', 'lang'),
    'L1_FR': (K + r'\第2层R6制作\一条成片\L1_FR.mp4', 'lang'),
}
A = {
    'line_01': K + r'\第2层剧本R6\配音\N1v3_h.wav',
    'line_02': K + r'\第2层剧本R6\配音\P3_a.wav',
    'line_03': K + r'\第2层剧本R6\配音\P4_b.wav',
    'line_04': K + r'\第2层剧本R6\配音\P5_b.wav',
    'line_05': K + r'\第2层剧本R6\配音\P6_b.wav',
    'bgm': K + r'\五语新造型\声音\heroclub_qte_bgm_amina_sunset_doubao_src.mp3',
    'amb': K + r'\五语新造型\声音\heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3',
    'react': K + r'\五语新造型\声音\heroclub_qte_react_amina_softlaugh_doubao_a.mp3',
}


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', p], capture_output=True).stdout)
    vs = [s for s in j['streams'] if s['codec_type'] == 'video']
    au = [s for s in j['streams'] if s['codec_type'] == 'audio']
    r = {'dur': round(float(j['format']['duration']), 3), 'bytes': os.path.getsize(p)}
    if vs:
        v = vs[0]; n, d = v['r_frame_rate'].split('/')
        r.update(w=v['width'], h=v['height'], fps=round(float(n) / float(d), 2), vkbps=round(int(v.get('bit_rate', 0)) / 1000))
    r['audio'] = bool(au)
    if au:
        r['akbps'] = round(int(au[0].get('bit_rate', 0)) / 1000)
        r['ar'] = au[0].get('sample_rate')
    return r


info = {'video': {}, 'audio': {}}
for k, (src, mode) in V.items():
    s = probe(src); s['src'] = src; s['mode'] = mode
    # 关键帧：首帧 + 25% / 50% / 末前 0.2s
    frames = []
    for i, t in enumerate([0, s['dur'] * 0.25, s['dur'] * 0.5, max(0, s['dur'] - 0.2)]):
        o = f'{OUT}/{k}_kf{i}.jpg'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', 'scale=180:-2', '-q:v', '5', o])
        frames.append((round(t, 2), o))
    s['frames'] = frames
    if mode != 'none':
        o = f'{OUT}/{k}_prev.mp4'
        vb = {'full': '520k', 'mute': '300k', 'lang': '300k'}[mode]
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', 'scale=360:-2', '-c:v', 'libx264', '-preset', 'slow', '-b:v', vb, '-maxrate', vb, '-bufsize', '1M',
               '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
        cmd += (['-an'] if mode == 'mute' else ['-c:a', 'aac', '-b:a', '48k', '-ac', '1'])
        subprocess.run(cmd + [o])
        s['preview'] = o; s['preview_bytes'] = os.path.getsize(o)
    info['video'][k] = s
    print(k, s.get('preview_bytes'), s['dur'], s.get('w'), s.get('vkbps'), s['audio'])
for k, src in A.items():
    s = probe(src); s['src'] = src
    o = f'{OUT}/{k}_prev.mp3'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-ac', '1', '-b:a', '64k', o])
    s['preview'] = o; s['preview_bytes'] = os.path.getsize(o)
    info['audio'][k] = s
    print(k, s['preview_bytes'], s['dur'])
json.dump(info, open('D:/AminaRes/l2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tot = sum(v.get('preview_bytes', 0) for v in info['video'].values()) + sum(v['preview_bytes'] for v in info['audio'].values())
print('preview total MB', round(tot / 1e6, 2), 'base64≈', round(tot * 4 / 3 / 1e6, 2))
