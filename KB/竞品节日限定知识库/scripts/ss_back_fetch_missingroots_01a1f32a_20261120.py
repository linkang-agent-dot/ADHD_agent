"""Fetch only exact indexed missing SS root containers, never a game APK/dependency sweep."""
import hashlib,json,re,shutil,subprocess,zlib
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));assert shutil.disk_usage('D:/').free>=5*2**30
assets=read(U/'官方DLC_0554/asset_rows_GR.json');rows=read(U/'官方DLC_0554/bundle_rows_GR.json');catalog={b['id']:b for b in rows};names={(b['group'],b['name']):b for b in rows};selected={}
for r in read(D/'后半原prefab动态审计.json')['records']:
 if 'original physical source not locally available' not in r.get('unknown_reason',''):continue
 matches=[a for a in assets if a['name']==r['resource_key']];assert len(matches)==1;b=catalog[matches[0]['bundle']];parent=names[(b['group'],b['vfs'])] if b['vfs'] else b;assert re.fullmatch('[0-9a-f]{32}',parent['hash']);selected.setdefault(parent['id'],{'parent':parent,'skin_ids':[]})['skin_ids'].append(r['id'])
assert len(selected)<=6 and shutil.disk_usage(E).free>sum(x['parent']['size'] for x in selected.values())+2*2**30
def fetch(task):
 b=task['parent'];p=E/'原根补取/physical'/b['group']/b['hash'];p.parent.mkdir(parents=True,exist_ok=True);receipt=p.with_suffix('.receipt.json');url=f"https://ss-global-cdn.akamaized.net/assets/bundle/1.27.200.5155/{b['group']}/Android/{b['hash']}"
 if receipt.exists():
  old=read(receipt);assert old['accepted'] and old['url']==url and hashlib.sha256(p.read_bytes()).hexdigest()==old['sha256'];return old
 assert not p.exists();run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','90','--max-filesize',str(b['size']+1024),'-D',str(p.with_suffix('.headers.txt')),'-o',str(p),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace');raw=p.read_bytes() if p.exists() else b''
 try:meta=json.loads(run.stdout)
 except ValueError:meta={}
 accepted=run.returncode==0 and meta.get('http_code')==200 and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'];result={'at':datetime.now().astimezone().isoformat(),'skin_ids':task['skin_ids'],'catalog_parent':b,'url':url,'path':str(p),'http':meta.get('http_code'),'exit':run.returncode,'actual_bytes':len(raw),'expected_bytes':b['size'],'crc32':zlib.crc32(raw),'expected_crc32':b['crc'],'sha256':hashlib.sha256(raw).hexdigest(),'accepted':accepted,'error':run.stderr[:300]};receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(fetch,selected.values()))
out=D/'六根官方补源回执.json';out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':results,'accepted_count':sum(r['accepted'] for r in results),'new_APK_downloaded':False,'game_installed':False,'dependencies_not_downloaded':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'receipt':str(out),'accepted':sum(r['accepted'] for r in results),'total':len(results),'bytes':sum(r['actual_bytes'] for r in results)},ensure_ascii=False));assert all(r['accepted'] for r in results)
