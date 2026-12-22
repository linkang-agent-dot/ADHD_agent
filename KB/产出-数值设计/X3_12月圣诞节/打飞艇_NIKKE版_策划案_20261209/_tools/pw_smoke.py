# demo 冒烟测试：先在 demo_v1 目录起 python -m http.server 8791，再运行 python -X utf8 pw_smoke.py <截图输出目录>
# 会依次截图：连射、齐射切入、齐射+自动、集火+批量、击沉、刷新；最后打印页面报错
import asyncio,sys
from playwright.async_api import async_playwright
SP=sys.argv[1]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe",args=["--autoplay-policy=no-user-gesture-required"])
    pg=await b.new_page(viewport={"width":1440,"height":1000})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
    await pg.goto("http://127.0.0.1:8791/index.html");await pg.wait_for_timeout(1500)
    st=await pg.query_selector('#stage');bx=await st.bounding_box()
    # hold fire on ship
    await pg.mouse.move(bx['x']+bx['width']*.5,bx['y']+bx['height']*.3);await pg.mouse.down();await pg.wait_for_timeout(1800)
    await pg.screenshot(path=SP+"/s_fire.png");await pg.mouse.up()
    await pg.click('#tEnergy');await pg.click('#burstBtn');await pg.wait_for_timeout(1200);await pg.screenshot(path=SP+"/s_cutin.png")
    await pg.wait_for_timeout(2000);await pg.click('#autoBtn');await pg.wait_for_timeout(1500);await pg.screenshot(path=SP+"/s_burst.png")
    await pg.click('#autoBtn');await pg.click('#focusBtn');await pg.click('#b10');await pg.wait_for_timeout(700);await pg.screenshot(path=SP+"/s_focus.png")
    await pg.click('#tLow');await pg.click('#b50');await pg.wait_for_timeout(1300);await pg.screenshot(path=SP+"/s_kill.png")
    await pg.wait_for_timeout(4500);await pg.screenshot(path=SP+"/s_respawn.png")
    print("errors:",errs)
    await b.close()
asyncio.run(main())
