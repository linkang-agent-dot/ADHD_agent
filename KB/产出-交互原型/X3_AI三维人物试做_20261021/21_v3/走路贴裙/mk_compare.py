# 走路贴裙 修前vs修后 对照图：同帧并排，每格裁到手+裙摆区域放大
import glob, json
from PIL import Image, ImageDraw, ImageFont
B = '21_v3/'; OLD = B + '最终_v3a_走路贴裙/渲染/'; NEW = B + '最终_v3/渲染/'; D = B + '走路贴裙/data/'
ft = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22); fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 17)
def fr(base, cam, m, i): return Image.open(sorted(glob.glob(f'{base}f_{cam}_{m}/{m}_*.png'))[i]).convert('RGB')
def clr(tag, m):
    d = json.load(open(f'{D}clear_{tag}_{m}.json', encoding='utf-8'))
    return min(d[s]['min_d3_cm'] for s in 'LR'), max(d[s]['max_pen_cm'] for s in 'LR')
before = {m: json.load(open(f'{B}走路贴裙/data/clear_before_{m}.json', encoding='utf-8')) for m in ('walk', 'idle', 'wave')}
rows = [('walk', 'eye', [0, 2, 4, 13, 17, 20], (70, 120, 330, 380)),
        ('walk', 'home', [0, 2, 4, 13, 17, 20], (60, 110, 340, 390)),
        ('idle', 'eye', [0, 36, 72, 108], (70, 120, 330, 380)),
        ('wave', 'eye', [0, 28, 56, 84], (70, 120, 330, 380))]
CW = 230; LW = 250; out = []
NAME = {'walk': '走路', 'idle': '待机', 'wave': '挥手'}; CAM = {'eye': '平视', 'home': '家园镜头'}
for m, cam, idx, box in rows:
    ch = int(CW * (box[3] - box[1]) / (box[2] - box[0]))
    for tag, base in (('修前', OLD), ('修后', NEW)):
        r = Image.new('RGB', (LW + CW * 6, ch), 'white'); dr = ImageDraw.Draw(r)
        for k, i in enumerate(idx):
            r.paste(fr(base, cam, m, i).crop(box).resize((CW, ch)), (LW + k * CW, 0))
        if tag == '修前':
            b = before[m]; d3 = min(b[s]['min_d3_cm'] for s in 'LR'); pen = max(b[s]['max_pen_cm'] for s in 'LR')
        else:
            d3, pen = clr('after', m)
        col = (200, 30, 30) if tag == '修前' else (20, 140, 40)
        dr.text((12, 12), f'{NAME[m]}·{CAM[cam]}', fill='black', font=ft); dr.text((12, 44), tag, fill=col, font=ft)
        dr.text((12, 84), f'手离裙最近 {d3:.1f} cm', fill='black', font=fs); dr.text((12, 110), f'插进裙子最深 {pen:.1f} cm', fill='black', font=fs)
        out.append(r)
    out.append(Image.new('RGB', (LW + CW * 6, 10), (60, 60, 60)))
H = sum(x.height for x in out) + 56
S = Image.new('RGB', (LW + CW * 6, H), 'white'); ImageDraw.Draw(S).text((12, 12), '走路「手黏住裙子」修前 vs 修后（同帧并排，裁到手和裙摆）：手臂往外展开 13~16°，手离开裙摆；待机/挥手原本手插进裙子 2.7/3.9 cm，一并外展 6~9° 修掉', fill='black', font=ft)
y = 56
for x in out: S.paste(x, (0, y)); y += x.height
S.save('对照_走路贴裙_修前vs修后.jpg', quality=88); print(S.size)
