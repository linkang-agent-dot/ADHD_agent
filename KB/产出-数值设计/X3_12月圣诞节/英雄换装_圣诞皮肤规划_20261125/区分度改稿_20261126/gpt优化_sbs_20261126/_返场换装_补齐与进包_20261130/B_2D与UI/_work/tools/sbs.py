"""灰底/蓝幕视频 → 透明 SBS 入包规格。
python sbs.py matte CODE SRC.mp4         提交 GRFal video_remove_background(veed, sbs) → _work/tasks/<CODE>_matte.json
python sbs.py norm CODE RAW_SBS.mp4 OUT.mp4 W H FPS [BITRATE]
    统一到目标规格：左色右 alpha 各半宽，缩放到 W/2 x H 半幅（等比，居中补黑），fps，H.264 High yuv420p，无音轨。
python sbs.py key SRC.mp4 OUT_SBS.mp4 HALF_W H FPS    本地蓝幕(#0000FF)色键 → SBS（保留丝带/光点半透明）
"""
import os, sys, json, subprocess

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
WORK = B + '/_work'
G = 'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'

def matte(code, src):
    tj = f'{WORK}/tasks/{code}_matte.json'
    params = {'export_platform': 'sbs', 'export_quality': 16, 'model': 'veed'}
    r = subprocess.run(['python', G, '--tool', 'video_remove_background', '--submit-only', '--params', json.dumps(params),
                        '--file', f'video_path={src}'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    o = r.stdout.strip(); d = json.loads(o[o.find('{'):]); d['code'] = code; d['src'] = src; d['params'] = params
    json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(code, d.get('task_id'))

def norm(raw, out, W, H, fps, br='2000k'):
    hw = W // 2
    vf = (f'[0:v]crop=iw/2:ih:0:0,scale={hw}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,'
          f'pad={hw}:{H}:(ow-iw)/2:(oh-ih)/2:black[c];'
          f'[0:v]crop=iw/2:ih:iw/2:0,scale={hw}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,'
          f'pad={hw}:{H}:(ow-iw)/2:(oh-ih)/2:black[a];[c][a]hstack=2,fps={fps},format=yuv420p[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter_complex', vf, '-map', '[v]', '-an',
                    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', br, '-maxrate', '3000k',
                    '-bufsize', '4000k', '-movflags', '+faststart', out], check=True)

def key(src, out, hw, H, fps):
    # 蓝幕色键：colorkey 出 alpha，despill 去蓝边；alpha 拆成灰度放右半边
    vf = (f'[0:v]fps={fps},scale={hw}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,'
          f'pad={hw}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0000FF,format=rgba,'
          f'colorkey=0x0000FF:0.32:0.08,despill=type=blue:mix=0.6:expand=0.1,split[x][y];'
          f'[x]premultiply=inplace=1,format=rgb24[c];[y]alphaextract,format=gray,format=rgb24[a];'
          f'[c][a]hstack=2,format=yuv420p[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', vf, '-map', '[v]', '-an',
                    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', '2200k', '-maxrate', '3000k',
                    '-bufsize', '4000k', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'matte': matte(a[1], a[2])
    elif a[0] == 'norm': norm(a[2], a[3], int(a[4]), int(a[5]), int(a[6]), *(a[7:8]))
    elif a[0] == 'key': key(a[1], a[2], int(a[3]), int(a[4]), int(a[5]))
