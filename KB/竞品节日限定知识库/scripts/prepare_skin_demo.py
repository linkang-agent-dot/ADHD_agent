"""Prepare this gallery's external-media demo with its authorized company login."""
import json,os,re
from pathlib import Path

CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
SOURCE=CACHE/'八款游戏_皮肤资源.html'
OUT=CACHE/'demo/index.html'
GATE='''<style id="company-login-visibility">html{visibility:hidden}</style>
<script id="company-login-gate">
(function(){
var VERIFY="https://demo.tap4fun.com/demo-auth/verify";
var LOGIN="https://demo.tap4fun.com/demo-auth/login";
function login(){location.replace(LOGIN+"?returnUrl="+encodeURIComponent(location.href));}
window.companyLoginReady=fetch(VERIFY,{credentials:"include"}).then(function(r){return r.json();}).then(function(info){
if(!info.loggedIn){login();return false;}document.getElementById("company-login-visibility").remove();return true;
}).catch(function(){login();return false;});
})();
</script>'''

def scan(text):
    failures=[]
    for label,pattern in [('private_key',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
                          ('bearer_literal',r'(?i)Authorization\s*[:=]\s*["\x27]?Bearer\s+[A-Za-z0-9_-]{12}'),
                          ('jwt_literal',r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}'),
                          ('local_file_link',r'(?:href|src)=["\x27]file://'),
                          ('external_script',r'<script[^>]+src=')]:
        if re.search(pattern,text):failures.append(label)
    key=os.environ.get('GAMELAB_APP_KEY')
    if not key and os.name=='nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as env:key=winreg.QueryValueEx(env,'GAMELAB_APP_KEY')[0]
    if key and key in text:failures.append('gamelab_key_in_artifact')
    payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
    from gallery_media_volumes import validate_public_url
    delivery=payload.get('media_delivery',{})
    assert all(validate_public_url(url,ref,delivery.get('volumes',[])) for ref,url in delivery.get('routes',{}).items()),'Unsafe media route'
    from gallery_test_support import load_gallery_payload
    if payload.get('metadata_delivery'):payload=load_gallery_payload(SOURCE)
    urls=[l['url'] for r in payload['records'] for l in r['links']]
    assert all(u.startswith('https://') for u in urls),'Unsafe outbound link'
    assert not failures,failures
    external=payload.get('media_delivery',{}).get('mode')=='external_lazy'
    if external:
        assert all(re.fullmatch(r'(?:media/(?:metadata/binary_)?|media_d/)[A-Za-z0-9_-]+/[a-f0-9]{64}\.(?:gif|png|jpg|jpeg|webp|mp4)',m['url']) for m in payload['image_pool'].values())
        assert all(m['mime']=='video/mp4' if m['url'].endswith('.mp4') else m['mime'].startswith('image/') for m in payload['image_pool'].values())
        assert 'data:image/' not in text and 'data:video/' not in text
    return {'result':'PASS','credential_values_printed':False,'records':len(payload['records']),'image_files':len(payload['image_pool']),'external_media':external}

def main():
    text=SOURCE.read_text(encoding='utf-8')
    before=scan(text)
    OUT.parent.mkdir(exist_ok=True)
    staged=OUT.with_suffix('.html.building')
    staged.write_text(text.replace('<head>','<head>\n'+GATE,1),encoding='utf-8');staged.replace(OUT)
    after=scan(OUT.read_text(encoding='utf-8'))
    result={'source':str(OUT.parent),'login':True,'before_login_gate':before,'after_login_gate':after,'bytes':OUT.stat().st_size}
    (CACHE/'demo_safety.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
