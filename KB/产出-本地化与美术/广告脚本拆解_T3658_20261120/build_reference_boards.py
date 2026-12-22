"""Extract uncropped original frames and timestamped review boards from local references."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).resolve().parent
ffmpeg = shutil.which('ffmpeg')
assert ffmpeg, 'ffmpeg unavailable'
cases = {
    'T3820': [1.5, 4.0, 8.5, 15.5, 21.0, 29.9],
    'T2947': [0.5, 7.5, 10.5, 14.5, 20.5, 24.0],
    'T2941': [0.5, 5.5, 14.5, 18.5, 24.5, 29.0],
    'T3631': [0.5, 5.5, 10.5, 16.5, 20.5, 25.5],
    'T3893': [0.5, 5.5, 9.5, 14.5, 20.5, 25.5],
}
if len(sys.argv) > 1:
    cases = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
assert all(len(times) == 6 for times in cases.values())
overview_name = sys.argv[2] if len(sys.argv) > 2 else '五案例_场景动作机位总览.jpg'
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
small_font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 16)
overview = Image.new('RGB', (1120, len(cases)*355+10), '#12171b')
ovdraw = ImageDraw.Draw(overview)
for row, (case, times) in enumerate(cases.items()):
    folder = root/(case+'_原帧')
    folder.mkdir(exist_ok=True)
    board = Image.new('RGB', (760,944), '#12171b')
    draw = ImageDraw.Draw(board)
    for n, t in enumerate(times):
        path = folder/(f'{t:04.1f}'+'.jpg')
        if not path.exists():
            subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-ss',str(t),'-i',str(root/(case+'.mp4')),'-frames:v','1','-q:v','2',str(path)], check=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
        im = Image.open(path).convert('RGB')
        large = im.copy(); large.thumbnail((240,427))
        x=10+(n%3)*250; y=10+(n//3)*467
        draw.text((x+4,y+3),f'{case} | {t:.1f}s',fill='white',font=font)
        board.paste(large,(x+(240-large.width)//2,y+30))
        small=im.copy();small.thumbnail((175,312))
        ox=10+n*185;oy=10+row*355
        ovdraw.text((ox+2,oy),f'{case} {t:.1f}s',fill='white',font=small_font)
        overview.paste(small,(ox+(175-small.width)//2,oy+28))
    board.save(root/('案例_'+case+'_六帧对照.jpg'),quality=92)
    print(case,'six source frames ready')
overview.save(root/overview_name,quality=92)
print('reference overview ready:', overview_name)
