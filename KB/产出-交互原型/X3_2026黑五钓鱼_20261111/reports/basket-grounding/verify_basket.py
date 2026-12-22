from pathlib import Path
import json,sys,hashlib,subprocess
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/basket-grounding')
if len(sys.argv)>1:V=V/sys.argv[1];V.mkdir(exist_ok=True)
checks=[];errors=[];shots={};flows=[];geometry=[]
def check(ok,msg):
 assert ok,msg
 checks.append(msg);print('PASS',msg,flush=True)
def act(p,a,id=None):
 s=f'[data-action="{a}"]'+(f'[data-id="{id}"]' if id is not None else '')
 p.locator(s).filter(visible=True).first.click()
def phase(p,k):p.wait_for_function('(k)=>fishingPrototype.getPhase()===k',arg=k)
def shot(p,k):
 path=R/(k+'.png');p.locator('#viewport').screenshot(path=str(path));shots[k]=str(path)
def geom(p):return p.evaluate('''()=>{const prop=document.querySelector('#basketProp'),art=document.querySelector('#basketArt'),c=document.querySelector('#camera'),a=art.getBoundingClientRect(),b=prop.getBoundingClientRect(),s=Math.min(a.width,a.height);return {phase:fishingPrototype.getPhase(),parent:prop.parentElement.parentElement.id,camera:c.style.transform,anchor:{x:b.x,y:b.y},alphaGround:{x:a.x+a.width/2,y:a.y+(a.height-s)/2+s*244/256},art:{x:a.x,y:a.y,w:a.width,h:a.height},cast:document.querySelector('#cast').getBoundingClientRect().toJSON(),visible:getComputedStyle(document.querySelector('#sceneProps')).visibility}}''')
def grounded(p):
 g=geom(p);geometry.append(g);check(g['parent']=='camera' and abs(g['anchor']['x']-g['alphaGround']['x'])<.2 and abs(g['anchor']['y']-g['alphaGround']['y'])<.2,'basket alpha base follows the camera-space plank anchor');return g
def freeze(p,k):p.evaluate('''async(k)=>{const v=document.querySelector('video[data-clip="'+k+'"]');v.pause();if(v.currentTime!==0)await new Promise(r=>{v.addEventListener('seeked',r,{once:true});v.currentTime=0});await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}''',k)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 # Fixed same-frame comparison is separate from the uninterrupted recording.
 c=b.new_context(viewport={'width':720,'height':1372});p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.wait_for_timeout(350);freeze(p,'idle');shot(p,'after-idle');g=grounded(p)
 check(g['art']['y']+g['art']['h']<g['cast']['y']-30,'basket stays clear of the cast button')
 act(p,'basket');check(p.locator('.nativeModal h2').inner_text()=='鱼篓','world-space basket click target opens inventory');act(p,'close');act(p,'gmcast',1);phase(p,'reeling');freeze(p,'reel');shot(p,'after-reel');check(geom(p)['visible']=='hidden','basket continues to avoid the native reel control while it is open');c.close()
 c=b.new_context(viewport={'width':720,'height':1372},record_video_dir=str(V),record_video_size={'width':720,'height':1372});p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");sync=p.evaluate('''()=>{const m=document.createElement('div');m.style.cssText='position:fixed;right:10px;top:10px;width:8px;height:8px;background:magenta;z-index:9999';document.body.append(m);return performance.now()}''')
 for n,kind in enumerate(['ordinary','legend','x10'],1):
  start=p.evaluate('performance.now()')
  if kind=='x10':act(p,'gmtools');act(p,'unlock');act(p,'addbait');act(p,'gmtools');act(p,'multi');act(p,'multi');act(p,'cast')
  else:act(p,'gmcast',4 if kind=='legend' else 1)
  phase(p,'reeling');check(geom(p)['visible']=='hidden',f'{kind}: native reel area remains clear')
  while p.evaluate('fishingPrototype.getPhase()')=='reeling':
   p.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56');p.locator('#reel .hit').dispatch_event('click')
   if p.evaluate('fishingPrototype.getPhase()')=='reeling':p.wait_for_timeout(650)
  phase(p,'basket');g=grounded(p);check(g['visible']=='visible',f'{kind}: grounded basket returns for the catch')
  p.wait_for_function('document.querySelector(".groundedBasketPlus")!==null');label=p.locator('.groundedBasketPlus').inner_text();check(label==('+'+str(10 if kind=='x10' else 1)),f'{kind}: +N follows the basket anchor and actual batch');shot(p,f'landing-{kind}')
  phase(p,'result');check(p.locator('#basketFeedback').inner_html()=='' and p.locator('#catchLayer').inner_html()=='',f'{kind}: reward entry clears flight and feedback layers');shot(p,f'reward-{kind}');act(p,'rewardclose');phase(p,'idle');p.wait_for_timeout(350);grounded(p);end=p.evaluate('performance.now()');flows.append({'kind':kind,'start':start,'end':end,'phases':[x for x in p.evaluate('fishingPrototype.phaseLog()') if start<=x['t']<=end]})
 shot(p,'after-return');events=p.evaluate('fishingPrototype.basketEvents()');check(len(events)==6 and all(abs(e['mouth']['x']-474)<.01 and abs(e['mouth']['y']-924.7421875)<.01 for e in events),'all flights and landing pulses use the same mouth point');check(all(e['anchor']=={'x':474,'y':1000} for e in events),'bounce and +N use the same ground anchor');check(not errors,'zero JavaScript errors')
 layout=p.evaluate('fishingPrototype.basketLayout()');motion=p.evaluate('fishingPrototype.motion()');raw=p.video.path();c.close();b.close()
movie=V/'basket-grounded-continuous.mp4';subprocess.run(['ffmpeg','-v','error','-n','-i',str(raw),'-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True)
import cv2
cap=cv2.VideoCapture(str(movie));sync_video=None
while True:
 ok,f=cap.read()
 if not ok:break
 blue,green,red=map(int,f[14,706])
 if blue>180 and red>180 and green<90:sync_video=cap.get(cv2.CAP_PROP_POS_MSEC)/1000;break
cap.release();assert sync_video is not None;offset=sync_video-sync/1000
timeline=[{'kind':flow['kind'],'phases':[{**e,'video_seconds':round(e['t']/1000+offset,3)} for e in flow['phases']]} for flow in flows]
font=ImageFont.truetype('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf',24)
for phase_name in ['idle','reel']:
 before=Image.open(R/('before-'+phase_name+'.png')).convert('RGB');after=Image.open(R/('after-'+phase_name+'.png')).convert('RGB');pair=Image.new('RGB',(1440,1320),'#101a25');pair.paste(before,(0,40));pair.paste(after,(720,40));draw=ImageDraw.Draw(pair);draw.text((20,5),'改前',font=font,fill='white');draw.text((740,5),'改后',font=font,fill='white');pair.save(R/('compare-'+phase_name+'.png'))
out={'checks':checks,'errors':errors,'geometry':geometry,'layout':layout,'events':events,'motion':motion,'timeline':timeline,'sync_tolerance_seconds':.05,'video':str(movie),'raw_video':str(raw),'screenshots':shots,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()};(R/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('VIDEO',movie,flush=True)
