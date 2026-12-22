"""Contact sheet of flagged videos: middle frame, color half composited on gray by alpha half, with label + frame border."""
import json, subprocess, os, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
root = 'E:/X3Worktrees/skin-reframe-20261214/client/Assets/Res/Video/'
S = 'C:/Users/linkang/AppData/Local/Temp/claude/s/380376454411/scratchpad/'
L = json.load(open(S + 'issues.json', encoding='utf-8'))
which = sys.argv[1]  # 英雄信息 / 女仆俱乐部
extra = sys.argv[3:]  # extra file names to force-include
items = [x for x in L if x['where'].startswith(which)]
names = {x['file'] for x in items}
for e in extra:
    if e not in names: items.append(dict(file=e, skin='', issue='(参照/已知)'))
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
TH = 330
cells = []
for x in items:
    sub = 'VideoRes/HeroSkin/' if which.startswith('英雄') else 'HeroClubVideo/'
    p = root + sub + x['file']
    tmp = tempfile.mktemp(suffix='.png')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 2)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(dur / 2), '-i', p, '-frames:v', '1', tmp])
    im = Image.open(tmp).convert('RGB'); W, H = im.size; hw = W // 2
    col = im.crop((0, 0, hw, H)); a = im.crop((hw, 0, W, H)).convert('L')
    bg = Image.new('RGB', (hw, H), (70, 70, 80)); bg.paste(col, (0, 0), a)
    d = ImageDraw.Draw(bg); d.rectangle([0, 0, hw - 1, H - 1], outline=(255, 210, 0), width=4)
    d.line([0, int(H * 0.95), hw, int(H * 0.95)], fill=(0, 200, 255), width=2)
    t = bg.resize((round(hw * TH / H), TH))
    cell = Image.new('RGB', (t.width + 10, TH + 70), (25, 25, 25)); cell.paste(t, (5, 5))
    d = ImageDraw.Draw(cell)
    d.text((5, TH + 8), f"{x.get('skin','')} {x['file'][:30]}", font=font, fill=(240, 220, 150))
    d.text((5, TH + 30), x['issue'][:26], font=font, fill=(230, 230, 230))
    d.text((5, TH + 48), x['issue'][26:52], font=font, fill=(230, 230, 230))
    cells.append(cell)
cols = 8
cw = max(c.width for c in cells); ch = cells[0].height
rows = (len(cells) + cols - 1) // cols
sheet = Image.new('RGB', (cw * cols, ch * rows), (15, 15, 15))
for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * cw, (i // cols) * ch))
sheet.save(sys.argv[2], quality=85)
print(len(cells), sheet.size)
