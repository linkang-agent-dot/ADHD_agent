import ast,datetime as dt,hashlib,json,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent; ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'
tree=ast.parse(SOURCE.read_text(encoding='utf-8-sig'))
keys={'VER','OUT_DATE','COSMETICS','SECTIONS','OWNERS','TICKETS','ATMOS'}
data={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in keys}
assert data['OUT_DATE']=='20261119_v1.12',data['OUT_DATE']
HTML=ROOT/('圣诞排期总览_'+data['OUT_DATE']+'.html')
NEW=ROOT/'圣诞排期总览_20261119_v1.13.html'
stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S'); backups=[]
for f in (SOURCE,HTML):
    dest=f.with_name(f.stem+'_bak_'+stamp+f.suffix); assert not dest.exists()
    shutil.copy2(f,dest); assert dest.read_bytes()==f.read_bytes(); backups.append(str(dest))
with sync_playwright() as p:
    opts={'headless':True}
    if not Path(p.chromium.executable_path).is_file():opts['executable_path']=str(next(f for f in [Path(os.environ.get(k,'C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe' for k in ('ProgramFiles(x86)','ProgramFiles')] if f.is_file()))
    b=p.chromium.launch(**opts); page=b.new_page(viewport={'width':1800,'height':1100}); page.goto(HTML.as_uri(),wait_until='load')
    nodes=page.locator('h1').evaluate('e=>({path:"h1",parent_chain:["html","body"],layout_owner:"normal flow",layout:{fontSize:getComputedStyle(e).fontSize},binding_review:"VER + CHANGES from Python data"})')
    t=page.locator('table').filter(has=page.get_by_role('columnheader',name='投放线',exact=True))
    node=t.evaluate('e=>({path:"COSMETICS table",parent_chain:["html","body","div.wrap"],layout_owner:"overflow-x:auto wrapper and table",layout:{columns:e.rows[0].cells.length,width:getComputedStyle(e).width,overflowX:getComputedStyle(e.parentElement).overflowX},binding_review:"COSMETICS eight fields escaped into COSHTML; row status uses CS map"})')
    b.close()
inspection={'references':[str(HTML)],'targets':[str(SOURCE),str(NEW)],'nodes':[nodes,node],'backups':backups}
(OUT/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'before_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
mf=OUT/'gui-evidence.json'; m=json.loads(mf.read_text(encoding='utf-8')); m['inspection']=str(OUT/'inspection.json'); mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'backups':backups,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest()},ensure_ascii=False))
