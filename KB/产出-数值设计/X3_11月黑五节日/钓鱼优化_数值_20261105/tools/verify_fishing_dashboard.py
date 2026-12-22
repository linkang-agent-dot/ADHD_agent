"""分页数值报告验收：模块、预算切换、键盘、打印、隔离及数值不变。"""
from pathlib import Path
import hashlib,json,shutil
from playwright.sync_api import sync_playwright

if __name__=='__main__' and '"rank_proposal"' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_rank_2047.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and '"auto_rod_policy"' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_auto_20261110.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and '"shop_current_policy"' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_shop_policy_2033_20261110.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'fishing-emission-budget-combined' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_emission_budget_20261110.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'fishing-daily-clone-combined' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_daily_clone_20261110.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'fishing-daily-combined' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_daily_20261109.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'fishing-puzzle-combined' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_puzzle_20261109.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'basis-fishing-model' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_fishing_basis_20261109.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'bp-path-model' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_bp_paths_20261109.py')),run_name='__main__')
    raise SystemExit(0)

if __name__=='__main__' and 'copy-medal-model' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_copy_medal_alignment_20261109.py')),run_name='__main__')
    raise SystemExit(0)

# Current report moved from the historic 13-panel layout to the slot-method report.
if __name__=='__main__' and 'slot-fishing-model' in (Path(__file__).resolve().parents[1]/'正式值_给98_20261109.html').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('verify_slot_style_fishing.py')),run_name='__main__')
    raise SystemExit(0)

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'正式值_给98_20261109.html'
out=ROOT/'收口_20261109/分页格式验收';out.mkdir(exist_ok=True)
isolated=out/'isolated';isolated.mkdir(exist_ok=True)
copy=isolated/'report.html';shutil.copy2(source,copy)
sim=json.loads((ROOT/'收口_20261109/整期路径_试算.json').read_text(encoding='utf-8'))
meta=json.loads((ROOT/'收口_20261109/分页格式_生成记录.json').read_text(encoding='utf-8'))
checks=[];external=[];errors=[];shots=[]
def check(name,passed,**extra):checks.append(dict(name=name,passed=bool(passed),**extra))

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    check('all declared tabs, one visible panel',page.get_by_role('tab').count()==len(meta['panels']) and page.locator('[role=tabpanel]:visible').count()==1)
    check('default opens token values first',page.locator('#panel-values').is_visible())
    token_values=json.loads((ROOT/'收口_20261109/代币价值_1748/代币价值.json').read_text(encoding='utf-8'))
    check('token values source bound exactly',json.loads(page.locator('#fishing-token-values-data').text_content())==token_values)
    embedded=page.locator('#fishing-scenario-data').text_content()
    check('scenario JSON unchanged',json.loads(embedded)['paths']==sim['paths'])
    check('scenario SHA unchanged',meta['scenario_sha256']==hashlib.sha256((ROOT/'收口_20261109/整期路径_试算.json').read_bytes()).hexdigest())
    check('field MD unchanged',meta['fields_md_sha256']==hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest())
    experience=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
    check('experience model embedded exactly',json.loads(page.locator('#fishing-experience-data').text_content())==experience)
    if 'exchange-cost' in meta['panels']:
        expected=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))
        check('exchange cost embedded JSON matches model',json.loads(page.locator('#fishing-exchange-data').text_content())==expected)
        human_baseline=ROOT/'收口_20261109/三目标白话/改写前_字段表.md'
        current=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
        if human_baseline.exists():
            from exchange_cost_report import md_section
            check('exchange cost chapter bound to recomputed model',('## 8.'+current.split('## 8.',1)[1]).strip()==md_section(expected).strip())
            expected_period=json.loads((ROOT/'收口_20261109/三目标白话/同预算整期对比.json').read_text(encoding='utf-8'))
            check('period comparison embedded JSON matches source',json.loads(embedded)['target_period']==expected_period)
        else:
            baseline=(ROOT/'收口_20261109/兑换美元成本/新增前_字段表.md').read_text(encoding='utf-8')
            check('original fields unchanged; cost section only appended',current.startswith(baseline))
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
        page.get_by_role('tab',name='先看这版',exact=True).click()
        for i,z in enumerate(sim['paths']):
            page.locator('#scenario').select_option(str(i))
            check(f'{width} budget {i} matches source',page.locator('#metric-cash').text_content()==f"${z['cash_usd']:.2f}" and page.locator('#metric-card').text_content()==f"{z['mean']['total_card']:.2f}张")
        page.locator('#scenario').select_option('2')
        for key in meta['panels']:
            page.locator('#tab-'+key).click()
            if key=='fields':page.locator('#panel-fields > details > summary').click()
            check(f'{width} {key} correct panel',page.locator('[role=tabpanel]:visible').count()==1 and page.locator('#panel-'+key).is_visible())
            check(f'{width} {key} body fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            if key in ['values','overview','experience','targets','rods','shop','budget','exchange-cost']:
                page.locator('#panel-'+key).evaluate('(x)=>window.scrollTo(0,x.offsetTop-70)')
                dst=out/f'{width}_{key}.png';page.screenshot(path=str(dst));shots.append(str(dst))
            if key=='experience':
                for j in range(len(experience['cases'])):
                    chart=page.locator('#panel-experience .experience-chart').nth(j)
                    chart.scroll_into_view_if_needed()
                    dst=out/f'{width}_experience_chart_{j}.png';chart.screenshot(path=str(dst));shots.append(str(dst))
        if width==390:
            page.locator('#tab-overview').click();page.evaluate('window.scrollTo(0,0)')
            dst=out/'390_header.png';page.screenshot(path=str(dst));shots.append(str(dst))
    page.set_viewport_size({'width':1440,'height':1100})
    page.locator('#tab-overview').focus();page.keyboard.press('ArrowRight')
    check('keyboard arrow selects next tab',page.locator('#tab-experience').get_attribute('aria-selected')=='true')
    page.keyboard.press('End')
    check('keyboard End selects final tab',page.locator('#tab-fields').get_attribute('aria-selected')=='true')
    page.keyboard.press('Home')
    check('keyboard Home selects first token-values tab',page.locator('#tab-values').get_attribute('aria-selected')=='true')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    page.emulate_media(media='print')
    check('print shows all panels and details',page.locator('[role=tabpanel]:visible').count()==len(meta['panels']) and page.locator('details').evaluate_all('(xs)=>xs.every(x=>x.open)'))
    page.emulate_media(media='screen');page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    page.goto(copy.as_uri()+'#budget',wait_until='load')
    check('isolated copy deep link works',page.locator('#panel-budget').is_visible())
    page.get_by_role('tab',name='先看这版',exact=True).click();page.locator('#scenario').select_option('3')
    check('isolated copy interactive data works',page.locator('#metric-cash').text_content()=='$349.90')
    check('no remote images',page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/"))'))
    check('no empty table cells',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim().length>0)'))
    check('no page errors or external requests',not external and not errors,errors=errors,external=external)
    browser.close()
result={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checks':checks,'screenshots':shots,'passed':all(x['passed'] for x in checks)}
(out/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
