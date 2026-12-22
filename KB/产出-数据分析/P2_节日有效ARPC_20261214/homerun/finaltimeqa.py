from pathlib import Path as P
from playwright.sync_api import sync_playwright
import json,hashlib
f=P('全垒打.html')
m=json.loads(P('timing-evidence.json').read_text(encoding='utf-8-sig'))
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
 def check():
  assert not errors,errors
  assert t.evaluate("first()&&total()===0&&historyLog.length===0")
 t.wait_for_function('places.every(i=>i.complete)');check();assert not t.locator('#rank').count();snap('首购半价');c('#hit');snap('购买确认');c('.chip');check()
 c('#switch');t.wait_for_timeout(600);snap('自动蓄力');t.wait_for_selector('.cine');assert t.evaluate('buildSky()&&places.length===5')
 for j,name in enumerate(['彩球','热气球','飞机','飞船','月面']):
  t.wait_for_function(f'shot&&performance.now()-shot.t>420+shot.times[{j}].start+shot.times[{j}].flight*.40');snap(name)
 t.wait_for_function('shot&&shot.finish');t.wait_for_timeout(680);assert t.evaluate('shot.impacts===1&&shot.hitTier===4');snap('登月定格');t.wait_for_selector('dialog[open]');snap('演示结束');c('dialog .go');check()
 c('#hit');c('#confirm');t.wait_for_selector('.result');t.wait_for_timeout(400);snap('购买结算');assert '个人最远' in t.inner_text('.result');c('.result .go');assert t.evaluate('total()===1&&price()===30');snap('原价击球')
 t.reload();t.wait_for_function('price()===30');c('#hit');snap('复购确认');c('#confirm');t.reload();assert t.evaluate('total()===2&&historyLog.map(v=>v.paid).join()==="15,30"')
 c('#prizes');snap('购买记录');c('#close');c('#help');snap('购买规则');c('#close')
 t.set_viewport_size({'width':360,'height':680});c('#skin');snap('小屏皮肤');c('#claim')
 for i in range(8):
  if i==7:
   assert t.evaluate('leftToRed()===1');snap('必出红心');c('#hit');snap('保底确认');c('.chip')
   c('#switch');t.wait_for_selector('.cine');c('#hit');c('dialog .go');assert t.evaluate('leftToRed()===1')
  c('#hit');c('#confirm');t.evaluate('spin.start-=1400');t.wait_for_function('!!shot');t.evaluate('shot.t-=650');t.wait_for_selector('.cine');c('#hit');t.evaluate('shot.t-=1790');t.wait_for_selector('.result')
  if i==7:assert t.evaluate('historyLog[9].guaranteed&&historyLog[9].factor===10&&leftToRed()===10');snap('累计十棒')
  c('.result .go')
 c('#claim');snap('购买已领');c('#claim');t.reload();assert t.evaluate('taken&&total()===10&&historyLog.length===10')
 t.evaluate('Math.random=()=>0.12');c('#hit');c('#confirm');t.reload();assert t.evaluate('leftToRed()===9')
 t.evaluate('Math.random=()=>0.99');c('#hit');c('#confirm');assert t.evaluate('spin.tier===4&&!spin.guaranteed&&leftToRed()===10')
 t.reload();assert t.evaluate('leftToRed()===10&&taken')
 c('#help');c('.settings');c('#clear');check();snap('小屏首购');assert not t.locator('#rank').count()
 for idx in range(4):
  t.keyboard.press(str(idx+1));t.wait_for_function('!!shot');t.evaluate('shot.t-=420+shot.times[shot.tier].stop+550');t.wait_for_function('shot&&shot.finish')
  assert t.evaluate('shot.impacts===1&&shot.hitTier===shot.tier&&shot.tier==='+str(idx));snap('终点'+str(idx+1))
  t.wait_for_selector('dialog[open]');c('dialog .go');check()
 P('timing-evidence.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
 print(m['views'])
 t.set_viewport_size({'width':850,'height':1050})
 t.set_content('<body style="background:#536"><div style="display:flex;flex-wrap:wrap;gap:3px">'+''.join('<img style="width:'+('215px' if i<9 else '205px')+';object-fit:contain" src="'+P(x+'.png').resolve().as_uri()+'">' for i,x in enumerate(m['views']))+'</div>')
 t.screenshot(path='timingreview.png',full_page=True)


