from pathlib import Path as P
from playwright.sync_api import sync_playwright
import json,hashlib
f=P('全垒打.html')
m=json.loads(P('motion-evidence.json').read_text(encoding='utf-8-sig'))
m.update(views=[],runtime=[],targets={k.name:hashlib.sha256(k.read_bytes()).hexdigest() for k in (f,P("game.src"))},build=dict(status='not_applicable',reason='本地单文件，无编译过程'))
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 t=b.new_page(viewport={'width':1280,'height':800})
 t.set_default_timeout(11500);errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(f.resolve().as_uri())
 def snap(k):
  assert not errors,errors
  assert t.evaluate('''()=>document.getElementById("hero").naturalWidth>0&&document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll("button")].every(b=>!b.offsetWidth||b.scrollWidth<=b.offsetWidth+2)''')
  t.screenshot(path=k+'.png',clip=t.locator('main').bounding_box())
  m['views'].append(k);m['runtime'].append(dict(view=k,screenshot=k+'.png',tested_targets=m['targets'],checks={v:True for v in ('bounds','text','resources','interaction_states')}))
 c=t.click
 assert t.evaluate('buildSky()')
 snap('击球');c('#switch');snap('切换');c('#switch')
 t.locator('#hit').hover();t.mouse.down();t.wait_for_function("dir===-1 && pos<.94");assert t.evaluate("hold!==null");snap("回程");t.mouse.move(420,350);t.mouse.up();t.wait_for_timeout(271);snap('触球');t.wait_for_timeout(850);snap('飞行');t.wait_for_selector('.result');t.wait_for_timeout(440);assert '新纪录' not in t.inner_text('.result');snap('结算');c('.result .chip');c('dialog nav button:nth-child(2)');snap('双榜');c('#close')
 t.keyboard.down('Space');t.wait_for_timeout(860);t.keyboard.up('Space');t.wait_for_selector('.result');t.wait_for_timeout(440);snap('二棒');c('.result .go');assert t.evaluate('total()===2');c('#skin');snap('预览');c('#claim')
 c('#switch');c('#modes button:first-child');snap('原版');c('#hit');t.wait_for_selector('.cine');c('#hit');assert t.evaluate('total()===3');c('.result .go')
 c('#switch');c('#modes button:last-child');snap('练习');c('#hit');c('.result .go');assert t.evaluate('records.map(a=>a.length)')==[1,2,1]
 t.set_viewport_size({'width':390,'height':844});c('#switch');c('#modes button:nth-child(2)');snap('手机');c('#help');snap('规则');c('#close');c('#help');c('.settings');c('#clear');assert t.evaluate('records.flat().length')==0
 t.set_viewport_size({'width':360,'height':680});c('#switch');c('#modes button:last-child');snap('小屏');t.keyboard.press('Space');c('.result .go');assert not errors,errors
 t.keyboard.down('Space');t.evaluate("window.dispatchEvent(new Event('blur'))");t.keyboard.up('Space');assert t.evaluate('!shot&&hold===null');snap('取消')
 c('#switch');c('#modes button:nth-child(2)')
 for pos0,direction,grade in [(.7,1,'松早了'),(.7,-1,'松晚了'),(.98,-1,'松早了'),(.98,1,'松晚了'),(.82,1,'红心全垒打')]:
  test=t.evaluate(f'()=>{{pos={pos0};dir={direction};fire();let a=shot.grade;setup();return a}}')
  assert test==grade,test
 t.evaluate("()=>{pos=.82;fire()}")
 t.wait_for_timeout(480);snap('起飞');t.wait_for_timeout(650);snap('升空');t.wait_for_timeout(750);snap('穿云');t.wait_for_timeout(1350);snap('轨道');t.wait_for_timeout(1140);snap('月球');t.wait_for_selector('.result');t.wait_for_timeout(450);snap('登月');assert '×10' in t.inner_text('.result')
 assert '金砖 ×100' in t.inner_text('.result');c('.result .go');c('#prizes');snap('奖励记录');assert t.evaluate('historyLog.length===2&&built');c('#close')
 t.evaluate("()=>{records[0]=[300,400,500,600,700,800,900];save();setup()}")
 assert t.evaluate('total()===9')
 snap('九棒');c('#switch');c('#modes button:first-child');c('#hit');t.wait_for_selector('.result');t.wait_for_timeout(450);snap('达标')
 c('.result .go');snap('领取');c('#claim');snap('已领');c('#claim');t.reload();assert t.evaluate('taken&&total()===10&&!ready()');c('#skin');c('#claim');assert t.evaluate('taken&&!ready()')
 c('#help');c('.settings');c('#clear');assert t.evaluate('total()===0&&!taken&&historyLog.length===0');assert not errors,errors
 P('motion-evidence.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
 print(m['views'])
 t.set_viewport_size({'width':850,'height':1050})
 t.set_content('<body style="background:#536"><div style="display:flex;flex-wrap:wrap;gap:3px">'+''.join('<img style="width:'+('215px' if i<9 else '205px')+';object-fit:contain" src="'+P(x+'.png').resolve().as_uri()+'">' for i,x in enumerate(m['views']))+'</div>')
 t.screenshot(path='review.png',full_page=True)


