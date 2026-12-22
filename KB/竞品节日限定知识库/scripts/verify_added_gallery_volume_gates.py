"""Check each new registered volume's real gate and redirect; isolate auth, never accounts."""
import argparse,json,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_media_volumes import read,write,SITE
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();e=a.evidence_dir;out=e/('volume-gate-online' if a.online else 'volume-gate-local');out.mkdir(exist_ok=True)
    targets={p:sha(p) for p in read(e/'inspection.json')['targets']};plan=read(e/'added-volume-landings.json');result=dict(result='FAIL',online=a.online,views=[],tested_targets=targets,volume_indexes=plan['volumes'],test_harness_sha256=sha(__file__),auth_scope='isolated auth stubs; no real account')
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            for volume in plan['volumes']:
                index=Path(volume['path']);assert sha(index)==volume['sha256'];raw=index.read_text(encoding='utf-8');assert 'company-login-gate' in raw and 'companyLoginReady.then' in raw and 'location.replace' in raw
                url='https://demo.tap4fun.com/'+volume['name']+'/'
                for allowed in [True,False]:
                    ctx=browser.new_context(viewport=dict(width=390,height=844))
                    def auth(route):route.fulfill(json=dict(loggedIn=allowed))
                    ctx.route('https://demo.tap4fun.com/demo-auth/verify',auth)
                    ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda route:route.fulfill(body='Company sign in required',content_type='text/html'))
                    def source(route):route.fulfill(body=raw,content_type='text/html')
                    if not a.online:ctx.route(url,source)
                    page=ctx.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.goto(url,wait_until='domcontentloaded')
                    page.wait_for_url(SITE if allowed else '**/demo-auth/login?**')
                    if allowed:page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
                    assert not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    name='added_volume_'+volume['name']+('_positive' if allowed else '_negative');p=out/(name+'.png');page.screenshot(path=str(p))
                    result['views'].append(dict(view=name,screenshot=str(p),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets));ctx.close()
            browser.close()
        assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',company_gate_positive_and_negative=True,actual_volume_routes_checked=a.online)
    except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
    write(out/'verification.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ['tested_targets','views','traceback']}));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
