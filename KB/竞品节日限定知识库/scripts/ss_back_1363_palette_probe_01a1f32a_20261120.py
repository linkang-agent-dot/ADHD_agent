"""Recreate the failed cover palette from original PNGs; never alter source pixels."""
import json,hashlib,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageChops
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');N=E/'原生作业/20261120-083731-ed302d/out/29201363/cycle';times=[json.loads(s) for s in (N/'frames.jsonl').read_text(encoding='utf-8').splitlines()];bg=(85,97,111)
def measure(t):
 with Image.open(N/'frames'/t['file']) as im:
  im=im.convert('RGB');d=ImageChops.difference(im,Image.new('RGB',im.size,bg));c=d.split();mask=ImageChops.lighter(ImageChops.lighter(c[0],c[1]),c[2]);return d.getbbox(),im.width*im.height-mask.histogram()[0]
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(measure,times))
start=max(range(len(rows)-72+1),key=lambda s:sum(r[1] for r in rows[s:s+72]));boxes=[r[0] for r in rows[start:start+72]];x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes);side=max(x1-x0,y1-y0)+48
if side<=768:left=max(0,min(768-side,int((x0+x1-side)/2)));top=max(0,min(768-side,int((y0+y1-side)/2)));crop=(left,top,left+side,top+side)
else:crop=(max(0,x0-24),max(0,y0-24),min(768,x1+24),min(768,y1+24))
atlas=Image.new('RGB',(128*10,128*math.ceil(72/10)))
for i,t in enumerate(times[start:start+72]):
 with Image.open(N/'frames'/t['file']) as im:atlas.paste(im.convert('RGB').crop(crop).resize((128,128)),((i%10)*128,(i//10)*128))
pal=atlas.quantize(colors=255,method=Image.Quantize.MEDIANCUT).getpalette();data=pal[:765]+list(bg)
proof={'id':'29201363','native_job':'20261120-083731-ed302d','cover_start_native_frame':start,'cover_crop':crop,'quantizer_palette_bytes':len(pal),'old_background_appended_at_index':len(pal[:765])//3,'forced_background_pixel_index':255,'old_data_bytes':len(data),'old_effective_palette255':(data+[0]*768)[765:768],'expected_native_background':bg,'root_cause_confirmed':len(pal)<765,'source_frames_jsonl_sha256':hashlib.sha256((N/'frames.jsonl').read_bytes()).hexdigest(),'source_changed':False}
p=E/'编码诊断/29201363/原帧调色板长度证据.json';p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof))
