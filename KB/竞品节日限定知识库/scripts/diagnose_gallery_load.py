"""Capture lifecycle and small DOM state without returning embedded media to the terminal."""
import json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
out=ROOT/'美术资产/网页验收_DW行军批2_20261119/load-diagnostic.json'
events=[];start=time.monotonic();state={}
def event(kind,detail=''):
    item={'seconds':round(time.monotonic()-start,3),'event':kind,'detail':str(detail)[:500]};events.append(item);print(json.dumps(item,ensure_ascii=False),flush=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);page=browser.new_page()
    page.on('pageerror',lambda e:event('pageerror',e));page.on('crash',lambda *_:event('crash'))
    page.on('domcontentloaded',lambda *_:event('domcontentloaded'));page.on('load',lambda *_:event('load'))
    try:
        page.goto(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\八款游戏_皮肤资源.html').as_uri(),wait_until='commit',timeout=90000);event('committed')
        page.locator('.game-button').first.wait_for(timeout=90000);event('gallery_initialized')
        state=page.locator('body').evaluate('e=>({readyState:document.readyState,gameButtons:document.querySelectorAll(".game-button").length,cards:document.querySelectorAll(".card").length,images:[...document.images].map(i=>({complete:i.complete,width:i.naturalWidth})),progress:document.querySelector("#core-progress").innerText})',timeout=15000)
        event('state',json.dumps(state,ensure_ascii=False))
    except Exception as e:event('error',repr(e))
    finally:browser.close()
out.write_text(json.dumps({'events':events,'state':state},ensure_ascii=False,indent=2),encoding='utf-8')
