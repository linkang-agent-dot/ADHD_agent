import time, re, io
from playwright.sync_api import sync_playwright

out = io.open('dbg8.txt', 'w', encoding='utf-8')
URL = 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-22'

def report(pg, tag):
    try:
        t = pg.inner_text('body')
    except Exception as e:
        t = ''
        out.write('%s inner_text ERR %s\n' % (tag, str(e)[:120]))
    out.write('%s LEN=%d direct=%s nprice=%d sample=%s kw=%s\n' % (
        tag, len(t), re.findall(r'直飞[^\n]{0,8}', t)[:5],
        len(re.findall(r'[¥￥]\s*\d{3,6}', t)),
        re.findall(r'[¥￥]\s*\d{3,6}', t)[:8],
        [k for k in ['成都','东京','日本','无结果','暂无','筛选','舱位','whaleguard','验证'] if k in t]))
    out.flush()

# mode A: headless=new with real chrome
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, channel='chrome')
    ctx = b.new_context(locale='zh-CN', timezone_id='Asia/Shanghai',
                        viewport={'width': 1440, 'height': 900})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    pg = ctx.new_page()
    pg.on('close', lambda _: out.write('A: PAGE CLOSED\n'))
    try:
        pg.goto(URL, timeout=45000, wait_until='domcontentloaded')
        time.sleep(18)
        report(pg, 'A')
    except Exception as e:
        out.write('A ERR %s\n' % str(e)[:200])
    out.write('A pages=%d\n' % len(ctx.pages))
    try: b.close()
    except Exception: pass

# mode B: headless=new + networkidle wait on m.ctrip
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, channel='chrome')
    ctx = b.new_context(locale='zh-CN', timezone_id='Asia/Shanghai',
                        viewport={'width': 1440, 'height': 900},
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    pg = ctx.new_page()
    pg.on('close', lambda _: out.write('B: PAGE CLOSED\n'))
    try:
        pg.goto(URL, timeout=45000, wait_until='domcontentloaded')
        time.sleep(18)
        report(pg, 'B')
    except Exception as e:
        out.write('B ERR %s\n' % str(e)[:200])
    try: b.close()
    except Exception: pass

out.close()
print('ok')
