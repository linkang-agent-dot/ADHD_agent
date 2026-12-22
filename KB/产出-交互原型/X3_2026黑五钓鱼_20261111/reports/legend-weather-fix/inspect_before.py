from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import json,hashlib
R=Path(__file__).parent;P=R.parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.locator('[data-action=gmcast][data-id="4"]').dispatch_event('click');p.wait_for_function("phase==='reeling'")
 p.screenshot(path=str(R/'before-reeling.png'))
 for i in range(3):
  p.wait_for_function('needle>.44&&needle<.56');p.locator('#reel .hit').dispatch_event('click');p.wait_for_timeout(650 if i<2 else 0)
 p.wait_for_function("phase==='basket'");p.wait_for_timeout(130)
 nodes=p.evaluate('''()=>['#weather','#weather .rain','#weather .speedRay','#motionLayer','#catchLayer','#catchLayer img','#sceneProps','#basketFeedback'].map(sel=>{const e=document.querySelector(sel);if(!e)return{path:sel,missing:true};const c=getComputedStyle(e),r=e.getBoundingClientRect();return{path:sel,parent_chain:(()=>{const a=[];for(let n=e.parentElement;n;n=n.parentElement)a.push(n.id||n.tagName);return a})(),layout_owner:e.parentElement.id,layout:{position:c.position,zIndex:c.zIndex,opacity:c.opacity,background:c.background,transform:c.transform,width:r.width,height:r.height,x:r.x,y:r.y,overflow:c.overflow,font:c.font,lineHeight:c.lineHeight},binding_review:sel.includes('weather')?'native bite() injects rain/speedRay until showReward clears; catchFish does not clear':sel.includes('catch')?'flyToBasket actual atlas pendingCatch spotlight, 660ms transform animation':'native basketLayout fixed world coordinates; basketLand +multi'}})''')
 p.evaluate("()=>{timers.forEach(clearTimeout);timers=[];phase='diagnostic';rodLiftRun?.cancel();cancelAnimationFrame(raf);for(const v of document.querySelectorAll('video'))v.pause();document.getAnimations().forEach(a=>a.pause())}");p.screenshot(path=str(R/'before-flight-weather.png'));p.evaluate("document.querySelector('#weather').style.visibility='hidden'");p.screenshot(path=str(R/'same-frame-weather-hidden.png'));b.close()
canvas=Image.new('RGB',(720,676),'#151e28');d=ImageDraw.Draw(canvas)
for i,n in enumerate(['before-flight-weather.png','same-frame-weather-hidden.png']):
 im=Image.open(R/n).convert('RGB');im.thumbnail((360,640));canvas.paste(im,(360*i,36));d.text((360*i+8,8),['BEFORE: weather covers fish','DIAGNOSTIC: same frame, weather hidden'][i],fill='white')
canvas.save(R/'before-ab-contact.jpg')
files=[P/'revision-v2/native.js',P/'revision-v2/native.css',P/'index.html']
inspection={'references':[str(P/'reports/reward-runtime-v1/results.json'),str(P/'reports/reward-static-v1/after.png')],'targets':list(map(str,files)),'nodes':nodes,'success_conditions':['No full-screen diagonal or white veil','Weather below fish/basket and cleared before lift','Approved ordinary/legend/NEW settlement unchanged','Fresh continuous ordinary2 legend1 recording']}
(R/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8');m=json.loads((R/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(R/'inspection.json');m['targets']={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files};(R/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('INSPECTED',len(nodes),'nodes; baseline SHA',m['targets'][str(files[-1])])
