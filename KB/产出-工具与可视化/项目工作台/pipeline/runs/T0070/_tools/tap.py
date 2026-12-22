import os,sys,time,socket,subprocess,urllib.request,json
from playwright.sync_api import sync_playwright
case=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
with socket.socket() as s: s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
srv=subprocess.Popen([sys.executable,os.path.join(case,'_tools','rangesrv.py'),os.path.join(case,'demo'),str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
url=f'http://127.0.0.1:{port}/index.html'
for _ in range(50):
    try: urllib.request.urlopen(url,timeout=1); break
    except Exception: time.sleep(0.2)
JS="""()=>{const vp=document.getElementById('gameViewport').getBoundingClientRect();const k=1080/vp.width;
 const out=[];document.querySelectorAll('#gameViewport button, #gameViewport [data-pick], #gameViewport [data-syn]').forEach(e=>{const b=e.getBoundingClientRect();if(!b.width||e.offsetParent===null)return;
 out.push([e.id||e.className.slice(0,30),(e.innerText||'').trim().slice(0,8),Math.round(b.width*k),Math.round(b.height*k)])});
 const act=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).filter(r=>r.selectorText&&r.selectorText.includes(':active')).map(r=>r.selectorText.slice(0,60));
 return {vpw:vp.width,small:out.filter(o=>Math.min(o[2],o[3])<120),active:act}}"""
try:
 with sync_playwright() as p:
  br=p.chromium.launch(channel='msedge')
  pg=br.new_page(viewport={'width':412,'height':915},is_mobile=True,device_scale_factor=2.625)
  pg.goto(url,wait_until='networkidle'); pg.wait_for_timeout(500)
  print(json.dumps(pg.evaluate(JS),ensure_ascii=False,indent=0))
  br.close()
finally: srv.terminate()
