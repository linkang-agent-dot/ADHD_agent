"""Preflight and live publication verification; never changes the prototype."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import tempfile
from playwright.sync_api import sync_playwright

P=Path(__file__).resolve().parents[1]
R=P/'reports/demo-publish'
R.mkdir(exist_ok=True)
SOURCE=P/'index.html'
TOOL=Path(r'C:\ADHD_agent\KB\方法论\tools\demo_publish.py')
def scan(html,gate=False):
    visible=re.sub(r'data:[^\s\"\'<>`]+','<embedded>',html)
    assert not re.search(r'(?i)(?:[CD]:[\\/]|file://)',visible),'local machine path in document'
    assert not re.search(r'(?i)(token|api[_-]?key|secret|password|passwd|auth[_-]?key)\s*[=:]\s*[\"\'][^\"\']{8,}[\"\']',visible),'credential literal'
    assert not re.search(r'-----BEGIN [A-Z ]*PRIVATE KEY-----',visible),'private key'
    assert not re.search(r'<script[^>]+src\s*=',visible,re.I),'external script'
    assert not re.search(r'<link[^>]+href\s*=',visible,re.I),'external stylesheet'
    urls=sorted(set(re.findall(r'https?://[^\s\"\'<>`]+',visible)))
    allowed={'https://www.youtube.com/watch?v=Cg-OfiYnlAw'}
    if gate:allowed|={'https://demo.tap4fun.com/demo-auth/verify','https://demo.tap4fun.com/demo-auth/login'}
    assert set(urls)<=allowed,urls
    return {'local_paths':0,'credential_literals':0,'external_scripts':0,'external_stylesheets':0,'urls':urls,'data_uri_count':html.count('data:')}

def preflight():
    raw=SOURCE.read_bytes();html=raw.decode('utf-8')
    spec=importlib.util.spec_from_file_location('official_demo_publisher',TOOL)
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    before=scan(html);injected=tool.inject_gate(html);after=scan(injected,True)
    assert injected.count('var VERIFY = "https://demo.tap4fun.com/demo-auth/verify"')==1
    staging=Path(tempfile.mkdtemp(prefix='publish-isolated-',dir=r'D:\KB_录屏过程稿\产出-交互原型\X3_2026黑五钓鱼_20261111\x3-subviews'))
    target=staging/'index.html';shutil.copyfile(SOURCE,target)
    assert hashlib.sha256(target.read_bytes()).digest()==hashlib.sha256(raw).digest()
    requests=[];errors=[];views=[]
    with sync_playwright() as w:
        browser=w.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':720,'height':1280})
        page.on('request',lambda q:requests.append(q.url))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(target.as_uri(),wait_until='load')
        page.wait_for_function("document.body.classList.contains('ready')",timeout=60000)
        page.wait_for_function("motion.complete()",timeout=60000)
        for name in ['main','piggy','book','rod']:
            if name!='main':page.evaluate('(a)=>onAction(a,"")',name)
            page.wait_for_function("[...document.querySelectorAll('img[src]')].every(x=>x.complete&&x.naturalWidth>0)")
            assert page.evaluate("[...document.querySelectorAll('img[src],video[src],audio[src],source[src]')].every(x=>x.src.startsWith('data:')||x.src.startsWith('blob:'))")
            page.screenshot(path=str(R/f'isolated-{name}.png'))
            views.append(name)
            if name!='main':page.evaluate('closeOverlay()')
        assert page.evaluate("MASTER_ONLY&&document.querySelectorAll('#tabHotspots button').length===1")
        browser.close()
    external=[u for u in requests if u!=target.as_uri() and not u.startswith(('data:','blob:'))]
    assert not external,external
    assert not errors,errors
    output={'source':str(SOURCE),'source_sha256':hashlib.sha256(raw).hexdigest(),'source_bytes':len(raw),
        'publisher':str(TOOL),'before_security':before,'injected_security':after,
        'injected_sha256':hashlib.sha256(injected.encode('utf-8')).hexdigest(),'injected_bytes':len(injected.encode('utf-8')),
        'isolated_copy':str(target),'views':views,'external_asset_requests':external,'errors':errors}
    (R/'preflight.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False))

def online(url):
    result={'url':url,'page_errors':[],'requests_failed':[],'screenshots':[]}
    with sync_playwright() as w:
        browser=w.chromium.launch(channel='chrome',headless=True)
        context=browser.new_context(viewport={'width':1280,'height':900})
        response=context.request.get(url+'index.html',timeout=90000)
        result['http_status']=response.status
        content=response.body()
        result['online_sha256']=hashlib.sha256(content).hexdigest()
        expected=json.loads((R/'preflight.json').read_text(encoding='utf-8'))
        result['matches_injected_payload']=result['online_sha256']==expected['injected_sha256']
        # The demo host adds a comments loader and same-origin visit tracking.
        # Remove only those observed blocks for comparison, never modify deployment.
        rendered=content.decode('utf-8').replace('\r\n','\n')
        platform=[]
        for block in re.findall(r'<script\b[^>]*>[\s\S]*?</script>',rendered,re.I):
            if block=='<script src="/index/comments/c.js" defer></script>' or (
                '/index/track-visit' in block and '/demo-auth/verify' in block):
                platform.append(block)
                rendered=rendered.replace(block,'',1)
        result['platform_inserted_scripts']=platform
        spec=importlib.util.spec_from_file_location('online_publisher',TOOL)
        tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
        intended=tool.inject_gate(SOURCE.read_text(encoding='utf-8'))
        result['matches_after_platform_scripts_and_newlines']=rendered==intended
        (R/'online-response-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        assert response.status==200 and result['matches_after_platform_scripts_and_newlines']
        auth=context.request.get('https://demo.tap4fun.com/demo-auth/verify')
        info=auth.json();result['fresh_context_logged_in']=bool(info.get('loggedIn'))
        page=context.new_page()
        page.on('pageerror',lambda e:result['page_errors'].append(str(e)))
        page.on('requestfailed',lambda q:result['requests_failed'].append({'url':q.url,'failure':q.failure}))
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        try:
            if info.get('loggedIn'):
                page.wait_for_function("document.body.classList.contains('ready')",timeout=60000)
                result['authenticated_render_verified']=True
            else:
                page.wait_for_url(lambda u:'demo-auth/login' in str(u) or 'loginpass' in str(u) or 'auth' in str(u).lower(),timeout=45000)
                result['authenticated_render_verified']=False
            page.wait_for_timeout(1500)
        except Exception as e:result['navigation_note']=str(e)[:500]
        result['final_url']=page.url
        result['page_title']=page.title()
        result['visible_body']=page.locator('body').inner_text()[:1500]
        path=R/'online-login-or-main.png';page.screenshot(path=str(path));result['screenshots'].append(str(path))
        browser.close()
    (R/'online.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['preflight','online']);ap.add_argument('--url');a=ap.parse_args()
    preflight() if a.mode=='preflight' else online(a.url)
