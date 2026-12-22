"""Fresh headless UI verification of all discussion tabs; no game/Unity interactions."""
from pathlib import Path
import functools,hashlib,http.server,json,threading
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'档期顺延_1501_证据';O=E/'浏览器验收';O.mkdir(exist_ok=True)
P=R/'03_老虎机整体数值_讨论稿.html'
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  if self.path=='/favicon.ico':self.send_response(204);self.end_headers();return
  super().do_GET()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(R)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
data=json.loads((R/'整体数值_用户口径_1443_证据/计算结果.json').read_text(encoding='utf-8'))
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--disable-gpu'])
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];ext=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:ext.append(r.url) if not r.url.startswith(url) else None)
 page.goto(url+P.name,wait_until='networkidle')
 nodes=[]
 for selector in ['header','main','.tabs','.tabs button','.panel','.table-wrap','.sim','.controls','.metrics','figure','svg']:
  obs=page.locator(selector).first.evaluate('''e=>{let a=e,p=[];while(a&&p.length<7){p.unshift(a.tagName.toLowerCase()+(a.id?'#'+a.id:''));a=a.parentElement}const r=e.getBoundingClientRect(),s=getComputedStyle(e);return {parent_chain:p,layout:{x:r.x,y:r.y,width:r.width,height:r.height,display:s.display,position:s.position,gridTemplateColumns:s.gridTemplateColumns,overflowX:s.overflowX,fontSize:s.fontSize,lineHeight:s.lineHeight}}}''')
  obs.update(path=selector,layout_owner='Inline discussion CSS / normal flow, flex and grid; tab panels hidden by inline JS',binding_review='Embedded numeric-data and current input→update; data-tab→show, ARIA selected and keyboard arrows; source frozen baseline plus calculate_schedule_1501.py and render_schedule_1501.py')
  nodes.append(obs)
 (E/'布局与绑定检查.json').write_text(json.dumps({'references':[str(R/'03_老虎机整体数值_讨论稿_20261105_1439.html'),str(P),str(E/'计算结果.json')],'targets':[str(P)],'nodes':nodes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 states=[];screens=[]
 count=page.locator('[role=tab]').count();assert count==14
 for width,height in [(1440,1000),(390,844)]:
  page.set_viewport_size({'width':width,'height':height})
  for i in range(count):
   page.locator(f'#tab-{i}').click();page.evaluate('window.scrollTo(0,0)')
   assert page.locator('[role=tabpanel]:visible').count()==1
   assert page.locator(f'#panel-{i}').is_visible()
   assert page.locator(f'#tab-{i}').get_attribute('aria-selected')=='true'
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,i,'global overflow')
   h2=page.locator(f'#panel-{i} h2').first.inner_text()
   if i==11:
    assert page.locator('#panel-11 img').count()==2
    assert page.locator('#panel-11 img').evaluate_all('es=>es.every(e=>e.complete&&e.naturalWidth>0)')
   path=O/f'tab_{i:02}_{width}.png';page.screenshot(path=str(path));screens.append(str(path))
   states.append({'width':width,'tab':i,'heading':h2,'bounds_pass':True})
 page.locator('#tab-0').click();tests=[]
 for i,s in enumerate(data['scenarios']):
  page.select_option('#budget',str(i))
  for m in ['1','5','10']:
   page.select_option('#mult',m)
   for n in [1,1000]:
    page.fill('#people',str(n));page.locator('#people').dispatch_event('change')
    v=page.locator('#simout b').all_text_contents()
    assert v[0]==f"${s['cash']:.2f}"
    assert v[1]==f"{s['S']:,}"
    assert v[4]==f"{s['by_multiplier'][m]['frame_probability']*100:.3f}%"
    assert v[7]==f"${s['cash']*n:,.2f}"
    assert v[5]==f"{s['by_multiplier'][m]['interaction_expected']:.3f}"
    assert (v[2]=='固定达档')==s['base_guaranteed']
    assert (v[3]=='固定达档')==s['private_guaranteed']
    assert ('已达2500分' in v[6])==s['rank_qualified']
    assert '任何预算不保证名次' in page.locator('#simnote').inner_text()
    tests.append({'budget_index':i,'multiplier':m,'people':n,'passed':True})
 newdata=json.loads((E/'计算结果.json').read_text(encoding='utf-8'));newtests=[]
 page.locator('#tab-12').click()
 def money(v):return '不可达' if v is None else f'${v:.2f}'
 for row in newdata['late_entry']:
  for op in ['regular_only','A','B']:
   for visiting in [False,True]:
    for preorder in [False,True]:
     page.locator('#newdays').select_option(str(row['days']));page.locator('#newoption').select_option(op)
     page.locator('#newvisit').set_checked(visiting);page.locator('#newpre').set_checked(preorder)
     tail=('pre_owned_visit_incremental' if visiting else 'pre_owned_no_visit_incremental') if preorder else ('visit' if visiting else 'no_visit')
     a=row['options'][op]['ordinary_'+tail];b=row['options'][op]['private_'+tail]
     values=page.locator('#newmetrics .metric b').all_text_contents();assert len(values)==8
     assert values[0]==money(a['expected']) and values[1]==money(b['expected']),(row['days'],op,visiting,preorder,values)
     assert values[2]==money(a['P50'])+' / '+money(a['P90'])
     assert values[3]==money(b['P50'])+' / '+money(b['P90'])
     expectedcap=row['options'][op]['paid_capacity']+(row['free_max'] if visiting else row['days'])+(75 if preorder else 0)
     assert values[6]==str(expectedcap)
     assert values[7]==(money(b['expected']+99.99) if preorder and b['expected'] is not None else '未额外计前置')
     newtests.append({'days':row['days'],'option':op,'visits':visiting,'preowned':preorder,'passed':True})
 page.locator('#newdays').select_option('7');page.locator('#newoption').select_option('B');page.locator('#newvisit').set_checked(True);page.locator('#newpre').set_checked(False)
 for width,height,label in [(1440,1000,'desktop'),(390,844,'mobile')]:
  page.set_viewport_size({'width':width,'height':height});page.locator('#newmetrics').scroll_into_view_if_needed();path=O/f'new_calculator_{label}.png';page.screenshot(path=str(path));screens.append(str(path))
 page.locator('#tab-0').focus();page.keyboard.press('ArrowRight');assert page.locator('#panel-1').is_visible()
 page.keyboard.press('End');assert page.locator('#panel-13').is_visible()
 page.keyboard.press('Home');assert page.locator('#panel-0').is_visible()
 assert page.locator('svg').count()==7
 assert page.locator('body').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')==16
 assert page.locator('script[src],link[rel=stylesheet],img:not([src^="data:"])').count()==0
 page.emulate_media(media='print');assert page.locator('[role=tabpanel]:visible').count()==14
 page.emulate_media(media='screen')
 iso=E/'isolated';iso.mkdir(exist_ok=True);ip=iso/'report.html';ip.write_bytes(P.read_bytes())
 response=page.goto(url+'档期顺延_1501_证据/isolated/report.html',wait_until='networkidle')
 assert hashlib.sha256(response.body()).hexdigest()==hashlib.sha256(P.read_bytes()).hexdigest()
 assert json.loads(page.locator('#numeric-data').text_content())==data
 assert page.locator('[role=tab]').count()==14
 page.locator('#tab-13').click();assert '待拍板清单' in page.locator('#panel-13').inner_text()
 page.screenshot(path=str(O/'isolated_mobile.png'));screens.append(str(O/'isolated_mobile.png'))
 assert not ext,ext
 assert not errors,errors
 result={'html_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'tabs':count,'viewport_states':states,'calculator_states':tests,'schedule_calculator_states':newtests,'keyboard_pass':True,'print_all_panels':True,'isolated_single_file':True,'svg_charts':7,'external_requests':ext,'page_errors':errors,'screenshots':screens}
 (E/'浏览器验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'tabs':count,'viewport_states':len(states),'calculator_states':len(tests),'schedule_calculator_states':len(newtests),'screenshots':len(screens),'errors':errors,'external':ext},ensure_ascii=False))
 browser.close()
server.shutdown();server.server_close()
