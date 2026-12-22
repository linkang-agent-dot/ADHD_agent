"""Render the delivered single file and a standalone copy without foreground UI."""
from pathlib import Path
import json,hashlib,shutil,sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).parent
target=root/'远航赛优化效果图_v1.html'
out=root/'optimized-v1'
isolated=out/'isolated';isolated.mkdir(exist_ok=True)
copy=isolated/target.name;shutil.copy2(target,copy)
proofs=out/'browser-check';proofs.mkdir(exist_ok=True)
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True)
 for label,path in [('final',target),('isolated',copy)]:
  page=browser.new_page(viewport={'width':1600,'height':1100},device_scale_factor=1)
  errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
  page.goto(path.as_uri(),wait_until='load')
  imgs=page.locator('section img').evaluate_all('(xs)=>xs.map(x=>({ok:x.complete&&x.naturalWidth>0,embedded:x.src.startsWith("data:"),w:x.naturalWidth,h:x.naturalHeight}))')
  sections=page.locator('section').count()
  if label=='final':
   for section in page.locator('section').all():section.screenshot(path=str(proofs/(section.get_attribute('id')+'.png')))
  page.locator('section img').nth(1).click();zoom=page.locator('dialog').evaluate('(e)=>e.open&&e.querySelector("img").naturalWidth>0')
  page.locator('dialog button').click()
  page.set_viewport_size({'width':390,'height':844});overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth')
  page.screenshot(path=str(proofs/(label+'-mobile.png')))
  results.append({'variant':label,'sections':sections,'images':len(imgs),'all_images_decode':all(i['ok'] for i in imgs),
   'all_embedded':all(i['embedded'] for i in imgs),'zoom':zoom,'mobile_overflow':overflow,'page_errors':errors,
   'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
  page.close()
 browser.close()
snapshot=json.loads((root.parent/'原生化排查_20261114/source-snapshot.json').read_text(encoding='utf-8-sig'))
changed=[r['path'] for r in snapshot['files'] if hashlib.sha256(Path(r['path']).read_bytes()).hexdigest().lower()!=r['sha256'].lower()]
result={'pass':all(r['sections']==12 and r['images']==36 and r['all_images_decode'] and r['all_embedded'] and r['zoom'] and not r['mobile_overflow'] and not r['page_errors'] for r in results),'results':results,
 'game_source_snapshot':{'checked':len(snapshot['files']),'changed':changed}}
(out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
if not result['pass']:raise SystemExit(1)
