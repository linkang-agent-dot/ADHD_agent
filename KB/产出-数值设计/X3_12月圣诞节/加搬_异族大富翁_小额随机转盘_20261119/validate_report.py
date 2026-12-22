"""Focused source cross-check and fresh headless rendering of the final report."""
import json,hashlib,re,shutil
from decimal import Decimal
from pathlib import Path
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).parent; EV=ROOT/'evidence'
PAGE=ROOT/'圣诞加搬两项_源现状摸底_20261119.html'
checks=[]
def check(name,ok,detail=''):
    checks.append({'name':name,'pass':bool(ok),'detail':detail})
    if not ok:raise AssertionError(name+': '+str(detail))
def load(name):return json.loads((EV/name).read_text(encoding='utf-8'))
p=load('p2_rows.json'); d=load('p2_deep_rows.json'); v=load('computed_values.json'); old=load('p2_legacy_rows.json'); x=load('x3_rows.json')
check('legacy mounted bosses',len(old['activity_monopoly_monster'])==20)
check('current mounted bosses',len(p['activity_monopoly_monster'])==80)
check('current positive boss weights',sum(int(r['A_INT_weight'])>0 for r in p['activity_monopoly_monster'])==40)
check('legacy and current board 28',len(old['activity_monopoly_gacha_reward'])==len(d['activity_monopoly_gacha_reward'])==28)
check('legacy/current UI templates',old['activity_config'][0]['A_INT_ui_template']=='21191420' and next(r for r in p['activity_config'] if r['A_INT_id']=='21127704')['A_INT_ui_template']=='21191704')
old_template=next(r for r in old['activity_ui_template'] if r['A_INT_id']=='21191420')
check('alien template to actual module',21201567 in json.loads(old_template['A_ARR_modules']))
actual_module=next(r for r in p['activity_ui_module'] if r['A_INT_id']=='21201567')
check('alien module identity',actual_module['C_STR_constant']=='MonsterMonopolyModule' and actual_module['S_INT_proto_module']=='21380168')
meta=(EV/'p2/client/Assets/P2/Res/UI/Prefab/Activity/Module/21201567.prefab.meta').read_text(encoding='utf-8')
check('alien prefab GUID', '8751cc21a81cf744a8e70ff1935dd740' in meta)
binding=(EV/'p2_prefab_binding.txt').read_text(encoding='utf-8')
check('correct input in binding report','21201567.prefab' in binding and '21201570.prefab' not in binding)
check('30 cash packages and 5x6 tabs',len(v['small'])==30 and all(sum(r['tab']==t for r in v['small'])==6 for t in range(5)))
prices=[Decimal('1.99'),Decimal('4.99'),Decimal('9.99'),Decimal('14.99'),Decimal('19.99'),Decimal('24.99')]
for tab in range(5):
    rr=[r for r in v['small'] if r['tab']==tab]
    check('tab price ladder '+str(tab),[Decimal(r['price']) for r in rr]==prices)
    for r in rr:
        raw=next(z for z in d['activity_drop'] if z['A_INT_id']==r['drop'])
        args=json.loads(raw['A_MAP_drop'])['args']; sw=sum(a['wgt'] for a in args)
        ev=sum(a['wgt']*a['num']/sw for a in args)
        check('drop EV '+r['drop'],abs(ev-r['random_ev'])<1e-9)
        expect=[20,40,30,7,3] if tab==4 else [9500,299,150,50,1]
        check('source weights '+r['drop'],[a['wgt'] for a in args]==expect)
check('cash totals',sum(prices)==Decimal('76.94') and sum(Decimal(r['price']) for r in v['small'])==Decimal('384.70'))
check('source 2013 templates exact',sorted(int(r['template']) for r in v['small'])==list(range(2013500203,2013500233)))
check('source2011 configs exact',sorted(int(r['iap']) for r in v['small'])==list(range(2011400015,2011400045)))
check('X3 price24.99 gap',bool(x['Pack__PackPrice']) and not any(r.get('Dollar')=='2499' for r in x['Pack__PackPrice']))
for r in v['dice']:
    args=json.loads(next(a for a in d['activity_drop'] if a['A_INT_id']==r['drop'])['A_MAP_drop'])['args']
    check('dice weights '+r['drop'],sum(a['wgt'] for a in args)==396)
    check('dice EV '+r['drop'],abs(sum(a['wgt']*a['num'] for a in args)/396-r['ev'])<1e-9)
check('estimate arithmetic',sum([3,4,7,3])==17 and sum([4,6,10,5])==25 and sum([.5,1.5,3,1])==6 and sum([1,2,4,2])==9)

class Markup(HTMLParser):
    def __init__(self):super().__init__();self.ids=set();self.links=[];self.imgs=[];self.externals=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='img':self.imgs.append(a.get('src',''))
        if tag in ['script','link','iframe'] and (a.get('src') or a.get('href')):self.externals.append(a.get('src') or a.get('href'))
html=PAGE.read_text(encoding='utf-8'); parser=Markup();parser.feed(html)
check('no template residue','@@' not in html)
check('self-contained resources',not parser.externals and all(src.startswith('data:image/') for src in parser.imgs),'no images requested; all styling inline')
for link in parser.links:
    if link.startswith('#'):check('anchor '+link,link[1:] in parser.ids)
    elif not re.match(r'https?://',link):check('artifact link '+link,(ROOT/link).exists())
for path in ROOT.glob('*.md'):
    check('no unfilled template '+path.name,not re.search(r'<(?:案名|源项目|…)>',path.read_text(encoding='utf-8')))

isolated=EV/'isolated';isolated.mkdir(exist_ok=True)
isopage=isolated/PAGE.name;shutil.copyfile(PAGE,isopage)
render=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for name,width,height in [('desktop',1440,1100),('mobile',390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
        errors=[];page.on('pageerror',lambda err: errors.append(str(err)))
        page.goto(PAGE.as_uri(),wait_until='load')
        page.screenshot(path=str(EV/f'html_{name}.png'),full_page=True)
        dims=page.evaluate('({w:document.documentElement.clientWidth, sw:document.documentElement.scrollWidth, bodyFont:getComputedStyle(document.body).fontSize, h:document.documentElement.scrollHeight})')
        check(name+' no page horizontal overflow',dims['sw']<=dims['w']+1,dims)
        check(name+' readable body font',int(dims['bodyFont'].replace('px',''))>=16)
        check(name+' no JS errors',not errors,errors)
        page.locator('summary').nth(1).click()
        check(name+' source details open',page.locator('details').nth(1).get_attribute('open') is not None)
        page.locator('summary').nth(1).click()
        page.locator('nav a[href="#decisions"]').click()
        check(name+' navigation anchor',page.evaluate('location.hash')=='#decisions')
        page.goto(isopage.as_uri(),wait_until='load')
        check(name+' isolated core renders',page.locator('h1').inner_text().startswith('圣诞加搬两项') and page.locator('table').count()==6)
        render.append({'viewport':name,'dimensions':dims,'screenshot':str(EV/f'html_{name}.png'),'final_source_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'isolated_core':'pass','details_and_anchor':'pass'})
        page.close()
    browser.close()
report={'scope':'source report; not game runtime acceptance','checks':checks,'passed':sum(c['pass'] for c in checks),'failed':sum(not c['pass'] for c in checks),'renders':render}
(EV/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':report['passed'],'failed':report['failed'],'renders':render},ensure_ascii=False,indent=2))
