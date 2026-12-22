"""Small review sheet from existing GIF first/middle frames; no source rendering or downloads."""
import argparse,hashlib,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser();ap.add_argument('--batch',type=Path,default=ROOT/'美术资产/DW_行军原动作_批1_20261119.json');ap.add_argument('--output',type=Path);ap.add_argument('--title',default='DW 首批15根原行军动作');a=ap.parse_args()
p=a.batch;batch=json.loads(p.read_text(encoding='utf-8'))
font_path=Path(r'C:\Windows\Fonts\msyh.ttc');assert font_path.is_file()
title=ImageFont.truetype(str(font_path),20);small=ImageFont.truetype(str(font_path),14)
W=440;H=264;header=76;canvas=Image.new('RGB',(W*2,header+H*math.ceil(len(batch['records'])/2)),(238,241,233));draw=ImageDraw.Draw(canvas)
draw.text((10,8),a.title+' · GIF首帧 / 中帧',font=title,fill=(17,39,40))
draw.text((10,40),f"{batch['configurations']}条配置；{batch['complete_roots']}根本体动作可验，{batch['partial_roots']}根随附效果待补；未复现完整Unity渲染。",font=small,fill=(60,75,70))
entries=[]
for i,r in enumerate(batch['records']):
    source=Path(r['gif']);assert hashlib.sha256(source.read_bytes()).hexdigest()==r['gif_sha256']
    x=(i%2)*W;y=header+(i//2)*H
    name=' / '.join(r['names']);status='本体动作可验' if r['complete_visible_appearance'] else '随附效果待补'
    draw.text((x+8,y+3),name,font=title,fill=(17,39,40))
    draw.text((x+8,y+29),f"{status} · 原片段{r['source_duration_seconds']:g}s / 展示{r['presentation_duration_seconds']:g}s",font=small,fill=(54,80,70) if r['complete_visible_appearance'] else (155,84,22))
    with Image.open(source) as im:
        for n,j in enumerate([0,im.n_frames//2]):
            im.seek(j);frame=im.convert('RGBA');base=Image.new('RGBA',frame.size,(25,35,47,255));base.alpha_composite(frame);frame=base.convert('RGB');frame.thumbnail((204,204),Image.Resampling.LANCZOS);canvas.paste(frame,(x+8+n*214+(204-frame.width)//2,y+54+(204-frame.height)//2))
    entries.append({'model':r['model'],'names':r['names'],'sha256':r['gif_sha256'],'first_frame':0,'middle_frame':r['frames']//2,'complete_visible_appearance':r['complete_visible_appearance']})
out=a.output or ROOT/'美术资产/审查接触表/20261119/DW_首批15根_首中帧_20261119.png';assert not out.exists(),'Keep earlier evidence; use a fresh sheet name'
canvas.save(out,optimize=True)
batch['contact_sheet']=str(out);batch['contact_sheet_sha256']=hashlib.sha256(out.read_bytes()).hexdigest();p.write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
out.with_suffix('.json').write_text(json.dumps({'source_batch':str(p),'sheet_sha256':batch['contact_sheet_sha256'],'entries':entries,'limits':batch['limits']},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sheet':str(out),'bytes':out.stat().st_size,'gifs':len(entries),'source_rendering':False},ensure_ascii=False))
