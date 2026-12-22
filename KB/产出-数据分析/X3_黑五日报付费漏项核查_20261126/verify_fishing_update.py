import hashlib
import json
import os
import re
import runpy
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent


def main():
    report, cutoff, generator = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    m = runpy.run_path(str(generator))
    ids, mapping = m['load_festival_packs']()
    fish = m['FISHING_PACK_IDS']
    assert len(fish) == 27 and len(ids) == len(set(ids))
    assert {k for k, v in mapping.items() if v == '钓鱼大师'} == set(fish)

    fmt = lambda xs: ','.join(repr(x) for x in xs)
    utc_day = m['UD']
    sql = f"""WITH t AS (
        SELECT {utc_day} AS utc_day, o.iap_id, o.user_id, o.order_id, {m['REV_EXPR']} AS rev
        FROM v1090.ods_user_order o WHERE o.pay_status=1
        AND {m['ts_where'](m['LAUNCH_TS'], cutoff)} {m['SERVER_FILTER']}
    ) SELECT utc_day, sum(rev) AS total_rev,
        sum(rev) FILTER (WHERE iap_id IN ({fmt(ids)})) AS festival_rev,
        sum(rev) FILTER (WHERE iap_id IN ({fmt(fish)})) AS fish_rev,
        count(DISTINCT user_id) FILTER (WHERE iap_id IN ({fmt(fish)})) AS fish_buyers,
        count(DISTINCT order_id) FILTER (WHERE iap_id IN ({fmt(fish)})) AS fish_orders
      FROM t GROUP BY GROUPING SETS ((utc_day),()) ORDER BY utc_day"""
    db = m['query'](sql)
    overall = next(row for row in db if row['utc_day'] is None)
    daily = {row['utc_day']: row for row in db if row['utc_day'] is not None}
    assert overall['fish_rev'] > 9010.90
    assert daily['2026-11-25']['fish_rev'] == 8624.1

    before = report.read_bytes()
    dated = report.with_name('X3黑五日报_D13_2026-11-26.html')
    assert before == dated.read_bytes()
    html = before.decode('utf-8')
    assert f'数据截止 {cutoff[5:16]} 北京' in html
    stale = (ROOT / 'report_copy_before.txt').read_text(encoding='utf-8')
    fixed = (ROOT / 'report_copy_after.txt').read_text(encoding='utf-8')
    if stale in html:
        assert html.count(stale) == 1
        html = html.replace(stale, fixed, 1)
    assert html.count(fixed) == 1
    assert '外显投放线' in html and '双倍券礼包' in html
    days = json.loads(re.search(r'(?m)^const allDays = (.*);\r?$', html).group(1))
    assert [d['day_label'] for d in days[-2:]] == ['D12', 'D13']
    for d in days:
        row = daily[d['date']]
        assert d['modules']['钓鱼大师'] == round(row['fish_rev'] or 0), (d, row)
        assert d['festival'] == round(row['festival_rev'] or 0), (d, row)
        assert d['total'] == round(row['total_rev'] or 0), (d, row)
    img_srcs = [n.get('src') for n in BeautifulSoup(html, 'html.parser').find_all('img')]
    assert all(src and src.startswith('data:image/') for src in img_srcs)
    observed = html.encode('utf-8')
    if observed != before:
        # A run which had already imported the generator may still have the old
        # explanatory sentence. Patch only that sentence in the identical pair.
        for file in (dated, report):
            assert file.read_bytes() == before, f'concurrent report rebuild: {file}'
            tmp = file.with_suffix('.fishing-note.tmp')
            tmp.write_bytes(observed)
            os.replace(tmp, file)

    class Report(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != '/report':
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(observed)

    server = ThreadingHTTPServer(('127.0.0.1', 0), Report)
    Thread(target=server.serve_forever, daemon=True).start()
    errors = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/report', wait_until='load')
            cumulative = page.locator('#modTotalBars .mod-row').filter(has_text='钓鱼大师')
            daily_row = page.locator('#modBars .mod-row').filter(has_text='钓鱼大师')
            total_display = sum(d['modules']['钓鱼大师'] for d in days)
            assert cumulative.count() == 1 and cumulative.is_visible()
            assert cumulative.locator('.mod-val').inner_text() == f'${total_display:,}'
            assert daily_row.locator('.mod-val').inner_text() == f"${days[-1]['modules']['钓鱼大师']:,}"
            page.locator('#dayTabs .day-date').filter(has_text=re.compile(r'^2026-11-25$')).click(timeout=5000)
            assert daily_row.locator('.mod-val').inner_text() == '$8,624'
            tab = page.locator('#modTabs .mod-tab').filter(has_text='钓鱼大师')
            tab.click()
            assert 'active' in tab.get_attribute('class')
            cumulative.screenshot(path=str(ROOT / 'fishing_cumulative.png'))
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    assert not errors, errors
    assert observed == report.read_bytes() == dated.read_bytes()
    result = dict(cutoff_beijing=cutoff, detected_skus=len(ids), all_fishing=overall,
                  d12=daily['2026-11-25'], d13=daily['2026-11-26'],
                  fishing_display=total_display, latest_equals_dated=True, js_errors=errors,
                  fishing_row_day_toggle_and_trend_checked=True, asset_image_count=len(img_srcs),
                  sha256=hashlib.sha256(observed).hexdigest())
    (ROOT / 'fishing_update_verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
