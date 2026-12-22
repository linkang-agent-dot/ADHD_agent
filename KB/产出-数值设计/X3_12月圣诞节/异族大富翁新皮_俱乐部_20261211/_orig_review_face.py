"""源片脸部特写审核（闭眼/崩脸）：每支 raw 抽 12 帧裁头部区域（按锚点 alpha 顶部定位），一支一行。
用法：python review_face.py <out.jpg> <task_id...>"""
import sys, json, cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).parent; S = Path(r'C:\Users\linkang\.agents\skills\x3-media'); FONT = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 16)
plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); recs = {x['task_id']: x for x in plan['generation_tasks']}
# 锚点(1080x1440)里的脸部框，换算到源片比例
FACE = {'1017': (420, 90, 640, 290), '1040': (430, 140, 640, 340)}
FACE_S = {'101706': (400, 110, 620, 330), '104006': (430, 110, 650, 330)}
HERO = {'101706': '1017', '104006': '1040', '101707': '1017', '101708': '1017', '101709': '1017', '104007': '1040', '104008': '1040', '104009': '1040'}
rows = []
for tid in sys.argv[2:]:
    t = json.loads((S / 'state/tasks' / f'{tid}.json').read_text(encoding='utf-8')); rec = recs[tid]
    c = cv2.VideoCapture(t['result']['saved_to'][0]); n = int(c.get(7)); W = int(c.get(3)); H = int(c.get(4))
    x0, y0, x1, y1 = [round(v * W / 1080) for v in FACE_S.get(rec['skin'], FACE[HERO[rec['skin']]])]
    row = Image.new('RGB', (12 * 150, 176), '#fff'); d = ImageDraw.Draw(row); d.text((3, 1), f"{rec['skin']} {rec['action']} {rec['revision']}", font=FONT, fill='#000')
    for i, k in enumerate(np.linspace(0, n - 1, 12).astype(int)):
        c.set(1, int(k)); ok, f = c.read(); crop = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)
        row.paste(Image.fromarray(crop).resize((150, 150)), (i * 150, 22))
    c.release(); rows.append(row)
sheet = Image.new('RGB', (1800, 176 * len(rows)), '#fff')
for i, r in enumerate(rows): sheet.paste(r, (0, i * 176))
sheet.save(sys.argv[1], quality=88); print(sys.argv[1])
