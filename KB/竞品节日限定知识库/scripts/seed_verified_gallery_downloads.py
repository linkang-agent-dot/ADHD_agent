"""Deduplicate saved MP4 evidence; native verifier still downloads and hashes every response."""
import argparse,json,os,re,shutil
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
def read(p):assert p.is_file(),p;return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source-evidence-dir',type=Path,required=True);ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args()
    target=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');data=load_gallery_payload(target);clients={r['id']:r['original_client_preview']['video_sha256'] for r in data['records'] if r.get('original_client_preview')};links=[]
    for folder,prefix,receipt in [('full-native-local','','verification.json'),('full-native-online','online-','online-verification.json')]:
        source=a.source_evidence_dir/folder;out=a.evidence_dir/folder;assert read(source/receipt)['result']=='PASS';out.mkdir(exist_ok=True)
        for key,expected in clients.items():
            src=source/(prefix+key+'-client.mp4');dst=out/src.name;assert src.is_file() and sha(src)==expected,(key,src)
            if not dst.exists():
                if src.resolve().drive.casefold()==dst.parent.resolve().drive.casefold():os.link(src,dst)
                else:shutil.copyfile(src,dst)
            assert sha(dst)==expected;links.append({'source':str(src),'target':str(dst),'sha256':expected,'bytes':src.stat().st_size})
    result={'result':'PASS','linked_files':len(links),'reused_bytes':sum(v['bytes'] for v in links),'fresh_verification_required':'verify_native_gallery.save_verified_download first hashes the current actual browser download, then compares the seeded file. Every current UI/play/copy/download check still runs. These links alone are not acceptance.','files':links};(a.evidence_dir/'download_cache_links.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:result[k] for k in ['result','linked_files','reused_bytes']}))
if __name__=='__main__':main()
