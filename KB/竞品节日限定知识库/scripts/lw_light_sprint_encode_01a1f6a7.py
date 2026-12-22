"""Worker encoding of exact V28 native jobs. Small old-frame references, no full old archive transfer."""
import argparse,hashlib,json,os,re,shutil,subprocess,zipfile,time
from datetime import datetime
from pathlib import Path
import os
def _copy_frozen_file(src,dst):
 try:os.link(src,dst)
 except OSError as ex:
  if getattr(ex,'winerror',None)==17 or ex.errno==18:shutil.copyfile(src,dst)
  else:raise
R=Path(__file__).resolve().parent;E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'));C=R.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();run=lambda args,**kw:subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','status','collect','migrate-queued','prepare-local']);ap.add_argument('--id',required=True);ap.add_argument('--worker',choices=['node16','node27'],default=os.environ.get('LW_LIGHT_ENCODE_WORKER','node27'));a=ap.parse_args();sid=a.id;regp=E/'encode_jobs.json';reg=read(regp) if regp.exists() else {};stage=read(E/'sample_stage.json');row=next(x for x in stage['records'] if x['id']==sid)
if a.mode in ['submit','migrate-queued']:raise SystemExit('AWM_POLICY_1710_BLOCK: new AWM encoding and migration submissions forbidden. Use local ffmpeg. Existing remote status/collect remains available; no forced cancellation.')
_raw_run=run
def run(args,**kwargs):
 args=list(args)
 if a.mode=='prepare-local' and len(args)>1 and args[0]==AWM and args[1]=='run':print('LOCAL_INPUT_PREPARED: no AWM job submitted');raise SystemExit(0)
 if len(args)>1 and args[0]==AWM and args[1]=='run' and '--workspace' in args:
  i=args.index('--workspace')+1;nonce=hashlib.sha256(datetime.now().isoformat().encode()).hexdigest()[:10];args[i]=args[i][:50]+'-'+nonce;assert len(args[i])<=64
 try:return _raw_run(args,**kwargs)
 except subprocess.CalledProcessError as ex:
  log=E/'awm_cli_errors.jsonl'
  with log.open('a',encoding='utf-8') as stream:stream.write(json.dumps({'at':datetime.now().astimezone().isoformat(),'args':args,'returncode':ex.returncode,'stdout':ex.stdout,'stderr':ex.stderr},ensure_ascii=False)+'\n')
  raise RuntimeError('AWM failed: '+(ex.stderr[-700:] if ex.stderr else str(ex.returncode))+'; full error '+str(log)) from None
if a.mode=='migrate-queued':
 entry=reg[sid];s=json.loads(run([AWM,'status',entry['job'],'--json']).stdout)
 proofdir=E/'migration_receipts';proofdir.mkdir(exist_ok=True)
 if s['state']!='cancelled':
  assert s['state']=='queued' or (s['state']=='assigned' and s.get('phase')=='waiting-lock'),'Only cancel our unstarted queued/waiting-lock encoding task'
  (proofdir/(entry['job']+'_before.json')).write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
  run([AWM,'cancel',entry['job']])
  for _ in range(20):
   s=json.loads(run([AWM,'status',entry['job'],'--json']).stdout)
   if s['state']=='cancelled':break
   time.sleep(.5)
 else:
  assert s.get('cancelRequested') and s.get('error')=='external lock: context canceled' and not entry.get('verified'),'Resume only own confirmed external-lock cancellation'
 assert s['state']=='cancelled'
 (proofdir/(entry['job']+'_cancelled.json')).write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
 target=Path(entry['input']);v=json.loads(run([AWM,'verify',entry['job'],'--json'],cwd=target).stdout);assert v['matches'];temp=E/'awm_temp';r=run([AWM,'run','--dir',str(target),'--no-git','--worker',a.worker,'--workspace','lw-light-sprint1-encode-01a1f6a7-'+sid+'-'+a.worker,'--input',entry['source_job']+':native','--output','out/**','--timeout','20m','--detach','--','python','encode.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)));jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs;reg[sid]={'job':jobs[-1],'input':str(target),'source_job':entry['source_job'],'at':datetime.now().astimezone().isoformat(),'worker':a.worker,'prior_cancelled_queued':entry};regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':sid,'new_job':jobs[-1],'old_own_queued_cancelled':entry['job'],'worker':a.worker}));raise SystemExit()
