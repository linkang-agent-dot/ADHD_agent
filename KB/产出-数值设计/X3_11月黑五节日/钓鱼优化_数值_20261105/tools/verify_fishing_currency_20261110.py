"""Verify active numerical anchor without rewriting frozen simulations."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109';checks=[];fields=[];shots=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
names=['基础表统一重算_1846/基础表统一模型.json','活跃拼图_2001/活跃拼图模型.json','每日礼包_活跃增强_2001/温和20/每日礼包模型.json','每日礼包_案例换皮_2001/换皮源与ID查重.json']
names.append('基础表统一重算_1846/基础表输入.json')
def walk(x,path):
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ['coin_usd','medal_usd','material_reference_coin_usd']:fields.append({'path':path+'.'+k,'value':v});check(path+'.'+k,v==.048)
   elif isinstance(v,(dict,list)):walk(v,path+'.'+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):
   if isinstance(v,(dict,list)):walk(v,path+'.'+str(i))
for n in names:walk(json.loads((OUT/n).read_text(encoding='utf-8')),n)
ref=ROOT.parent/'第3包_20261030/接手_20261105/数值配置_v1_1502/数值配置_v1说明.md';text=ref.read_text(encoding='utf-8')
check('medal source formula not old fishing shop',all(s in text for s in ['600÷25＝24钻/勋章','135710','3791010','25枚勋章、限100份']))
check('basis .048 exactly unchanged',600/25/500==.048 and len(fields)==7)
policy=json.loads((OUT/'ACTIVE_NUMERIC_POLICY.json').read_text(encoding='utf-8'));check('active marker',policy['coin_usd']==.048 and policy['coin_gems']==24)
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8');check('current doc rejects old anchor explicitly','撤销$0.03264/鱼币' in md and '拿旧店定币价再评新店会形成循环论证' in md)
path=ROOT/'正式值_给98_20261109.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page()
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(path.as_uri()+'#basis');panel=page.locator('#panel-basis');check(str(width)+' first page currency note and source visible',panel.locator('h3').first.is_visible() and '1鱼币＝1福箱／老虎机兑换勋章＝24钻＝$0.048' in panel.inner_text() and page.locator('a',has_text='老虎机数值配置说明').get_attribute('href')==ref.with_suffix('.html').as_uri());check(str(width)+' fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.evaluate('scrollTo(0,document.querySelector("#panel-basis").offsetTop-70)');shot=OUT/f'鱼币口径_2003_{width}.png';page.screenshot(path=str(shot));shots.append(str(shot))
 browser.close()
result={'passed':all(c['passed'] for c in checks),'checks':checks,'fields':fields,'reference_path':str(ref),'reference_sha256':hashlib.sha256(ref.read_bytes()).hexdigest(),'html_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'screenshots':shots,'simulations_recomputed':False};(OUT/'鱼币单价_核对_2003.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'fields':len(fields),'failed':[c for c in checks if not c['passed']]},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
