"""One owned contact sheet per16 already-reviewed native city previews."""
import json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
rows=json.loads((A/'manifest.json').read_text(encoding='utf-8'))['records']
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
pages=[]
for offset in range(0,len(rows),16):
 group=rows[offset:offset+16];sheet=Image.new('RGB',(256*3,280*len(group)),(85,97,111));draw=ImageDraw.Draw(sheet)
 for k,row in enumerate(group):
  evidence=Path(row['original_evidence_directory']) if row.get('original_evidence_directory') else Path(row['cover']['path']).parent.parent/'原证据'/row['id']
  for j,label in enumerate(['首帧','中帧','末帧']):
   with Image.open(evidence/(label+'.png')) as im:
    im=im.convert('RGB');im.thumbnail((250,250));sheet.paste(im,(j*256+(256-im.width)//2,k*280+(250-im.height)//2))
   draw.text((j*256+5,k*280+253),row['id']+' '+label+' / '+str(round(row['timeline_source_duration_seconds'],2))+'s',font=font,fill='white')
 path=A/('自验接触表_'+str(offset//16+1).zfill(3)+'.png');sheet.save(path);pages.append(str(path))
(A/'自验接触表索引.json').write_text(json.dumps({'configuration_count':len(rows),'pages':pages,'scope':'self-reviewed native source previews; leader pending'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'configurations':len(rows),'pages':len(pages)},ensure_ascii=False))
