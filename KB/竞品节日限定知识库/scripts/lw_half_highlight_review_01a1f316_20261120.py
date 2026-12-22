"""Read original full-interval samples to choose11 leader-requested highlight cover windows."""
import json,zipfile,io,argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',default=['16146','16147','16148','16149','16150','16152','16153','16154','16156','16157','16158']);ap.add_argument('--manifest',type=Path,default=A/'manifest.json');ap.add_argument('--name',default='首批11_原区间选窗_2353.png');ap.add_argument('--front-transfer',action='store_true');ap.add_argument('--times',nargs='+',type=float,default=[0,3,6,9,12,15,18]);args=ap.parse_args();ids=args.ids
if args.front_transfer:A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
assert '/' not in args.name and '\\' not in args.name
rows={r['id']:r for r in json.loads(args.manifest.read_text(encoding='utf-8'))['records']}
sheet=Image.new('RGB',(len(args.times)*220,len(ids)*240),(85,97,111));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
for k,sid in enumerate(ids):
 row=rows[sid];fps=row['cover']['source_fps'];print(json.dumps({'id':sid,'current_start':row['cover_excerpt_start_seconds'],'cover':row['cover']['path'],'period':row['timeline_source_duration_seconds']},ensure_ascii=False))
 with zipfile.ZipFile(row['original_frames']['path']) as z:
  ts=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()]
  for j,t in enumerate(args.times):
   entry=ts[min(round(t*fps),len(ts)-1)]
   with Image.open(io.BytesIO(z.read('frames/'+entry['file']))) as im:thumb=im.convert('RGB').crop(row['crop_union_all_frames']);thumb.thumbnail((216,208));sheet.paste(thumb,(j*220+(220-thumb.width)//2,k*240+(208-thumb.height)//2))
   draw.text((j*220+3,k*240+213),sid+' / '+str(round(entry['time_seconds'],2))+'s',fill='white',font=font)
sheet.save(A/args.name)
