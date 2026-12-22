"""11-30 主会话：俱乐部改色对齐 B 的定稿。FB 原锚点（gpt 图生图）条纹袜黑红、斗篷金绣边，和 B 立绘（黑金条纹袜、红毛边斗篷）不一致 → 作废重做。
B 的 FA/FB 立绘本身就是用 103001 俱乐部 idle 首帧做锚点（README 61 行），姿势与原皮 idle 同源。
做法：B 立绘 RGBA 按外框高度缩放到原皮 idle 锚点外框高，脚底 Y 和水平中心对齐原皮锚点，铺 #555555 → references/{code}_idle_anchor.png。路径一律正斜杠。
用法：python anchor_from_B.py FB [FA ...]"""
import sys, json
from pathlib import Path
from PIL import Image
R = Path(__file__).parent; BD = R.parent / 'B_2D与UI'
for code in sys.argv[1:]:
    b = Image.open(BD / code / f'{code}_Role_F_1024x1536.png').convert('RGBA'); bb = b.getbbox(); cut = b.crop(bb)
    o = Image.open(R / 'references' / f'{code}_orig_idle_rgba.png'); ob = o.getbbox()
    s = (ob[3] - ob[1]) / cut.height; cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.Resampling.LANCZOS)
    cx = (ob[0] + ob[2]) / 2; xy = (round(cx - cut.width / 2), ob[3] - cut.height)
    rgba = Image.new('RGBA', (1080, 1440), (0, 0, 0, 0)); rgba.alpha_composite(cut, xy)
    old = R / 'references' / f'{code}_idle_anchor.png'
    if old.exists(): old.replace(R / 'references' / f'{code}_idle_anchor_gpt_r1_superseded.png')
    rgba.save(R / 'references' / f'{code}_idle_anchor_rgba.png')
    bg = Image.new('RGBA', rgba.size, '#555555'); bg.alpha_composite(rgba); bg.convert('RGB').save(old)
    plan = json.loads((R / 'anchor_plan.json').read_text(encoding='utf-8')); plan.setdefault('picked', {})[code] = f'B_2D与UI/{code}/{code}_Role_F_1024x1536.png (scale {s:.4f}, xy {xy})'
    (R / 'anchor_plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    print(code, 'orig bbox', ob, 'new bbox', rgba.getbbox(), 'scale', round(s, 4))
