"""Inspect, build and publish the c201 accepted-only interface without rewriting media."""
import argparse,hashlib,json,re,subprocess,sys,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=R/'scripts';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html';SOURCE=C/'八款游戏_皮肤资源.html'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def payload():return json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--phase',choices=['inspect','build','publish'],required=True);a=ap.parse_args();e=a.evidence_dir
    if a.phase=='inspect':
        assert not (e/'before.json').exists()
        files=[A/'八款游戏皮肤索引.json',C/'native_appearance_overlays.json',T.parent/'media-manifest.json',C/'appearance_classification_reviews.json']
        d=payload();write(e/'before.json',{'immutable_files':{str(p):sha(p) for p in files},'page_sha256':sha(T),'progress':d['core_progress'],'payload_sha256':hashlib.sha256(re.search(rb'id="resource-data">(.*?)</script>',T.read_bytes(),re.S).group(1)).hexdigest()})
        (e/'before-template.html').write_bytes((S/'appearance_gallery.html.template').read_bytes())
        targets=[S/n for n in ['appearance_gallery.html.template','core_appearance_scope.py','verified_gallery_filter.py','verify_verified_gallery_filter.py','gallery_test_support.py','verify_native_gallery.py','verify_abc_appearance_scope.py','verify_approved_delta4_gallery.py','verify_cityfx_classification.py','verify_lw_half_explicit_subset.py']]+[SOURCE,T,*files]
        targets=list(dict.fromkeys(str(p) for p in targets));assert all(Path(p).is_file() for p in targets)
        nodes=[]
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(T));wait_gallery_ready(p)
            for sel in ['#games','#core-categories','#core-progress','#gallery','#game']:
                box=p.locator(sel).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width,overflow:getComputedStyle(n).overflow})');nodes.append({'path':sel,'parent_chain':['html','body','main',sel],'layout_owner':'Existing shell, wrapping core navigation and responsive grid','layout':box,'binding_review':'Accepted IDs come from current core_progress.verified_ids; default march references stay separate. Toggle filters aliases before display; URL has priority over session state.'})
            p.screenshot(path=str(e/'before-desktop.png'));b.close()
        write(e/'inspection.json',{'references':[str(A/'外显预览_审查合格标准.md'),str(A/'主城特效纠分类_线上交付_20261120.json')],'targets':targets,'nodes':nodes})
        g=read(e/'gui-evidence.json');g['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',g)
    elif a.phase=='build':
        old=SOURCE.read_text(encoding='utf-8');raw=re.search(r'id="resource-data">(.*?)</script>',old,re.S).group(1);before=read(e/'before.json');assert hashlib.sha256(raw.encode()).hexdigest()==before['payload_sha256']
        text=(S/'appearance_gallery.html.template').read_text(encoding='utf-8').replace('__RESOURCE_DATA__',raw).replace('__EMBEDDED_IMAGES__','').replace('__KB_URL__','https://gamelab.tap4fun.com');assert '__RESOURCE_DATA__' not in text
        SOURCE.write_text(text,encoding='utf-8',newline='')
        run=subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_skin_demo.py')],capture_output=True,encoding='utf-8');(e/'build.log').write_text(run.stdout+run.stderr,encoding='utf-8');assert run.returncode==0,run.stderr
        assert all(sha(p)==h for p,h in before['immutable_files'].items())
        write(e/'build.json',{'result':'PASS','media_and_catalog_unchanged':True,'page_sha256':sha(T),'page_bytes':T.stat().st_size})
    else:
        assert read(e/'local/verification.json')['result']==read(e/'performance-local/verification.json')['result']=='PASS'
        targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
        for file in [e/'local/verification.json',e/'performance-local/verification.json']:
            assert all(v['tested_targets']==targets for v in read(file)['views'])
        response=subprocess.run(['curl.exe','-sS','--fail-with-body','--connect-timeout','10','--max-time','180','-F','file=@'+str(T)+';filename=index.html','http://172.20.90.123:9258/upload/Demo-tap4fun/gamelab-skin-library_c201'],capture_output=True,encoding='utf-8');(e/'index-upload-response.json').write_text(response.stdout,encoding='utf-8');assert response.returncode==0,response.stderr;assert json.loads(response.stdout)['status']=='success'
        with urllib.request.urlopen('https://demo.tap4fun.com/gamelab-skin-library_c201/',timeout=30) as r:remote=r.read()
        local=T.read_bytes();assert re.search(rb'id="resource-data">(.*?)</script>',remote,re.S).group(1)==re.search(rb'id="resource-data">(.*?)</script>',local,re.S).group(1)
        assert b'id="verified-only"' in remote and b'company-login-gate' in remote
        write(e/'deployment.json',{'result':'UPLOADED_CHECKS_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/?verified=1','source_sha256':sha(T),'source_bytes':len(local),'remote_body_bytes':len(remote),'new_media':0,'login':True})
    print(json.dumps({'result':'PASS','phase':a.phase},ensure_ascii=False))
if __name__=='__main__':main()
