"""Reuse exact original P&S APK set; collect only public resource URLs/metadata."""
import json,re
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\_awm\20261117\pns_smoke\input')
OUT=Path(r'D:\gamelab_cache\_awm\20261119\pns_night_01a1f316_cdn')
assert not OUT.exists();OUT.mkdir(parents=True)
for p in SRC.glob('*.apk'):(OUT/p.name).hardlink_to(p)
(OUT/'apk-inputs.sha256').write_bytes((SRC/'apk-inputs.sha256').read_bytes())
runner=(SRC/'run.sh').read_text(encoding='utf-8');assert runner.count('python3 guest_probe.py')==1
runner=runner.replace('python3 guest_probe.py','python3 guest_probe.py\npython3 resource_probe.py')
(OUT/'run.sh').write_bytes(runner.encode('utf-8'))
probe=(SRC/'guest_probe.py').read_text(encoding='utf-8');assert probe.count('time.sleep(165)')==1
probe=probe.replace('time.sleep(165)','time.sleep(225)').replace('after_cancel_180s','after_cancel_240s')
(OUT/'guest_probe.py').write_bytes(probe.encode('utf-8'))
collector='''import json,os,re,subprocess,urllib.parse
from pathlib import Path
out=Path('out');pkg='com.global.ztmslg';adb=[os.environ['AWM_ADB'],'-s',os.environ['ANDROID_SERIAL']]
def call(*a):return subprocess.run(adb+list(a),capture_output=True,encoding='utf-8',errors='replace',timeout=35)
clock=call('shell','date','-u').stdout.strip();pid=call('shell','pidof',pkg).stdout.strip().split();urls=[]
for p in pid:
 if not p.isdigit():continue
 text=call('logcat','-d','--pid='+p,'-t','5000').stdout
 for u in sorted(set(re.findall(r'https?://[^\\s\\x00<>"\\x27]+',text))):
  if not any(k in u.lower() for k in ['cdn','assetbundle','version','server.json','37games']):continue
  try:
   parts=urllib.parse.urlsplit(u);safe=urllib.parse.urlunsplit((parts.scheme,parts.netloc,parts.path,'',''))
  except ValueError:continue
  if safe not in urls:urls.append(safe)
listing=call('shell','find','/sdcard/Android/data/'+pkg+'/files','-maxdepth','3','-type','f')
resources=[]
for p in listing.stdout.splitlines():
 if Path(p).name not in ['server.json','Version.txt','PackageVersion.txt','VersionTime.txt']:continue
 data=subprocess.run(adb+['exec-out','cat',p],capture_output=True,timeout=30)
 if data.returncode or len(data.stdout)>4*2**20:continue
 name=Path(p).name
 if name=='server.json':
  try:
   j=json.loads(data.stdout);j={k:j[k] for k in ['cdn','versionPath','appVersion'] if k in j};payload=json.dumps(j).encode()
  except (ValueError,TypeError):continue
 else:payload=data.stdout
 target=out/('resource_'+name);target.write_bytes(payload);resources.append({'name':name,'bytes':len(payload)})
e={'job':os.environ.get('AWM_JOB_ID'),'serial':os.environ['ANDROID_SERIAL'],'package':pkg,'device_utc':clock,'public_resource_urls_no_query':urls,'resource_metadata':resources,'external_resource_file_count':len(listing.stdout.splitlines()) if listing.returncode==0 else None,'resource_directory_readable':listing.returncode==0,'scope':'Only our newly installed game resource metadata; no raw logcat, account UI, login response, token or other package files retained'}
(out/'resource_cdn_probe.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8');print('RESOURCE_CDN_PROBE '+json.dumps(e,ensure_ascii=False),flush=True)
'''
compile(collector,'resource_probe.py','exec');(OUT/'resource_probe.py').write_bytes(collector.encode('utf-8'))
print(json.dumps({'input':str(OUT),'package':'com.global.ztmslg','seconds':240,'original_APKs_hardlinked':True,'capture':'game-only privacy gate inherited','cleanup':'worker automatically uninstalls only newly installed package'},ensure_ascii=False))
