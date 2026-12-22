import sys, asyncio
from playwright.sync_api import sync_playwright
url=sys.argv[1]; out=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    pg=b.new_page(viewport={"width":1000,"height":880})
    pg.goto(url); pg.wait_for_timeout(800)
    pg.locator('#phone').screenshot(path=out+"_0.png")
    pg.evaluate("pay(19.99)"); pg.wait_for_timeout(500)
    pg.locator('#phone').screenshot(path=out+"_1.png")
    pg.evaluate("pay(49.99)"); pg.wait_for_timeout(900)
    pg.locator('#phone').screenshot(path=out+"_2.png")
    pg.evaluate("openPop(0)"); pg.wait_for_timeout(300)
    pg.locator('#phone').screenshot(path=out+"_3.png")
    pg.evaluate("closePop(); document.getElementById('mapwrap').style.scrollBehavior='auto'; document.getElementById('mapwrap').scrollTop=0"); pg.wait_for_timeout(300)
    pg.locator('#phone').screenshot(path=out+"_4.png")
    pg.evaluate("openPop(5)"); pg.wait_for_timeout(300)
    pg.locator('#phone').screenshot(path=out+"_5.png")
    b.close()
