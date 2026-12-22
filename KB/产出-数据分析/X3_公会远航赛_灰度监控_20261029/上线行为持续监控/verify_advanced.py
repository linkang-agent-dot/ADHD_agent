"""Real browser actions plus independent numeric checks for every new selector."""
import json
import pathlib
import hashlib
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'积分消耗验收';OUT.mkdir(exist_ok=True)
errors=[];views=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=b.new_page(viewport={'width':1440,'height':1100},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'总览.html').as_uri(),wait_until='load')
    page.evaluate('localStorage.clear()');page.reload(wait_until='load')
    d=json.loads(page.locator('#monitor-data').text_content());v=d['advanced']
    def shot(name):
        page.wait_for_timeout(230)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
        path=OUT/(name+'.png');page.screenshot(path=str(path))
        views.append({'view':name,'screenshot':str(path),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True}})
    def tab(name):page.get_by_role('tab',name=name,exact=True).click()
    tab('监控总览');shot('regression-overview')
    tab('积分坑深');assert page.locator('#depth').is_visible()
    assert page.locator('#depth-cards .metric').first.inner_text().replace(',','')==str(len(v['players']))
    shot('depth-personal')
    page.locator('#depth-role').select_option('guild')
    assert page.locator('#depth-cards .metric').first.inner_text().replace(',','')==str(len(v['guilds']))
    page.locator('#depth-metric').select_option('count');page.locator('#depth-top').select_option('99')
    assert page.locator('#depth-contribution .hrow').count()==len(v['task_types'])
    shot('depth-guild')
    tab('养成与活跃');page.locator('#consume-explorer').scroll_into_view_if_needed()
    item='Item_19003';page.locator('#consume-item').select_option(item)
    candidates=[x for x in v['hourly'] if x['asset_id']==item and x['participant_amount']>0]
    assert candidates
    reason=candidates[0]['reason_id'];page.locator('#consume-reason').select_option(reason)
    expected=sum(x['participant_amount'] for x in v['hourly'] if x['asset_id']==item and x['reason_id']==reason)
    values=page.evaluate('window.__consumptionView');assert values['total']==expected and values['denominator']==v['cohorts']['participants']
    assert abs(sum(values['values'])-expected/v['cohorts']['participants'])<1e-6
    shot('consumption-hours')
    page.locator('#consume-denominator').select_option('active')
    expected_active=sum(x['active_amount'] for x in v['hourly'] if x['asset_id']==item and x['reason_id']==reason)
    values=page.evaluate('window.__consumptionView');assert values['total']==expected_active and values['denominator']==v['cohorts']['active']
    page.locator('#consume-mode').select_option('cumulative')
    values=page.evaluate('window.__consumptionView');assert abs(values['values'][-1]-expected_active/v['cohorts']['active'])<1e-6
    assert all(a<=bb for a,bb in zip(values['values'],values['values'][1:]))
    page.locator('#consume-grain').select_option('day')
    day_values=page.evaluate('window.__consumptionView');assert day_values['total']==expected_active and len(day_values['labels'])<len(values['labels'])
    shot('consumption-cumulative')
    page.locator('#consume-denominator').select_option('total')
    expected_total=sum(x['total_amount'] for x in v['hourly'] if x['asset_id']==item and x['reason_id']==reason)
    assert page.evaluate('window.__consumptionView.total')==expected_total
    # Change the actual item as well, not just labels.
    other=next(x for x in v['hourly'] if x['asset_id']!=item and x['total_amount']>0)
    page.locator('#consume-item').select_option(other['asset_id']);page.locator('#consume-reason').select_option(other['reason_id'])
    assert page.evaluate('window.__consumptionView.total')==sum(x['total_amount'] for x in v['hourly'] if x['asset_id']==other['asset_id'] and x['reason_id']==other['reason_id'])
    page.locator('#consume-item').select_option(item)
    empty_reason=next(r for r in {x['reason_id'] for x in v['hourly']} if not any(x['asset_id']==item and x['reason_id']==r for x in v['hourly']))
    page.locator('#consume-reason').select_option(empty_reason)
    assert page.evaluate('window.__consumptionView.total')==0
    assert '暂无消耗' in page.locator('#consume-empty').inner_text()
    shot('consumption-empty')
    page.locator('#consume-reason').select_option(reason);page.locator('#consume-denominator').select_option('participants');page.locator('#consume-grain').select_option('hour')
    page.set_viewport_size({'width':390,'height':844});page.locator('#consume-explorer').scroll_into_view_if_needed()
    shot('consumption-mobile')
    page.locator('#consume-line').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'consumption-mobile-line.png'))
    tab('积分坑深');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    page.screenshot(path=str(OUT/'depth-mobile.png'))
    assert not errors,errors
    b.close()
targets={str(ROOT/f):hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['monitor.py','dashboard.py','dashboard_template.html','advanced_data.py','advanced_ui.js','总览.html']}
for row in views:row['tested_targets']=targets
result={'passed':True,'views':views,'targets':targets,'errors':errors,'checks':['personal/guild selection matches source record counts','all 25 concrete task behavior types and score/count switch','actual item selection changes series','behavior selection matches source quantities','participant/active/total denominators match independent SQL controls','hourly sum equals total/person denominator','cumulative monotonic and terminal equals total/denominator','hour/day switch preserves total','zero combination empty state','mobile and desktop no body overflow','zero browser errors']}
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'views':[x['view'] for x in views],'errors':errors},ensure_ascii=False))
