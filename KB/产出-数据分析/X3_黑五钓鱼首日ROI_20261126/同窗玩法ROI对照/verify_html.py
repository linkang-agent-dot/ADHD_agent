import hashlib
import json
from pathlib import Path
from threading import Thread
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent
SRC = ROOT/'黑五首日_四玩法ROI对比报告.html'
HTML = SRC.read_bytes()
EVIDENCE = ROOT/'html_check'
EVIDENCE.mkdir(exist_ok=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/report':
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(HTML)


server=ThreadingHTTPServer(('127.0.0.1',0), Handler)
Thread(target=server.serve_forever,daemon=True).start()
errors=[]
external=[]
try:
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True)
        url=f'http://127.0.0.1:{server.server_port}/report'
        for label,width,height in [('desktop',1440,1000),('mobile',390,844)]:
            page=b.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('request',lambda request:external.append(request.url) if not request.url.startswith(url) else None)
            page.goto(url,wait_until='load')
            assert page.locator('img[src]:not([src^="data:image/"])').count()==0
            h=page.locator('#panel-all')
            assert h.is_visible()
            assert h.locator('.chart-value').all_text_contents()==['2.02×','5.72×','9.10–9.78×','12.01×']
            assert h.locator('tbody tr').count()==4
            assert page.locator('#why .why-card').count()==2
            assert '8,048' in page.locator('#why .dig').inner_text()
            assert '3,307' in page.locator('#why .voyage').inner_text()
            assert page.evaluate('document.documentElement.scrollWidth')==width
            assert h.locator('.core-table').evaluate('(el) => el.parentElement.scrollWidth <= el.parentElement.clientWidth')
            page.screenshot(path=str(EVIDENCE/f'{label}.png'))
            page.get_by_role('tab',name='实付 $50–150').click()
            assert not h.is_visible()
            band=page.locator('#panel-band')
            assert band.is_visible()
            assert band.locator('.chart-value').all_text_contents()==['2.33×','6.52×','6.31–6.75×','10.81×']
            assert [row.locator('td').nth(1).inner_text() for row in band.locator('tbody tr').all()]==['10','9','5','4']
            assert page.evaluate('document.documentElement.scrollWidth')==width
            assert band.locator('.core-table').evaluate('(el) => el.parentElement.scrollWidth <= el.parentElement.clientWidth')
            if label=='desktop':
                page.locator('#compare').screenshot(path=str(EVIDENCE/'spend-band.png'))
                page.locator('#why').screenshot(path=str(EVIDENCE/'drivers.png'))
            page.get_by_role('tab',name='实付 $50–150').press('ArrowLeft')
            assert h.is_visible()
            for key in ('fish','box','dig','voyage'):
                d=page.locator(f'#detail-{key}')
                d.locator('summary').click()
                assert d.evaluate('el=>el.open') and d.locator('tbody tr').count()==20
                assert page.evaluate('document.documentElement.scrollWidth')==width
                d.locator('summary').click()
            d=page.locator('#method details')
            d.locator('summary').click()
            assert '含玩法付费战令购入' in d.inner_text()
            page.close()
        b.close()
finally:
    server.shutdown()
    server.server_close()

assert not errors,errors
assert not external,external
assert HTML==SRC.read_bytes()
result={'pass':True,'widths':[1440,390], 'verified_panels':2,'verified_player_rows':80,
        'js_errors':errors,'external_requests':external,'report_sha256':hashlib.sha256(HTML).hexdigest()}
(EVIDENCE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
