"""Compare approved and retake full-native evidence at identical display scale; no acceptance mutation."""
import json,argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--name',required=True);ap.add_argument('--covers',action='store_true');a=ap.parse_args();assert '/' not in a.name and '\\' not in a.name
old={r['id']:r for r in json.loads((A/'leader已批_汇总/manifest.json').read_text(encoding='utf-8'))['records']};new=json.loads(a.candidate.read_text(encoding='utf-8'))['records'];font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15)
sheet=Image.new('RGB',(6*220,len(new)*250),(85,97,111));d=ImageDraw.Draw(sheet)
if a.covers:
 sheet=Image.new('RGB',(8*180,len(new)*220),(85,97,111));d=ImageDraw.Draw(sheet)
 for k,row in enumerate(new):
  for v,r in enumerate([old[row['id']],row]):
   elapsed=0;samples={};targets=[0,2000,4000,5900]
   with Image.open(r['cover']['path']) as gif:
    for frame in ImageSequence.Iterator(gif):
     hold=frame.info.get('duration',0)
     for j,target in enumerate(targets):
      if j not in samples and elapsed<=target<elapsed+hold:samples[j]=frame.convert('RGB').copy()
     elapsed+=hold
   for j,target in enumerate(targets):
    im=samples[j];im.thumbnail((176,176));x=(v*4+j)*180;sheet.paste(im,(x+(180-im.width)//2,k*220+(176-im.height)//2));d.text((x+2,k*220+181),r['id']+(' OLD' if v==0 else ' NEW'),font=font,fill='white');d.text((x+2,k*220+200),'src '+str(round(r['cover_excerpt_start_seconds']+target/1000,2))+'s',font=font,fill='white')
 sheet.save(A/a.name);raise SystemExit(0)
for k,row in enumerate(new):
 for j,label in enumerate(['首帧','中帧','末帧']):
  for v,r in enumerate([old[row['id']],row]):
   ev=Path(r['original_evidence_directory']) if r.get('original_evidence_directory') else Path(r['cover']['path']).parent.parent/'原证据'/r['id']
   with Image.open(ev/(label+'.png')) as im:thumb=im.convert('RGB');thumb.thumbnail((216,216));x=(j*2+v)*220;sheet.paste(thumb,(x+(220-thumb.width)//2,k*250+(216-thumb.height)//2))
   d.text((x+3,k*250+220),r['id']+(' OLD ' if v==0 else ' R7 ')+label,font=font,fill='white')
sheet.save(A/a.name)
