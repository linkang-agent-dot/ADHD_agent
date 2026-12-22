"""Check expiry UI and exact UTC eligibility boundaries without closing live forms."""
from pathlib import Path
from datetime import timedelta
import json,sys
from playwright.sync_api import sync_playwright
from survey_window import load,timestamp,eligible,WINDOW_COPY
ROOT=Path(__file__).resolve().parent;QA=ROOT/'qa-window';QA.mkdir(exist_ok=True)
window=load();start=timestamp(window['opens_at']);end=timestamp(window['closes_at'])
assert end-start==timedelta(days=5)
assert eligible(window,start.isoformat())
assert eligible(window,(end-timedelta(milliseconds=1)).isoformat())
assert not eligible(window,end.isoformat())
assert not eligible(window,(start-timedelta(milliseconds=1)).isoformat())
url=json.loads((ROOT/'public-tunnel'/'preview-state.json').read_text(encoding='utf-8'))['url']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    for code,width in [('zh-CN',1440),('de',390),('en',320)]:
        c=b.new_context(viewport={'width':width,'height':1000},locale=code)
        c.add_init_script('const ActualDate=Date;const future='+str(int(end.timestamp()*1000)+1000)+';Date=class extends ActualDate{constructor(...a){super(...(a.length?a:[future]));}static now(){return future;}};')
        q=c.new_page();q.goto(url+'?player_lang='+code,wait_until='load')
        assert q.locator('html').get_attribute('data-survey-status')=='closed'
        assert q.locator('#survey').is_hidden() and q.locator('#survey-expired').is_visible()
        assert q.locator('#survey-expired h2').inner_text()==WINDOW_COPY[code]['closedTitle']
        result=q.evaluate('()=>{const stopped=!document.querySelector("#survey").dispatchEvent(new Event("submit",{bubbles:true,cancelable:true}));return {stopped,sender:document.querySelectorAll("#native-sender").length}}')
        assert result=={'stopped':True,'sender':0}
        assert q.evaluate('document.documentElement.scrollWidth<=innerWidth')
        q.locator('#survey-expired').scroll_into_view_if_needed();q.screenshot(path=str(QA/('expired-'+code+'.png')),full_page=True);c.close()
    b.close()
result={'passed':True,'window':window,'checks':['Exactly 120 hours','Start inclusive/end exclusive','Expired page closes custom submission','Expired state translated and fits desktop/mobile','No native POST constructed after expiry']};(QA/'ui-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');sys.stdout.reconfigure(encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
