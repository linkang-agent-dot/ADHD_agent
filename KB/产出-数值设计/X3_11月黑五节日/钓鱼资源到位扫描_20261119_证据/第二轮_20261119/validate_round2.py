"""Round 2 report/draft evidence validation and fresh headless rendering."""
import json,re,hashlib,shutil,sys
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R2=Path(__file__).parent;ROOT=R2.parent;PAGE=ROOT.parent/'钓鱼资源到位扫描_20261119.html';checks=[]
def c(n,v,d=None):
 checks.append({'name':n,'pass':bool(v),'detail':d})
 if not v:raise AssertionError(n+': '+str(d))
D=json.loads((R2/'decisions.json').read_text(encoding='utf-8'));T=json.loads((R2/'钓鱼_25条文案_15语翻译草稿_待审_20261119.json').read_text(encoding='utf-8'));P=json.loads((R2/'packaging_and_literals.json').read_text(encoding='utf-8'));S=json.loads((R2/'runtime_i18n_scan.json').read_text(encoding='utf-8'));R=json.loads((R2/'reward_appearance_check.json').read_text(encoding='utf-8'));source=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'))['text_missing_records']
c('decision count 2/5',len(D['must_fix'])==2 and len(D['can_ignore'])==5)
c('25 rows / 29 keys / 15 languages /375 cells',len(T['rows'])==25 and sum(len(r['keys']) for r in T['rows'])==29 and len(T['languages'])==15 and sum(len(r['translations']) for r in T['rows'])==375)
c('draft explicitly not approved',not T['approved'] and T['status']=='DRAFT_FOR_REVIEW_ONLY')
for r,(keys,v) in zip(T['rows'],source.items()):
 c('source key+cn preserved '+str(r['record']),r['keys']==keys.split('|') and r['cn']==v['cn'])
 c('all translations and uses filled '+str(r['record']),set(r['translations'])==set(T['languages']) and all(x.strip() for x in r['translations'].values()) and set(r['usages'])==set(r['keys']))
actor={'en':'Amina','sp':'Amina','fr':'Amira','id':'Amina','de':'Amira','kr':'아르미나','zh':'阿米娜','ru':'Амина','ua':'Аміна','jp':'アミナ','it':'Amina','pl':'Amina','po':'Amina','tr':'Amina','th':'อามีนา'}
c('existing hero names retained',all(name in T['rows'][16]['translations'][l] for l,name in actor.items()))
for b in ['df','audit']:
 c(b+' QTE whitelist',all(P[b]['qte_validator_whitelist'].values()))
 c(b+' source marks',all(P[b]['source_marks'][folder]['meaning']=='DOWNLOAD' for folder in ['Assets/Res/Video/HeroClubVideo','Assets/Res/Audio/HeroClubQte','Assets/Res/Video/VideoRes/FishingGame']))
 c(b+' runtime scope104 only5diagnostics',len(S[b]['files'])==104 and not S[b]['todo_i18n'] and len(S[b]['chinese_strings'])==5 and all('throw new' in r['code'] for r in S[b]['chinese_strings']))
 c(b+' reward 16 files and sprite import',len(R[b]['rows'])==16 and all(r['exists'] and r['build_key'] and (r['textureType']=='8' if r['path'].endswith('.png') else True) for r in R[b]['rows']))
 c(b+' uncovered path images unchanged',len(P[b]['uncovered'])==4)
rows=json.loads((R2/'path_image_reference_followup.json').read_text(encoding='utf-8'));c('3 unregistered standalone images vs one shared dep',all(not v['references'] for p,v in rows.items() if 'CommonNew' not in p) and len(next(v for p,v in rows.items() if 'CommonNew' in p)['references'])==3)
shader=(R2/'source/df/client/Assets/Res/Shader/Effect/FX_AddBlend_DistortionDissolve_Flow_New.shader').read_text(encoding='utf-8');c('old dissolution property unused','_DissolutionTex' not in shader and '_dissloveTex' in shader)
prt=json.loads((R2/'particle_runtime_followup.json').read_text(encoding='utf-8'));rr=[v['renderers'][0] for v in prt['prefabs'].values()];c('both renderers billboard',all(r['renderMode']==['0'] for r in rr) and rr[0]['enabled']==['0'])
text=PAGE.read_text(encoding='utf-8');soup=BeautifulSoup(text,'html.parser');c('fresh header',soup.select_one('.headline').get_text()==D['headline']);c('first round archived collapsed',not soup.select_one('#round1').has_attr('open') and len(soup.select('#round2'))==1);c('15 draft tables x25 rows',len(soup.select('#round2 details.draft'))==15 and all(len(d.select('tbody tr'))==25 for d in soup.select('#round2 details.draft')));c('29 key use rows',any(len(t.select('tbody tr'))==29 for t in soup.select('#round2 table')))
c('selfcontained',not soup.select('script[src],link[href],iframe[src]') and all(i.get('src','').startswith('data:image/') for i in soup.select('img')))
iso=R2/'isolated';iso.mkdir(exist_ok=True);iso_page=iso/PAGE.name;shutil.copyfile(PAGE,iso_page);renders=[]
with sync_playwright() as pw:
 br=pw.chromium.launch(headless=True)
 for name,w,h in [('desktop',1440,1000),('mobile',390,844)]:
  p=br.new_page(viewport={'width':w,'height':h});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(PAGE.as_uri(),wait_until='load');p.screenshot(path=str(R2/('round2_'+name+'.png')),full_page=True);dim=p.evaluate('({w:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight})');c(name+' no outer overflow',dim['w']==dim['sw'],dim);c(name+' no JS errors',not errors)
  d=p.locator('details.draft[data-lang="en"]');d.locator('summary').click();c(name+' draft review usable',d.get_attribute('open') is not None and d.locator('tbody tr').count()==25);p.locator('a[href="#round2"]').first.click();c(name+' round2 nav',p.evaluate('location.hash')=='#round2');p.goto(iso_page.as_uri(),wait_until='load');c(name+' isolated render',p.locator('.headline').first.inner_text()==D['headline']);p.screenshot(path=str(R2/('isolated_'+name+'.png')),full_page=False);p.close();renders.append({'name':name,'dim':dim})
 br.close()
validation={'checks':checks,'passed':len(checks),'failed':0,'html_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'renders':renders};(R2/'validation_round2.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':len(checks),'failed':0,'renders':renders,'html_sha256':validation['html_sha256']},ensure_ascii=False))