if a.mode in ['submit','prepare-local']:
 assert E.drive.lower()=='d:' and sid not in reg and shutil.disk_usage(E).free>5*2**30
 native=read(E/'jobs.json')['jobs'][sid];assert native['released'] and native['matches'] and native['native_captured'];s=json.loads(run([AWM,'status',native['job'],'--json']).stdout);assert s['state']=='passed' and s.get('hasOutputs')
 target=E/'encode_inputs'/sid;assert not target.exists();target.mkdir(parents=True);base=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/导出输入/ss_remaining_031_cp310')
 dtools=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_原PNG恢复16024_R3/encode_inputs/16024')
 if E.drive.lower()=='d:' and (dtools/'tools/ffmpeg.exe').is_file():base=dtools
 shutil.copytree(base/'tools',target/'tools',copy_function=_copy_frozen_file);shutil.copytree(base/'wheels',target/'wheels',copy_function=_copy_frozen_file)
 shutil.copyfile(R/'lw_light_sprint_encode_worker_01a1f6a7.py',target/'encode.py');shutil.copyfile(R/'lw_half_gif_codec_01a1f316_20261119.py',target/'lw_codec.py');shutil.copyfile(Path(native['input'])/'requests'/(sid+'-cycle.json'),target/'capture_request.json')
 old=row['old_record'];original=Path(old['original_frames']['path']);assert sha(original)==old['original_frames']['sha256'];refs=target/'old_reference';refs.mkdir()
 with zipfile.ZipFile(original) as z:
  names={Path(n).name:n for n in z.namelist()};raw_times=z.read(names['frames.jsonl']);(target/'old_frames.jsonl').write_bytes(raw_times);count=len([x for x in raw_times.decode('utf-8-sig').splitlines() if x.strip()]);selected=[0,count//2,count-1];old_probe=json.loads(z.read(names['probe.json']));assert isinstance(old_probe['missingScripts'],int);expected_missing=old_probe['missingScripts'];request=read(target/'capture_request.json');assert request.get('expectedManualLODCount') is None or request['expectedManualLODCount']==expected_missing
  for i in selected:
   name='frame_%06d.png'%i;(refs/name).write_bytes(z.read(names[name]))
  pixel_review=os.environ.get('LW_LIGHT_SOURCE_PIXEL_REVIEW')
  if pixel_review:
   proof_path=Path(pixel_review);proof=read(proof_path);assert proof['id']==sid and proof['source_job']==old['original_frames']['recovered_from_original_job']
   assert proof['qualified'] and proof['source_pixels_changed'] is False and proof['native_material_gate_completed_whole_interval'] is True and 0<proof['max_exact_magenta_pixels_preserved']<=2
   assert sha(Path(proof['frozen_runtime']['path']))==proof['frozen_runtime']['sha256']
   import sys,io
   sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
   from PIL import Image,ImageChops
   masks=[];max_pixels=0
   for i in range(count):
    im=Image.open(io.BytesIO(z.read(names['frame_%06d.png'%i]))).convert('RGB');red,green,blue=im.split();mask=ImageChops.multiply(ImageChops.multiply(red.point(lambda v:255 if v==255 else 0),green.point(lambda v:255 if v==0 else 0)),blue.point(lambda v:255 if v==255 else 0));bbox=mask.getbbox();points=[]
    if bbox:
     x0,y0,x1,y1=bbox;points=[[x0+k%(x1-x0),y0+k//(x1-x0)] for k,v in enumerate(mask.crop(bbox).getdata()) if v]
    max_pixels=max(max_pixels,len(points));masks.append(points)
   assert max_pixels==proof['max_exact_magenta_pixels_preserved']
   boundary={'source_visual_review_sha256':sha(proof_path),'source_job':proof['source_job'],'old_archive_sha256':old['original_frames']['sha256'],'max_old_exact_magenta_pixels':max_pixels,'per_frame_coordinates':masks,'policy':'new exact RGB255,0,255 accepted only at same-frame original coordinates; unchanged source RGB, no new positions, native material gate still required'}
   (target/'source_pixel_boundary.json').write_text(json.dumps(boundary,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copyfile(proof_path,target/'source_pixel_review.json')
 duration=old.get('timeline_source_duration_seconds') or old['cycle_basis']['captured_original_interval_seconds'];m={'id':sid,'name':row['name'],'old':{k:old[k] for k in ['key','camera','cover','original_frames']},'old_manifest':row['old_approved_manifest'],'frame_count':count,'original_frame_count_from_jsonl':True,'expected_missing_scripts':expected_missing,'selected_frames':selected,'duration':duration,'cover_start':float(old.get('cover_excerpt_start_seconds',0)),'source_job':native['job'],'apk_sha256':native['apk_sha256']};(target/'metadata.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(target/'input.json').write_text(json.dumps({'id':sid,'source_job':native['job'],'encoder_sha256':sha(target/'encode.py'),'source_stage_sha256':sha(E/'sample_stage.json'),'ready':False},indent=2),encoding='utf-8')
 temp=E/'awm_temp';r=run([AWM,'run','--dir',str(target),'--no-git','--worker',a.worker,'--workspace','lw-light-sprint1-encode-01a1f6a7-'+sid+'-'+a.worker,'--input',native['job']+':native','--output','out/**','--timeout','20m','--detach','--','python','encode.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)));matches=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert matches;reg[sid]={'job':matches[-1],'input':str(target),'source_job':native['job'],'at':datetime.now().astimezone().isoformat(),'worker':a.worker};regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(reg[sid],ensure_ascii=False));raise SystemExit()
entry=reg[sid];job=entry['job'];s=json.loads(run([AWM,'status',job,'--json']).stdout)
if a.mode=='status':print(json.dumps({'id':sid,'job':job,'state':s['state']},ensure_ascii=False));raise SystemExit()
assert s['state']=='passed' and s.get('hasOutputs');v=json.loads(run([AWM,'verify',job,'--json'],cwd=entry['input']).stdout);assert v['matches'];fetch=E/'encode_results'/job;fetch.mkdir(parents=True,exist_ok=True);run([AWM,'fetch',job,'--to',str(fetch)]);m=read(fetch/'out/manifest.json');assert m['id']==sid and m['source_job']==entry['source_job']
for k in ['cover','detail','mp4','original_frames','comparison','cover_decoded']:
 p=fetch/'out'/m[k]['path'];assert p.is_file() and p.stat().st_size==m[k]['bytes'] and sha(p)==m[k]['sha256'];m[k]['path']=str(p)
entry.update(result=str(fetch),verified=True,collected_at=datetime.now().astimezone().isoformat());regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');(fetch/'verify.json').write_text(json.dumps(v,indent=2),encoding='utf-8');(fetch/'status.json').write_text(json.dumps(s,indent=2),encoding='utf-8');(fetch/'local_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':sid,'result':str(fetch),'cover_bytes':m['cover']['bytes'],'ready':False},ensure_ascii=False))
