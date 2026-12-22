"""Stage exact validated original split APKs for one isolated AWM Android task."""
import hashlib,json,os,shutil
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
def main():
    manifest=json.loads((P/'apk108/download_manifest.json').read_text(encoding='utf-8'))
    identity=json.loads((P/'apk_identity_108.json').read_text(encoding='utf-8'))
    assert identity['package']=='com.phs.global' and identity['versionName']=='1.0.108' and identity['versionCode']==108
    out=P/'install_source';(out/'apks').mkdir(parents=True,exist_ok=True)
    for f in manifest['files']:
        src=Path(f['path']);assert hashlib.sha256(src.read_bytes()).hexdigest()==f['sha256']
        target=out/'apks'/f['file']
        if not target.exists():os.link(src,target)
    shutil.copyfile(Path(__file__).with_name('la_device_install_session.sh'),out/'session.sh')
    (out/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'source':str(out),'package':identity['package'],'version':identity['versionName'],'files':len(manifest['files']),'bytes':sum(f['size'] for f in manifest['files'])},ensure_ascii=False))
if __name__=='__main__':main()
