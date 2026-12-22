"""Fresh evidence consistency and headless HTML validation; no game/client actions."""
import json,hashlib,shutil,re
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from snapshot import ROOT,PINS
OUT=ROOT.parent;PAGE=OUT/'钓鱼资源到位扫描_20261119.html';checks=[]
def check(n,v,detail=None):
 checks.append({'name':n,'pass':bool(v),'detail':detail})
 if not v:raise AssertionError(n+':'+str(detail))
I=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'));D={b:json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']}
check('inventory arithmetic',len(I['items'])==43 and I['counts']=={'ready':33,'partial':10})
check('25 exact skin checklist items',all(x['source'].startswith('皮肤HTML表1行') for x in I['items'][:25]))
check('no ungrounded asset groups',all(r['dks'] or r['paths'] or r['source'] for r in I['items']))
check('25 audio clips',len(I['items'][36]['dks'])==25)
for b,j in D.items():
 check(b+' pinned',j['sha']==PINS[b])
 check(b+' 233 DK registered and mapped',len(j['dks'])==233 and all(x['ok'] for x in j['dks'].values()))
 check(b+' 103 direct path files',len(j['direct_paths'])==103 and all(x['exists'] for x in j['direct_paths'].values()))
 cfgused={k:v for k,v in j['dk_references'].items() if any('__' in s and not s.startswith('client/') for s in v)}
 check(b+' config DK whitelist',all(j['dks'][k]['whitelist'] for k in cfgused),[k for k in cfgused if not j['dks'][k]['whitelist']])
 bad={k:v for k,v in j['i18n']['checks'].items() if v['missing_languages']}
 check(b+' 25 untranslated records / 29 keys',len(bad)==29 and len({v['alias_group'] for v in bad.values()})==25)
 check(b+' missing only 15 non-CN languages',all(len(v['missing_languages'])==15 and 'cn' not in v['missing_languages'] for v in bad.values()))
 dep=json.loads((ROOT/('dependencies_'+b+'.json')).read_text(encoding='utf-8'))
 check(b+' serialized missing refs',len(dep['unresolved'])==3 and len(dep['files'])==779)
check('DK resource blobs equal across branches',all([x['blob'] for x in v['paths']]==[x['blob'] for x in D['audit']['dks'][k]['paths']] for k,v in D['df']['dks'].items()))
t=PAGE.read_text(encoding='utf-8');s=BeautifulSoup(t,'html.parser')
check('self-contained assets',not s.select('script[src],link[href],iframe[src]') and all(x.get('src','').startswith('data:image/') for x in s.select('img')))
tables=s.select('table')
check('source detail row coverage',len(tables[1].select('tbody tr'))==25 and len(tables[2].select('tbody tr'))==18 and len(tables[5].select('tbody tr'))==233 and len(tables[6].select('tbody tr'))==103 and len(tables[7].select('tbody tr'))==20)
check('headline and business recommendation','到位 33 / 部分 10 / 缺 0' in s.get_text() and '11-25' in s.get_text() and '可调' in s.get_text())
iso=ROOT/'isolated';iso.mkdir(exist_ok=True);isopage=iso/PAGE.name;shutil.copyfile(PAGE,isopage);renders=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for tag,w,h in [('desktop',1440,1000),('mobile',390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(PAGE.as_uri(),wait_until='load');page.screenshot(path=str(ROOT/('report_'+tag+'.png')),full_page=True)
  dims=page.evaluate('({w:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight})');check(tag+' page fits',dims['sw']<=dims['w']+1,dims);check(tag+' no page errors',not errors,errors)
  closed=page.locator('details').nth(3);closed.locator('summary').click();check(tag+' DK table opens',closed.get_attribute('open') is not None);closed.locator('summary').click();page.locator('a[href="#translation"]').click();check(tag+' navigation',page.evaluate('location.hash')=='#translation')
  page.goto(isopage.as_uri(),wait_until='load');check(tag+' isolated renders',page.locator('h1').inner_text()=='钓鱼资源到位扫描' and '33' in page.locator('.headline').inner_text());page.screenshot(path=str(ROOT/('isolated_'+tag+'.png')),full_page=False);page.close();renders.append({'viewport':tag,'dimensions':dims})
 browser.close()
report={'checks':checks,'passed':len(checks),'failed':0,'html_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'renders':renders};(ROOT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':len(checks),'renders':renders},ensure_ascii=False))
