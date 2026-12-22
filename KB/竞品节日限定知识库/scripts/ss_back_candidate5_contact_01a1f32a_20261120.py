"""Contact only from actual decoded GIFs, five candidates; no acceptance count change."""
import json
from pathlib import Path
from PIL import Image,ImageSequence,ImageDraw,ImageFont
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);sheet=Image.new('RGB',(1000,5*230),'#eeeeee');draw=ImageDraw.Draw(sheet);i=0
for job in ['20261120-050316-67db84','20261120-050621-4d2d5c']:
 folder=E/'导出作业'/job/'out';data=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
 for r in data['records']:
  draw.text((5,i*230+3),r['id']+' '+r['name']+' 实际GIF解码',font=font,fill='black')
  with Image.open(folder/r['cover']['path']) as gif:frames=[f.convert('RGB') for f in ImageSequence.Iterator(gif)]
  for col,n in enumerate([0,len(frames)//3,2*len(frames)//3,len(frames)-1]):
   im=frames[n].copy();im.thumbnail((235,200));sheet.paste(im,(250*col+(250-im.width)//2,i*230+27))
  i+=1
assert i==5;out=E/'自验接触表/第四批候选5_1308.png';out.parent.mkdir(exist_ok=True);sheet.save(out);print(out)
