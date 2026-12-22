import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig/basis_probe')
rows=json.loads((B/'rows.json').read_text(encoding='utf-8'));names=list(dict.fromkeys(r['model'] for r in rows))
im=Image.new('RGB',(4*256,len(names)*290),'#eef1eb');draw=ImageDraw.Draw(im);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',14)
for i,r in enumerate(rows):
    x=(i%4)*256;y=(i//4)*290
    draw.text((x+4,y),r['model'].replace('WorldTroopSkin_','')+' '+r['mode']+' rx'+str(r['rx']),font=font,fill='#142d2e')
    with Image.open(r['image']) as src:im.paste(src.resize((256,256)),(x,y+30))
im.save(B/'comparison.png')
print(B/'comparison.png')
