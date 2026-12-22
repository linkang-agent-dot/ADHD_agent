"""Download only the observed current DW APKPure link; no key or network changes."""
import argparse,hashlib,html,json,shutil,subprocess,time,zipfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
ap=argparse.ArgumentParser();ap.add_argument('--page',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--expected-bytes',type=int,required=True);ap.add_argument('--resume',action='store_true');ap.add_argument('--max-seconds',type=int,default=900);a=ap.parse_args()
assert a.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
assert not a.out.exists()
assert a.resume or not a.out.with_suffix(a.out.suffix+'.partial').exists()
raw=a.page.read_bytes();text=raw.decode('utf-8');assert '1.250.672' in text
class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.urls.extend(v for k,v in attrs if k=='href' and v)
parser=Links();parser.feed(text)
urls=set(u for u in parser.urls if urlsplit(u).netloc=='d.apkpure.net' and urlsplit(u).path=='/b/XAPK/com.readygo.dark.gp' and parse_qs(urlsplit(u).query).get('versionCode')==['1636'])
assert len(urls)==1,'Need one actually observed exact-package/version download link'
url=urls.pop();reserve=5*2**30
assert shutil.disk_usage('D:/').free>2*a.expected_bytes+reserve,'Keep D above5GiB after archive and declared APK extraction'
a.out.parent.mkdir(parents=True,exist_ok=True);partial=a.out.with_suffix(a.out.suffix+'.partial')
started=datetime.now().astimezone().isoformat()
assert 30<=a.max_seconds<=900
cmd=['curl.exe','-4','--http1.1','-sS','--fail','-L','--connect-timeout','15','--max-time',str(a.max_seconds),
    '--max-filesize',str(a.expected_bytes+1),'-o',str(partial),'-w','%{json}']
if a.resume:
    assert partial.is_file() and 0<partial.stat().st_size<a.expected_bytes
    assert partial.open('rb').read(4)==b'PK\x03\x04'
    cmd+=['--continue-at','-']
cmd.append(url)
proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
last=0;low=False
while proc.poll() is None:
    free=shutil.disk_usage('D:/').free
    if free<reserve:low=True;proc.terminate();break
    if time.monotonic()-last>20:
        print(json.dumps({'downloaded_bytes':partial.stat().st_size if partial.exists() else 0,'free_D_GiB':round(free/2**30,3)}),flush=True);last=time.monotonic()
    time.sleep(1)
stdout,stderr=proc.communicate(timeout=15)
try:meta=json.loads(stdout)
except ValueError:meta={}
receipt={'started':started,'finished':datetime.now().astimezone().isoformat(),
    'source_page':'https://apkpure.net/darkrim-survival/com.readygo.dark.gp/download/1.250.672',
    'source_page_file':str(a.page),'source_page_sha256':hashlib.sha256(raw).hexdigest(),
    'observed_download_endpoint':url,'final_host':urlsplit(meta.get('url_effective','')).hostname,
    'http':meta.get('http_code'),'exit':proc.returncode,'head':False,'bytes_downloaded':partial.stat().st_size if partial.exists() else 0,
    'low_disk_stopped':low,'ipv4_for_this_request_only':True,'device_network_changed':False,'credential_used':False,
    'source_provider':'APKPure; not a gamelab or publisher-hosted download','error':stderr.decode('utf-8',errors='replace').strip()}
receipt['resumed_transfer']=a.resume
ok=proc.returncode==0 and receipt['http'] in ([200,206] if a.resume else [200]) and receipt['bytes_downloaded']==a.expected_bytes and not low
if ok:
    with zipfile.ZipFile(partial) as archive:
        manifest=json.loads(archive.read('manifest.json'))
        assert manifest['package_name']=='com.readygo.dark.gp' and manifest['version_name']=='1.250.672' and str(manifest['version_code'])=='1636'
    partial.replace(a.out)
    with a.out.open('rb') as stream:receipt['sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
    receipt['output']=str(a.out)
a.out.with_suffix(a.out.suffix+'.receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'download_complete':ok,'http':receipt['http'],'exit':proc.returncode,'bytes':receipt['bytes_downloaded'],'output':str(a.out) if ok else str(partial),'low_disk_stopped':low}),flush=True)
assert ok,'Download not complete; partial retained, no install'
