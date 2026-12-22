import os,sys,time,socket,subprocess,urllib.request
from playwright.sync_api import sync_playwright
case=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
with socket.socket() as s: s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
srv=subprocess.Popen([sys.executable,os.path.join(case,'_tools','rangesrv.py'),os.path.join(case,'demo'),str(port)])
url=f'http://127.0.0.1:{port}/index.html'
for _ in range(50):
    try: urllib.request.urlopen(url,timeout=1); break
    except Exception: time.sleep(0.2)
try:
 with sync_playwright() as p:
  br=p.chromium.launch(channel='msedge')
  for vw,vh,m in [(412,915,True),(1920,1080,False),(915,412,True)]:
    pg=br.new_page(viewport={'width':vw,'height':vh},is_mobile=m,device_scale_factor=2.625 if m else 1)
    pg.goto(url,wait_until='networkidle'); pg.wait_for_timeout(500)
    r=pg.evaluate("""()=>{const q=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return [Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]};
      const sp=document.querySelector('#btnSwitchPose').getBoundingClientRect();const top=document.elementFromPoint(sp.x+sp.width/2,sp.y+sp.height/2);
      return {vp:q('#gameViewport'),pose:q('#poseControls'),sw:q('#btnSwitchPose'),syn:q('#synergyBar'),bottom:q('.stage-bottom-zone'),rail:q('#chromaRail'),left:q('#leftEntries'),fig:q('#heroFigureWrap'),badge:q('#skinHeaderBadge'),topAtPose:top&&(top.id||top.className)}}""")
    print(vw,vh,r); pg.close()
  br.close()
finally: srv.terminate()
