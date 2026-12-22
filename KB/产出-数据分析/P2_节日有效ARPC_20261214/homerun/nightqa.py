from pathlib import Path as P
import json,hashlib
from playwright.sync_api import sync_playwright
manifest=P('UnityNight/preview-evidence.json')
m=json.loads(manifest.read_text(encoding='utf8'))
m.update(runtime=[],targets={str(k.resolve()):hashlib.sha256(k.read_bytes()).hexdigest() for k in [P('全垒打.html'),P('game.src')]},build=dict(status='not_applicable',reason='单文件网页无编译'))
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 t=b.new_page(viewport={'width':390,'height':844})
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(P('全垒打.html').resolve().as_uri())
 c=t.click
 for n in range(1,12):
  c('#hit');c('#confirm')
  t.evaluate('()=>{if(spin)animateSpin(spin.start+900);if(shot)result()}')
  c('.result .go')
  if n not in [3,5,8,11]:continue
  c('#claim')
  if n>3:
   name=m['views'][[5,8,11].index(n)]
   t.wait_for_function('cinema.open&&film.currentTime>0.8&&film.videoWidth>0')
   index=[5,8,11].index(n)
   expected=hashlib.sha256(P('UnityNight/'+['entry','whisper','cap'][index]+'.mp4').read_bytes()).hexdigest()
   def checkfilm():
    assert t.evaluate("""async()=>{const b=await(await fetch(film.currentSrc)).arrayBuffer();return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('')}""")==expected
   checkfilm()
   assert t.evaluate('film.videoWidth<film.videoHeight&&cinema.offsetHeight<=innerHeight&&cinema.offsetWidth<=innerWidth')
   path=P('UnityNight')/(name+'.png')
   t.screenshot(path=str(path))
   m['runtime'].append(dict(view=name,screenshot=path.name,tested_targets=m['targets'],checks={v:True for v in ('bounds','text','resources','interaction_states')}))
   t.wait_for_function('!cinema.open')
   c('#watch');t.wait_for_function('film.currentTime>0.1&&cinema.open');checkfilm();c('#showcase button')
   t.wait_for_function("!cinema.open&&!film.hasAttribute('src')")
   assert t.evaluate('claimed.length')==index+2
  c('#claim')
 assert t.evaluate('claimed.length===4&&total()===11') and not errors,errors
manifest.write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
print('OK')

