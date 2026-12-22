import asyncio, os
from playwright.async_api import async_playwright
SRC = r"C:\x3-project\AIDocs\alliance\mobilization\联盟总动员-UI交互稿_src.html"
OUT = r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\95536192-4e46-4514-aacb-69a31c9a5645\scratchpad\ui_shots"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width":1280,"height":1000})
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file:///"+SRC.replace("\\","/")); await pg.wait_for_timeout(500)
        ph=pg.locator("#phone")
        async def shot(n): await pg.wait_for_timeout(350); await ph.screenshot(path=os.path.join(OUT,n+".png"))
        async def dlg(): await pg.locator("[data-dialog='0']").click(); await pg.wait_for_timeout(250)
        await pg.locator("[data-ticket]").click(); await pg.wait_for_timeout(1500)
        await pg.locator(".gpTabs [data-modal='ship']").click(); await shot("q1_fleet")
        await pg.locator(".passGo").click(); await shot("q2_shop")
        await pg.locator("[data-pass='1']").click(); await pg.wait_for_timeout(500); await dlg(); await shot("q3_shop_t1")
        await pg.locator("[data-pass='2']").click(); await pg.wait_for_timeout(500); await dlg(); await shot("q4_shop_t2")
        await pg.locator(".psBack").click(); await shot("q5_fleet_t2")
        await pg.locator("[data-passclaim]").click(); await pg.wait_for_timeout(500); await dlg(); await shot("q6_claimed")
        print("ERR:", errs or "none"); await b.close()
asyncio.run(main())