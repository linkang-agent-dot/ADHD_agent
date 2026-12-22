"""展示 SBS / 过场 SBS 终验：ffprobe 规格 + 首/中/尾帧人物外框（对比原皮展示 SBS）+ 并排对照图。"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
REF = B + '/_现役参考'
ORIG = {'LS': 'lingshuang_skin01_sbs', 'LN': 'luna_skin02_sbs', 'YM': 'nightrose_skin05_sbs',
        'FA': 'fletcher_skin02_sbs', 'FB': 'fletcher_skin02_sbs'}
FONT = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 24)

def probe(p):
    d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,codec_name,profile,width,height,r_frame_rate,bit_rate,pix_fmt:format=duration,bit_rate',
        '-of', 'json', p], capture_output=True, text=True).stdout)
    v = [s for s in d['streams'] if s['codec_type'] == 'video'][0]
    return {'w': v['width'], 'h': v['height'], 'fps': v['r_frame_rate'], 'codec': f"{v['codec_name']} {v.get('profile')}",
            'pix_fmt': v['pix_fmt'], 'kbps': round(int(d['format']['bit_rate']) / 1000), 'dur': round(float(d['format']['duration']), 2),
            'audio': sum(1 for s in d['streams'] if s['codec_type'] == 'audio')}

def frame(p, t):
    tmp = B + '/_work/video/_qa_tmp.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', p, '-frames:v', '1', tmp], check=True)
    f = np.array(Image.open(tmp).convert('RGB')); w = f.shape[1] // 2
    return np.dstack([f[:, :w], f[:, w:, 0]])

def bbox(rgba):
    ys, xs = np.where(rgba[..., 3] > 40)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None

def comp(rgba, h=540):
    im = Image.fromarray(rgba, 'RGBA'); bg = Image.new('RGBA', im.size, (40, 40, 48, 255)); bg.alpha_composite(im)
    bg = bg.convert('RGB'); return bg.resize((round(bg.width * h / bg.height), h))

rep = {}
for code in ORIG:
    new = f'{B}/{code}/{code}_entrance_sbs.mp4'
    if not os.path.exists(new): continue
    old = f'{REF}/{ORIG[code]}.mp4'
    pn, po = probe(new), probe(old)
    ts = [0, pn['dur'] / 2, max(0, pn['dur'] - 0.1)]
    fn = [frame(new, t) for t in ts]; fo = frame(old, 0)
    bn = [bbox(x) for x in fn]; bo = bbox(fo)
    rep[code] = {'new': pn, 'ref': {'file': ORIG[code], **po}, 'bbox_new_first_mid_last': bn, 'bbox_ref_first': bo,
                 'foot_y_delta_vs_ref': bn[0][3] - bo[3], 'height_delta_vs_ref': (bn[0][3] - bn[0][1]) - (bo[3] - bo[1]),
                 'center_x_delta_vs_ref': (bn[0][0] + bn[0][2]) // 2 - (bo[0] + bo[2]) // 2,
                 'loop_seam_bbox_delta': [a - b for a, b in zip(bn[2], bn[0])]}
    ims = [comp(fo)] + [comp(x) for x in fn]
    sh = Image.new('RGB', (sum(i.width + 8 for i in ims) + 8, 600), 'white'); d = ImageDraw.Draw(sh)
    d.text((8, 6), f'{code} 展示SBS  左1=参照 {ORIG[code]} 首帧；后 3 张=新件 首/中/尾帧（深底合成，检查 alpha）', fill='black', font=FONT)
    x = 8
    for i in ims: sh.paste(i, (x, 50)); x += i.width + 8
    sh.save(f'{B}/_对照图/{code}_展示SBS_原皮vs换装.jpg', quality=88)
json.dump(rep, open(B + '/_对照图/展示SBS_终验.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in rep.items():
    print(k, v['new'], 'foot', v['foot_y_delta_vs_ref'], 'h', v['height_delta_vs_ref'], 'cx', v['center_x_delta_vs_ref'], 'seam', v['loop_seam_bbox_delta'])
