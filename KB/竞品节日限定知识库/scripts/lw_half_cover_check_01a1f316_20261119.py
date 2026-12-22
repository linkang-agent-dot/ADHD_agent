"""Inspect actual decoded cover contents at0/2/4/5.9s, not full-detail stills."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--name',default='封面实际抽样.png');ap.add_argument('--manifest',type=Path);ap.add_argument('--front-transfer',action='store_true');a=ap.parse_args()
assert a.name.endswith('.png') and '/' not in a.name and '\\' not in a.name
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
if a.front_transfer:A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
root=json.loads((a.manifest or A/'manifest.json').read_text(encoding='utf-8'));rows={r['id']:r for r in root['records']};fallback={}
for path in A.glob('*/manifest.json'):
 m=json.loads(path.read_text(encoding='utf-8'))
 for r in m.get('records',[]):
  if r['id'] not in fallback or m.get('at','')>fallback[r['id']][0]:fallback[r['id']]=(m.get('at',''),r)
for sid in a.ids:
 if sid not in rows:rows[sid]=fallback[sid][1]
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17);sheet=Image.new('RGB',(1024,len(a.ids)*284),(85,97,111));draw=ImageDraw.Draw(sheet)
for k,sid in enumerate(a.ids):
 row=rows[sid];targets=[0,2000,4000,min(5900,row['cover']['duration_ms']-1)];samples={};elapsed=0
 with Image.open(row['cover']['path']) as decoded:
  for frame in ImageSequence.Iterator(decoded):
   hold=frame.info.get('duration',0)
   for j,target in enumerate(targets):
    if j not in samples and elapsed<=target<elapsed+hold:samples[j]=frame.convert('RGB').copy()
   elapsed+=hold
 for j,target in enumerate(targets):
  im=samples[j];im.thumbnail((250,250));sheet.paste(im,(j*256+(256-im.width)//2,k*284+(250-im.height)//2));draw.text((j*256+4,k*284+257),sid+' cover '+str(target/1000)+'s',font=font,fill='white')
path=A/a.name;sheet.save(path);print(path)
