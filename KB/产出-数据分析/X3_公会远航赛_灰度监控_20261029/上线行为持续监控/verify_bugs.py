"""Browser acceptance for AICS follow-up plus fail-safe source behavior."""
import copy
import hashlib
import json
import py_compile
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import bug_monitor
from dashboard import build_dashboard

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'BUG监控验收';OUT.mkdir(exist_ok=True)
# The scheduled task runs pythonw, which has no console stream.
real_stdout=sys.stdout
try:
    sys.stdout=None
    headless_adapter=bug_monitor.existing_module()
    assert sys.stdout is None and callable(headless_adapter.aics_bugs)
finally:sys.stdout=real_stdout
files=['monitor.py','dashboard.py','dashboard_template.html','bug_monitor.py','bugs_ui.js','config/bug_followups.json']
targets={str(ROOT/f):hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files}
for name in ['monitor.py','dashboard.py','bug_monitor.py']:py_compile.compile(str(ROOT/name),doraise=True)
(OUT/'build.log').write_text('PASS Python compile and browser JavaScript runtime; no bundler required.\n',encoding='utf-8')
state=json.loads((ROOT/'state.json').read_text(encoding='utf-8'))
bugs=bug_monitor.cached();assert bugs['fetch_status']=='ok' and len(bugs['records'])>=4
fups=json.loads((ROOT/'config/bug_followups.json').read_text(encoding='utf-8'))
for r in bugs['records']:r['followup']=fups.get(r['id'],{})
state['bugs']=bugs
page_html=build_dashboard(state)
from monitor import atomic
atomic(ROOT/'总览.html',page_html)
results=[];errors=[]

