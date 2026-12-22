import asyncio, os
from playwright.async_api import async_playwright
SRC = r"C:\x3-project\AIDocs\alliance\mobilization\联盟总动员-UI交互稿_src.html"
OUT = r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\95536192-4e46-4514-aacb-69a31c9a5645\scratchpad\ui_shots"
os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1280,"height":1000})
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
        await pg.goto("file:///"+SRC.replace("\\","/"))
        await pg.wait_for_timeout(600)
        phone = pg.locator("#phone")
        async def shot(name): 
            await pg.wait_for_timeout(450); await phone.screenshot(path=os.path.join(OUT,name+".png"))
        async def click(sel): await pg.locator(sel).first.click(); await pg.wait_for_timeout(450)
        await shot("01_ticket")
        await pg.locator("[data-ticket]").click(); await pg.wait_for_timeout(280); await phone.screenshot(path=os.path.join(OUT,"01b_tearing.png")); await pg.wait_for_timeout(1300); await shot("02_map")
        await click("#leagueBadge"); await shot("03_league"); await click("[data-close]")
        await click(".gpTabs [data-modal='ship']"); await shot("04_ship")
        await click(".passGo"); await click("[data-pass='2']"); await pg.wait_for_timeout(500); await shot("05_ship_bought"); 
        await pg.locator("[data-dialog='0']").first.click(); await pg.wait_for_timeout(300)
        await click(".psBack"); await click("[data-close]")
        await click(".gpMain"); await shot("06_board")
        await click("[data-task='a8']"); await pg.locator("[data-dialog='2']").click(); await pg.wait_for_timeout(450); await shot("07_fulllvl")
        await pg.locator("[data-dialog='0']").click()
        await click("[data-task='a5']"); await pg.locator("[data-dialog='2']").click(); await pg.wait_for_timeout(600); await shot("08_accepted")
        await pg.locator("[data-debug='expire']").click(); await pg.wait_for_timeout(300); await shot("09_expired")
        await click("[data-board='rank']"); await shot("10_rank")
        await pg.locator("[data-debug='short']").click(); await pg.wait_for_timeout(300); await shot("11_rank_short")
        await click("[data-board='tasks']"); await click(".chanceBtn"); await shot("12_buy"); await click("[data-close]")
        await click(".boardBack"); await click(".gpTabs [data-modal='rewards']"); await shot("13_rewards"); await click("[data-close]")
        await pg.locator("[data-debug='nextperiod']").click(); await pg.wait_for_timeout(400); await shot("14_settle")
        print("ERRORS:", errs if errs else "none")
        await b.close()
asyncio.run(main())