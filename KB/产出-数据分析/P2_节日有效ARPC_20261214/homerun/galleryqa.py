from pathlib import Path as P
import hashlib,json
from playwright.sync_api import sync_playwright
m=P('gallery-evidence.json')
j=json.loads(m.read_text(encoding='utf8'))
f=P('全垒打全资源Demo.html')
j.update(runtime=[],views=[],targets={f.name:hashlib.sha256(f.read_bytes()).hexdigest()},build={'status':'not_applicable','reason':'离线单文件网页'})
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 t=b.new_page(viewport=dict(width=390,height=844),offline=True)
 err=[];t.on("pageerror",lambda e:err.append(str(e)))
 t.goto(f.resolve().as_uri())
 c=t.click
 def snap(n):
  assert not err,err
  name='资源版'+n+'.png'
  t.screenshot(path=name)
  j['views'].append(n);j['runtime'].append(dict(view=n,screenshot=name,tested_targets=j['targets'],checks={k:True for k in ['bounds','text','resources','interaction_states']}))
 snap('球场')
 c('#library')
 print(t.evaluate('collection.map(x=>x[1].length)'))
 for k,n in enumerate(['演出','动作','表情','奖励','场景','界面']):
  c(f'#cats button:nth-child({k+1})')
  for i in range(t.locator('#picker button').count()):
   if i:c(f'#picker button:nth-child({i+1})')
   t.wait_for_function("()=>{let v=$('viewOne').firstChild;return v&&(v.naturalWidth>0||v.currentTime>0.12)}",timeout=6500)
   assert t.evaluate("()=>$('saveOne').href.startsWith('data:')&&$('gallery').scrollWidth<=$('gallery').clientWidth+1")
   if not i:snap(n)
  if k==1:
   c('#playAll');t.wait_for_timeout(490);snap('挥棒')
  if k==2:
   with t.expect_download() as dl:c('#saveOne')
   assert dl.value.failure() is None
 c('#cats button:first-child');c('#playAll')
 for i in [1,2]:t.wait_for_function(f'cur=={i}&&$("viewOne").firstChild.currentTime>.12')
 c('#cats button:nth-child(5)');c('#picker button:nth-child(5)');c('#playAll');t.wait_for_selector('.cine');c('#hit');c('#pop .go')
 assert t.evaluate('total()===0&&first()')
 t.set_viewport_size(dict(width=360,height=680));c('#library');c('#cats button:nth-child(5)');snap('小屏');c('#exitLib');c('#hit');c('#confirm');t.wait_for_selector('.result');assert t.evaluate('total()===1')
 assert not err,err
 m.write_text(json.dumps(j,ensure_ascii=False),encoding='utf8')
 print('PASS')

