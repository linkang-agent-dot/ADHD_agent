"""Compare original PNGs from the controlled day/night experiment; no asset editing."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));jobs=read(D/'作业.json')['jobs'];modes=['legacy','day'];proof=[]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);sheet=Image.new('RGB',(384*3,44+3*(384*2+38)),(230,230,230));draw=ImageDraw.Draw(sheet);draw.text((10,10),'原PNG同机位校准：每款上 legacy0 / 下 day1；0/3/5.9秒',fill='black',font=font)
for row,sid in enumerate(['29201564','29201387','29201145']):
 records=[];configs=[];probes=[];images=[]
 for mi,mode in enumerate(modes):
  j=jobs['own_daycal_'+mode];folder=E/'原生作业'/j['native_job']/'out'/sid/'cycle';cfg=read(Path(j['native_input'])/'requests'/(sid+'-cycle.json'));probe=read(folder/'probe.json');assert read(folder/'done.json')['done'] and not read(folder/'done.json')['failed'];assert probe['shaderIsDayTime']==mi and probe['shaderNightBeginTime']==0
  configs.append(cfg);probes.append(probe);selected=[]
  for col,frame in enumerate([0,36,71]):
   path=folder/'frames'/f'frame_{frame:06d}.png';im=Image.open(path).convert('RGB');images.append(im);sheet.paste(im.resize((384,384)),(col*384,44+row*806+38+mi*384));selected.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
  records.append({'mode':mode,'job':j['native_job'],'frames':selected,'cameraPosition':probe['cameraPosition'],'orthoSize':probe['orthoSize'],'preroll':probe['originalPrerollFrames'],'global':probe['shaderIsDayTime']})
 a=dict(configs[0]);b=dict(configs[1]);a.pop('neutralDayPreview');b.pop('neutralDayPreview');assert a==b
 assert probes[0]['cameraPosition']==probes[1]['cameraPosition'] and probes[0]['orthoSize']==probes[1]['orthoSize']
 diffs=[ImageStat.Stat(ImageChops.difference(images[i],images[i+3])).mean for i in range(3)]
 draw.text((10,44+row*806+8),sid+' 原速预演 '+str(probes[0]['originalPrerollFrames'])+'帧；相机相同',fill='black',font=font);proof.append({'id':sid,'records':records,'mean_absolute_RGB_difference':diffs,'requests_only_neutralDayPreview_diff':True})
out=D/'R5昼夜同机位原PNG接触表.png';sheet.save(out);(D/'R5昼夜同机位原PNG对照.json').write_text(json.dumps({'diagnostic_only':True,'new_qualified_count':0,'records':proof,'contact':str(out)},ensure_ascii=False,indent=2),encoding='utf-8');print(out)
