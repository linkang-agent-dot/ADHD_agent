import asyncio,subprocess,sys,time,pathlib,json
from playwright.async_api import async_playwright
CASE=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008\demo'
srv=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).parent/'srv.py'),CASE,'8854'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='msedge',headless=True)
    for vp in [(432,960),(375,812),(1920,1080)]:
      ctx=await b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=2.5 if vp[0]<500 else 1,is_mobile=vp[0]<500);pg=await ctx.new_page()
      await pg.goto('http://127.0.0.1:8854/index.html?clean=1',wait_until='networkidle');await pg.wait_for_timeout(600)
      r=await pg.evaluate('[document.documentElement.scrollWidth,innerWidth,JSON.stringify(document.querySelector("#phone").getBoundingClientRect())]')
      print(vp,r)
      await pg.screenshot(path=fr'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0036\shots\x_clean_{vp[0]}.png')
      await ctx.close()
    await b.close()
try: asyncio.run(m())
finally: srv.kill()
