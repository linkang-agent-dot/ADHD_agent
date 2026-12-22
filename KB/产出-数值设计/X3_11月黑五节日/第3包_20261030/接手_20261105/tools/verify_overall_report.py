"""Headless browser inspect/QA for final standalone report, including isolation copy."""
from pathlib import Path
import functools,hashlib,http.server,json,sys,threading
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'整体数值_v1_证据'
P=R/'03_老虎机整体数值_v1.html';mode=sys.argv[1] if len(sys.argv)>1 else 'inspect'
O=Path('D:/X3ReportChecks/slot-whole-v1-20261105');O.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  if self.path=='/favicon.ico':self.send_response(204);self.end_headers();return
  super().do_GET()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(R)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
url=f'http://127.0.0.1:{server.server_port}/'+P.name
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--disable-gpu'])
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda req:external.append(req.url) if not req.url.startswith('http://127.0.0.1:') else None)
 page.goto(url,wait_until='networkidle')
 selectors=['header','main','.sim','.controls','#roleSelect','.metric-grid','.track','.ticks','article','.table-wrap']
 nodes=[]
 for selector in selectors:
  observation=page.locator(selector).first.evaluate('''e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);let a=e,p=[];while(a&&p.length<6){p.unshift(a.tagName.toLowerCase()+(a.id?'#'+a.id:''));a=a.parentElement}return {parent_chain:p,layout:{x:r.x,y:r.y,width:r.width,height:r.height,display:s.display,gridTemplateColumns:s.gridTemplateColumns,fontSize:s.fontSize,overflowX:s.overflowX},path:e.tagName.toLowerCase()+(e.id?'#'+e.id:'')}}''')
  observation['path']=selector;observation['layout_owner']='Report CSS grid/normal flow; no Unity or game layout changed'
  observation['binding_review']='Inline JSON numeric-data→roleSelect/change and data-mult/click→metrics/result; source is overall-v1 calculation JSON'
  nodes.append(observation)
 if mode=='inspect':
  inspection={'references':[str(R/'03_老虎机整体数值_v1.md'),str(E/'计算结果.json')],
   'targets':[str(P)],'nodes':nodes,'scope':'Standalone numeric report only; inherited game-GUI runtime remains pending in its own ledger'}
  (E/'report-inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  mp=E/'gui-report-evidence.json';m=json.loads(mp.read_text(encoding='utf-8'));m['inspection']=str(E/'report-inspection.json');mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  page.screenshot(path=str(O/'draft_desktop.png'))
  print(json.dumps({'inspect_nodes':len(nodes),'errors':errors,'external':external},ensure_ascii=False))
 else:
  data=json.loads((E/'计算结果.json').read_text(encoding='utf-8'))
  events=[]
  for i,s in enumerate(data['scenarios']):
   page.select_option('#roleSelect',str(i))
   for mult in ['1','5','10']:
    page.locator(f'[data-mult="{mult}"]').click()
    text=page.locator('#metrics .metric strong').all_text_contents()
    assert text[0]=='$'+format(s['cash_usd'],',.2f'),text
    assert text[1]==format(s['spent_S'],',d')+' S',text
    result=page.locator('#result').inner_text();assert ('已到私密固定档' in result)==(s['spent_S']>=3000)
    assert ('完整至尊已有确定保底' in result)==(s['spent_S']>=4000)
    events.append({'role':s['role'],'multiplier':mult,'cash':text[0],'consumed':text[1],'result':result})
  page.select_option('#roleSelect','4');page.locator('[data-mult="1"]').click();page.evaluate('window.scrollTo(0,0)')
  page.screenshot(path=str(O/'desktop_overview.png'))
  page.locator('.sim').scroll_into_view_if_needed();page.screenshot(path=str(O/'desktop_controls.png'))
  page.get_by_role('heading',name='4. 九阶段与2800H硬保底',exact=True).scroll_into_view_if_needed();page.screenshot(path=str(O/'desktop_stages.png'))
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), 'desktop global overflow'
  page.set_viewport_size({'width':390,'height':844});page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(O/'mobile_overview.png'))
  page.locator('.sim').scroll_into_view_if_needed();page.screenshot(path=str(O/'mobile_controls.png'))
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'mobile global overflow'
  assert page.locator('body').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=16
  assert not page.locator('img:not([src^="data:"])').count()
  assert not external,external
  assert not errors,errors
  # Copy HTML alone under a new served folder, with no CSS/JS/JSON neighbors.
  iso=R/'整体数值_v1_证据/isolated';iso.mkdir(exist_ok=True);copy=iso/'report.html';copy.write_bytes(P.read_bytes())
  page.goto(f'http://127.0.0.1:{server.server_port}/整体数值_v1_证据/isolated/report.html',wait_until='networkidle')
  assert page.locator('#metrics .metric').count()==8
  page.select_option('#roleSelect','5');assert '完整至尊已有确定保底' in page.locator('#result').inner_text()
  page.screenshot(path=str(O/'isolated_mobile.png'))
  result={'html_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'events':events,'external_requests':external,'page_errors':errors,
    'desktop_width':1440,'mobile_width':390,'global_overflow':False,'isolation_copy':str(copy),'isolation_passed':True,
    'screenshots':{x:str(O/(x+'.png')) for x in ['desktop_overview','desktop_controls','desktop_stages','mobile_overview','mobile_controls','isolated_mobile']}}
  (E/'browser-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  print(json.dumps({'events':len(events),'errors':errors,'isolated':True,'screenshots':len(result['screenshots'])},ensure_ascii=False))
 browser.close()
server.shutdown();server.server_close()
