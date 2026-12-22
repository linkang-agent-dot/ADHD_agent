"""当前单文件的最短浏览器验收；数字独立复算见task-checker报告。"""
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

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/按老虎机重组_1749'
SHOTS=OUT/'页面验收';SHOTS.mkdir(exist_ok=True)
source=ROOT/'正式值_给98_20261109.html'
meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'))
model=json.loads((OUT/'数值模型.json').read_text(encoding='utf-8'))
checks=[];shots=[];errors=[];external=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
check('current HTML SHA',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
check('current MD SHA',hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest()==meta['md_sha256'])
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    check('embedded model exact',json.loads(page.locator('#slot-fishing-model').text_content())==model)
    check('price first',page.locator('#panel-price').is_visible())
    check('experience before distribution',meta['panels'].index('experience')<meta['panels'].index('targets'))
    check('7 tabs',page.get_by_role('tab').count()==7)
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
        for key in meta['panels']:
            page.locator('#tab-'+key).click()
            check(f'{width} {key} unique panel',page.locator('[role=tabpanel]:visible').count()==1 and page.locator('#panel-'+key).is_visible())
            check(f'{width} {key} body width',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            page.locator('#panel-'+key).evaluate('(x)=>window.scrollTo(0,x.offsetTop-70)')
            dst=SHOTS/f'{width}_{key}.png';page.screenshot(path=str(dst));shots.append(str(dst))
            if key=='experience':
                for i in range(page.locator('.experience-chart').count()):
                    dst=SHOTS/f'{width}_curve_{i}.png'
                    page.locator('.experience-chart').nth(i).screenshot(path=str(dst));shots.append(str(dst))
        page.locator('#tab-price').focus();page.keyboard.press('ArrowRight')
        check(f'{width} arrow',page.locator('#panel-ev').is_visible())
        page.keyboard.press('End');check(f'{width} End',page.locator('#panel-handoff').is_visible())
        page.keyboard.press('Home');check(f'{width} Home',page.locator('#panel-price').is_visible())
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    page.emulate_media(media='print')
    check('print all7',page.locator('[role=tabpanel]:visible').count()==7)
    page.emulate_media(media='screen');page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    check('print restores selected',page.locator('[role=tabpanel]:visible').count()==1)
    isolated=SHOTS/'isolated.html';shutil.copy2(source,isolated)
    page.goto(isolated.as_uri()+'#paths',wait_until='load')
    check('isolated deep link',page.locator('#panel-paths').is_visible())
    check('4 charts',page.locator('svg').count()==4)
    check('table cells nonempty',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())'))
    check('no external media',page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:"))'))
    check('no JS errors or remote dependencies',not errors and not external)
    browser.close()
result={'source_sha256':meta['html_sha256'],'checks':checks,'passed':all(x['passed'] for x in checks),'screenshots':shots,'errors':errors,'external_requests':external}
(OUT/'页面核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
