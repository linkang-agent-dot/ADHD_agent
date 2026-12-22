"""Test the immersive ballot, its real Google receipt and private response readback."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
import hashlib,json,re,sys,uuid,shutil
from playwright.sync_api import sync_playwright,expect
from survey_locales import LOCALES
from immersive_survey import COPY
from survey_runtime import LIVE_COPY
from survey_window import WINDOW_COPY
from google_forms import api
ROOT=Path(__file__).resolve().parent;PAGE=ROOT/'皮肤偏好调研_Demo.html';QA=ROOT/'qa-immersive';QA.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main(url=None):
    state=json.loads((ROOT/'forms-state.json').read_text(encoding='utf-8'))
    server=None
    if not url:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_address[1]}/'+quote(PAGE.name)
    public=url.startswith('https://demo.');prefix='public-' if public else '';errors=[];checks=[]
    marker='[QA-TAVERN-IMMERSIVE-'+uuid.uuid4().hex[:8]+'] 深色界面 <b>literal text</b>'
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True);ctx=b.new_context(locale='zh-CN',viewport={'width':1440,'height':1080},reduced_motion='reduce',accept_downloads=True)
        q=ctx.new_page();q.on('pageerror',lambda e:errors.append(str(e)));q.goto(url,wait_until='load');q.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
        assert q.locator('html').get_attribute('data-collector')=='google_forms_custom'
        assert q.locator('#google-form').count()==0 and q.locator('#survey').is_visible()
        assert q.locator('#native-receipt').is_hidden()
        assert q.locator('input[name=preference]:checked').count()==0
        assert q.locator('#survey').evaluate('e=>getComputedStyle(e).backgroundImage.includes("gradient")')
        assert q.locator('.brand').inner_text()=='Tavern Legend'
        for code in LOCALES:
            q.locator('#locale').select_option(code);expected={**LOCALES[code],**LIVE_COPY[code],**COPY[code],**WINDOW_COPY[code]}
            actual=q.locator('[data-t]').evaluate_all('els=>els.map(e=>[e.dataset.t,e.textContent])')
            assert all(v==expected[k] for k,v in actual),code
            for width in [1440,390,320]:
                q.set_viewport_size({'width':width,'height':900});assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),(code,width)
        checks.append('Ten locale strings and responsive dark custom ballot at 1440/390/320; no large native form shown')
        q.locator('#locale').select_option('zh-CN');q.set_viewport_size({'width':1440,'height':1080});q.evaluate('scrollTo(0,0)');q.screenshot(path=str(QA/(prefix+'desktop.png')),full_page=True)
        for group,value in [('a','palette2'),('b','original'),('b','top')]:
            button=q.locator(f'[data-group={group}][data-value={value}]');button.click();assert button.get_attribute('aria-pressed')=='true'
        assert q.locator('[data-value=skirt]').count()==0
        assert q.locator('.sprite img').evaluate_all('els=>els.every(i=>{const r=i.getBoundingClientRect();return Math.abs(r.width/i.naturalWidth-r.height/i.naturalHeight)<0.001})')
        q.locator('button[type=submit]').click();assert q.locator('#form-error').inner_text()==LOCALES['zh-CN']['errorPreference']
        q.locator('input[name=preference][value=b]').check();q.locator('button[type=submit]').click();assert q.locator('#form-error').inner_text()==LOCALES['zh-CN']['errorReasons']
        q.locator('input[name=reason][value=part]').check();q.locator('input[name=reason][value=custom]').check();assert q.locator('input[name=reason]:disabled').count()==6
        assert q.locator('#form-error').is_hidden(),'Correcting a required answer must clear the stale error'
        q.locator('#feedback').fill(marker)
        q.locator('#locale').select_option('de');assert q.locator('input[name=preference][value=b]').is_checked();assert q.locator('#feedback').input_value()==marker
        q.set_viewport_size({'width':390,'height':844});q.locator('#survey').screenshot(path=str(QA/(prefix+'mobile.png')))
        q.locator('#locale').select_option('zh-CN');q.set_viewport_size({'width':1440,'height':1080});q.locator('#survey').screenshot(path=str(QA/(prefix+'selected.png')))
        q.locator('button[type=submit]').click()
        expect(q.frame_locator('#native-receipt').get_by_text('您的回复已记录。',exact=True)).to_be_visible(timeout=30000)
        assert q.locator('#completion-title').inner_text()==COPY['zh-CN']['savedTitle']
        assert q.locator('#summary-feedback').inner_text()==marker
        assert q.locator('#summary-feedback b').count()==0
        assert q.locator('#completion .checkmark').inner_text()=='✦'
        q.locator('#completion').screenshot(path=str(QA/(prefix+'receipt.png')))
        response=api(['forms','responses'],'list',{'formId':state['zh-CN']['formId'],'pageSize':500})
        rows=[r for r in response.get('responses',[]) if marker in json.dumps(r,ensure_ascii=False)];assert len(rows)==1
        row=rows[0];answer=row['answers'];entry=state['zh-CN'];qid=entry['questions']
        for key,value in [('preference',entry['preference_values']['b']),('reason1',entry['reason_values']['part']),('reason2',entry['reason_values']['custom']),('feedback',marker)]:assert answer[qid[key]]['textAnswers']['answers'][0]['value']==value,key
        with q.expect_download() as download:q.locator('#download-answer').click()
        dest=QA/(prefix+'choice-record.json');download.value.save_as(str(dest));record=json.loads(dest.read_text(encoding='utf-8'));assert record['submittedToServer'] is None and record['status']=='confirmation_pending'
        checks.append('Custom ballot POST and native receipt privately verified for preference, two reasons and literal comment; no fake parent receipt')
        q.locator('#edit-answer').click();assert q.locator('#survey').is_visible();assert q.locator('#feedback').input_value()==marker
        q.reload(wait_until='load');assert q.locator('#restored').is_visible();assert q.locator('#feedback').input_value()==marker
        if not public:
            for browser_lang,query,expected,source in [('de-DE','','de','browser'),('en-US','?player_lang=KR','ko','player'),('ja-JP','','en','fallback')]:
                c=b.new_context(locale=browser_lang);page=c.new_page();page.goto(url+query,wait_until='load');assert page.locator('html').get_attribute('lang')==expected;assert page.locator('html').get_attribute('data-language-source')==source;c.close()
            # A failed transport must leave the user's draft and show no invented success.
            q.route('https://docs.google.com/forms/**/formResponse*',lambda route:route.abort())
            q.locator('button[type=submit]').click();assert q.locator('#completion-title').inner_text()==COPY['zh-CN']['savedTitle'];assert '确认' in q.locator('[data-t=savedDesc]').inner_text()
            assert q.locator('#native-sender').count()==1
            checks.append('Draft restoration, editing, automatic languages and failed-transport neutral state pass')
        assert not errors,errors;b.close()
    if server:server.shutdown()
    result={'passed':True,'url':url,'source_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'test_marker':marker,'stored_response_id':row['responseId'],'stored_at':row['lastSubmittedTime'],'checks':checks,'page_errors':errors}
    (QA/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');main(sys.argv[1] if len(sys.argv)>1 else None)
