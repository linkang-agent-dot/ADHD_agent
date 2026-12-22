import ast
import datetime as dt
import json
import os
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'
HTML=ROOT/'圣诞排期总览_20261119.html'
stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S')
backups=[]
for path in (SOURCE,HTML,ROOT/'verify_christmas_schedule.py'):
    dest=path.with_name(path.stem+'_bak_'+stamp+path.suffix)
    assert not dest.exists()
    shutil.copy2(path,dest)
    assert dest.read_bytes()==path.read_bytes()
    backups.append(str(dest))
with sync_playwright() as p:
    opts={'headless':True}
    if not Path(p.chromium.executable_path).is_file():
        opts['executable_path']=str(next(f for f in [Path(os.environ.get(k,'C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe' for k in ('ProgramFiles(x86)','ProgramFiles')] if f.is_file()))
    browser=p.chromium.launch(**opts)
    page=browser.new_page(viewport={'width':1800,'height':1100})
    page.goto(HTML.as_uri())
    nodes=page.locator('body > .gaps:first-of-type, body > .sub, .wrap').evaluate_all('''els=>els.map(e=>({path:e.tagName.toLowerCase()+'.'+e.className,parent_chain:['html','body'],layout_owner:e.className==='wrap'?'CSS .wrap overflow-x:auto + child table':'normal document flow',layout:{display:getComputedStyle(e).display,overflowX:getComputedStyle(e).overflowX,width:getComputedStyle(e).width,fontSize:getComputedStyle(e).fontSize,lineHeight:getComputedStyle(e).lineHeight,children:e.children.length},binding_review:e.className==='wrap'?'gen_christmas_schedule.py: SECTIONS/OWNERS/TICKETS -> escaped table rows':'gen_christmas_schedule.py: CHANGES + version/subheader literals'}))''')
    browser.close()
inspection={'references':[str(ROOT/'verify_christmas_schedule.py'),str(ROOT/'圣诞排期总览_20261119.html')],
            'targets':[str(SOURCE),str(HTML)],'nodes':nodes,'backups':backups}
path=OUT/'inspection.json'
path.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=OUT/'gui-evidence.json'
m=json.loads(manifest.read_text(encoding='utf-8'))
m['inspection']=str(path)
manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'nodes':len(nodes),'backups':backups},ensure_ascii=False))
