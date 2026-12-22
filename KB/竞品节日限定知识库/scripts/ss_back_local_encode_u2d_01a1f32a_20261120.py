"""Encode one collected native batch locally; exact source proof, no AWM encoder job."""
import argparse,json,hashlib,shutil,os,sys,subprocess,time
from pathlib import Path
from datetime import datetime
import numpy,PIL
ap=argparse.ArgumentParser();ap.add_argument('--batch',required=True);a=ap.parse_args();assert a.batch.startswith('own_u2d')
S=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');B=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
registry=B/'作业.json';jobs=rd(registry);job=jobs['jobs'][a.batch];assert not job.get('encode_job') and not job.get('local_encode_receipt');native=job['native_job'];source=Path(job['native_input']);subset=Path(job.get('encoding_subset_input',str(source)));batch=rd(subset/'batch.json');ids=[r['id'] for r in batch['runs']];assert 5<=len(ids)<=10 and shutil.disk_usage('D:/').free>=5*2**30
# A jointly captured device job remains verified against its full immutable input.
# Only this window's previously prepared five roots enter the local encoder.
if subset.resolve()!=source.resolve():
 joint_runs={r['id']:r for r in rd(source/'batch.json')['runs']};assert ids==job['ids'] and set(ids)<set(joint_runs)
 for run in batch['runs']:
  assert run['seconds']==joint_runs[run['id']]['seconds']
  request=subset/'requests'/(run['id']+'-cycle.json');cfg=rd(request)
  for original in [request,*[subset/'original-bundles'/r['file'] for r in cfg['bundles']]]:
   candidate=source/original.relative_to(subset);assert candidate.is_file() and sha(original)==sha(candidate)
 assert sha(subset/'SsOriginalCapture.apk')==sha(source/'SsOriginalCapture.apk')
approved_ids={r['id'] for r in rd(B.parent/'SS_01a1f316/leader已批_汇总/manifest.json')['records']}
assert not set(ids)&approved_ids,'Leader09:21: approved IDs complete; skip instead of reencoding or resubmitting'
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');query=lambda args:json.loads(subprocess.check_output([awm,*args],encoding='utf-8'));status=query(['status',native,'--json']);verify=query(['verify',native,'--dir',str(source),'--no-git','--json']);assert status['state']=='passed' and verify['matches'];N=Path(job.get('native_output',str(D/'原生作业'/native/'out')));assert N.resolve().is_relative_to(Path('D:/').resolve());receipt=rd(N/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed'];assert all(next(r for r in receipt['runs'] if r['id']==sid)['captured'] for sid in ids)
artifact_recovery=None
if job.get('native_artifact_recovery_receipt'):
 p=Path(job['native_artifact_recovery_receipt']);assert sha(p)==job['native_artifact_recovery_receipt_sha256'];cert=rd(p)
 assert cert['producer_job']==native and Path(cert['producer_input']).resolve()==source.resolve()
 assert cert['source_frames_rerendered'] is False and cert['device_return_verified'] and cert['receipt_sha256']==sha(N/'receipt.json')
 assert Path(cert['shared_readonly_out']).resolve()==N.resolve()
 artifact_status=query(['status',cert['artifact_collection_job'],'--json']);assert artifact_status['state']=='passed'
 artifact_recovery={'receipt':str(p),'sha256':sha(p),'record':cert,'collection_status':artifact_status,'new_recording':False}
