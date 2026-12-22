"""Fresh static evidence + desktop/mobile/isolated report checks."""
import json,hashlib,re,shutil
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent;PAGE=ROOT.parent/'俱乐部互动_皮肤资源盘点_20261119.html';I=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'));D={b:json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']};checks=[]
def c(n,v,d=None):
 checks.append({'name':n,'pass':bool(v),'detail':d})
 if not v:raise AssertionError(n+': '+str(d))
c('all200 counted 144+56',I['hero_skin_rows']==200 and len(I['outfits'])==144 and len(I['base'])==56)
c('main1/141/2',I['counts_outfits']=={'none':2,'partial':141,'full':1})
c('none exact two',[r['id'] for r in I['outfits'] if r['status']=='none']==['103603','101705'])
c('all9+mask142',I['basic_complete_outfits']==142 and sum(r['mask']['exists'] and r['audit']['mask']['exists'] for r in I['outfits'])==142)
c('12 two-layer capable',len(I['legacy_two_layers_ready'])==12)
c('all source rows unique',len({r['id'] for r in I['outfits']+I['base']})==200)
c('branch data same',not I['differences'])
c('no same-bits base substitute',json.loads((ROOT/'same_bytes_as_base.json').read_text(encoding='utf-8'))==[])
for b,j in D.items():
 c(b+' DK75 registered/mapped/build ready',len(j['used_dks'])==75 and all(v['ok'] and (v['const'] or v['whitelist']) for v in j['used_dks'].values()))
 c(b+' collection covered',all(j['rules'].values()))
 c(b+' no missing club dialogue',all(not r['talk_missing'] and r['effective_interact'] for r in j['skins']))
 r=next(r for r in j['skins'] if r['id']=='102004');q=r['layers']['whisper']['qte'];c(b+' amina sample full',r['status']=='full' and q['complete'] and len(q['voices'])==25 and len(q['audio'])==3 and all(p['exists'] for p in q['localized_movies'].values()))
 c(b+' true blackgold distinct',next(r for r in j['skins'] if r['id']=='103405')['quality']=='黑金' and next(r for r in j['skins'] if r['id']=='103603')['quality']=='史诗')
 unlock=json.loads((ROOT/'unlock_items_check.json').read_text(encoding='utf-8'))[b];c(b+' unlock12 valid',len(unlock['tokens'])==12 and not unlock['bad_tokens'])
 rule=json.loads((ROOT/'runtime_build_evidence.json').read_text(encoding='utf-8'))[b];c(b+' QTE whitelist70',rule['qte_validator_files']==70 and not rule['qte_whitelist_missing'])
s=BeautifulSoup(PAGE.read_text(encoding='utf-8'),'html.parser');c('no external resources',not s.select('script[src],link[href],iframe[src]') and all(v.get('src','').startswith('data:image/') for v in s.select('img')))
c('primary headline explicit scope','共144款换装皮肤' in s.select_one('.headline').get_text() and '齐全1 / 部分141 / 没有2' in s.select_one('.headline').get_text())
c('141 partial rows',len(s.select('.skin-row'))==141)
c('all200 matrices',len([x for x in s.select('[id]') if re.fullmatch('skin-\d+',x['id'])])==200)
c('every matrix has each 9 pose and layer entries',all(len(s.select_one('#skin-'+r['id']).select('tbody tr'))>=26 for r in I['outfits']+I['base']))
c('no duplicate anchors',len([x['id'] for x in s.select('[id]')])==len({x['id'] for x in s.select('[id]')}))
c('not declaring live deployment','不是iGame已经开服的证明' in s.get_text() and '未操作Unity' in s.get_text())
iso=ROOT/'isolated';iso.mkdir(exist_ok=True);iso_page=iso/PAGE.name;shutil.copyfile(PAGE,iso_page);renders=[]
with sync_playwright() as pw:
 br=pw.chromium.launch(headless=True)
 for tag,w,h in [('desktop',1440,1000),('mobile',390,844)]:
  p=br.new_page(viewport={'width':w,'height':h});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(PAGE.as_uri(),wait_until='load');p.screenshot(path=str(ROOT/('report_'+tag+'.png')),full_page=True);dim=p.evaluate('({w:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight})');c(tag+' no outer overflow',dim['w']==dim['sw'],dim);c(tag+' no JS errors',not errors,errors)
  p.locator('#search').fill('104704');c(tag+' search finds exact one',p.locator('.skin-row:visible').count()==1);p.locator('#search').fill('');p.get_by_role('button',name='已有两层',exact=True).click();c(tag+' legacy filter11partial',p.locator('.skin-row:visible').count()==11);p.get_by_role('button',name='全部141',exact=True).click()
  p.locator('#none .gap').first.get_by_role('button').click();c(tag+' detail opens',p.locator('#detail-group').get_attribute('open') is not None and p.locator('#skin-103603').get_attribute('open') is not None)
  p.goto(iso_page.as_uri(),wait_until='load');c(tag+' isolated fully renders',p.locator('.headline').inner_text().startswith('共144款换装皮肤') and p.locator('.skin-row').count()==141);p.screenshot(path=str(ROOT/('isolated_'+tag+'.png')),full_page=False);renders.append({'viewport':tag,'dimensions':dim});p.close()
 br.close()
result={'checks':checks,'passed':len(checks),'failed':0,'html_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'renders':renders};(ROOT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':len(checks),'renders':renders,'sha':result['html_sha256']},ensure_ascii=False))
