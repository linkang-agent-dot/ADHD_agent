import time, re, io, os
from playwright.sync_api import sync_playwright

out = io.open('dbg6.txt', 'w', encoding='utf-8')
PROFILE = r'C:\ADHD_agent\openclaw\workspace\.chrome_ctrip_profile'
os.makedirs(PROFILE, exist_ok=True)

URLS = [
    ('list', 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-22'),
    ('list2', 'https://flights.ctrip.com/online/list/oneway-ctu-bkk?depdate=2026-12-22'),
]

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        PROFILE, channel='chrome', headless=False,
        args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
        locale='zh-CN', timezone_id='Asia/Shanghai',
        viewport={'width': 1440, 'height': 900},
    )
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    pg = ctx.new_page()
    pg.on('crash', lambda _: out.write('CRASH\n'))
    pg.on('close', lambda _: out.write('PAGE CLOSED\n'))

    for name, u in URLS:
        try:
            r = pg.goto(u, timeout=45000, wait_until='domcontentloaded')
            time.sleep(15)
            t = pg.inner_text('body')
            out.write('%s LEN=%d status=%s\n' % (name, len(t), r.status if r else None))
            out.write(' direct:%s\n' % re.findall(r'直飞[^\n]{0,10}', t)[:6])
            out.write(' nprice=%d sample=%s\n' % (len(re.findall(r'[¥￥]\s*\d{3,6}', t)),
                                                 re.findall(r'[¥￥]\s*\d{3,6}', t)[:8]))
            out.write(' kw:%s\n' % [k for k in ['成都','东京','曼谷','日本','无结果','暂无','筛选','舱位','whaleguard','验证'] if k in t])
            out.write(' ----\n')
        except Exception as e:
            out.write('%s ERR %s\n' % (name, str(e)[:200]))
    out.close()
    try:
        ctx.close()
    except Exception:
        pass
print('ok')
