import asyncio, os
from playwright.async_api import async_playwright
SRC = r"C:\x3-project\AIDocs\alliance\mobilization\联盟总动员-UI交互稿.html"
OUT = r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\95536192-4e46-4514-aacb-69a31c9a5645\scratchpad\ui_shots"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width":1280,"height":1000})
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file:///"+SRC.replace("\\","/")); await pg.wait_for_timeout(800)
        ph=pg.locator("#phone")
        await ph.screenshot(path=OUT+r"\r1_ticket.png")
        await pg.locator("[data-close]").first.click(); await pg.wait_for_timeout(400)
        await ph.screenshot(path=OUT+r"\r0_guild.png")
        await pg.locator(".guildHudCard").click(); await pg.wait_for_timeout(400)
        await pg.locator("[data-ticket]").click(); await pg.wait_for_timeout(1500)
        await ph.screenshot(path=OUT+r"\r2_map.png")
        t = await pg.evaluate("document.body.innerText")
        import re
        print("TITLE:", await pg.title()); print("联盟 in visible text:", len(re.findall("联盟",t)), re.findall(".{0,8}联盟.{0,8}",t)[:8]); print("ERR:", errs or "none")
        await b.close()
asyncio.run(main())