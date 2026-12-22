# demo v2 冒烟：先在 demo_v2 目录起 python -m http.server 8792；python -X utf8 pw_smoke_v2.py <截图目录>。依次截：掩体、起身4帧、开火、换弹、再起身、蹲回、剪影、特写、齐射自动、击沉
import asyncio,sys
from playwright.async_api import async_playwright
SP=sys.argv[1];URL=sys.argv[2] if len(sys.argv)>2 else "http://127.0.0.1:8792/index.html"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe",args=["--autoplay-policy=no-user-gesture-required"])
    pg=await b.new_page(viewport={"width":1440,"height":1000})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
    pg.on("response",lambda r:errs.append(f"{r.status} {r.url}") if r.status>=400 else None)
    await pg.goto(URL);await pg.wait_for_timeout(1500)
    st=await pg.query_selector('#stage');bx=await st.bounding_box()
    await pg.screenshot(path=SP+"/01_cover.png")
    await pg.mouse.move(bx['x']+bx['width']*.55,bx['y']+bx['height']*.27);await pg.mouse.down()
    for i,t in enumerate([120,120,150,400]):
      await pg.wait_for_timeout(t);await pg.screenshot(path=SP+f"/02_rise{i}.png")
    await pg.wait_for_timeout(700);await pg.screenshot(path=SP+"/03_aimfire.png")
    await pg.wait_for_timeout(1300);await pg.screenshot(path=SP+"/04_reload.png")
    await pg.wait_for_timeout(1500);await pg.screenshot(path=SP+"/05_reaim.png")
    await pg.mouse.up();await pg.wait_for_timeout(900);await pg.screenshot(path=SP+"/06_duck.png")
    await pg.click('#tEnergy');await pg.click('#burstBtn')
    await pg.wait_for_timeout(350);await pg.screenshot(path=SP+"/07_sil.png")
    await pg.wait_for_timeout(900);await pg.screenshot(path=SP+"/08_cutin.png")
    await pg.wait_for_timeout(1500);await pg.click('#autoBtn');await pg.wait_for_timeout(1200);await pg.screenshot(path=SP+"/09_burst_auto.png")
    await pg.click('#autoBtn');await pg.click('#tLow');await pg.click('#b50');await pg.wait_for_timeout(1300);await pg.screenshot(path=SP+"/10_kill.png")
    print("errors:",errs)
    await b.close()
asyncio.run(main())
