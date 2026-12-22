"""Try the actual native manifest filename at the public original CDN; bounded probe."""
import json,hashlib,urllib.request,urllib.error
from pathlib import Path
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
route=json.loads((D/'atlas_manifest_real_names.json').read_text(encoding='utf-8'))['records'][0]
cdn=json.loads((D/'ztmslg_2022_server_live.json').read_text(encoding='utf-8'))['cdn'];name=route['atlas']['guidName'];out=D/'bundle_probe';out.mkdir(exist_ok=True)
results=[]
for prefix in ['', 'ABAsset/']:
 url=cdn.rstrip('/')+'/'+prefix+name
 try:
  with urllib.request.urlopen(url,timeout=20) as response:
   data=response.read(4*2**20+1);status=response.status
 except urllib.error.HTTPError as e:results.append({'url':url,'http':e.code});continue
 except (OSError,TimeoutError) as e:results.append({'url':url,'error':str(e)});continue
 assert len(data)<=4*2**20,'Probe exceeds source expected size; do not retain'
 md5=hashlib.md5(data).hexdigest().upper();matched=md5==route['atlas']['md5'].upper();row={'url':url,'http':status,'bytes':len(data),'md5':md5,'expected_md5':route['atlas']['md5'],'matched':matched,'magic':data[:12].hex()}
 if matched:
  p=out/route['atlas']['guidName'];p.write_bytes(data);row['saved']=str(p)
 results.append(row)
 if matched:break
(D/'bundle_guid_probe_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(results,ensure_ascii=False))
