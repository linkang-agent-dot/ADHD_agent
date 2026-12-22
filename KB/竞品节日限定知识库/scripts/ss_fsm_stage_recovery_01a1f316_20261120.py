"""Prepare original1472 longer-cycle capture and1638 source-FSM encode input, never edit old inputs."""
import json,hashlib,shutil,os,sys,subprocess,copy
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(R));from ss_original_fsm_clock_01a1f316_20261120 import verify_original_fsm
idx=read(E/'时钟分析/原控制器/index.json');analysis=E/'时钟分析/20261120-015134-da6f0b/out'
for sid in ['29201638','29201472']:
 times=[json.loads(x) for x in (analysis/sid/'frames.jsonl').read_text().splitlines()];cfg=read(E/'原生输入'/('ss_bulk_002_v4' if sid=='29201638' else 'ss_bulk_retry_R001_v4')/'requests'/(sid+'-cycle.json'));proof=next(r['entries'] for r in idx if r['id']==sid)
 try:
  result=verify_original_fsm(times,times[0]['animators'][0],cfg,proof);assert sid=='29201638';print('ORIGINAL1638_FSM_PASS',result)
 except AssertionError as ex:
  assert sid=='29201472';print('OLD1472_FULL_CYCLE_CORRECTLY_REJECTED',str(ex))
 if sid=='29201638':
  bad=copy.deepcopy(times)
  for t in bad:
   for s in t['animators']:s['normalizedTime']=times[0]['animators'][0]['normalizedTime']
  try:verify_original_fsm(bad,bad[0]['animators'][0],cfg,proof)
  except AssertionError:print('STOPPED_CLOCK_CORRECTLY_REJECTED')
  else:raise AssertionError('negative stopped-clock fixture unexpectedly accepted')
src=E/'原生输入/ss_bulk_retry_R001_v4';D=E/'原生输入/ss_bulk_retry_R002_v4';assert not D.exists();D.mkdir();(D/'requests').mkdir();shutil.copytree(src/'runtime-source',D/'runtime-source');(D/'original-bundles').mkdir()
for p in (src/'original-bundles').glob('*.unity3d'):os.link(p,D/'original-bundles'/p.name)
for n in ['SsOriginalCapture.apk','png_probe.py','device_batch.py']:os.link(src/n,D/n)
sid='29201472'
for label in ['diagnostic','cycle']:
 cfg=read(src/'requests'/(sid+'-'+label+'.json'));cfg['seconds']=40;(D/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
batch=read(src/'batch.json');batch['runs']=[r for r in batch['runs'] if r['id']==sid];batch['runs'][0]['seconds']=40;batch['interval_reason']='Original controller has idle4s -> lookaournd28.233s -> NewState same4s -> idle;40s records complete native cycle. No speed/state override.';(D/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8');identity=read(src/'input.json');identity.update(revision=D.name,interval_change_reason=batch['interval_reason']);(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print('NEW_NATIVE_INPUT',str(D))
