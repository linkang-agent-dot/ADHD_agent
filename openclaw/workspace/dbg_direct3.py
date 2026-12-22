import sys, time
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')

u = 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-02'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
INIT = "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"

def probe(label, headless, channel=None):
    try:
        with sync_playwright() as p:
            kw = {'headless': headless}
            if channel: kw['channel'] = channel
            b = p.chromium.launch(**kw)
            ctx = b.new_context(user_agent=UA, locale='zh-CN', viewport={'width':1440,'height':900})
            ctx.add_init_script(INIT)
            pg = ctx.new_page()
            pg.goto(u, timeout=45000)
            time.sleep(7)
            t = pg.inner_text('body')
            print(f'[{label}] LEN={len(t)} head={t[:150]!r}', flush=True)
            b.close()
    except Exception as e:
        print(f'[{label}] ERR {str(e)[:150]}', flush=True)

probe('headed-shell', False)
probe('headed-chrome', False, 'chrome')