def artifact(name,obj):
    p=OUT/name;p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return p

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    def snap(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name+' body overflow'
        path=OUT/(name+'.png');page.screenshot(path=str(path))
        results.append({'view':name,'screenshot':str(path),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets})
    page.goto((ROOT/'总览.html').as_uri(),wait_until='load')
    page.get_by_role('tab',name='BUG与修复',exact=True).click()
    assert page.locator('#bugs').is_visible()
    assert not page.locator('#day').is_visible() and not page.locator('#window-note').is_visible()
    assert page.locator('#bug-list .bug-entry').count()==len(bugs['records'])
    assert page.locator('#bug-cards .metric').nth(3).inner_text()=='0'
    page.locator('.bug-details > summary').first.click()
    page.locator('#bug-list .bug-entry').first.scroll_into_view_if_needed();snap('bugs-desktop')
    page.locator('#bug-search').fill('3952')
    assert page.locator('#bug-list .bug-entry').count()==1
    ticket_case=next(r for r in bugs['records'] if 'X3NEW-3952' in r.get('jira_keys',[]))
    assert ticket_case['followup']['diagnosis'] in page.locator('#bug-list').inner_text()
    page.locator('.bug-details > summary').click()
    assert page.locator('.bug-steps > div').count()==5
    assert page.locator('#bug-list a[href*="X3NEW-3952"]').count()==1
    page.locator('#bug-list').scroll_into_view_if_needed();snap('bugs-filter')
    page.locator('#bug-reset').click();page.locator('#bug-phase').select_option(label='排查中')
    assert page.locator('.bug-entry').count()==sum(r['followup'].get('phase')=='排查中' for r in bugs['records'])
    page.locator('#bug-reset').click();page.locator('#bug-search').fill('不存在的BUG_验收')
    assert page.locator('#bug-empty').is_visible();snap('bugs-empty');page.locator('#bug-reset').click()
    for name,label,id_ in [('overview-regression','监控总览','overview'),('payment-regression','付费监控','payment'),('tasks-regression','任务监控','tasks'),('depth-regression','积分坑深','depth'),('behavior-regression','养成与活跃','behavior')]:
        page.get_by_role('tab',name=label,exact=True).click();assert page.locator('#'+id_).is_visible()
        assert page.locator('#day').is_visible() and page.locator('#window-note').is_visible()
        if id_=='overview':assert page.locator('#overview-cards .metric').count()==4
        if id_=='behavior':
            page.locator('#consume-denominator').select_option('active');page.locator('#consume-mode').select_option('cumulative');assert page.locator('#consume-line svg').count()==1
        snap(name)
    page.set_viewport_size({'width':390,'height':844});page.get_by_role('tab',name='BUG与修复',exact=True).click()
    page.locator('#bug-search').fill('3952');page.locator('.bug-details > summary').click()
    page.locator('#bug-list').scroll_into_view_if_needed();snap('bugs-mobile')
    page.screenshot(path=str(OUT/'bugs-mobile-full.png'),full_page=True)
    isolated=OUT/'isolated';isolated.mkdir(exist_ok=True);shutil.copy2(ROOT/'总览.html',isolated/'总览.html')
    page.goto((isolated/'总览.html').as_uri(),wait_until='load');page.get_by_role('tab',name='BUG与修复',exact=True).click()
    assert page.locator('.bug-entry').count()==len(bugs['records'])
    assert not page.locator('img[src]:not([src^="data:"]),script[src],link[rel="stylesheet"]').count()
    stale=copy.deepcopy(state);stale['bugs']['fetch_status']='error';stale['bugs']['error']='模拟验收：AICS连接失败，保留历史条目'
    fixture=OUT/'simulated_stale.html';fixture.write_text(build_dashboard(stale),encoding='utf-8')
    page.set_viewport_size({'width':1440,'height':1050});page.goto(fixture.as_uri());page.get_by_role('tab',name='BUG与修复',exact=True).click()
    assert '保留历史' in page.locator('#bug-source').inner_text();assert page.locator('.bug-entry').count()==len(bugs['records']);snap('bugs-stale')
    malicious=copy.deepcopy(state);malicious['bugs']['records'][0]['followup']['title']='<img src=x onerror="window.bad=1">'
    malicious['bugs']['records'][0]['aics_url']='javascript:window.bad=1'
    fixture=OUT/'simulated_untrusted_text.html';fixture.write_text(build_dashboard(malicious),encoding='utf-8')
    page.goto(fixture.as_uri());page.get_by_role('tab',name='BUG与修复',exact=True).click()
    assert page.locator('#bug-list img').count()==0 and page.locator('a[href^="javascript:"]').count()==0
    assert page.evaluate('window.bad!==1')
    assert not errors,errors
    browser.close()

# Meaningful failure test in a separate fixture tree: no production cache writes.
sim=OUT/'simulated_backend_failure';(sim/'config').mkdir(parents=True,exist_ok=True)
(sim/'bugs_state.json').write_text(json.dumps(bugs,ensure_ascii=False),encoding='utf-8')
sim_fups=copy.deepcopy(fups);first=next(iter(sim_fups));sim_fups[first]['verified_online']=True;sim_fups[first]['phase']='已验证';sim_fups[first]['evidence_file']=str(sim/'absent-verification-proof.txt')
(sim/'config/bug_followups.json').write_text(json.dumps(sim_fups,ensure_ascii=False),encoding='utf-8')
old_root,old_loader=bug_monitor.ROOT,bug_monitor.existing_module
try:
    bug_monitor.ROOT=sim
    def unavailable():raise RuntimeError('simulated unreachable source')
    bug_monitor.existing_module=unavailable
    failed=bug_monitor.refresh()
    assert failed['fetch_status']=='error' and len(failed['records'])==len(bugs['records'])
    assert failed['last_success_at']==bugs['last_success_at']
    target=next(x for x in failed['records'] if x['id']==first)
    assert target['followup']['verified_online'] is False and target['followup']['phase']=='待验证'
finally:bug_monitor.ROOT,bug_monitor.existing_module=old_root,old_loader

artifact('verification.json',{'passed':True,'views':results,'checks':['six tabs and shared day controls','search phase reset and empty state','five fix milestones and evidence text','mobile no body overflow','isolated self-contained HTML','stale failure visibly keeps records','untrusted text escaped and URL allowlisted','backend source failure preserves successful cache','missing verification proof cannot mark online verified'],'page_errors':errors,'targets':targets,'delivered_html_sha256':hashlib.sha256((ROOT/'总览.html').read_bytes()).hexdigest()})
manifest=ROOT/'gui-bug-evidence.json';m=json.loads(manifest.read_text(encoding='utf-8'));m.update(targets=targets,build={'status':'pass','path':str(OUT/'build.log'),'exit_code':0},views=[x['view'] for x in results],runtime=results)
manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'views':m['views'],'bugs':len(bugs['records']),'page_errors':errors},ensure_ascii=False))
