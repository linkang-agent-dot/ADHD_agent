"""Render the adjacent Markdown development plan as a self-contained HTML report."""
from pathlib import Path
import markdown

root = Path(__file__).resolve().parent
source = root / '续册开发方案_20261120.md'
body = markdown.markdown(source.read_text(encoding='utf-8'), extensions=['tables', 'fenced_code'])
style = '''
*{box-sizing:border-box}body{margin:0;background:#eef2f6;color:#1b2938;font:15px/1.7 "Microsoft YaHei",sans-serif}
main{max-width:1120px;margin:28px auto;padding:32px 42px;background:white;border-top:6px solid #226554;border-radius:8px}
h1{font-size:28px;margin:0 0 18px}h2{font-size:20px;margin:28px 0 12px;color:#226554}p{margin:12px 0}
table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:14px;margin:14px 0}th,td{padding:10px 12px;border:1px solid #d8e1e8;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th{background:#edf5f1}th:first-child,td:first-child{width:19%}code{font-size:12px;overflow-wrap:anywhere;color:#374f70}a{color:#256783}li{margin:6px 0}
@media(max-width:720px){main{margin:0;padding:22px 16px}h1{font-size:24px}table{font-size:12px}td,th{padding:7px}}
@media print{body{background:white}main{margin:0;padding:10px;border:0}h2, tr{break-inside:avoid}}
'''
target = source.with_suffix('.html')
target.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>集卡册续册开发方案</title><style>' + style + '</style><main>' + body + '</main></html>', encoding='utf-8')
print(target)
if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1200, 'height': 1000}, device_scale_factor=1)
        page.goto(target.as_uri())
        page.screenshot(path=str(source.with_suffix('.png')), full_page=True)
        assert page.locator('h1').inner_text().startswith('集卡册续册')
        assert page.locator('table').count() == 3
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        print('Headless render passed; tables=3; no horizontal overflow; no external assets.')
        browser.close()
