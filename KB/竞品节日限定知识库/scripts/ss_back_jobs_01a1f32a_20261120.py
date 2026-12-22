"""Own SS back-half staging/collection; upstream sources and jobs stay read-only."""
import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent; A=R.parent/'美术资产/交付暂存/A主城_20261119'; U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120'); E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120'); D=A/'SS_后半_01a1f32a'; awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def query(argv):return json.loads(subprocess.check_output([awm,*argv],encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['claim-post','stage-encode','collect','record-job','record-native']);ap.add_argument('--batch',default='004');ap.add_argument('--job');ap.add_argument('--input',type=Path);ap.add_argument('--kind',choices=['native','encode','source'],default='native');ap.add_argument('--owned-subset',action='store_true');a=ap.parse_args()
if a.mode=='record-native':
 active_scope=read(D/'范围与进度.json');active_ids={r['id'] for r in active_scope['records'] if not r.get('delegated_to')};assert set(r['id'] for r in read(a.input/'batch.json')['runs'])<=active_ids,'Contains released IDs; do not register or produce them'
 assert a.job and a.input and a.batch.startswith('own_');ids=[r['id'] for r in read(a.input/'batch.json')['runs']];scope=read(D/'范围与进度.json');assert set(ids)<=set(r['id'] for r in scope['records']);status=query(['status',a.job,'--json']);verify=query(['verify',a.job,'--dir',str(a.input),'--no-git','--json']);assert verify['matches'];p=D/'作业.json';d=read(p);assert a.batch not in d['jobs'];d['jobs'][a.batch]={'native_job':a.job,'native_input':str(a.input),'ids':ids,'encode_job':None,'owner':'01a1f32a','business_owner':'01a1f32a','native_state_at_registration':status['state'],'source_verify':verify};write(p,d);print(json.dumps(d['jobs'][a.batch],ensure_ascii=False));sys.exit()
if a.mode=='record-job':
 assert a.job;t=read(D/f'后处理接管_原批{a.batch}.json');p=D/'作业.json';d=read(p);previous=d['jobs'].get(a.batch);attempts=previous.get('prior_encode_attempts',[]) if previous else []
 if previous and previous.get('encode_job') and previous['encode_job']!=a.job:attempts.append({'job':previous['encode_job'],'input':previous['encode_input']})
 encode_input=a.input or E/'导出输入'/f'ss_back_encode_{a.batch}';assert encode_input.resolve().is_relative_to(E.resolve());d['jobs'][a.batch]={**(previous or {}),'native_job':t['native_job'],'native_input':t['native_input'],'ids':t['ids'],'encode_job':a.job,'encode_input':str(encode_input),'owner':'01a1f32a','prior_encode_attempts':attempts};write(p,d);print(json.dumps(d['jobs'][a.batch],ensure_ascii=False));sys.exit()
if a.mode in ('claim-post','stage-encode'):
 if a.batch=='003_retry' or a.batch.startswith('own_'):
  item=read(D/'作业.json')['jobs'][a.batch];source=Path(item['native_input'])
 else:
  registry=read(A/'SS_01a1f316/批量原生作业.json');item=registry['jobs'][a.batch];source=U/'原生输入'/item['native_input']
 job=item['native_job'];source_ids=[r['id'] for r in read(source/'batch.json')['runs']];scope=read(D/'范围与进度.json');owned_ids={r['id'] for r in scope['records'] if not r.get('delegated_to')};ids=[sid for sid in source_ids if sid in owned_ids];assert ids and (a.owned_subset or len(ids)==len(source_ids));assert not item.get('encode_job'),'Upstream already encoding; do not duplicate'
 status=query(['status',job,'--json']);verify=query(['verify',job,'--dir',str(source),'--no-git','--json']);assert status['state']=='passed' and verify['matches']
 proof=E/'原生作业'/job;write(proof/'job_status.json',status);write(proof/'source_verify.json',verify)
 if a.mode=='claim-post':
  record={'at':datetime.now().astimezone().isoformat(),'original_batch':a.batch,'native_job':job,'native_input':str(source),'ids':ids,'postprocessing_owner':'01a1f32a','upstream_encode_job_at_claim':None,'policy':'Reuse immutable original frames; do not rerender/cancel upstream jobs; source capture belongs to original producer; count new self review only once.'};write(D/f'后处理接管_原批{a.batch}.json',record)
  for r in scope['records']:
   if r['id'] in ids and not r.get('qualified'):r.update(state='native_passed_own_encode_pending',postprocessing_takeover=str(D/f'后处理接管_原批{a.batch}.json'))
  scope['at']=record['at'];scope['active_batch']={'original_batch':a.batch,'ids':ids,'native_job':job};write(D/'范围与进度.json',scope)
  p=A/'SS_01a1f316/分工_SS_20261120.md';text=p.read_text(encoding='utf-8');note=f"\n## 后处理归属更新 {record['at']}\n\n原批{a.batch} / 原生作业 `{job}` 已通过且输入匹配；登记时尚无编码作业。以下{len(ids)}条属于本窗有效范围，01a1f32a接管这些ID的编码、自验与报审，请01a1f316不重复处理这些ID。其余ID仍归原窗，不由本窗编码。保留原作业与原源不动，不重新录制。精确ID："+','.join(ids)+'。\n\n机器回执：../SS_后半_01a1f32a/后处理接管_原批'+a.batch+'.json。原序主游标仍158/29200810待源脚本审计，本批先推进可复用原帧。\n';p.write_text(text+note,encoding='utf-8');print(json.dumps(record,ensure_ascii=False))
 else:
  assert (D/f'后处理接管_原批{a.batch}.json').is_file();dest=E/'导出输入'/f'ss_back_encode_{a.batch}';assert not dest.exists();(dest/'tools').mkdir(parents=True)
  for src,name in ((R/'ss_city_encode_worker_01a1f316_20261120.py','encode.py'),(R/'original_gif_codec.py','original_gif_codec.py'),(source/'batch.json','batch.json')):shutil.copyfile(src,dest/name)
  shutil.copytree(source/'requests',dest/'requests');shutil.copyfile(shutil.which('ffmpeg'),dest/'tools/ffmpeg.exe');shutil.copytree(U/'编码依赖_cp310',dest/'wheels')
  if len(ids)!=len(source_ids):
   worker=dest/'encode.py';code=worker.read_text(encoding='utf-8');anchor="for row_index,run in enumerate(batch['runs']):";assert code.count(anchor)==1;worker.write_text(code.replace(anchor,"owned_encoding_ids=set(read(Path('owned_encoding_ids.json')))\nfor row_index,run in enumerate(r for r in batch['runs'] if r['id'] in owned_encoding_ids):"),encoding='utf-8');write(dest/'owned_encoding_ids.json',ids)
  if len(source_ids)!=10:
   worker=dest/'encode.py';code=worker.read_text(encoding='utf-8');anchor="assert len(batch['runs'])==10";assert code.count(anchor)==1;worker.write_text(code.replace(anchor,"assert 1<=len(batch['runs'])<=10"),encoding='utf-8')
  full=read(R.parent/'美术资产/主城皮肤_批次_20261119/SS/batch.json');metadata={r['id']:r for r in full['records'] if r['id'] in source_ids};assert len(metadata)==len(source_ids)
  write(dest/'metadata.json',metadata);write(dest/'source_job.json',{'job':job,'verify':verify,'source_input_sha256':sha(source/'input.json'),'source_APK_sha256':read(source/'input.json')['sha256']});print(json.dumps({'encode_input':str(dest),'native_job':job,'ids':ids},ensure_ascii=False))
else:
 assert a.input and a.job;dest=E/{'native':'原生作业','encode':'导出作业','source':'下载作业'}[a.kind]/a.job;status=query(['status',a.job,'--json']);verify=query(['verify',a.job,'--dir',str(a.input),'--no-git','--json']);assert status['state']=='passed' and verify['matches'];write(dest/'job_status.json',status);write(dest/'source_verify.json',verify)
 (dest/'job.log').write_text(subprocess.check_output([awm,'logs',a.job],encoding='utf-8'),encoding='utf-8')
 p=subprocess.run([awm,'fetch',a.job,'--to',str(dest)],capture_output=True,encoding='utf-8',errors='replace',check=False)
 attempt=dest/'fetch_attempts'/datetime.now().strftime('%Y%m%d_%H%M%S_%f');attempt.mkdir(parents=True)
 (attempt/'stdout.log').write_text(p.stdout,encoding='utf-8');(attempt/'stderr.log').write_text(p.stderr,encoding='utf-8');write(attempt/'result.json',{'returncode':p.returncode,'at':datetime.now().astimezone().isoformat(),'original_job':a.job})
 if p.returncode:print(json.dumps({'fetch_failed':p.returncode,'evidence':str(attempt),'stderr':p.stderr[-1600:]},ensure_ascii=False));raise SystemExit(p.returncode)
 (dest/'fetch.log').write_text(p.stdout,encoding='utf-8');print(json.dumps({'job':a.job,'out':str(dest/'out')},ensure_ascii=False))
