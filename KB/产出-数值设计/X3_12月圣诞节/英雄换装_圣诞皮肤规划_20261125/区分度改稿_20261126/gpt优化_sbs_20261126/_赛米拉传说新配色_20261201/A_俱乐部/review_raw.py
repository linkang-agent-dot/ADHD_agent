"""源片审核图：每支 raw 抽 8 帧（0~末帧均匀）+ 锚点，拼成一行；多支纵向拼成一张 sheet，供主 agent 目视判穿帮/跳装/闭眼/崩坏/幅度。
用法：python review_raw.py <out.jpg> <task_id...>   （task 必须 success）"""
import sys, json, cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).parent; S = Path(r'C:\Users\linkang\.claude\skills\x3-media')
FONT = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 18)
plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); recs = {x['task_id']: x for x in plan['generation_tasks']}
rows = []
for tid in sys.argv[2:]:
    t = json.loads((S / 'state/tasks' / f'{tid}.json').read_text(encoding='utf-8')); rec = recs[tid]
    c = cv2.VideoCapture(t['result']['saved_to'][0]); n = int(c.get(7)); fps = c.get(5); W = int(c.get(3)); H = int(c.get(4))
    ims = [Image.open(R / 'references' / f"{rec['skin']}_idle_anchor.png").resize((210, 280))]
    for k in np.linspace(0, n - 1, 8).astype(int):
        c.set(1, int(k)); ok, f = c.read(); ims.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).resize((210, 280)))
    c.release()
    row = Image.new('RGB', (210 * 9, 306), '#ffffff'); d = ImageDraw.Draw(row)
    d.text((4, 2), f"{rec['skin']} {rec['action']} {rec['revision']} {tid}  {W}x{H} {fps:.0f}fps {n}f   [anchor | 8 frames]", font=FONT, fill='#000')
    for i, im in enumerate(ims): row.paste(im, (i * 210, 26))
    rows.append(row)
sheet = Image.new('RGB', (210 * 9, 306 * len(rows)), '#fff')
for i, r in enumerate(rows): sheet.paste(r, (0, i * 306))
sheet.save(sys.argv[1], quality=88); print(sys.argv[1])
