from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,hashlib,subprocess,cv2
sys.stdout.reconfigure(encoding='utf-8');R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/catch-v7d');V.mkdir(exist_ok=True,parents=True);checks=[];errors=[];flows=[]
def check(ok,msg):
 assert ok,msg
 checks.append(msg);print('PASS',msg,flush=True)
def phase(p,k):p.wait_for_function('(k)=>fishingPrototype.getPhase()===k',arg=k)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);c=b.new_context(viewport={'width':720,'height':1280},record_video_dir=str(V),record_video_size={'width':720,'height':1280});p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');sync=p.evaluate("()=>{const m=document.createElement('div');m.id='recordSync';m.style.cssText='position:fixed;right:10px;top:10px;width:8px;height:8px;background:magenta;z-index:9999';document.body.append(m);return performance.now()}")
 check(p.evaluate('fishingPrototype.rodLift().available&&fishingPrototype.rodLift().config.enabled'),'approved fish-free V7d is enabled and decoded')
 blob_sha=p.evaluate("async()=>{const a=await(await fetch(document.querySelector('video[data-clip=lift]').src)).arrayBuffer();return [...new Uint8Array(await crypto.subtle.digest('SHA-256',a))].map(x=>x.toString(16).padStart(2,'0')).join('')}")
 source=json.loads((R/'source-info.json').read_text(encoding='utf-8'));check(blob_sha==source['sha256'],'runtime blob matches c6 V7d original byte for byte')
 p.wait_for_timeout(500);sync=p.evaluate("()=>{document.querySelector('#recordSync').style.background='cyan';return performance.now()}");p.wait_for_timeout(200);p.evaluate("document.querySelector('#recordSync').remove()");p.wait_for_timeout(180);clean_start=p.evaluate('performance.now()');p.wait_for_timeout(300)
 p.evaluate("()=>{window.__fishBounds=[];function tick(){const f=document.querySelector('#catchLayer img');if(f){const b=f.getBoundingClientRect();window.__fishBounds.push({t:performance.now(),top:b.top,bottom:b.bottom,id:f.dataset.fish})}requestAnimationFrame(tick)}requestAnimationFrame(tick)}")
 check(p.locator('#gmBar').evaluate("e=>getComputedStyle(e).display==='none'"),'clean recording hides GM only in capture context')
 for n,q in enumerate([1,1,4],1):
  started=p.evaluate('performance.now()');p.locator(f'[data-action=gmcast][data-id="{q}"]').dispatch_event('click');phase(p,'reeling');p.screenshot(path=str(R/f'cast{n}-reeling.png'))
  while p.evaluate('fishingPrototype.getPhase()')=='reeling':
   p.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56');p.locator('#reel .hit').dispatch_event('click')
   if p.evaluate('fishingPrototype.getPhase()')=='reeling':p.wait_for_timeout(650)
  phase(p,'lifting');p.wait_for_function('document.querySelector("video[data-clip=lift]").currentTime>.20');p.screenshot(path=str(R/f'cast{n}-line-pull.png'));phase(p,'basket');check(p.locator('#catchLayer img').count()==1,f'cast{n}: exactly one UI fish');check(p.locator('#catchLayer img').get_attribute('data-fish')==p.evaluate('fishingPrototype.pendingCatch().spotlight'),f'cast{n}: visible sprite is this cast actual atlas fish');p.screenshot(path=str(R/f'cast{n}-handoff.png'));p.wait_for_function('fishingPrototype.basketEvents().some(x=>x.event==="land"&&x.t>'+str(started)+')');p.screenshot(path=str(R/f'cast{n}-landing.png'));phase(p,'result');p.screenshot(path=str(R/f'cast{n}-reward.png'))
  motion=p.evaluate('fishingPrototype.motion()');events=[x for x in p.evaluate('fishingPrototype.rodLift().events') if x['t']>=started];switches=[x for x in motion['switches'] if x['t']>=started];phases=[x for x in p.evaluate('fishingPrototype.phaseLog()') if x['t']>=started];basket=[x for x in p.evaluate('fishingPrototype.basketEvents()') if x['t']>=started];result=p.evaluate('fishingPrototype.lastResult()')
  lift=next(x for x in switches if x['key']=='lift');idle=next(x for x in switches if x['key']=='idle');handoff=next(x for x in events if x['event']=='handoff');ended=next(x for x in events if x['event']=='ended');land=next(x for x in basket if x['event']=='land');flight=next(x for x in basket if x['event']=='flight')
  check(lift['startTime']==0 and lift['firstMediaTime']<.13,f'cast{n}: real lift starts from beginning');check(lift['dissolveMs']==150,f'cast{n}: entrance is 150ms dissolve');check(abs(handoff['mediaTime']-26/24)<1/48 and handoff['t']<ended['t'],f'cast{n}: UI fish pops at c6 frame26 marker');check(idle['startTime']==0 and idle['dissolveMs']==0,f'cast{n}: V7d baked exit gets no extra dissolve');check(abs(flight['start']['x']-755/1.5)<.1 and abs(flight['start']['y']-392/1.5)<.1,f'cast{n}: sprite starts at measured V7d line tip');check(abs(land['mouth']['x']-474)<.1 and abs(land['mouth']['y']-924.7421875)<.1,f'cast{n}: flight lands at grounded basket mouth');check(flight['apex']['y']>=184.99,f'cast{n}: raised tip arc stays below HUD');check(flight['path']=='quadratic-bezier' and flight['control'] is not None,f'cast{n}: continuous quadratic fish flight');check(result['quality']==q,f'cast{n}: ordinary/legend rarity stays truthful');check(not motion['errors'],f'cast{n}: no video errors')
  check(p.evaluate('document.querySelector("video[data-clip=lift]").loop')==False,f'cast{n}: lift never loops');p.wait_for_timeout(650);p.locator('[data-action=rewardclose]').click();phase(p,'idle');p.wait_for_timeout(300);check(p.evaluate('document.querySelectorAll("#motionLayer video.active").length')==1,f'cast{n}: return leaves one active video');flows.append({'cast':n,'quality':q,'phases':phases,'switches':switches,'lift_events':events,'basket_events':basket,'playback':motion['clips'],'result':result})
 bounds=p.evaluate('window.__fishBounds');check(bounds and min(x['top'] for x in bounds)>=60,'all visible fish frames clear the top resource HUD');check(not errors,'zero JavaScript errors');raw=p.video.path();c.close();b.close()
