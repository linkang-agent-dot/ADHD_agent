import asyncio,subprocess,sys,time,pathlib,json
from playwright.async_api import async_playwright
CASE=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo'
srv=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).parent/'srv.py'),CASE,'8813'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='msedge',headless=True);pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://127.0.0.1:8813/index.html',wait_until='networkidle');await pg.evaluate('localStorage.clear()');await pg.reload(wait_until='networkidle')
    await pg.click('#btnBuy');await pg.click('#btnBuy',force=True);await pg.click('#btnBuy',force=True)
    for _ in range(30):
      if await pg.is_visible('#settleOk'):break
      await pg.wait_for_timeout(500)
    await pg.click('#settleOk');await pg.wait_for_timeout(500)
    st=await pg.evaluate('window.__homerun.state()');print(json.dumps({'hits':st['hits'],'hist':len(st['history']),'errs':errs},ensure_ascii=False))
    # pity: set hits 9 misses 9 then buy -> expect moon
    await pg.evaluate('window.__homerun.setState({hits:9,misses:9})');await pg.click('#btnBuy')
    for _ in range(40):
      if await pg.is_visible('#settleOk'):break
      await pg.wait_for_timeout(500)
    await pg.screenshot(path=r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0020\shots\x_pity_settle.png')
    st=await pg.evaluate('window.__homerun.state()');print(json.dumps(st['history'][-1],ensure_ascii=False),st['misses'])
    await b.close()
try: asyncio.run(m())
finally: srv.kill()
