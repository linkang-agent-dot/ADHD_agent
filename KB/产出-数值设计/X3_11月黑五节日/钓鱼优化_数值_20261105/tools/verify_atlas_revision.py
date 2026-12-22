"""当前10档页面的关键数与最小渲染验收。"""
from pathlib import Path
import json,shutil
from playwright.sync_api import sync_playwright
O=Path(__file__).resolve().parents[1]/'单渔场图鉴阶段投放_20261106'
d=json.loads((O/'图鉴阶段_当前调整.json').read_text('utf-8'))
c=json.loads((O/'预期成本数据.json').read_text('utf-8'))
budgets={x['unique_fish']:x['cash_budget_usd'] for x in c['stages']}
src=O/'FINAL_图鉴10档_奖励投放总览.html';iso=O/'10档隔离预览.html';shutil.copy2(src,iso)
checks=[];errors=[];external=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=b.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('https:','http:')) else None)
    page.goto(src.as_uri(),wait_until='load')
    rows=page.locator('table').first.locator('tbody tr').all()
    assert len(rows)==10
    for row,x in zip(rows,d['active_stages']):
        cells=row.locator('td').all_text_contents();n=int(cells[0]);assert n==x['target_unique_fish']
        assert cells[2]==str(x['cumulative'].get('NEW_FISH_CARD',0))
        assert cells[3]==str(x['cumulative'].get('52003',0))
        assert cells[4]==f"${budgets[n]['mean']:,.2f}" and cells[5]==f"${budgets[n]['p50']:,.2f}"
    checks.append({'name':'最终页面10档奖励及预算逐行匹配冻结输入','passed':True})
    checks.append({'name':'10个非商店投放入口','passed':page.locator('table').nth(1).locator('tbody tr').count()==10})
    page.screenshot(path=str(O/'10档_电脑.png'))
    checks.append({'name':'桌面页面不横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.set_viewport_size({'width':390,'height':1000});page.screenshot(path=str(O/'10档_手机.png'))
    checks.append({'name':'手机表内横滚不溢出页面','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.goto(iso.as_uri(),wait_until='load')
    checks.append({'name':'隔离文件显示相同10档且无外链与页面异常','passed':page.locator('table').first.locator('tbody tr').count()==10 and not external and not errors})
    b.close()
r={'passed':all(x['passed'] for x in checks),'checks':checks,'errors':errors,'external':external}
(O/'10档_渲染验证.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(r,ensure_ascii=False));raise SystemExit(0 if r['passed'] else 1)
