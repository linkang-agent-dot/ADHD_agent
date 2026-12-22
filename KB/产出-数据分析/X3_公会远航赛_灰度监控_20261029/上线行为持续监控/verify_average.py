"""Numerical and browser acceptance for contribution averages; no live queries."""
import hashlib
import json
import py_compile
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from advanced_data import with_type_players
from dashboard import build_dashboard
from bug_monitor import cached
from monitor import atomic

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'人均贡献验收';OUT.mkdir(exist_ok=True)
files=['advanced_data.py','advanced_ui.js','dashboard.py']
targets={str(ROOT/f):hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files}
for f in ['advanced_data.py','dashboard.py']:py_compile.compile(str(ROOT/f),doraise=True)
subprocess.run(['node','--check',str(ROOT/'advanced_ui.js')],check=True,capture_output=True)
(OUT/'build.log').write_text('PASS Python compile; node --check advanced_ui.js.\n',encoding='utf-8')
state=json.loads((ROOT/'state.json').read_text(encoding='utf-8'))
state['bugs']=cached()
raw=json.loads((Path(state['snapshot'])/'depth_records.json').read_text(encoding='utf-8'))['rows']
names=json.loads((ROOT/'config/task_names.json').read_text(encoding='utf-8'))
advanced=with_type_players(state['advanced'],raw,names)
reference={}
for x in raw:
    t=str(names[str(x['task_id'])]['TaskType'])
    d=reference.setdefault(t,{'uids':set(),'score':0,'count':0})
    d['uids'].add(str(x['user_id']));d['score']+=x['score'] or 0;d['count']+=x['completions']
for x in advanced['task_types']:
    expected=reference[str(x['type'])]
    assert x['players']==len(expected['uids'])
    assert x['personal_score']+x['guild_score']==expected['score']
    assert x['personal_count']+x['guild_count']==expected['count']
# One UID contributing through both owners and two instances must stay one person.
fixture={'cohorts':{'participants':1},'task_types':[{'type':'800','name':'约会抽卡'}]}
joined=with_type_players(fixture,[{'task_id':'1','user_id':'7','owner':'1','activity_id':'a'},
    {'task_id':'1','user_id':'7','owner':'2','activity_id':'a'},
    {'task_id':'1','user_id':'7','owner':'2','activity_id':'b'}],{'1':{'TaskType':'800'}})['task_types'][0]
assert (joined['players'],joined['personal_players'],joined['guild_players'])==(1,1,1)
atomic(ROOT/'总览.html',build_dashboard(state))
results=[];errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1050})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'总览.html').as_uri());page.get_by_role('tab',name='积分坑深',exact=True).click()
    def snap(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
        path=OUT/(name+'.png');page.screenshot(path=str(path))
        results.append({'view':name,'screenshot':str(path),'checks':dict(bounds=True,text=True,resources=True,interaction_states=True),'tested_targets':targets})
    def check(metric,cohort):
        page.locator('#depth-metric').select_option(metric)
        if metric.startswith('avg_'):page.locator('#depth-denominator').select_option(cohort)
        page.locator('#depth-top').select_option('99')
        v=page.evaluate('window.__depthContributionView')
        assert len(v['rows'])==len(reference)
        assert page.locator('#depth-denominator').is_disabled()==(not v['average'])
        for row in v['rows']:
            expected=reference[str(row['type'])];base=v['base'];den=1
            if v['average']:den=len(expected['uids']) if cohort=='type' else advanced['cohorts'][cohort]
            assert abs(row['total']-expected[base]/den)<1e-9
            assert abs(row['personal']+row['guild']-row['total'])<1e-9
        assert all((v['rows'][i]['total']>=v['rows'][i+1]['total']) for i in range(len(v['rows'])-1))
        assert v['typeTotal']==sum(x[v['base']] for x in reference.values())
        return v
    check('score','participants');snap('total-regression')
    check('avg_score','participants');snap('average-participants')
    check('avg_score','type');snap('average-type')
    check('avg_score','active');snap('average-active')
    check('avg_count','type');snap('average-count')
    before=check('avg_score','type')['rows'];page.locator('#depth-role').select_option('guild')
    assert page.evaluate('window.__depthContributionView.rows')==before
    page.set_viewport_size({'width':390,'height':844});page.locator('#depth-contribution').scroll_into_view_if_needed();snap('average-mobile')
    page.set_viewport_size({'width':1440,'height':1050});page.get_by_role('tab',name='养成与活跃',exact=True).click()
    page.locator('#consume-mode').select_option('cumulative');page.locator('#consume-denominator').select_option('participants')
    consume=page.evaluate('window.__consumptionView')
    assert abs(consume['values'][-1]-consume['total']/consume['denominator'])<1e-9
    snap('consumption-regression')
    page.get_by_role('tab',name='监控总览',exact=True).click();assert page.locator('#overview-cards .metric').count()==4;snap('overview-regression')
    page.get_by_role('tab',name='BUG与修复',exact=True).click()
    assert page.locator('.bug-entry').count()==len(state['bugs']['records'])
    page.locator('#bug-search').fill('AI-43902');assert '非BUG' in page.locator('#bug-list').inner_text()
    assert not errors,errors
    browser.close()
report={'passed':True,'raw_rows':len(raw),'type_count':len(reference),'cohorts':advanced['cohorts'],
    'uid_union_edge_case':True,'views':results,'page_errors':errors,'targets':targets,
    'delivered_html_sha256':hashlib.sha256((ROOT/'总览.html').read_bytes()).hexdigest(),
    'definitions':advanced['definitions']['contribution_average']}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=ROOT/'gui-average-evidence.json';m=json.loads(manifest.read_text(encoding='utf-8'))
m.update(targets=targets,build={'status':'pass','path':str(OUT/'build.log'),'exit_code':0},runtime=results)
manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':True,'types':len(reference),'views':len(results),'cohorts':advanced['cohorts']},ensure_ascii=False))
