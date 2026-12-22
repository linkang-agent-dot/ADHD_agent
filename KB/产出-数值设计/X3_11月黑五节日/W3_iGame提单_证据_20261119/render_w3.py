"""Render final and isolated delivery, check dates, coverage and local dependencies."""
import hashlib
import json
import os
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
HTML=ROOT.parent/'交接_W3_iGame提单清单_20261119.html'
ISO=ROOT/'isolated'
ISO.mkdir(exist_ok=True)
COPY=ISO/HTML.name
shutil.copy2(HTML,COPY)
assert COPY.read_bytes()==HTML.read_bytes()
plans=json.loads((ROOT/'plan_validations.json').read_text(encoding='utf-8'))
assert len(plans)==10 and sum(p['category']=='operator' for p in plans)==1
assert all(p['dryrun_exit']==0 and p['not_submitted'] for p in plans)
checks=[]
with sync_playwright() as p:
    options={'headless':True}
    if not Path(p.chromium.executable_path).is_file():
        options['executable_path']=str(next(f for f in [Path(os.environ.get(k,'C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe' for k in ('ProgramFiles(x86)','ProgramFiles')] if f.is_file()))
    browser=p.chromium.launch(**options)
    for label,target in [('final',HTML),('isolated',COPY)]:
        page=browser.new_page(viewport={'width':1600,'height':1100})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(target.as_uri(),wait_until='load')
        page.evaluate('document.fonts.ready')
        text=page.locator('body').inner_text()
        assert all(str(r['ao']) in text for r in plans)
        assert page.locator('h2').count()==6 and page.locator('table').count()==7
        assert '10/10' in text and '9张主清单' in text and '1张运营待确认' in text
        for s in ['玩家可玩','iGame开始','没有预告期','previewTime=0','dev','旧版本','df/master','25','125','Reward10560901','未真提交']:
            assert s in text,s
        assert '11-30 08:00:00 → 12-07 07:59:59' in text
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors and page.locator('script[src],link[href],iframe,img:not([src^="data:image/"])').count()==0
        page.screenshot(path=str(ROOT/(label+'_top.png')))
        page.screenshot(path=str(ROOT/(label+'_full.png')),full_page=True)
        page.locator('table').first.screenshot(path=str(ROOT/(label+'_windows.png')))
        page.get_by_role('heading',name='3. 新配置引用核验与发布前提').evaluate("e=>e.scrollIntoView({block:'start'})")
        page.screenshot(path=str(ROOT/(label+'_versions.png')))
        checks.append({'label':label,'path':str(target),'page_errors':errors,'no_body_overflow':True,'no_external_dependencies':True})
        page.close()
    browser.close()
result={'passed':True,'dryrun_cards':10,'not_submitted':True,'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'checks':checks}
(ROOT/'render_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
