"""Render the final review file and its isolated single-file copy headlessly."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).resolve().parent
source = root / '多倍券效果图_待补全_单文件.html'
isolated = Path('D:/CodexEvidence/coupon3740-review-20261106')
isolated.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, isolated / 'report.html')
evidence = root / '网页验证'
evidence.mkdir(exist_ok=True)
results = {'html_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'views': []}

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless=True,
    )
    for name, size, path in [
        ('desktop', {'width': 1360, 'height': 1100}, source),
        ('mobile', {'width': 390, 'height': 900}, source),
        ('isolated', {'width': 1360, 'height': 1100}, isolated / 'report.html'),
    ]:
        page = browser.new_page(viewport=size, device_scale_factor=1)
        page.goto(path.as_uri(), wait_until='load')
        page.locator('img').evaluate_all('(xs)=>Promise.all(xs.map(x=>x.decode()))')
        summary = page.evaluate('''() => ({
            title: document.title,
            horizontalOverflow: document.documentElement.scrollWidth > innerWidth,
            images: [...document.images].map(x => ({
                embedded: x.src.startsWith('data:image/'),
                width: x.naturalWidth, height: x.naturalHeight,
                complete: x.complete,
                fits: !x.getClientRects().length || Math.abs(x.getBoundingClientRect().width / x.getBoundingClientRect().height - x.naturalWidth / x.naturalHeight) < .04 || x.classList.contains('icon')
            })),
            pendingText: document.body.innerText.includes('当前未补齐选券三种状态和到账展示'),
            sourceCount: document.querySelectorAll('details').length
        })''')
        assert not summary['horizontalOverflow'], summary
        assert len(summary['images']) == 7, summary
        assert all(i['embedded'] and i['complete'] and i['width'] > 0 and i['fits'] for i in summary['images']), summary
        assert summary['pendingText'], summary
        page.screenshot(path=str(evidence / f'{name}_full.png'), full_page=True)
        if name == 'desktop':
            for idx, article in enumerate(page.locator('article').all(), 1):
                article.screenshot(path=str(evidence / f'card_{idx}.png'))
            page.locator('details').first.locator('summary').click()
            assert page.locator('details').first.get_attribute('open') is not None
            page.locator('details').first.screenshot(path=str(evidence / 'source_comparison.png'))
            summary['sourceToggleTested'] = True
        summary['name'] = name
        summary['screenshot'] = str(evidence / f'{name}_full.png')
        results['views'].append(summary)
        page.close()
    browser.close()
(evidence / 'render_results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'html_sha256': results['html_sha256'], 'views': [x['name'] for x in results['views']], 'embedded_images': 7}, ensure_ascii=False))
