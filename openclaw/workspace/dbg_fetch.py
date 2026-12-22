import time, re, io, sys
from playwright.sync_api import sync_playwright

out = io.open('dbg5.txt', 'w', encoding='utf-8')

URLS = [
    ('list', 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-22'),
    ('intl', 'https://flights.ctrip.com/international/search/oneway-ctu-tyo?depdate=2026-12-22'),
    ('m',    'https://m.ctrip.com/html5/flight/swift/domestic/ctu/tyo/2026-12-22'),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, channel='chrome',
                          args=['--disable-blink-features=AutomationControlled'])
    ctx = b.new_context(locale='zh-CN', timezone_id='Asia/Shanghai',
                        viewport={'width': 1440, 'height': 900})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    pg = ctx.new_page()
    pg.on('crash', lambda _: out.write('CRASH\n'))
    pg.on('close', lambda _: out.write('PAGE CLOSED\n'))

    for name, u in URLS:
        try:
            r = pg.goto(u, timeout=40000, wait_until='domcontentloaded')
            time.sleep(14)
            t = pg.inner_text('body')
            out.write('%s LEN=%d status=%s\n' % (name, len(t), r.status if r else None))
            out.write(' direct:%s\n' % re.findall(r'直飞[^\n]{0,10}', t)[:6])
            out.write(' nprice=%d sample=%s\n' % (len(re.findall(r'[¥￥]\s*\d{3,6}', t)),
                                                 re.findall(r'[¥￥]\s*\d{3,6}', t)[:8]))
            out.write(' kw:%s\n' % [k for k in ['成都','东京','日本','无结果','暂无','筛选','舱位','推荐','whaleguard'] if k in t])
            out.write(' ----\n')
        except Exception as e:
            out.write('%s ERR %s\n' % (name, str(e)[:200]))
    out.close()
    try:
        b.close()
    except Exception:
        pass
print('ok')
