from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];E=R/'performance-recheck';checks=[]
with sync_playwright()as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()')
 for tier in range(4):
  p.evaluate('(tier)=>{S.rod=tier;S.packBuys={};for(let i=0;i<tier;i++)S.packBuys[4903086+i]=1;rods()}',tier);p.wait_for_timeout(300);assert p.evaluate('(n)=>document.querySelector("#overlay .fullAsset").getAttribute("src")===A["native_rod"+n]',tier);assert p.locator('.x3RodCards').count()==0;assert p.locator('#overlay [data-action=x3rod]:enabled').count()==int(tier<3);assert p.locator('#overlay [data-action=x3rodall]').count()==int(tier==0);p.screenshot(path=str(E/f'rod-restored-tier{tier}.png'));p.locator('#overlay [data-action=close]').click();checks.append(f'原完整美术图{tier}档、下一档资格、全购互斥、关闭均正确')
 b.close()
(E/'rod-restore-checks.json').write_text(json.dumps({'checks':checks,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'restored_reference':str(R/'before-rod.png')},ensure_ascii=False,indent=2),encoding='utf-8');print('PASS restored original illustrated rod page, all four purchase states')
