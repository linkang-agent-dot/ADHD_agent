"""展示 SBS（照 103603 honey_skin03_entrance_sbs：1216x1080 / 30fps / 无音轨）。
LS/LN/YM：原皮现役展示 SBS 铺灰底 → seadance25 视频编辑，只改服装配色材质，动作/镜头全锁；参考图=本套换装立绘。
FA/FB：原皮 103001 没有展示视频（走 Spine），用换装立绘首尾帧同图 → seadance25 图生视频 8s 轻微待机。
python gen_videos.py submit | poll
"""
import os, sys, json, subprocess, time, glob, urllib.request, ssl
from PIL import Image

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
WORK = B + '/_work'; VD = WORK + '/video'
G = 'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
os.makedirs(VD, exist_ok=True)

DESC = {
    'LS': 'her qipao is deep pine-green velvet with polished gold embroidery and gold piping, dark red-gold heels',
    'LN': 'her kimono is midnight ice-blue velvet with silver-gold snowflake embroidery, silver-gold brocade obi, white inner collar',
    'YM': 'her gown is deep crimson velvet with champagne-gold satin lining, champagne-gold jewelry, crimson leather boots, red-gold rifle',
    'FA': 'icy frost-blue velvet hood, cape and bikini with snow-white fur trims, icy-blue-and-white striped stockings, icy-blue shoes',
    'FB': 'jet-black velvet hood, cape and bikini with gold piping and crimson-red plush fur trims, black-and-gold striped stockings, black shoes',
}

def ref_png(code):
    """换装立绘铺灰底，FA/FB 再补成 9:16 画布（864x1536），人物不缩放。"""
    p = f'{VD}/{code}_F_gray.png'
    im = Image.open(f'{B}/{code}/{code}_Role_F_1024x1536.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im); bg = bg.convert('RGB')
    if code in ('FA', 'FB'):
        can = Image.new('RGB', (864, 1536), (128, 128, 128)); can.paste(bg.crop((80, 0, 944, 1536)), (0, 0)); bg = can
    bg.save(p); return p

def submit(code):
    tj = f'{WORK}/tasks/{code}_entrance.json'
    if os.path.exists(tj):
        print('skip', code); return
    ref = ref_png(code)
    if code in ('LS', 'LN', 'YM'):
        params = {'model': 'seadance25', 'prompt': (
            'Video edit, recolor only. Keep Video 1 exactly: same character, same face, same hair, same body, same every motion, '
            'same timing, same camera, same framing and the same flat plain gray background. Do not add or remove any garment, '
            'prop, fur, person or effect. Only change the costume colors and fabric material to match Image 1: ' + DESC[code] +
            '. Same 2D semi-realistic game illustration style as Video 1, not photorealistic.')}
        cmd = ['python', G, '--tool', 'video_modify', '--submit-only', '--params', json.dumps(params, ensure_ascii=False),
               '--file', f'video_path={VD}/{code}_entrance_src_gray.mp4', '--file', f'reference_images={ref}']
    else:
        params = {'model': 'seadance25', 'ref_types': '首帧图像,尾帧图像', 'duration': 8, 'resolution': '720p',
                  'aspect_ratio': '9:16', 'skip_prompt_enhance': True, 'prompt': (
            'Fixed camera, no zoom, no pan. The same character from the first frame stands in place on a flat plain gray background '
            'and does a gentle confident idle: soft breathing, a playful small smile, a slight sway of the hips and the cape hem '
            'moving lightly, curls bouncing a little; both feet stay planted exactly where they are, arms stay relaxed in the same pose. '
            'She returns to exactly the first-frame pose at the end. Costume: ' + DESC[code] + '. '
            'No other people, no hands from outside the frame, no props added, no text, no snow, no particles. '
            'Same 2D semi-realistic game illustration style as the image, not photorealistic.')}
        cmd = ['python', G, '--tool', 'generate_video', '--submit-only', '--params', json.dumps(params, ensure_ascii=False),
               '--file', f'reference_images={ref}', '--file', f'reference_images={ref}']
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    o = r.stdout.strip()
    try: d = json.loads(o[o.find('{'):])
    except Exception: d = {'raw': o, 'err': r.stderr[-800:]}
    d['params'] = params; d['code'] = code
    json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(code, d.get('task_id'), d.get('error'), d.get('validation_errors'))

def poll(pattern='*_entrance.json'):
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    while True:
        pending = 0
        for tj in sorted(glob.glob(f'{WORK}/tasks/{pattern}')):
            d = json.load(open(tj, encoding='utf-8'))
            if d.get('done') or not d.get('task_id'): continue
            r = subprocess.run(['python', G, '--check-task', d['task_id']], capture_output=True, text=True, encoding='utf-8', errors='replace')
            o = r.stdout.strip()
            try: s = json.loads(o[o.find('{'):])
            except Exception: pending += 1; continue
            res = s.get('result')
            if s.get('success') and res:
                urls = res if isinstance(res, list) else [res]
                files = []
                for i, u in enumerate(urls):
                    ext = u.rsplit('.', 1)[-1][:4]
                    fn = f"{VD}/{os.path.basename(tj)[:-5]}_r{i + 1}.{ext}"
                    with urllib.request.urlopen(u, context=ctx, timeout=300) as resp: open(fn, 'wb').write(resp.read())
                    files.append(fn)
                d['done'] = True; d['result'] = urls; d['files'] = files; print('DONE', tj[-30:], flush=True)
            elif s.get('status') == 'failed' or (s.get('success') is False and s.get('status') not in ('running', 'pending')):
                d['done'] = True; d['failed'] = s; print('FAIL', tj[-30:], str(s)[:400], flush=True)
            else:
                pending += 1
            json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if pending == 0: break
        time.sleep(30)

if __name__ == '__main__':
    if sys.argv[1] == 'submit':
        for c in (sys.argv[2:] or list(DESC)): submit(c)
    else:
        poll(sys.argv[2] if len(sys.argv) > 2 else '*_entrance.json')
