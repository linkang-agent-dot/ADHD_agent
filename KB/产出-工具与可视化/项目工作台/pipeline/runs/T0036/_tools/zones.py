import asyncio,subprocess,sys,time,pathlib,json
from playwright.async_api import async_playwright
CASE=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo'
OUT=pathlib.Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0036\shots')
srv=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).parent/'srv.py'),CASE,'8855'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
R={}
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='msedge',headless=True)
    ctx=await b.new_context(viewport={'width':432,'height':960},device_scale_factor=2.5,is_mobile=True,has_touch=True);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda c:errs.append(c.text) if c.type=='error' else None)
    U='http://127.0.0.1:8855/index.html?clean=1'
    await pg.goto(U,wait_until='networkidle');await pg.evaluate('localStorage.clear()');await pg.reload(wait_until='networkidle');await pg.wait_for_timeout(800)
    ph='document.querySelector("#phone").innerText'
    for t in range(5):
      await pg.evaluate(f'window.__homerun.setMode("A")');await pg.evaluate(f'window.__homerun.enterHighFiveDemo({t},{{pity:false}})');await pg.wait_for_timeout(500)
      await pg.screenshot(path=str(OUT/f'z_A_highfive_t{t}.png'));R[f'hf{t}']=await pg.evaluate(ph)
      await pg.evaluate('window.__homerun.finishHighFive(false)');await pg.wait_for_timeout(900)
      if await pg.is_visible('#settleOk'):
        await pg.screenshot(path=str(OUT/f'z_A_settle_t{t}.png'));R[f'st{t}']=await pg.evaluate(ph);await pg.click('#settleOk');await pg.wait_for_timeout(300)
    # mode B cheer real flow
    await pg.evaluate('window.__homerun.setMode("B")');await pg.wait_for_timeout(400);await pg.evaluate('window.__homerun.closeModal()');await pg.wait_for_timeout(300);await pg.click('#btnBuy')
    seen=[]
    for i in range(40):
      try: await pg.click('#stageActionCatcher',timeout=300,force=True)
      except Exception: pass
      tx=await pg.evaluate('document.querySelector("#actionPromptPill").innerText + " | " + (document.querySelector("#cutinMain")?.innerText||"")')
      if tx not in seen: seen.append(tx); await pg.screenshot(path=str(OUT/f'z_B_{len(seen):02d}.png'))
      if await pg.is_visible('#settleOk'): break
      await pg.wait_for_timeout(200)
    R['B_seq']=seen; await pg.screenshot(path=str(OUT/'z_B_settle.png')); R['B_settle']=await pg.evaluate(ph)
    if await pg.is_visible('#settleOk'): await pg.click('#settleOk')
    # mode C pose + fireworks
    await pg.evaluate('window.__homerun.setMode("C")');await pg.wait_for_timeout(500)
    await pg.screenshot(path=str(OUT/'z_C_pose_full.png'))
    el=await pg.query_selector('.pose-btn'); bb=await el.bounding_box() if el else None; R['pose_bb']=bb
    boxes=await pg.evaluate('[...document.querySelectorAll(".pose-btn")].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height),getComputedStyle(b).backgroundImage.slice(-40)]})'); R['pose_boxes']=boxes
    if boxes:
      x0=min(b[0] for b in boxes)-8;y0=min(b[1] for b in boxes)-8;x1=max(b[0]+b[2] for b in boxes)+8;y1=max(b[1]+b[3] for b in boxes)+8
      await pg.screenshot(path=str(OUT/'z_C_pose_zoom.png'),clip={'x':x0,'y':y0,'width':x1-x0,'height':y1-y0})
    await pg.evaluate('window.__homerun.closeModal()');await pg.wait_for_timeout(300);await pg.click('#btnBuy'); seen=[]
    for i in range(50):
      await pg.wait_for_timeout(250)
      try: await pg.click('#stageActionCatcher',timeout=300,force=True)
      except Exception: pass
      tx=await pg.evaluate('document.querySelector("#actionPromptPill").innerText')
      if tx not in seen: seen.append(tx); await pg.screenshot(path=str(OUT/f'z_C_{len(seen):02d}.png'))
      if await pg.is_visible('#settleOk'): break
    R['C_seq']=seen; await pg.screenshot(path=str(OUT/'z_C_settle.png')); R['C_settle']=await pg.evaluate(ph)
    if await pg.is_visible('#settleOk'): await pg.click('#settleOk')
    # closeup zoom & settle banner zoom
    await pg.evaluate('window.__homerun.setMode("A")');await pg.evaluate('window.__homerun.setCloseup(true)');await pg.wait_for_timeout(900)
    await pg.screenshot(path=str(OUT/'z_closeup_full.png'))
    cb=await pg.evaluate('[...document.querySelectorAll(".closeup-chip")].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]})');R['chips']=cb
    await pg.evaluate('window.__homerun.setCloseup(false)');await pg.wait_for_timeout(500)
    await pg.evaluate('window.__homerun.setState({hits:9,misses:9})');await pg.evaluate('window.__homerun.closeModal()');await pg.wait_for_timeout(300);await pg.click('#btnBuy')
    for _ in range(80):
      if await pg.is_visible('#btnHighFive'):
        await pg.screenshot(path=str(OUT/'z_pity_highfive.png'))
        try: await pg.click('#btnHighFive',force=True,timeout=1500)
        except Exception: pass
      if await pg.is_visible('#settleOk'): break
      await pg.wait_for_timeout(250)
    await pg.wait_for_timeout(600)
    await pg.screenshot(path=str(OUT/'z_pity_settle.png')); R['pity_settle']=await pg.evaluate(ph)
    bn=await pg.evaluate('(()=>{const e=document.querySelector(".settle-banner");if(!e)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()');R['banner']=bn
    if bn: await pg.screenshot(path=str(OUT/'z_banner_zoom.png'),clip={'x':bn[0]+bn[2]/2-40,'y':bn[1],'width':80,'height':bn[3]})
    R['errs']=errs
    await b.close()
try: asyncio.run(m())
finally: srv.kill()
(OUT/'_zones.json').write_text(json.dumps(R,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps({k:v for k,v in R.items() if k in('B_seq','C_seq','pose_boxes','chips','banner','errs')},ensure_ascii=False,indent=1))
for k in ['hf0','hf1','hf2','hf3','hf4','st0','st2','st4']: print(k,'::',(R.get(k) or '')[:300].replace('\n',' / '))
