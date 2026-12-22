import re, time, random, sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

url = "https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-02"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page()
    pg.goto(url, timeout=40000)
    time.sleep(6)
    txt = pg.inner_text('body')
    print("LEN", len(txt))
    print("TITLE", pg.title())
    print("---- first 3000 ----")
    print(txt[:3000])
    print("---- 直飞 occurrences ----")
    for m in re.finditer('直飞', txt):
        print(repr(txt[max(0, m.start()-80):m.start()+120]))
    print("---- price-ish ----")
    for m in list(re.finditer(r'[¥￥](\d{3,5})', txt))[:30]:
        print(repr(txt[max(0,m.start()-60):m.start()+40]))
    pg.screenshot(path='C:/ADHD_agent/openclaw/workspace/uploads/dbg_page.png', full_page=False)
    b.close()
