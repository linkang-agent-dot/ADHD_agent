"""12-18 新增：源片中段放大审（上半身+手炮），每支取 1.2/2.0/2.8/3.6s 四帧，裁上 62%。用法：python zoom_mid.py out.jpg task_id..."""
import sys, json, cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
S = Path('C:/Users/linkang/.claude/skills/x3-media/state/tasks'); F = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 18)
rows = []
for tid in sys.argv[2:]:
    t = json.loads((S / f'{tid}.json').read_text(encoding='utf-8')); c = cv2.VideoCapture(t['result']['saved_to'][0]); fps = c.get(5)
    row = Image.new('RGB', (4 * 380, 430), '#fff'); d = ImageDraw.Draw(row); d.text((3, 1), tid, font=F, fill='#000')
    for i, s in enumerate([1.2, 2.0, 2.8, 3.6]):
        c.set(1, int(s * fps)); ok, f = c.read(); h, w = f.shape[:2]; crop = cv2.cvtColor(f[int(h*.04):int(h*.62), int(w*.15):int(w*.85)], cv2.COLOR_BGR2RGB)
        im = Image.fromarray(crop); im.thumbnail((380, 405)); row.paste(im, (i * 380, 24))
    rows.append(row)
sh = Image.new('RGB', (1520, 430 * len(rows)), '#fff')
for i, r in enumerate(rows): sh.paste(r, (0, 430 * i))
sh.save(sys.argv[1], quality=88); print(sys.argv[1])
