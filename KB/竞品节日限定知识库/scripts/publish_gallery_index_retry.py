"""Retry only the c201 index after a fully recorded successful media/manifest upload."""
import argparse,json,re,subprocess,urllib.request
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from gallery_media_volumes import read,write,STATE,SITE
C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=C/'demo/index.html'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
    targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
    for name in ['local/verification.json','performance-local/verification.json']:
        proof=read(e/name);assert proof['result']=='PASS' and all(all(v['tested_targets'].get(p)==h for p,h in targets.items()) for v in proof['views'])
    manifest=read(T.parent/'media-manifest.json');state=read(STATE);assert all(state['files'][row['sha256']]['uploaded'] for row in manifest['files'])
    previous=e/'deployment.json';raw=previous.read_bytes();old=read(previous);assert old['media_uploaded_before_index'] and sha(old['root_archive'])==old['root_archive_sha256']
    snapshot=e/'inputs'/('deployment_before_index_retry_'+sha(previous)+'.json');snapshot.write_bytes(raw)
    with urllib.request.urlopen(SITE+'media-manifest.json',timeout=30) as response:
        import hashlib
        assert hashlib.sha256(response.read()).hexdigest()==sha(T.parent/'media-manifest.json')
    data=json.loads(re.search(rb'id="resource-data">(.*?)</script>',T.read_bytes(),re.S).group(1));assert data['media_delivery']['routes']==manifest['volume_routes']
    current=sha(T);r=subprocess.run(['curl.exe','-sS','--fail-with-body','--connect-timeout','10','--max-time','180','-F','file=@'+str(T)+';filename=index.html','http://172.20.90.123:9258/upload/Demo-tap4fun/gamelab-skin-library_c201'],capture_output=True,encoding='utf-8');assert r.returncode==0,r.stderr
    response=json.loads(r.stdout);assert response['status']=='success';write(e/'index-upload-response.json',response)
    with urllib.request.urlopen(SITE,timeout=30) as response:body=response.read()
    assert sha(T)==current and re.search(rb'id="resource-data">(.*?)</script>',body,re.S).group(1)==re.search(rb'id="resource-data">(.*?)</script>',T.read_bytes(),re.S).group(1)
    old.update(result='UPLOADED_ONLINE_CHECKS_PENDING',source_sha256=current,source_bytes=T.stat().st_size,remote_body_bytes=len(body),index_only_retry=True,reused_media_deployment=dict(path=str(snapshot),sha256=sha(snapshot)),index_retry_script_sha256=sha(__file__),at=datetime.now().astimezone().isoformat());write(previous,old)
    print(json.dumps(dict(result=old['result'],page_sha256=current,media_reuploaded=0)))
if __name__=='__main__':main()
