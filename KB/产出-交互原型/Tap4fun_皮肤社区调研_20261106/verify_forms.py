"""Real browser submission + private Google API readback; never fabricate a receipt."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
import hashlib,json,sys,uuid,re
from playwright.sync_api import sync_playwright,expect
from google_forms import api
from survey_locales import LOCALES

ROOT=Path(__file__).resolve().parent
QA=ROOT/'qa-forms';QA.mkdir(exist_ok=True)
PAGE=ROOT/'皮肤偏好调研_Demo.html'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main(url=None):
    state=json.loads((ROOT/'forms-state.json').read_text(encoding='utf-8'))
    server=None
    if not url:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_address[1]}/'+quote(PAGE.name)
    public=url.startswith('https://demo.')
    prefix='public-' if public else ''
    errors=[];checks=[];marker='[QA-TAVERN-20261109-'+uuid.uuid4().hex[:8]+'] acceptance test; exclude from player results.'
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True)
        ctx=b.new_context(locale='zh-CN',viewport={'width':1440,'height':1080},reduced_motion='reduce')
        page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url,wait_until='load');page.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
        assert page.locator('.brand').inner_text()=='Tavern Legend'
        assert page.locator('#survey').count()==0 and page.locator('#completion').count()==0
        assert page.locator('html').get_attribute('data-collector')=='google_forms'
        assert '本地演示' not in page.locator('body').inner_text()
        for code in LOCALES:
            page.locator('#locale').select_option(code)
            for width in [1440,390,320]:
                page.set_viewport_size({'width':width,'height':900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(code,width)
            assert page.locator('html').get_attribute('lang')==code
            assert page.locator('#google-form').get_attribute('src').startswith(state[code]['responderUri'])
            assert page.locator('#open-google-form').get_attribute('href').startswith(state[code]['responderUri'])
        checks.append('All ten locale form mappings; no overflow at 1440/390/320; legacy local-only form absent')
        for group,value in [('a','palette2'),('a','original'),('a','palette1'),('b','original'),('b','top')]:
            el=page.locator(f'[data-group={group}][data-value={value}]');el.click();assert el.get_attribute('aria-pressed')=='true'
        assert page.locator('.sprite img').evaluate_all('imgs=>imgs.every(i=>{const r=i.getBoundingClientRect();return Math.abs(r.width/i.naturalWidth-r.height/i.naturalHeight)<0.001})')
        assert page.locator('[data-value=skirt]').count()==0
        page.locator('#locale').select_option('zh-CN');page.set_viewport_size({'width':1440,'height':1080});page.evaluate('scrollTo(0,0)')
        page.locator('#google-form').scroll_into_view_if_needed()
        frame=page.frame_locator('#google-form')
        expect(frame.get_by_role('radio')).to_have_count(5,timeout=45000)
        native=page.locator('#google-form').element_handle().content_frame()
        native.wait_for_load_state('networkidle')
        page.evaluate('scrollTo(0,0)');page.screenshot(path=str(QA/(prefix+'desktop.png')),full_page=True)
        page.set_viewport_size({'width':390,'height':844});page.locator('#google-survey').scroll_into_view_if_needed();page.screenshot(path=str(QA/(prefix+'mobile.png')),full_page=True)
        page.set_viewport_size({'width':1440,'height':1080})
        native.wait_for_function('innerWidth>600')
        # Interact with the actual third-party form as an anonymous player.
        frame.get_by_role('radio',name=state['zh-CN']['preference_values']['b'],exact=True).check()
        box=frame.get_by_role('listbox').nth(0);box.click()
        expect(box).to_have_attribute('aria-expanded','true',timeout=15000)
        frame.locator('[role="option"]:visible').filter(has_text=re.compile('^'+re.escape(state['zh-CN']['reason_values']['part'])+'$')).click()
        expect(box).to_have_attribute('aria-expanded','false')
        expect(native.locator('input[name="entry.10000002"]')).to_have_value(state['zh-CN']['reason_values']['part'])
        frame.get_by_role('textbox').fill(marker)
        print('Native values',native.locator('input[type=hidden][name^="entry."]').evaluate_all('els=>els.map(e=>[e.name,e.value])'),flush=True)
        frame.get_by_role('button',name='提交',exact=True).click()
        try:
            expect(frame.get_by_text(re.compile('您的回复已记录|您的回答已记录|您的回覆已記錄|Your response has been recorded'))).to_be_visible(timeout=15000)
        except Exception:
            print('Native submission outcome',native.url,native.locator('body').inner_text()[:4000],flush=True)
            page.screenshot(path=str(QA/'submission-diagnostic.png'),full_page=True)
            raise
        page.set_viewport_size({'width':1440,'height':1080});page.locator('#google-survey').screenshot(path=str(QA/(prefix+'confirmation.png')))
        response=api(['forms','responses'],'list',{'formId':state['zh-CN']['formId'],'pageSize':500})
        matches=[r for r in response.get('responses',[]) if any(a.get('value')==marker for answer in r.get('answers',{}).values() for a in answer.get('textAnswers',{}).get('answers',[]))]
        assert len(matches)==1,'Native success was not matched by private readback'
        stored=matches[0];answers=stored['answers'];qid=state['zh-CN']['questions']
        assert answers[qid['preference']]['textAnswers']['answers'][0]['value']==state['zh-CN']['preference_values']['b']
        assert answers[qid['reason1']]['textAnswers']['answers'][0]['value']==state['zh-CN']['reason_values']['part']
        assert 'respondentEmail' not in stored
        checks.append('Anonymous real submission, native confirmation and private API readback match preference/reason/comment; no email collected')
        if not public:
            # Public responder URLs for every language must work without a Google account.
            for code,entry in state.items():
                q=ctx.new_page();q.goto(entry['responderUri']+'?hl='+code,wait_until='load')
                assert q.url.startswith('https://docs.google.com/forms/'),code
                expect(q.get_by_role('radio')).to_have_count(5,timeout=30000)
                assert q.get_by_role('listbox').count()==2
                q.close();print(code+' anonymous form verified',flush=True)
            checks.append('All ten published forms render to an anonymous browser')
        assert not errors,errors
        b.close()
    if server:server.shutdown()
    result={'passed':True,'url':url,'source_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'test_marker':marker,'stored_response_id':stored['responseId'],'stored_at':stored['lastSubmittedTime'],'checks':checks,'page_errors':errors}
    (QA/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');main(sys.argv[1] if len(sys.argv)>1 else None)
