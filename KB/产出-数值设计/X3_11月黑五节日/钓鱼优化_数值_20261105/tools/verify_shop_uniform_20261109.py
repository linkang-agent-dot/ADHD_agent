"""17:53单位收益/共同价本专项及独立页渲染；不动游戏仓。"""
from pathlib import Path
import json,math,hashlib,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/单位收益统一价_1753'
d=json.loads((OUT/'统一价模型.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8)
b=d['box_known_basket'];p=d['proposals'];r=d['result']
check('11 known finite box rows',len(b)==11 and all(z['limit']>0 for z in b))
check('box basket sums independently',eq(sum(z['stock_goods_usd'] for z in b),5131.4) and eq(sum(z['stock_cost_usd'] for z in b),3304.704) and eq(d['target_roi'],5131.4/3304.704))
check('one target USD value per fish coin',eq(d['target_usd_per_fish_coin'],d['coin_usd']*d['target_roi']))
check('23 rows and 15 priced materials',len(p)==23 and sum(z['usd_per_coin'] is not None for z in p)==15)
check('integer prices round nearest target',all(z['price']==math.floor(z['goods_usd']/d['target_usd_per_fish_coin']+.5) for z in p if z['usd_per_coin'] is not None))
check('each priced row within 10 percent',all(abs(z['roi_vs_target']-1)<=.1 for z in p if z['roi_vs_target'] is not None))
check('known stock ROI and finite depth',eq(r['priced_value_usd'],2680.17636) and r['priced_coins']==53042 and r['whole_finite_coins_including_unpriced_confirmed']==62402 and eq(r['priced_roi'],2680.17636/(53042*.03264)))
check('stock ROI aligns box aggregate',abs(r['priced_roi_vs_box']-1)<=.1)
check('fixed reference explicitly marked',d['valuation_mode']=='fixed_current_coin_reference_for_candidate_comparison_not_rebased')
check('new metal rebase ROI returns about one',eq(d['rebased_metal_coin_usd'],40.8/805) and eq(d['rebased_stock_roi'],r['priced_value_usd']/(r['priced_coins']*(40.8/805))) and abs(d['rebased_stock_roi']-1)<.01)
check('unknown five old slots not invented',{z['row'] for z in p if z['price'] is None}=={850104,850105,850115,850116,850123})
check('no unlimited uniform material',all(z['limit']>0 for z in p if z['price'] is not None))
check('hour speed budgets 20 each',all(z['limit']==20 and z['price']==32 for z in p if z['item'] in ['11004','11024']))
check('token source counts 130 105 plus collection30',r['store_tokens_before']==130 and r['store_tokens_after']==105 and r['box_store_tokens']==105 and r['collection_tokens']==30)
check('approved unpriced items retained',[(z['price'],z['limit']) for z in p[-3:]]==[(320,3),(800,7),(2800,1)])
check('source hashes',all(hashlib.sha256(Path(a).read_bytes()).hexdigest()==h for a,h in d['source_sha256'].items()))
old=json.loads((OUT/'历史_1752/数值模型.json').read_text(encoding='utf-8'));new=json.loads((ROOT/'收口_20261109/按老虎机重组_1749/数值模型.json').read_text(encoding='utf-8'))
check('only new uniform model added',new.pop('shop_uniform')==d and old==new)
text=(OUT/'单位收益统一价_审稿.md').read_text(encoding='utf-8')
check('corrections and scope explicit',all(s in text for s in ['9.6/12.8','合计105','51031/51035','52003','11个已核价档','不声称完整商店未知效用']))
source=OUT/'单位收益统一价_审稿.html';errors=[];external=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    check('embedded data exact',json.loads(page.locator('#uniform-data').text_content())==d)
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
        for key,label in [('top',None),('plan','方案B（本轮推荐）')]:
            if label:page.get_by_role('heading',name=label,exact=False).scroll_into_view_if_needed()
            else:page.evaluate('scrollTo(0,0)')
            check(str(width)+' '+key+' body width',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            target=OUT/f'{width}_{key}.png';page.screenshot(path=str(target));shots.append(str(target))
        page.evaluate('scrollTo(0,document.body.scrollHeight)');target=OUT/f'{width}_result.png';page.screenshot(path=str(target));shots.append(str(target))
    check('23 candidate rows and 11 reference rows render',page.locator('table').nth(1).locator('tbody tr').count()==11 and page.locator('table').nth(2).locator('tbody tr').count()==23)
    check('no empty table cells',page.locator('th,td').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())'))
    isolated=OUT/'isolated.html';shutil.copy2(source,isolated);page.goto(isolated.as_uri(),wait_until='load')
    check('isolated self-contained',page.locator('table').count()==3 and not errors and not external)
    browser.close()
result={'main_html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest(),'html_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checks':checks,'passed':all(z['passed'] for z in checks),'screenshots':shots}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'main_html_sha256':result['main_html_sha256'],'standalone_sha256':result['html_sha256']},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
