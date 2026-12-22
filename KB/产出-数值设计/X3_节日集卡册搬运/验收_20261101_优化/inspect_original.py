from pathlib import Path
import json,threading,functools,urllib.parse,datetime
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
BASE=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运');OUT=BASE/'验收_20261101_优化';OUT.mkdir(exist_ok=True)
SRC=BASE/'验收_20261030'/'分享版'/'节日集卡册_验收_20261031_黑金礼包版.html';TARGET=SRC.parent/'节日集卡册_验收_20261101.html'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(SRC.parent)));threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True,args=['--disable-gpu']);page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
  page.goto('http://127.0.0.1:'+str(server.server_port)+'/'+urllib.parse.quote(SRC.name),wait_until='load',timeout=90000)
  nodes=page.evaluate('''() => ['header','section:first-of-type','.module-browser','.module-tabs','.module-panel:not([hidden])','.calc','nav'].map(sel=>{const e=document.querySelector(sel),s=getComputedStyle(e),r=e.getBoundingClientRect();return {path:sel,parent_chain:[e.parentElement.tagName,e.parentElement.className,'body'],layout_owner:'当前HTML中三个style块的层叠规则',layout:{display:s.display,width:r.width,height:r.height,fontSize:s.fontSize,gridTemplateColumns:s.gridTemplateColumns,overflowX:s.overflowX,position:s.position},binding_review: sel==='.calc'?'旧JS固定29.99证/9.99冲刺，需用19.99单证/49.99组合及每日预算替换；不重跑冻结模型': sel==='.module-browser'?'源页6实机模块+已取消冲刺，新版应换第7项黑金皮肤礼包':sel==='section:first-of-type'?'旧58秒集卡流程是第一节，最新103.6秒礼包片在07b，需合并播放器选择': '原DOM和实际computedStyle已读取，来源页无外部样式依赖'}})''')
  page.screenshot(path=str(OUT/'旧版_桌面首屏.png'));metrics=page.evaluate('''()=>({title:document.title,bodyWidth:document.body.scrollWidth,viewport:innerWidth,images:document.images.length,videos:document.querySelectorAll('video').length,headings:[...document.querySelectorAll('h2')].map(x=>x.textContent)})''');browser.close()
finally:server.shutdown()
inspection={'references':[str(SRC),r'C:\ADHD_agent\KB\产出-本地化与美术\X3\节日黑金皮肤礼包_20261031\Claude_UI包装_20261031\改法.md',str(BASE/'验收_20261030'/'玩家路径_条件模拟.json')],'targets':[str(TARGET)],'nodes':nodes,'source_metrics':metrics,'goal':'录屏前置、七模块一选一图、现行价格路径一致、奖励明细完整、条件模型和上线待办不混淆；桌面手机可读'}
(OUT/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'OUT':str(OUT),'target':str(TARGET),'metrics':metrics},ensure_ascii=False))