run_id='local_'+a.batch;inp=D/'导出输入'/run_id;target=D/'导出作业'/run_id;assert not inp.exists() and not target.exists();inp.mkdir();target.mkdir();(inp/'tools').mkdir();shutil.copyfile(S/'ss_city_encode_worker_01a1f316_20261120.py',inp/'encode.py');shutil.copyfile(D/'导出输入/ss_back_encode_own_light3_r12_pc39/original_gif_codec.py',inp/'original_gif_codec.py');ffmpeg=Path(shutil.which('ffmpeg'));assert ffmpeg.is_file();shutil.copyfile(ffmpeg,inp/'tools/ffmpeg.exe');shutil.copyfile(subset/'batch.json',inp/'batch.json');shutil.copytree(subset/'requests',inp/'requests');shutil.copytree(N,inp/'native/out',copy_function=os.link)
full=rd(S.parent/'美术资产/主城皮肤_批次_20261119/SS/batch.json');metadata={r['id']:r for r in full['records'] if r['id'] in ids};assert len(metadata)==len(ids);(inp/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8');(inp/'source_job.json').write_text(json.dumps(dict(job=native,verify=verify,source_input_sha256=sha(source/'input.json'),source_APK_sha256=rd(source/'input.json')['sha256']),ensure_ascii=False,indent=2),encoding='utf-8')
p=inp/'encode.py';s=p.read_text(encoding='utf-8');old="assert len(batch['runs'])==10";assert s.count(old)==1;s=s.replace(old,"assert 5<=len(batch['runs'])<=10")
anchor="  record.update(cover_crop_union_all_window_frames=";assert s.count(anchor)==1
gate="""  assert probe['u2dCount']==len(cfg['sourceInactiveU2D'])==2 and probe['u2dRejectedCallbacks']==0
  assert probe['u2dWidgetConstruct']>=2 and probe['u2dSpriteConstruct']>=1 and probe['u2dTextConstruct']>=1
  assert len(probe['originalU2DStates'])==2 and all('active=False' in x for x in probe['originalU2DStates'])
  assert len(probe['originalInactiveSortingStates'])==len(cfg['sourceInactiveSorting'])==4 and all('active=False' in x for x in probe['originalInactiveSortingStates'])
  assert probe['originalSortingOrderStartCalls']==probe['originalSortingOrderUpdateCalls']==0
  record['original_inactive_U2D_runtime_evidence']={k:probe[k] for k in ['u2dScope','u2dCount','u2dWidgetConstruct','u2dSpriteConstruct','u2dTextConstruct','u2dRejectedCallbacks','originalU2DStates','originalInactiveSortingStates','originalSortingOrderStartCalls','originalSortingOrderUpdateCalls']}
  record['UI_active_lifecycle_equivalence_asserted']=False
""";s=s.replace(anchor,gate+anchor);anchor="  (dest/'record.json').write_text";assert s.count(anchor)==1;s=s.replace(anchor,"  record['display_note']+='；原资源默认激活形态·原禁用名称栏未展示，原UI主动功能未还原'\n"+anchor);compile(s,str(p),'exec');p.write_text(s,encoding='utf-8')
environment=dict(python=sys.version,python_executable=sys.executable,numpy=numpy.__version__,pillow=PIL.__version__,ffmpeg_sha256=sha(inp/'tools/ffmpeg.exe'),wheels_injected=False,encoding_location='local',AWM_encoding_submitted=False)
(inp/'environment.json').write_text(json.dumps(environment,ensure_ascii=False,indent=2),encoding='utf-8');small=[inp/'encode.py',inp/'original_gif_codec.py',inp/'batch.json',inp/'metadata.json',inp/'source_job.json',inp/'environment.json',*sorted((inp/'requests').glob('*.json'))];frozen={str(p.relative_to(inp)):sha(p) for p in small}
proof=dict(at=datetime.now().astimezone().isoformat(),run_id=run_id,kind='local_encoding',AWM_job_id=None,source_native_job=native,source_native_status=status,source_native_input_verify=verify,source_native_receipt_sha256=sha(N/'receipt.json'),source_native_output=str(N),source_native_input=str(source),encoding_subset_input=str(subset),encoding_subset_batch_sha256=sha(subset/'batch.json'),capture_producer=job.get('capture_producer','01a1f32a'),input=str(inp),input_files_sha256=frozen,environment=environment,source_frames_hardlinked_same_drive=True,ids=ids,started=True,exit_code=None)
if artifact_recovery:proof['native_artifact_collection_recovery']=artifact_recovery
(target/'local_process.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');env=dict(os.environ,TEMP=str(D/'本机编码临时'),TMP=str(D/'本机编码临时'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',SS_SOURCE_JOB=native);Path(env['TEMP']).mkdir(exist_ok=True);start=time.monotonic()
with (target/'stdout.log').open('w',encoding='utf-8') as stdout,(target/'stderr.log').open('w',encoding='utf-8') as stderr:r=subprocess.run([sys.executable,'-X','utf8','encode.py'],cwd=inp,env=env,stdout=stdout,stderr=stderr)
proof.update(finished_at=datetime.now().astimezone().isoformat(),elapsed_seconds=time.monotonic()-start,exit_code=r.returncode);assert all(sha(inp/k)==v for k,v in frozen.items()),'Local encoding input mutated';report=inp/'out/manifest.json'
if report.exists():proof.update(output_manifest=str(report),output_manifest_sha256=sha(report))
(target/'local_process.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');assert r.returncode==0,(r.returncode,str(target/'stderr.log'));result=rd(report);assert len(result['records'])==len(ids) and not result['blocked'],result['blocked'];os.rename(inp/'out',target/'out');proof['output_manifest']=str(target/'out/manifest.json');proof['output_manifest_sha256']=sha(target/'out/manifest.json');(target/'local_process.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
new=rd(registry);item=new['jobs'][a.batch];assert item['native_job']==native and not item.get('local_encode_receipt');item.update(encoding_kind='local',encode_job=None,encode_input=str(inp),local_encode_run_id=run_id,local_encode_output=str(target/'out'),local_encode_receipt=str(target/'local_process.json'),local_encode_receipt_sha256=sha(target/'local_process.json'));registry.write_text(json.dumps(new,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(run_id=run_id,AWM_job_id=None,out=str(target/'out'),receipt=str(target/'local_process.json'),manifest_sha256=proof['output_manifest_sha256'],candidates=len(result['records']),qualified_count=0),ensure_ascii=False))
