from pathlib import Path
from playwright.sync_api import sync_playwright
import json, shutil, hashlib, sys
sys.stdout.reconfigure(encoding='utf-8');p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118');o=p/'evidence/render';o.mkdir(exist_ok=True);iso=o/'isolation';iso.mkdir(exist_ok=True)
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for stem in ['CS-306118_English','CS-306118_中文对照']:
  src=p/(stem+'.html');dst=iso/src.name;shutil.copyfile(src,dst)
  for mode,path,width in [('final',src,1280),('isolated',dst,1280),('mobile',dst,700)]:
   page=browser.new_page(viewport={'width':width,'height':1000},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(path.as_uri(),wait_until='load');page.screenshot(path=str(o/f'{stem}_{mode}_full.png'),full_page=True)
   d=page.evaluate('''() => ({title:document.title,bodyWidth:document.body.scrollWidth,viewport:innerWidth,tables:[...document.querySelectorAll('table')].map(t=>({rows:t.rows.length,columns:t.rows[0].cells.length})),external:[...document.querySelectorAll('[src],link[href]')].map(x=>x.src||x.href),height:document.body.scrollHeight})''')
   if mode=='final':
    page.screenshot(path=str(o/f'{stem}_top.png'))
    h=page.locator('h2').all()
    for idx in range(len(h)):
     y=h[idx].evaluate('(e)=>e.getBoundingClientRect().top+scrollY');page.evaluate('(y)=>scrollTo(0,y)',y);page.screenshot(path=str(o/f'{stem}_section_{idx}.png'))
   results.append({'file':str(path),'mode':mode,'html_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'errors':errors,**d});page.close()
 browser.close()
assert all(not d['errors'] and not d['external'] and d['bodyWidth']<=d['viewport'] for d in results)
assert all([x['rows'] for x in d['tables']]==[13,10,5] for d in results)
(o/'render_validation.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(results,ensure_ascii=False,indent=2))
