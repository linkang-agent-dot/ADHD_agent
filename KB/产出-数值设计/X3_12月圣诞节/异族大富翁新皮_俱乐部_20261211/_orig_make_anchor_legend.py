"""传说皮 101706 / 104006 锚点：照抄 101703 pipeline.anchor()（立绘 bbox 裁切 → 等比缩进 960x1260 → 1080x1440 灰底 #555555 水平居中、顶边 110，不重绘）。
源=各自 2D 派生立绘：101706=Role_F_17_Skin06；104006(新号)=Role_F_40_Skin05(旧号文件，104005 已作废)。路径一律正斜杠。"""
import json
from pathlib import Path
from PIL import Image
R = Path(__file__).parent
F = Path('C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/英雄换装_圣诞皮肤规划_20261125/区分度改稿_20261126/gpt优化_sbs_20261126/_FINAL_圣诞双至尊资源整理')
SRC = {'101706': F / '01_赛米拉_圣夜狂猎女王/04_2D派生三件/Role_F_17_Skin06.png',
       '104006': F / '02_爱莉希雅_永冬女神/04_2D派生三件/Role_F_40_Skin05.png'}
man = json.loads((R / 'anchor_manifest.json').read_text(encoding='utf-8'))
man = [m for m in man if m['id'] not in SRC]
for sid, src in SRC.items():
    im = Image.open(src).convert('RGBA'); bbox = im.getbbox(); cut = im.crop(bbox)
    scale = min(960 / cut.width, 1260 / cut.height)
    cut = cut.resize((round(cut.width * scale), round(cut.height * scale)), Image.Resampling.LANCZOS)
    xy = ((1080 - cut.width) // 2, 110)
    rgba = Image.new('RGBA', (1080, 1440), (0, 0, 0, 0)); rgba.alpha_composite(cut, xy)
    rgba.save(R / 'references' / f'{sid}_idle_anchor_rgba.png')
    bg = Image.new('RGBA', rgba.size, '#555555'); bg.alpha_composite(rgba); bg.convert('RGB').save(R / 'references' / f'{sid}_idle_anchor.png')
    man.append({'id': sid, 'source': src.as_posix(), 'source_bbox': bbox, 'transform': {'scale': scale, 'xy': xy}, 'no_redraw': True, 'method': '101703 anchor()'})
    print(sid, bbox, round(scale, 4), xy)
(R / 'anchor_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
