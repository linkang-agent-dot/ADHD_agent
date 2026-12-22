from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import json,io,base64,hashlib
R=Path(__file__).parent;P=R.parents[1];base=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/performance-recheck/before-async.html');outputs={};errors=[]
with sync_playwright()as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 for label,path in [('before',base),('after',P/'index.html')]:
  p=b.new_page(viewport={'width':720,'height':1280});p.on('pageerror',lambda e:errors.append(str(e)));p.goto(path.as_uri());p.wait_for_function("document.body.classList.contains('ready')");outputs[label]=p.evaluate('''async()=>{const q1=FISH.find(f=>f.quality===1),q4=FISH.find(f=>f.quality===4),cases=[{f:q1,first:false,multi:1,target:0},{f:q1,first:true,multi:1,target:45},{f:q4,first:true,multi:1,target:0},{f:q1,first:false,multi:10,target:112}],out=[];for(const c of cases){const r={spotlight:c.f.id,quality:c.f.quality,newIds:c.first?[c.f.id]:[],batch:Array(c.multi).fill(c.f.id),coins:123,targetBonus:c.target};out.push((await renderHarvest(r)).extras)}return out}''');p.close()
 p=b.new_page();p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.evaluate('()=>{for(let i=0;i<20;i++){X3UI.rollTargets();persist()}window.expectedTargets=[...S.orderFishIds]}');p.wait_for_function("JSON.stringify(X3UI.events.filter(e=>e.view==='targets-painted').at(-1)?.fish)===JSON.stringify(expectedTargets)");p.close();b.close()
assert not errors,errors
rows=[]
for i,(a,b)in enumerate(zip(outputs['before'],outputs['after'])):
 ia=Image.open(io.BytesIO(base64.b64decode(a.split(',',1)[1]))).convert('RGBA');ib=Image.open(io.BytesIO(base64.b64decode(b.split(',',1)[1]))).convert('RGBA');assert ia.size==ib.size;ia.save(R/'performance-recheck'/f'pixel-before-{i}.png');ib.save(R/'performance-recheck'/f'pixel-after-{i}.png');diff=ImageChops.difference(ia,ib);composites=[]
 for color in ['black','white','#143754']:
  bg=Image.new('RGBA',ia.size,color);cd=ImageChops.difference(Image.alpha_composite(bg,ia).convert('RGB'),Image.alpha_composite(bg,ib).convert('RGB'));composites.append({'background':color,'bbox':cd.getbbox(),'mean':ImageStat.Stat(cd).mean,'max':[v[1]for v in cd.getextrema()]})
 assert diff.getextrema()[3][1]==0 and max(v[1] for v in diff.getextrema())<=1 and all(max(c['max'])<=1 for c in composites),i
 rows.append({'case':i,'size':ia.size,'rgba_bbox':diff.getbbox(alpha_only=False),'rgba_max':[v[1]for v in diff.getextrema()],'composites':composites});print('PIXEL',rows[-1],flush=True)
(R/'performance-recheck/pixel-verification.json').write_text(json.dumps({'cases':rows,'raw_encoding_rounding_max_1_of_255':True,'alpha_identical':True,'rapid_target_refresh_last_update_wins':True,'errors':errors,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
