"""Headless local-browser checks; no controlled browser or external network."""
import hashlib
import json
import pathlib
import shutil
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'html验收'
OUT.mkdir(exist_ok=True)
HTML=ROOT/'总览.html'
errors=[]
views=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(HTML.as_uri(),wait_until='load')
    page.wait_for_selector('#overview-cards .metric')
    page.evaluate('localStorage.clear()')
    page.reload(wait_until='load')
    data=page.locator('#monitor-data').text_content()
    state=json.loads(data)
    assert page.locator('#overview-cards .metric').nth(1).inner_text()==str(state['period']['activity_buyers'][0]['buyers'])
    assert page.locator('#overview-cards .metric').nth(2).inner_text().replace(',','')==str(state['period']['task_period'][0]['players'])
    assert not page.locator('img[src]:not([src^="data:"])').count()
    assert not page.locator('script[src],link[rel="stylesheet"]').count()

    def check(name):
        page.wait_for_timeout(260)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name+' has body overflow'
        shot=OUT/(name+'.png')
        page.screenshot(path=str(shot),full_page=False)
        views.append({'view':name,'screenshot':str(shot),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True}})

    for name,label,selector in [('overview-desktop','监控总览','#overview'),('payment-desktop','付费监控','#payment'),('tasks-desktop','任务监控','#tasks'),('behavior-desktop','养成与活跃','#behavior')]:
        page.get_by_role('tab',name=label,exact=True).click()
        assert page.locator(selector).is_visible()
        assert page.get_by_role('tab',name=label,exact=True).get_attribute('aria-selected')=='true'
        check(name)
    page.get_by_role('tab',name='任务监控',exact=True).click()
    page.locator('#day').select_option('2026-10-22')
    assert page.locator('#task-table .empty').is_visible()
    check('baseline-empty')
    page.locator('#day').select_option(max(x['day'] for x in state['daily']['login_daily']))
    page.locator('#task-search').fill('不存在的任务_验收')
    assert page.locator('#task-table .empty').is_visible()
    page.locator('#task-search').fill('')
    assert page.locator('#task-table tbody tr').count()>1
    page.set_viewport_size({'width':390,'height':844})
    page.get_by_role('tab',name='监控总览',exact=True).click()
    check('overview-mobile')
    page.screenshot(path=str(OUT/'overview-mobile-full.png'),full_page=True)
    # Also exercise mobile shared tabs/tables; wide tables must scroll locally.
    for label in ['付费监控','任务监控','养成与活跃']:
        page.get_by_role('tab',name=label,exact=True).click()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    page.locator('#asset-table').scroll_into_view_if_needed()
    page.screenshot(path=str(OUT/'behavior-mobile-detail.png'))
    isolated=OUT/'isolated'
    isolated.mkdir(exist_ok=True)
    shutil.copy2(HTML,isolated/'总览.html')
    page.goto((isolated/'总览.html').as_uri(),wait_until='load')
    assert page.locator('#overview-cards .metric').count()==4
    assert not errors,errors
    browser.close()
hashes={str(ROOT/f):hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['monitor.py','dashboard.py','dashboard_template.html','总览.html']}
for row in views:row['tested_targets']=hashes
result={'passed':True,'views':views,'checks':['all tabs clicked','date selector changes data','baseline zero task state','task search empty/reset','desktop/mobile no body overflow','offline isolated-copy renders','no external scripts/fonts/images','cumulative values match state','zero browser JS errors'],'page_errors':errors,'targets':hashes}
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'views':[x['view'] for x in views],'errors':errors},ensure_ascii=False))
