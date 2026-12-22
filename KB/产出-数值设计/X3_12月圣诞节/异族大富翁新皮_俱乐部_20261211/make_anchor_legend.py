"""102803 维奥莱特 / 103407 霍普金斯 锚点：照抄 11-30 make_anchor_legend.py（= 101703 anchor()）：
2D 派生立绘 alpha>20 bbox 裁切 → 等比缩进 960x1260 → 1080x1440 灰底 #555555 水平居中、顶边 110，不重绘。路径一律正斜杠。"""
import json
from pathlib import Path
from PIL import Image
R = Path(__file__).parent
B = Path('C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节')
SRC = {'102803': B / '维奥莱特圣诞新皮_20261211/derive/Role_F_28_Skin03.png',
       '103407': B / '霍普金斯染色_兔耳魅影_20261211/derive/Role_F_34_Skin07.png'}
import sys
ONLY = sys.argv[1:] or list(SRC)  # 12-11：103407 换双脚平站立绘后只重做它
man = [m for m in (json.loads((R / 'anchor_manifest.json').read_text(encoding='utf-8')) if (R / 'anchor_manifest.json').exists() else []) if m['id'] not in ONLY]
for sid, src in SRC.items():
    if sid not in ONLY: continue
    im = Image.open(src).convert('RGBA'); bbox = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); cut = im.crop(bbox)
    scale = min(960 / cut.width, 1260 / cut.height)
    cut = cut.resize((round(cut.width * scale), round(cut.height * scale)), Image.Resampling.LANCZOS)
    xy = ((1080 - cut.width) // 2, 110)
    rgba = Image.new('RGBA', (1080, 1440), (0, 0, 0, 0)); rgba.alpha_composite(cut, xy)
    rgba.save(R / 'references' / f'{sid}_idle_anchor_rgba.png')
    bg = Image.new('RGBA', rgba.size, '#555555'); bg.alpha_composite(rgba); bg.convert('RGB').save(R / 'references' / f'{sid}_idle_anchor.png')
    man.append({'id': sid, 'source': src.as_posix(), 'source_bbox': bbox, 'transform': {'scale': scale, 'xy': xy}, 'no_redraw': True, 'method': '101703 anchor() / 11-30 make_anchor_legend.py'})
    print(sid, bbox, round(scale, 4), xy, cut.size)
(R / 'anchor_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
