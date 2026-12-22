import time, re, io
from playwright.sync_api import sync_playwright

out = io.open('dbg10.txt', 'w', encoding='utf-8')
URL = 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-22'

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, channel='chrome')
    ctx = b.new_context(locale='zh-CN', timezone_id='Asia/Shanghai')
    pg = ctx.new_page()
    pg.goto(URL, timeout=45000, wait_until='domcontentloaded')
    time.sleep(12)
    t = pg.inner_text('body')
    out.write('=== FULL BODY ===\n')
    out.write(t)
    out.write('\n=== PARSE CHECK ===\n')
    out.write('regex 直飞[¥￥]\\s*(\\d+): %s\n' % re.findall(r'直飞[¥￥]\s*(\d+)', t))
    out.write('regex 直飞.{0,6}?(\\d{3,5}): %s\n' % re.findall(r'直飞.{0,8}?(\d{3,5})', t))
    out.write('all 直飞 lines:\n')
    for line in t.split('\n'):
        if '直飞' in line:
            out.write('  |%s\n' % line)
    out.close()
    try: b.close()
    except Exception: pass
print('ok')
