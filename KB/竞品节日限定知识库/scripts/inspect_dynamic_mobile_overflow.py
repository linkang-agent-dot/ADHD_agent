"""Inspect the actual expanded dynamic-evidence node on a narrow viewport."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;folder=ROOT/'美术资产/网页验收_DW行军批2_20261119'
ap=argparse.ArgumentParser();ap.add_argument('--tag',default='before');a=ap.parse_args()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':390,'height':844})
    page.goto(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\八款游戏_皮肤资源.html').as_uri(),timeout=90000)
    page.locator('#game').select_option('Dark War');page.locator('#core-categories [data-core="march_skin"]').click();page.locator('#query').fill('爱之飞舟');page.locator('.media').click()
    node=page.locator('details[data-dynamic-state="是"]');node.locator('summary').click()
    state=node.evaluate('e=>({width:e.clientWidth,scroll:e.scrollWidth,parent:e.parentElement.className,parentWidth:e.parentElement.clientWidth,children:[...e.querySelectorAll("p")].map(p=>({width:p.clientWidth,scroll:p.scrollWidth,text:p.textContent.slice(0,100),wrap:getComputedStyle(p).overflowWrap,wordBreak:getComputedStyle(p).wordBreak}))})')
    page.screenshot(path=str(folder/('dynamic_mobile_overflow_'+a.tag+'.png')));browser.close()
(folder/('dynamic-mobile-inspection-'+a.tag+'.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(state,ensure_ascii=False))
