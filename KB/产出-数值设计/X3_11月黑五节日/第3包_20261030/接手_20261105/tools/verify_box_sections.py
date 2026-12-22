"""Capture readable P2/X3 box sections from the delivered standalone HTML."""
from pathlib import Path
import functools,hashlib,http.server,json,threading,urllib.parse
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'P2兑换币宝箱补充/说明页截图';O.mkdir(exist_ok=True)
p=E/'数值配置_v1说明.html';digest=hashlib.sha256(p.read_bytes()).hexdigest()
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(E)));threading.Thread(target=srv.serve_forever,daemon=True).start()
checks=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--disable-gpu'])
 page=b.new_page();url=f'http://127.0.0.1:{srv.server_port}/'+urllib.parse.quote(p.name);response=page.goto(url,wait_until='networkidle');assert response.ok and hashlib.sha256(response.body()).hexdigest()==digest
 page.locator('#tab-2').click()
 for width,height,heading_name,side in [(1440,1100,'P2原箱：哪层掉、开出多少','left'),(1440,1100,'X3直接落版：星璃兑换币宝箱（3791003）','left'),(390,1400,'X3直接落版：星璃兑换币宝箱（3791003）','left'),(390,1400,'X3直接落版：星璃兑换币宝箱（3791003）','right')]:
  page.set_viewport_size({'width':width,'height':height});heading=page.get_by_role('heading',name=heading_name,exact=True)
  heading.evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
  assert heading.evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".tabs").getBoundingClientRect().bottom')
  wrap=page.locator('#panel-2 .table-wrap').nth(1 if heading_name.startswith('P2') else 2)
  wrap.evaluate('(e,s)=>{e.scrollLeft=s==="left"?0:e.scrollWidth}',side)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  fn=('p2' if heading_name.startswith('P2') else 'x3')+f'_{width}_{side}.png';page.screenshot(path=str(O/fn),full_page=False)
  checks.append({'heading':heading_name,'width':width,'height':height,'side':side,'path':str(O/fn)})
 b.close()
srv.shutdown();assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
(O/'验收.json').write_text(json.dumps({'delivered_path':str(p),'htmlSHA256':digest,'captures':checks,'boundary':'Report HTML only; not game runtime/recording.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'htmlSHA256':digest,'captures':len(checks)},ensure_ascii=False))
