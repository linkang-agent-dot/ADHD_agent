import asyncio,subprocess,sys,time,pathlib,json
from playwright.async_api import async_playwright
CASE=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo'
OUT=pathlib.Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0033\shots')
srv=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).parent/'srv.py'),CASE,'8833'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='msedge',headless=True)
    ctx=await b.new_context(viewport={'width':432,'height':960},device_scale_factor=2.5,is_mobile=True,has_touch=True);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://127.0.0.1:8833/index.html?clean=1',wait_until='networkidle');await pg.evaluate('localStorage.clear()');await pg.reload(wait_until='networkidle');await pg.wait_for_timeout(800)
    await pg.screenshot(path=str(OUT/'x_clean_first.png'))
    # cutin real
    await pg.evaluate('window.__homerun.triggerCutin("红区全垒打","月球 ×10!",true,5000)');await pg.wait_for_timeout(600);await pg.screenshot(path=str(OUT/'x_cutin_red.png'))
    await pg.wait_for_timeout(5000)
    # moon flight freeze
    for ms in (900,2200,3600):
      await pg.evaluate(f'window.__homerun.freezeFlightAt(4,{ms})');await pg.wait_for_timeout(120);await pg.screenshot(path=str(OUT/f'x_moon_flight_{ms}.png'))
    await pg.reload(wait_until='networkidle');await pg.wait_for_timeout(600)
    # double click buy in mode B and A
    res={}
    for md in ('A','B','C'):
      await pg.evaluate('localStorage.clear()');await pg.reload(wait_until='networkidle');await pg.wait_for_timeout(500)
      await pg.evaluate(f'window.__homerun.setMode("{md}")');await pg.wait_for_timeout(300)
      await pg.click('#btnBuy');await pg.click('#btnBuy',force=True);await pg.click('#btnBuy',force=True)
      for _ in range(60):
        if await pg.is_visible('#settleOk'):break
        if await pg.is_visible('#btnHighFive'): await pg.wait_for_timeout(200)
        await pg.wait_for_timeout(300)
      await pg.click('#settleOk');await pg.wait_for_timeout(400)
      st=await pg.evaluate('window.__homerun.state()');res[md]={'hits':st['hits'],'hist':len(st['history'])}
    # pity mode A
    await pg.evaluate('window.__homerun.setMode("A")');await pg.evaluate('window.__homerun.setState({hits:9,misses:9})');await pg.click('#btnBuy')
    shot_i=0
    for _ in range(60):
      if await pg.is_visible('#btnHighFive') and shot_i==0: await pg.screenshot(path=str(OUT/'x_pity_highfive.png'));shot_i=1
      if await pg.is_visible('#settleOk'):break
      await pg.wait_for_timeout(300)
    await pg.screenshot(path=str(OUT/'x_pity_settle.png'))
    st=await pg.evaluate('window.__homerun.state()');res['pity']=st['history'][-1];res['misses']=st['misses']
    # closeup zoom
    await pg.click('#settleOk');await pg.wait_for_timeout(300)
    await pg.evaluate('window.__homerun.setCloseup(true)');await pg.wait_for_timeout(700)
    await pg.screenshot(path=str(OUT/'x_closeup_seam.png'),clip={'x':0,'y':520,'width':432,'height':200})
    print(json.dumps({'res':res,'errs':errs},ensure_ascii=False))
    await ctx.close()
    # landscape scroll
    ctx=await b.new_context(viewport={'width':960,'height':432},device_scale_factor=2.5,is_mobile=True,has_touch=True);pg=await ctx.new_page()
    await pg.goto('http://127.0.0.1:8833/index.html',wait_until='networkidle')
    print(await pg.evaluate('[document.documentElement.scrollHeight,innerHeight,getComputedStyle(document.body).overflowY]'))
    await pg.goto('http://127.0.0.1:8833/index.html?clean=1',wait_until='networkidle');await pg.wait_for_timeout(600);await pg.screenshot(path=str(OUT/'x_land_clean.png'))
    await b.close()
try: asyncio.run(m())
finally: srv.kill()
