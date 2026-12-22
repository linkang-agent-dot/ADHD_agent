"""Freeze the accepted input and inspect actual layout before async data changes."""
import json,shutil,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_test_support import gallery_url
S=Path(__file__).resolve().parent
E=S.parent/'美术资产/网页元数据分片_20261120'
T=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html')
targets=[S/'appearance_gallery.html.template',S/'build_resource_hub.py',S/'prepare_skin_demo.py',T]
backup=E/'before';backup.mkdir(exist_ok=True)
for p in targets:
    dest=backup/p.name
    if not dest.exists():shutil.copyfile(p,dest)
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True);c=b.new_context(viewport={'width':1440,'height':1080})
    c.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    page=c.new_page();page.goto(gallery_url(T),wait_until='domcontentloaded')
    page.wait_for_selector('#gallery .card')
    nodes=page.evaluate('''() => ['#gallery','#detail','#core-categories','#game','#query'].map(selector=>{
      const n=document.querySelector(selector),s=getComputedStyle(n),p=[];let a=n;
      while(a){p.push(a.tagName.toLowerCase()+(a.id?'#'+a.id:''));a=a.parentElement;}
      return {path:selector,parent_chain:p,layout:{display:s.display,width:s.width,overflow:s.overflow,gridTemplateColumns:s.gridTemplateColumns},owner:'appearance_gallery.html.template',bindings:selector==='#gallery'?'render() → state/filter/page → card open → showDetail()':selector==='#detail'?'showDetail(), lazy additional media, copy/download': 'state → render(true)'};
    })''')
    page.screenshot(path=str(E/'before-desktop.png'));b.close()
for node in nodes:
    node['layout_owner']=node.pop('owner');node['binding_review']=node.pop('bindings')
inspection={'references':[str(backup/'appearance_gallery.html.template'),str(E/'before-desktop.png')],'targets':[str(x) for x in targets],'nodes':nodes,'plan':'Inline small searchable index and counts; hash-addressed card metadata by viewport; full provenance/details on open; login before metadata requests; retries on failure. Existing source fields/media and approved totals preserved.'}
(E/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((E/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(E/'inspection.json')
(E/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','nodes':len(nodes),'backup':str(backup)},ensure_ascii=False))
