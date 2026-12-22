"""Find the smallest full-foreground 6s native window; selection still requires actual viewing."""
import argparse,io,json,zipfile,math
from pathlib import Path
from PIL import Image,ImageChops
ap=argparse.ArgumentParser();ap.add_argument('--directory',required=True,type=Path);ap.add_argument('--id',required=True);args=ap.parse_args()
m=json.loads((args.directory/'manifest.json').read_text(encoding='utf-8-sig'));r=next(r for r in m['records'] if r['id']==args.id);a=next(a for a in m['appearances'] if a['id']==r['appearance_id']);fps=a['cover']['source_fps']
with zipfile.ZipFile(r['original_frames']['path']) as z:
    ts=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()];boxes=[]
    for t in ts:
        with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as source:
            im=source.convert('RGB');bg=im.getpixel((0,0));boxes.append(ImageChops.difference(im,Image.new('RGB',im.size,bg)).getbbox())
rows=[];count=6*fps
for start in range(0,len(ts)-count+1,fps):
    selected=boxes[start:start+count];assert all(selected)
    box=[min(b[0] for b in selected),min(b[1] for b in selected),max(b[2] for b in selected),max(b[3] for b in selected)];side=math.ceil(max(box[2]-box[0],box[3]-box[1])*1.12)+8
    widest=max(range(start,start+count),key=lambda i:max(boxes[i][2]-boxes[i][0],boxes[i][3]-boxes[i][1]))
    rows.append({'start_seconds':start/fps,'crop_square_side':side,'foreground_union':box,'widest_frame_index':widest,'widest_source_frame':ts[widest]['file'],'widest_frame_box':boxes[widest]})
out=args.directory/('六秒全前景取景分析_'+args.id+'.json');out.write_text(json.dumps({'id':args.id,'windows':rows,'scope':'Every original non-background pixel retained; no threshold masking or effect removal.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'analysis':str(out),'windows_sorted':sorted(rows,key=lambda r:r['crop_square_side'])},ensure_ascii=False))
