"""Record one fresh failed-view-equivalent cold navigation, without changing application code."""
import json,os,shutil,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
E=Path(__file__).parent;S=Path('C:/ADHD_agent/KB/竞品节日限定知识库/scripts');sys.path.insert(0,str(S))
from gallery_external_media import sha
os.environ['TEMP']=os.environ['TMP']=str(E/'browser-temp')
out=E/'performance-online-first-failure';assert not out.exists();shutil.copytree(E/'performance-online',out)
targets={p:sha(p) for p in json.loads((E/'inspection.json').read_text(encoding='utf-8'))['targets']}
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True);c=b.new_context(viewport={'width':390,'height':844});c.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=c.new_page();errors=[];p.on('pageerror',lambda v:errors.append(str(v)))
    t=time.perf_counter();response=p.goto('https://demo.tap4fun.com/gamelab-skin-library_c201/',wait_until='domcontentloaded',timeout=30000)
    p.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"&&document.querySelector("#gallery .card")')
    p.wait_for_function('[...document.querySelectorAll("#gallery img")].filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
    elapsed=time.perf_counter()-t
    data=p.evaluate('''()=>({navigation:performance.getEntriesByType('navigation').map(v=>v.toJSON()),resources:performance.getEntriesByType('resource').map(v=>({name:v.name,duration:v.duration,startTime:v.startTime,responseStart:v.responseStart,responseEnd:v.responseEnd,transferSize:v.transferSize})),cards:[...document.querySelectorAll('#gallery .card')].map(v=>({key:v.dataset.resource,top:v.getBoundingClientRect().top})),images:[...document.querySelectorAll('#gallery img')].map(v=>({src:v.currentSrc,complete:v.complete,top:v.getBoundingClientRect().top,bottom:v.getBoundingClientRect().bottom}))})''')
    p.screenshot(path=str(E/'cold-mobile-diagnostic.png'));b.close()
assert all(sha(p)==v for p,v in targets.items())
data.update(result='DIAGNOSTIC_ONLY',same_source=True,page_errors=errors,status=response.status,cold_first_screen_seconds=elapsed,scope='One fresh isolated 390px context, same initial DOM and visible-image readiness as strict verifier. No threshold change or application mutation.')
(E/'cold-mobile-diagnostic.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False))