movie=V/'internal-with-sync.mp4';subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True);subprocess.run(['ffmpeg','-v','error','-i',str(movie),'-f','null','-'],check=True)
cap=cv2.VideoCapture(str(movie));sync_video=None
while True:
 ok,f=cap.read()
 if not ok:break
 blue,green,red=map(int,f[14,706])
 if blue>180 and green>180 and red<90:sync_video=cap.get(cv2.CAP_PROP_POS_MSEC)/1000;break
cap.release();assert sync_video is not None;offset=sync_video-sync/1000
cut=max(0,clean_start/1000+offset);internal=movie;movie=V/'ordinary-two-legend-one-clean.mp4';subprocess.run(['ffmpeg','-v','error','-y','-i',str(internal),'-ss',str(cut),'-c:v','libx264','-crf','19','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True);subprocess.run(['ffmpeg','-v','error','-i',str(movie),'-f','null','-'],check=True);offset-=cut
cap=cv2.VideoCapture(str(movie));marker_frames=0
while True:
 ok,f=cap.read()
 if not ok:break
 blue,green,red=map(int,f[14,706]);marker_frames+=int((blue>180 and red>180 and green<90)or(blue>180 and green>180 and red<90))
cap.release();check(marker_frames==0,'clean delivery has no synchronization marker')
def stamp(events):return [{**x,'video_seconds':round(x['t']/1000+offset,3)} for x in events]
for f in flows:
 for key in ['phases','switches','lift_events','basket_events']:f[key]=stamp(f[key])
(R/'results.json').write_text(json.dumps({'checks':checks,'errors':errors,'source':source,'runtime_blob_sha256':blob_sha,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'video':str(movie),'raw_video':str(raw),'internal_video':str(internal),'clean_cut_seconds':cut,'clean_capture':{'GM_hidden':True,'notes_panel':False,'sync_marker_frames':marker_frames,'viewport':[720,1280],'continuous_three_casts':True},'fish_bounds':bounds,'offset_seconds':offset,'sync_tolerance_seconds':1/48,'decode_exit':0,'flows':flows},ensure_ascii=False,indent=2),encoding='utf-8');print('VIDEO',movie,flush=True)
