"""Source-derived SS official index probe; E-only, bounded, stops on first failed response."""
import argparse,json,hashlib,subprocess,shutil,zlib
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';D=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--probe-index',action='store_true',required=True);ap.add_argument('--group',choices=['G','R'],default='G');a=ap.parse_args()
assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=2*2**30
proof=read(E/'来源证据/原元数据资源URL字面量.json');assert any(r['text']=='http://ss-global-cdn.akamaized.net' for r in proof['records'])
native=(E/'来源证据/AssetPathUtils_原URL拼接.txt').read_text(encoding='utf-8');assert '{0}/assets/bundle/{1}/{2}/{3}/{4}' in native and '"Android"' in native
catalog=D/'remote_xapk/com.kingsgroup.sos_index.json';entries={r['name']:r for r in read(catalog)['entries']};version='1.27.200.5155';results=[]
for kind in ('list','assets','dependences'):
 filename=f'bundle_{kind}_{a.group}_{version}.json';entry=entries[f'assets/GameAssets/AssetBundle2/{a.group}/Android/'+filename]
 url=f'https://ss-global-cdn.akamaized.net/assets/bundle/{version}/{a.group}/Android/{filename}'
 target=O/'indices'/filename;target.parent.mkdir(parents=True,exist_ok=True);receipt=target.with_suffix('.receipt.json')
 if receipt.exists():
  old=read(receipt);assert old['url']==url
  results.append(old)
  if not old['accepted']:break
  assert target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest()==old['sha256'];continue
 assert not target.exists(),'Keep prior responses; inspect before reusing names'
 run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','45','--max-filesize',str(entry['bytes']+1024),'-D',str(target.with_suffix('.headers.txt')),'-o',str(target),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace')
 try:meta=json.loads(run.stdout)
 except ValueError:meta={}
 raw=target.read_bytes() if target.is_file() else b'';accepted=run.returncode==0 and meta.get('http_code')==200 and len(raw)==entry['bytes'] and zlib.crc32(raw)==entry['crc32']
 row={'at':datetime.now().astimezone().isoformat(),'url':url,'url_derivation':'Original metadata default CDN, original AssetPathUtils.GetRemoteBundleUrl non-wem format: RemoteCDN/assets/bundle/version/bundleType/platform/EscapeURL(bundleName); HTTPS transport upgrade on same host','source_binary_URL_evidence':str(E/'来源证据/AssetPathUtils_原URL拼接.txt'),'source_literal_evidence':str(E/'来源证据/原元数据资源URL字面量.json'),'original_cached_APK_file_index':str(catalog),'index_name':filename,'expected_bytes':entry['bytes'],'expected_crc32':entry['crc32'],'http':meta.get('http_code'),'exit':run.returncode,'actual_bytes':len(raw),'crc32':zlib.crc32(raw),'sha256':hashlib.sha256(raw).hexdigest(),'magic_hex':raw[:32].hex(),'error':run.stderr[:400],'accepted':accepted,'path':str(target),'response_preview':raw[:200].decode('utf-8','replace') if not accepted else None,'new_APK_downloaded':False,'game_installed':False}
 write(receipt,row);results.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
 if not accepted:break
result={'at':datetime.now().astimezone().isoformat(),'authority':'leader05:54: only SS313 missing roots and required official DLC; no APK/install; all new source data E; D>=5GiB; stop on missing response','version':version,'receipts':results,'accepted_indices':sum(r['accepted'] for r in results),'status':'official_indices_verified' if len(results)==3 and all(r['accepted'] for r in results) else 'blocked_official_index_unavailable_or_validation_failed','new_APK_downloaded':False,'game_installed':False,'root_bundles_downloaded':0,'D_free_GiB':shutil.disk_usage('D:/').free/2**30,'E_free_GiB':shutil.disk_usage(E).free/2**30}
write(O/('官方取源探针.json' if a.group=='G' else '官方取源探针_R.json'),result);print(json.dumps({k:v for k,v in result.items() if k!='receipts'},ensure_ascii=False))
