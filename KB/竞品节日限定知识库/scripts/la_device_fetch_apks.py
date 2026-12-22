"""Download only observed original 1.0.108 split APKs; credentials remain in curl stdin."""
import concurrent.futures,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
def main():
    key=os.environ.get('GAMELAB_APP_KEY')
    if not key:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as handle:key=winreg.QueryValueEx(handle,'GAMELAB_APP_KEY')[0]
    entries=json.loads((P/'gamelab_package_v108_apk_entries.json').read_text(encoding='utf-8'))['items']
    manifest=json.loads((P/'apk108/manifest.json').read_text(encoding='utf-8'))
    assert shutil.disk_usage(P).free>sum(f['size'] for f in manifest['files'])+1_000_000_000
    def one(f):
        entry=next(x for x in entries if x['name']==f['file']);out=P/'apk108'/f['file'];start=time.monotonic()
        if not out.is_file():
            cmd=['curl.exe','-sS','--fail-with-body','--location','--connect-timeout','20','--max-time','600','-H','@-','-o',str(out),'-w','%{json}','https://gamelab.tap4fun.com'+entry['url']]
            r=subprocess.run(cmd,input='Authorization: Bearer '+key+'\n',capture_output=True,encoding='utf-8',errors='replace',timeout=610)
            assert r.returncode==0,(f['file'],r.returncode,r.stderr[:180])
            http=json.loads(r.stdout)['http_code'];assert http==200
        else:http='cached'
        raw=out.read_bytes();assert len(raw)==f['size'],(f['file'],len(raw),f['size']);assert hashlib.md5(raw).hexdigest()==f['md5'],f['file']
        record={'file':f['file'],'path':str(out),'size':len(raw),'source_url':'https://gamelab.tap4fun.com'+entry['url'],'md5':f['md5'],'sha256':hashlib.sha256(raw).hexdigest(),'http':http,'seconds':round(time.monotonic()-start,2)}
        out.with_suffix('.apk.receipt.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(record,ensure_ascii=False),flush=True);return record
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(one,manifest['files']))
    (P/'apk108/download_manifest.json').write_text(json.dumps({'package':manifest['package'],'version':manifest['version'],'versionCode':manifest['versionCode'],'files':results},ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
