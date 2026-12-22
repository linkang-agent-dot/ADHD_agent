import time, re, io, sys
from playwright.sync_api import sync_playwright

out = io.open('dbg9.txt', 'w', encoding='utf-8')
URLS = [
    ('list', 'https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-22'),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=False, channel='chrome')
    ctx = b.new_context(locale='zh-CN', timezone_id='Asia/Shanghai')
    pg = ctx.new_page()
    pg.on('close', lambda _: out.write('PAGE CLOSED\n'))
    for name, u in URLS:
        try:
            r = pg.goto(u, timeout=45000, wait_until='domcontentloaded')
            out.write('%s goto ok status=%s\n' % (name, r.status if r else None))
            out.flush()
            for wait in (10, 20, 30):
                time.sleep(10)
                try:
                    t = pg.inner_text('body')
                except Exception as e:
                    out.write('%s t=%ds inner ERR %s\n' % (name, wait, str(e)[:100]))
                    out.flush()
                    break
                out.write('%s t=%ds LEN=%d direct=%s nprice=%d sample=%s kw=%s\n' % (
                    name, wait, len(t), re.findall(r'直飞[^\n]{0,8}', t)[:5],
                    len(re.findall(r'[¥￥]\s*\d{3,6}', t)),
                    re.findall(r'[¥￥]\s*\d{3,6}', t)[:8],
                    [k for k in ['成都','东京','日本','无结果','暂无','筛选','舱位','whaleguard','验证','直飞'] if k in t]))
                out.flush()
        except Exception as e:
            out.write('%s ERR %s\n' % (name, str(e)[:200]))
            out.flush()
    try: b.close()
    except Exception: pass
out.close()
print('ok')
