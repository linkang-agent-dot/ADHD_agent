"""Fetch only explicit public original-bundle URLs; no device, account, or Editor."""
import json,urllib.request,hashlib,zlib,concurrent.futures
from pathlib import Path
rows=json.loads(Path('pending_downloads.json').read_text(encoding='utf-8'));out=Path('out');out.mkdir(exist_ok=True)
def fetch(b):
 url='https://lastwar-cdn.akamaized.net/hotupdate/com.fun.lastwar.gp/Android/'+b['name'];r={'url':url,'expected_bytes':b['size'],'expected_crc32':b['crc'],'accepted':False}
 try:
  with urllib.request.urlopen(url,timeout=40) as response:
   r['http']=response.status;data=response.read(b['size']+1)
  r.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),crc32=zlib.crc32(data));r['accepted']=r['http']==200 and len(data)==b['size'] and r['crc32']==b['crc'] and data.startswith(b'UnityFS')
  if r['accepted']:(out/b['name']).write_bytes(data)
 except Exception as e:r['error']=repr(e)
 (out/(b['name']+'.receipt.json')).write_text(json.dumps(r,indent=2),encoding='utf-8');print(json.dumps({'name':b['name'],**r}),flush=True);return r
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(fetch,rows))
(out/'summary.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
if not all(r['accepted'] for r in results):raise SystemExit(1)
