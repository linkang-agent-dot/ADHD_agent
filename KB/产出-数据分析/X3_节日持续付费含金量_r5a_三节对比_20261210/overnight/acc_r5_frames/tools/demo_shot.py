import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
url=Path(sys.argv[1]).resolve().as_uri(); out=Path(sys.argv[2])
def shot(pg,name,wait=600):
    pg.wait_for_timeout(wait); pg.locator('#phone').screenshot(path=str(out/f"{name}.png"))
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    pg=b.new_page(viewport={"width":1000,"height":880})
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("document.getElementById('mapwrap').style.scrollBehavior='auto'")
    shot(pg,"s1_initial")
    pg.evaluate("pay(19.99)"); shot(pg,"s2_balance")
    pg.evaluate("pay(49.99)"); shot(pg,"s3_today_done_claimable",1800)
    pg.evaluate("openPop(0)"); shot(pg,"s4_claimable_pop")
    pg.evaluate("claim(0)"); shot(pg,"s5_claimed",1800)
    pg.evaluate("openPop(0)"); shot(pg,"s5b_claimed_pop")
    pg.evaluate("closePop();openPop(2)"); shot(pg,"s6_unreached_pop_day3")
    pg.evaluate("closePop();reset();for(let i=0;i<10;i++){pay(50);if(i<9)nextDay();} for(let k=0;k<9;k++)S.claimed.add(k);render();scrollTo(9)"); shot(pg,"s7_day10_claimable",1800)
    pg.evaluate("openPop(9)"); shot(pg,"s7b_day10_pop")
    pg.evaluate("claim(9)"); shot(pg,"s8_terminal",1800)
    pg.evaluate("reset();for(let i=0;i<6;i++){pay(50);nextDay();} for(let k=0;k<6;k++)S.claimed.add(k);render();scrollTo(5)"); shot(pg,"s9_mid_milestones",1800)
    pg.evaluate("preview()"); shot(pg,"s10_preview")
    b.close()
