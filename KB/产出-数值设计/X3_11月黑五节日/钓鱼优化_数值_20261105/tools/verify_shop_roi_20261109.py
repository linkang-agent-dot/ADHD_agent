"""货架的价值/成本/ROI专项校验，不重跑玩法或轨迹。"""
from pathlib import Path
import json,math,hashlib
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/货架ROI_1750'
d=json.loads((OUT/'货架ROI.json').read_text(encoding='utf-8'))
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9)
check('23 slots and no zero costs',len(d['rows'])==23 and all(z['cost_usd']>0 for z in d['rows']))
check('value cost ROI single basis',all(eq(z['cost_usd'],z['coins']*d['coin_usd']) and (z['goods_usd'] is None and z['roi'] is None or z['goods_usd'] is not None and eq(z['roi'],z['goods_usd']/z['cost_usd'])) for z in d['rows']))
check('peer ROI same formula',all(eq(p['cost_usd'],p['medals']*.048) and (p['goods_usd'] is None and p['roi'] is None or p['goods_usd'] is not None and eq(p['roi'],p['goods_usd']/p['cost_usd'])) for z in d['rows'] for p in z['peers']))
by={z['item']:z for z in d['rows'] if z['item']}
check('Text actual names resolved',all(not z['name'].startswith(('Text_','TXT_','道具920')) for z in d['rows']) and by['9201082']['name']==by['9201036']['name']=='深海成长礼包')
small=by['9201082'];large=by['9201036']
check('small fixed 5-item contents',len(small['components'])==5 and eq(small['goods_usd'],1.2+2*2+7*.6+221*.8+766666*.00006))
check('large 9-item partial not zero unknown',len(large['components'])==9 and set(large['unknown_items'])=={'160110','55000'} and large['roi'] is None and eq(large['known_partial_usd'],70+6*10+15*1.2+29*2+88*.6+2941*.8+2671111*.00006))
check('100k items distinct and cost exact',by['81195']['coins']==large['coins']==100000 and eq(large['cost_usd'],3264))
check('frozen source hashes',all(Path(p).exists() and hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['source_sha256'].items()))
old=json.loads((OUT/'历史_1749/数值模型.json').read_text(encoding='utf-8'))
new=json.loads((ROOT/'收口_20261109/按老虎机重组_1749/数值模型.json').read_text(encoding='utf-8'))
new.pop('shop_benchmark',None)
new.pop('shop_uniform',None)
check('existing numerical model untouched',new.pop('shop_roi')==d and new==old)
soup=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
shop=soup.select_one('#panel-handoff table.shop-roi-table')
check('8 columns 23 product rows',len(shop.select('thead th'))==8 and len(shop.select('tbody tr'))==23)
check('shelf no cash route estimates',all(x not in shop.get_text() for x in ['最优/一般期望美元','兑1份','待接入','名称未核']))
check('independent exchange names and use explicit',all(x in soup.select_one('#panel-handoff').get_text() for x in ['永久岛屿皮肤','固定九项材料','结论1','结论2','结论3']))
result={'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest(),'checks':checks,'passed':all(z['passed'] for z in checks)}
(OUT/'货架核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
