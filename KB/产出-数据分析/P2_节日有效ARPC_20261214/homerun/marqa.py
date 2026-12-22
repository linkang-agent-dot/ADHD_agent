from pathlib import Path as P
from playwright.sync_api import sync_playwright
import json,hashlib
f=P('全垒打.html')
m=json.loads(P('mar-evidence.json').read_text(encoding='utf-8-sig'))
m.update(views=[],runtime=[],targets={k.name:hashlib.sha256(k.read_bytes()).hexdigest() for k in (f,P("game.src"))},build=dict(status='not_applicable',reason='本地单文件，无编译过程'))
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 t=b.new_page(viewport={'width':390,'height':844})
 t.set_default_timeout(20000);errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 t.add_init_script('Math.random=()=>0.12');t.goto(f.resolve().as_uri())
 def snap(k):
  assert not errors,errors
  assert t.evaluate('''()=>document.getElementById("hero").naturalWidth>0&&document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll("button")].every(b=>!b.offsetWidth||b.scrollWidth<=b.offsetWidth+2)''')
  t.screenshot(path=k+'.png',clip=t.locator('main').bounding_box())
  m['views'].append(k);m['runtime'].append(dict(view=k,screenshot=k+'.png',tested_targets=m['targets'],checks={v:True for v in ('bounds','text','resources','interaction_states')}))
 c=t.click
 assert t.evaluate('buildSky()')

 t.wait_for_function('["hero","faces","avatar","ear","heart","emoji"].every(i=>$(i).naturalWidth>0)')
 snap('玛琳娜球场')
 c('#skin [data-i="1"]');snap('玛琳娜试穿');c('#claim')
 c('#switch');t.wait_for_timeout(450);snap('准备挥棒');t.wait_for_selector('.cine');snap('击球飞行');c('#hit');c('dialog .go');assert t.evaluate('total()===0&&first()')
 for i in range(1,12):
  c('#hit')
  if i==1:snap('玛琳娜首购')
  c('#confirm')
  if i==1:t.wait_for_selector('.result');snap('玛琳娜结算')
  else:t.evaluate('()=>{if(spin)animateSpin(spin.start+900);if(shot)result()}')
  if i==10:assert t.evaluate('historyLog.at(-1).guaranteed')
  c('.result .go')
  if i in [3,5,8,11]:
   snap('累计'+str(i)+'棒');c('#claim');assert '已领取' in t.inner_text('.skinpanel');c('#claim')
 t.reload();assert t.evaluate('claimed.length===4&&total()===11&&historyLog[0].paid===4.99&&historyLog[10].paid===9.99')
 t.set_viewport_size({'width':360,'height':680});snap('小屏全领');c('#prizes');snap('玛琳娜记录');c('#close');c('#help');snap('玛琳娜说明');c('.settings');c('#clear');assert t.evaluate('first()&&!claimed.length')
 P('mar-evidence.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
 print(m['views'])
