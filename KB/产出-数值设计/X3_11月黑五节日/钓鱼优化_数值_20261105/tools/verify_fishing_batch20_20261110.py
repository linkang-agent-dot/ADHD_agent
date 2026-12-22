"""Check the priority comparison against frozen results and final HTML."""
from pathlib import Path
import json,hashlib
import numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿20条对比_2039';d=json.loads((OUT/'20条对比模型.json').read_text(encoding='utf-8'));raw=json.loads(Path(d['source_batch_path']).read_text(encoding='utf-8'));checks=[];shots=[]
def ck(n,v):checks.append(dict(name=n,passed=bool(v)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ck('frozen batch source',sha(Path(d['source_batch_path']))==d['source_batch_sha256']);ck('coin and cost fixed',d['coin_usd']==.048 and d['gross_bait_cost_usd']==.1996 and not d['configuration_written'])
for row in d['rows']:
 src=raw[str(row['level'])+'|'+('单条' if row['mode']=='自动逐条' else row['mode'])];ck(str(row['level'])+row['mode']+' sourced',row['point']==src['point'] and row['base']==src['hit'] and row['complete']==src['comp'] and np.isclose(row['total'],sum(src[k] for k in ['point','hit','comp'])) and np.isclose(row['usd'],row['total']*.048) and np.isclose(row['return_ratio'],row['usd']/.1996))
for level in [1,8]:
 a={x['mode']:x for x in d['actual_rod_rows'] if x['level']==level};condition=a['×20']['total']>a['×10']['total'] and a['×20']['total']>=a['单条']['total'];ck(str(level)+' actual tiers decision nuance',condition==(level==8) and a['自动逐条']['total']>a['×20']['total'])
ck('single auto exactly share x1 data',all({k:x[k] for k in ['point','base','complete','total']}=={k:next(t for t in d['rows'] if t['level']==x['level'] and t['mode']=='单条')[k] for k in ['point','base','complete','total']} for x in d['rows'] if x['mode']=='自动逐条'))
meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));p=OUT/'最高竿20条对比_单文件.html';errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1300 if width==1440 else 1100});page.goto(p.as_uri());ck(str(width)+' embedded and fits',json.loads(page.locator('#batch20-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));ck(str(width)+' exact12 rows per table',page.locator('table').count()==2 and all(t.locator('tr').count()==13 for t in page.locator('table').all()));shot=OUT/f'{width}_同倍率对比.png';page.screenshot(path=str(shot));shots.append(str(shot));page.locator('h2').filter(has_text='再看').evaluate('(e)=>scrollTo(0,e.offsetTop-20)');shot=OUT/f'{width}_实际权益对比.png';page.screenshot(path=str(shot));shots.append(str(shot))
 browser.close()
ck('no JS/external',not errors and not external);ck('actual final hashes',sha(p)==meta['html_sha256'] and sha(OUT/'20条对比模型.json')==meta['model_sha256']);ck('chosen auto main unchanged',sha(ROOT/'正式值_给98_20261109.html')==meta['existing_auto_main_sha256_unchanged']=='8668fb0c92879015910fd8284bc2236b7de8c8cedadf0b22bc16ae5b70a42bac')
result=dict(passed=all(x['passed'] for x in checks),checks=checks,screenshots=shots,html_sha256=sha(p),model_sha256=sha(OUT/'20条对比模型.json'));(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
