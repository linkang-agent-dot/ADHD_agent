"""AWM standard-library SS source downloader. No device, APK, package installation, or whole-game fetch."""
import concurrent.futures,http.client,ssl,json,hashlib,zlib,time,threading,re,sys,shutil
from pathlib import Path
from urllib.parse import quote_plus
sys.stdout.reconfigure(encoding='utf-8')
plan=json.loads(Path('download_plan.json').read_text(encoding='utf-8-sig'));assert len(plan['selected_ids'])==10 and plan['version']=='1.27.200.5155'
rows=plan['downloads'];assert sum(r['size'] for r in rows)<=4*2**30 and shutil.disk_usage('.').free>sum(r['size'] for r in rows)+2*2**30
out=Path('out');out.mkdir(exist_ok=True);stop=threading.Event();local=threading.local();start=time.monotonic();results=[];done_bytes=0;lock=threading.Lock()
def download(r):
 if stop.is_set():return None
 assert r['group'] in ('G','R') and re.fullmatch(r'[A-Za-z0-9_.-]+',r['hash']) and '.apk' not in r['hash'].lower() and '.xapk' not in r['hash'].lower()
 path=f"/assets/bundle/{plan['version']}/{r['group']}/Android/{quote_plus(r['hash'],safe='')}";target=out/'physical'/r['group']/r['hash'];target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists()
 record={'physical_source':r,'url':'https://ss-global-cdn.akamaized.net'+path,'path':target.as_posix(),'expected_bytes':r['size'],'expected_crc32':r['crc'],'accepted':False,'attempts':[]};total=0
 try:
  for attempt in range(2):
   connection=getattr(local,'connection',None)
   if connection is None:connection=http.client.HTTPSConnection('ss-global-cdn.akamaized.net',timeout=45,context=ssl.create_default_context());local.connection=connection
   connection.request('GET',path,headers={'Accept-Encoding':'identity','User-Agent':'SSOriginalResourceAudit/1.0'});response=connection.getresponse();record['http']=response.status;digest=hashlib.sha256();crc=total=0;current=target if attempt==0 else target.with_name(target.name+'.retry503');assert not current.exists()
   with current.open('wb') as f:
    while True:
     block=response.read(256*1024)
     if not block:break
     total+=len(block);assert total<=r['size']+1024,'Response exceeds original index bound';f.write(block);digest.update(block);crc=zlib.crc32(block,crc)
   record.update(path=current.as_posix(),actual_bytes=total,crc32=crc,sha256=digest.hexdigest(),accepted=response.status==200 and total==r['size'] and crc==r['crc'])
   record['attempts'].append({k:record[k] for k in ('path','http','actual_bytes','crc32','sha256','accepted')})
   if response.status!=503 or attempt==1:break
   connection.close();local.connection=None;time.sleep(2)
  if not record['accepted']:stop.set()
 except Exception as exc:
  record.update(actual_bytes=total,error=str(exc)[:500]);stop.set()
 target.with_suffix(target.suffix+'.receipt.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
 return record
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 futures=[pool.submit(download,r) for r in rows]
 for future in concurrent.futures.as_completed(futures):
  if future.cancelled():continue
  result=future.result()
  if result is None:continue
  results.append(result);done_bytes+=result.get('actual_bytes',0)
  with (out/'download_receipts.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(result,ensure_ascii=False)+'\n')
  if len(results)%25==0 or not result['accepted']:print(json.dumps({'done':len(results),'planned':len(rows),'accepted':sum(r['accepted'] for r in results),'MiB':round(done_bytes/2**20,1),'seconds':round(time.monotonic()-start,1),'failure':result if not result['accepted'] else None},ensure_ascii=False),flush=True)
  if stop.is_set():
   for pending in futures:pending.cancel()
report={'selected_ids':plan['selected_ids'],'physical_planned':len(rows),'accepted':sum(r['accepted'] for r in results),'bytes':done_bytes,'seconds':time.monotonic()-start,'stop_on_unrecovered_invalid_response':True,'parallelism':4,'maximum_same_URL_HTTP503_retry':1,'retry_other_status_or_CRC_mismatch':False,'new_APK_downloaded':False,'game_installed':False,'device_used':False,'receipts':results,'complete':len(results)==len(rows) and all(r['accepted'] for r in results)}
(out/'download_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='receipts'},ensure_ascii=False),flush=True);raise SystemExit(0 if report['complete'] else 2)
