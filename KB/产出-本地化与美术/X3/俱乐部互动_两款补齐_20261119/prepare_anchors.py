import json
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).parent;F=R/'references';out=[]
for sid in ['103603','101705']:
 src=F/f'{sid}_fullbody.png';im=Image.open(src).convert('RGBA');bbox=im.getbbox();cut=im.crop(bbox);scale=min(960/cut.width,1260/cut.height);cut=cut.resize((round(cut.width*scale),round(cut.height*scale)),Image.Resampling.LANCZOS);xy=((1080-cut.width)//2,110)
 rgba=Image.new('RGBA',(1080,1440),(0,0,0,0));rgba.alpha_composite(cut,xy);rgba.save(F/f'{sid}_idle_anchor_rgba.png');bg=Image.new('RGBA',rgba.size,'#555555');bg.alpha_composite(rgba);bg.convert('RGB').save(F/f'{sid}_idle_anchor.png');out.append({'id':sid,'source':str(src),'source_bbox':bbox,'anchor':str(F/f'{sid}_idle_anchor.png'),'rgba':str(F/f'{sid}_idle_anchor_rgba.png'),'transform':{'scale':scale,'xy':xy},'no_redraw':True})
(R/'anchor_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
