"""Fresh offline rendering and interaction checks for the generated report."""
from pathlib import Path
import hashlib
import json
import shutil
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
target = root / 'OAP退款验证_完整用例与执行记录.html'
out = root / 'execution_20261109/html_report_validation'
expected = json.loads((root / 'test_results.json').read_text(encoding='utf-8-sig'))['full_case_totals']
out.mkdir(exist_ok=True)
standalone = out / 'standalone'
standalone.mkdir(exist_ok=True)
copy = standalone / target.name
shutil.copy2(target, copy)
checks = []
errors = []
external_requests = []


def check(name, condition):
    checks.append({'name': name, 'pass': bool(condition)})
    assert condition, name


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1050}, device_scale_factor=1)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: external_requests.append(r.url) if r.url.startswith(('https://', 'http://')) else None)
    page.goto(target.as_uri(), wait_until='load')
    page.screenshot(path=str(out / '01_desktop_overview.png'))
    check('18完整用例均存在', page.locator('.case').count() == 18)
    check('初始显示18条', page.locator('.case:visible').count() == 18)
    page.locator('[data-filter="PARTIAL"]').click()
    check('部分覆盖筛选与台账一致', page.locator('.case:visible').count() == expected['PARTIAL'])
    page.locator('[data-filter="BLOCKED"]').click()
    check('待补齐筛选与台账一致', page.locator('.case:visible').count() == expected['BLOCKED'])
    page.locator('[data-filter="FAIL"]').click()
    check('当前FAIL0且有空态', page.locator('.case:visible').count() == 0 and page.locator('#empty-state').is_visible())
    page.locator('[data-filter="PASS"]').click()
    check('完整PASS筛选与台账一致', page.locator('.case:visible').count() == expected['PASS'])
    page.locator('[data-filter="ALL"]').click()
    page.locator('#case-search').fill('未领邮件再退款')
    check('中文搜索匹配T18', page.locator('.case:visible').count() == 1 and page.locator('#T18').is_visible())
    page.locator('#expand-all').click()
    check('展开当前筛选用例', page.locator('#T18').get_attribute('open') is not None)
    page.locator('#collapse-all').click()
    check('收起用例', page.locator('#T18').get_attribute('open') is None)
    page.locator('[data-case-link][href="#T2"]').click()
    check('跳转T2自动清筛选并展开', page.locator('.case:visible').count() == 18 and page.locator('#T2').get_attribute('open') is not None)
    page.locator('#T2').scroll_into_view_if_needed()
    page.screenshot(path=str(out / '02_case_detail.png'))
    page.locator('.nav a[href="#cold"]').click()
    page.locator('#cold').scroll_into_view_if_needed()
    page.screenshot(path=str(out / '03_cold_reload.png'))
    check('12档配置齐全', page.locator('.config-table tbody tr').count() == 12)
    check('桌面无页面级横向溢出', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check('未加载外部资源', not external_requests)

    mobile = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    mobile.on('pageerror', lambda e: errors.append(str(e)))
    mobile.goto(target.as_uri(), wait_until='load')
    mobile.screenshot(path=str(out / '04_mobile_overview.png'))
    check('手机无页面级横向溢出', mobile.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    mobile.locator('[data-filter="PARTIAL"]').click()
    check('手机筛选可用', mobile.locator('.case:visible').count() == expected['PARTIAL'])
    mobile.locator('#T2 > summary').click()
    check('手机用例可展开', mobile.locator('#T2').get_attribute('open') is not None)

    isolated = browser.new_page(viewport={'width': 1440, 'height': 1050})
    isolated.goto(copy.as_uri(), wait_until='load')
    check('单文件隔离副本仍显示18条', isolated.locator('.case:visible').count() == 18)
    check('隔离副本包含本轮最新结论', '四高档825在发奖前被拦下' in isolated.locator('.verdict').inner_text() and '已领返利追回仍待补测' in isolated.locator('.verdict').inner_text())
    check('无浏览器JS错误', not errors)
    page.locator('#next').scroll_into_view_if_needed()
    page.screenshot(path=str(out / '05_real_refund.png'))
    browser.close()

result = {'source': str(target), 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'checks': checks, 'errors': errors, 'external_requests': external_requests, 'screenshots': [x.name for x in out.glob('*.png')]}
(out / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'passed': len(checks), 'total': len(checks), 'sha256': result['sha256'], 'evidence': str(out)}, ensure_ascii=False))
