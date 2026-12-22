"""17:54商店复制、独立轨迹、同预算/美元和当前单文件验收。"""
from pathlib import Path
import json,hashlib,math,shutil
import numpy as np
from playwright.sync_api import sync_playwright
from fishing_experience_20261109 import inputs,run
from fishing_box_reference_20261109 import reference,table

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/同店同币反推_1754'
d=json.loads((OUT/'对齐模型.json').read_text(encoding='utf-8'));meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));a=np.load(OUT/'轨迹总账.npz');checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
def eq(x,y):return math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-8)
source=ROOT/'正式值_给98_20261109.html'
check('current HTML source SHA',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
check('16 base 3 specific and .048 coin',len(d['shop_base'])==16 and len(d['shop_specific'])==3 and d['coin_usd']==.048)
base=[z for z in table('ActvExchange__ActvExchange.tsv') if z['ContentID']=='1357']
check('base15 exact item qty price limit',all((z['item'],z['quantity'],z['price'],z['limit'])==(r['ChangeItem'],int(r['ChangeItemNum']),int(r['NeedItemNum']),int(r['Limit'])) for z,r in zip(d['shop_base'][:15],base)))
check('minute sink is unlimited one for one',d['shop_base'][-1]['item']=='11001' and d['shop_base'][-1]['price']==d['shop_base'][-1]['quantity']==1 and d['shop_base'][-1]['limit']==0)
check('finite depth excludes infinite',sum(z['price']*z['limit'] for z in d['shop_base']+d['shop_specific'] if z['limit']>0)==d['finite_depth']==133398)
p=d['proposal'];coins=np.array([z['new_coin'] for z in p['pack_coin']]);gates=np.array(p['collection_gates']);gr=np.array(p['collection_coin'])
check('target50/50 all qualities',p['target_hit_coin_before_rod']*3==p['target_complete_coin_before_rod']==3 and p['target_round_coin']==6)
check('free BP by level sum and no D1 preclaim',len(p['free_bp_by_level'])==20 and sum(p['free_bp_by_level'])==p['free_bp_total_coin']==23)
check('nondecreasing collection rewards',all(x<=y for x,y in zip(gr,gr[1:])))
check('same price supply same coin',all(len({z['new_coin'] for z in p['pack_coin'][12:] if z['cents']==price})==1 for price in {z['cents'] for z in p['pack_coin'][12:]}))
check('fit and validation seeds distinct',d['validation_seed'] not in [d['train_seed'],20261155,20261156] and d['train_players_per_fixed_case']==512 and d['players_per_case']==2048)
_,_,_,_,args=inputs()
old=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
for key,z in d['cases'].items():
    stats=a[key+'_stats'];wallet=a[key+'_coins'];purchases=a[key+'_purchases'][:,-1,:];unique=a[key+'_unique'][:,-1]
    calc=stats[:,2]+p['free_bp_total_coin']+purchases@coins+(unique[:,None]>=gates)@gr
    check(key+' exact source wallet no double count',np.array_equal(calc,wallet) and eq(wallet.mean(),z['coin']))
    check(key+' independent trace size/cash',stats.shape==(2048,23) and eq(stats[:,0].mean()/100,z['cash']))
    ref=reference(round(z['cash']*100));check(key+' full reference whitelist',ref==z['reference'])
    if z['per_usd_ratio'] is not None:check(key+' representative per USD within5 percent',abs(z['per_usd_ratio']-1)<.05 and eq(z['coins_per_usd'],z['coin']/z['cash']))
    else:check('free期末总币 within5 percent',abs(z['same_budget_coin_ratio']-1)<.05)
    if key!='optimal':
        c=old['cases'][key]
        before=run(64,d['validation_seed'],np.array(c['policy'],np.int64),0,*args,budget_cents=c['cap'],purchase_quota=np.array(c['purchase_quota'],np.int64))[0]
        fields=[0,1,6,7,15,16,17,22]
        check(key+' underlying fishing schedule unchanged',np.array_equal(before[:,fields],stats[:64,fields]))
check('source hashes current',all(hashlib.sha256(Path(x).read_bytes()).hexdigest()==h for x,h in d['source_sha256'].items()))
text=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('nonaligned paths and code boundary explicit',all(s in text for s in ['仍未闭合的购买组合','不是只有改Reward整数','未齐；不作为正式投放依据','不是每','BP130114/130115']))
errors=[];external=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    check('model embedded exact',json.loads(page.locator('#copy-medal-model').text_content())==d)
    check('four panels/default shop',page.locator('[role=tab]').count()==4 and page.locator('#panel-shop').is_visible())
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
        for key in meta['panels']:
            page.locator('#tab-'+key).click();page.locator('#panel-'+key).evaluate('(e)=>scrollTo(0,e.offsetTop-75)')
            check(f'{width} {key} one visible',page.locator('[role=tabpanel]:visible').count()==1 and page.locator('#panel-'+key).is_visible())
            check(f'{width} {key} body fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            target=OUT/f'{width}_{key}.png';page.screenshot(path=str(target));shots.append(str(target))
        page.locator('#tab-shop').focus();page.keyboard.press('End');check(str(width)+' End',page.locator('#panel-scope').is_visible());page.keyboard.press('Home');page.keyboard.press('ArrowRight');check(str(width)+' arrow',page.locator('#panel-emission').is_visible())
    page.emulate_media(media='print');check('print all panels',page.locator('[role=tabpanel]:visible').count()==4);page.emulate_media(media='screen')
    isolated=OUT/'isolated.html';shutil.copy2(source,isolated);page.goto(isolated.as_uri()+'#paths',wait_until='load')
    check('isolated self-contained deep link',page.locator('#panel-paths').is_visible())
    check('no empty table cells',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())'))
    check('no external errors',not errors and not external)
    browser.close()
result={'html_sha256':meta['html_sha256'],'checks':checks,'passed':all(z['passed'] for z in checks),'screenshots':shots}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
