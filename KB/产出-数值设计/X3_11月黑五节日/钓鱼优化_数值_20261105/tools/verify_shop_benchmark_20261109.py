"""三方对标专项验收，独立页在最终交付路径headless渲染。"""
from pathlib import Path
import json,hashlib,math,shutil
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/三方对标_1752'
d=json.loads((OUT/'三方对标.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8)
check('all row counts 15 21 23',tuple(sum(len(g[k]) for g in d['groups']) for k in ['box','slot','fish'])==(15,21,23))
for key,unit in [('box',.048),('slot',.048),('fish',.03264)]:
    zs=[z for g in d['groups'] for z in g[key]]
    check(key+' cost uses proper exchange currency',all(eq(z['cost'],z['coins']*unit) for z in zs))
check('all cost ratios normalized per quantity',all(eq(z['cost_ratio'],next(p['cost']/p['quantity'] for p in g['fish'] if p['row']==z['fish_row'])/next(p['cost']/p['quantity'] for p in g['box'] if p['row']==z['peer_row'])) for g in d['groups'] for z in g['ratios']))
check('all applicable proposals ROI within 10 percent',all(abs(z['roi_vs_reference']-1)<=.1 for z in d['proposals'] if z['roi_vs_reference'] is not None))
p={z['row']:z for z in d['proposals']};ps=d['proposals']
def qty(item):return sum(z['quantity']*z['suggested_limit'] for z in ps if z['item']==item and z['suggested_price'] is not None)
check('category caps combined',qty('19003')==300 and qty('55101')==95 and qty('55100')==300 and qty('1015')==9932940 and qty('55000')==99)
check('unknown high-ticket not assigned invented prices',all(p[i]['suggested_price'] is None and p[i]['suggested_limit'] is None for i in [850104,850105,850116,850123]))
check('zero means unlimited not disabled',p[850110]['suggested_price']==88 and p[850110]['suggested_limit']==0)
check('known 5-component pack whole-share reference',eq(p[850113]['reference_cost'],7518*.048) and p[850113]['suggested_price']==11056)
check('new card interaction approved price retained',[(z['suggested_price'],z['suggested_limit']) for z in ps[-3:]]==[(320,3),(800,7),(2800,1)])
check('proposed depth independently sums',sum(z['suggested_price']*z['suggested_limit'] for z in ps if z['suggested_price'] is not None and z['suggested_limit']>0)==d['depth']['fish_proposed_finite_coins']==119275)
check('entry bridge divides by medal yield',all(eq(z['cash_per_medal'],z['entry_price']/z['entry_yield_medals']) for z in d['bridge']))
check('snapshot hashes match',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['source_sha256'].items()))
old=json.loads((OUT/'历史_1750/数值模型.json').read_text(encoding='utf-8'));new=json.loads((ROOT/'收口_20261109/按老虎机重组_1749/数值模型.json').read_text(encoding='utf-8'))
new.pop('shop_uniform',None)
check('old model unmodified except new section',new.pop('shop_benchmark')==d and old==new)
source=OUT/'兑换商店三方对标_审稿.html';soup=BeautifulSoup(source.read_text(encoding='utf-8'),'html.parser')
check('standalone data exact',json.loads(soup.select_one('#three-way-data').text)==d)
main=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('comparison before shelf',main.index('### 兑换商店三方对标')<main.index('### 现有材料及外观货架'))
errors=[];external=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.evaluate('scrollTo(0,0)')
        check(str(width)+' body fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        for key,label in [('top',None),('anomalies','哪些地方离谱'),('proposal','方案A备选价与限购')]:
            if label:page.get_by_role('heading',name=label,exact=False).scroll_into_view_if_needed()
            target=OUT/(str(width)+'_'+key+'.png');page.screenshot(path=str(target));shots.append(str(target))
    check('all table cells nonempty',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())'))
    isolated=OUT/'isolated.html';shutil.copy2(source,isolated);page.goto(isolated.as_uri(),wait_until='load')
    check('isolated full report renders',page.locator('tbody tr').count()>=45 and page.get_by_role('heading',name='兑换商店三方对标',exact=True).count()==1)
    check('self contained no external errors',not errors and not external and not soup.select('img[src],script[src],link[href]'))
    browser.close()
result={'main_html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest(),'standalone_html_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checks':checks,'passed':all(x['passed'] for x in checks),'screenshots':shots}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots),'main_sha256':result['main_html_sha256'],'standalone_sha256':result['standalone_html_sha256']},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
