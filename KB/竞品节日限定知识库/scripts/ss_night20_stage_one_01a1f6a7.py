"""One root per native job with measured raw-pull/spool disk reserve; original timing unchanged."""
import argparse,hashlib,json,os,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True,choices=['29200687','29200860','29200861','29200869','29200870']);ap.add_argument('--probe',action='store_true');a=ap.parse_args();E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();sid=a.id;label=sid+('_probe' if a.probe else '_full');out=E/'原生输入'/('ss_one_'+label);assert not out.exists()
parent=E/'原生输入'/('ss_visibility_002' if sid=='29200687' else 'ss_visibility_001');batch=read(parent/'batch.json');run=next(r for r in batch['runs'] if r['id']==sid);P=E/('UnityProjectVisibilityR2' if sid=='29200687' else 'UnityProjectVisibilityR1');build=read(P/'outputs/build-result.json');process=read(P/'outputs/android-process-result.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0
semantic=read(P/'outputs/semantic-source.json')
for p,h in semantic['source_files'].items():assert sha(P/p)==h
out.mkdir(parents=True);(out/'requests').mkdir();(out/'original-bundles').mkdir();shutil.copyfile(P/'outputs/SsOriginalCapture.apk',out/'SsOriginalCapture.apk');shutil.copyfile(P/'outputs/semantic-source.json',out/'semantic-source.json')
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(parent/name,out/name)
pkg='com.tap4fun.ssvisibilityr201a1f6a7' if sid=='29200687' else 'com.tap4fun.ssvisibility01a1f6a7'
worker=out/'device_batch.py';s=worker.read_text(encoding='utf-8');s=s.replace("PKG='com.tap4fun.ssvisibility01a1f6a7'","PKG='"+pkg+"'");anchor='dest.mkdir(parents=True,exist_ok=True);base=dest.resolve()';assert s.count(anchor)==1;s=s.replace(anchor,"assert shutil.disk_usage('.').free>2*len(raw)+256*2**20,'Refuse pull before native/spool disk pressure';"+anchor);worker.write_text(s,encoding='utf-8')
for capture,kind in [(False,'diagnostic'),(True,'cycle')]:
 cfg=read(parent/'requests'/(sid+'-'+kind+'.json'));cfg['seconds']=6 if a.probe else run['seconds']
 if sid=='29200687':cfg['originalZeroSizeBillboardSlots']=semantic['originalZeroSizeBillboardSlots']
 (out/'requests'/(sid+'-'+kind+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
 for b in cfg['bundles']:
  target=out/'original-bundles'/b['file'];src=parent/'original-bundles'/b['file'];assert sha(src)==b['sha256']
  if not target.exists():os.link(src,target)
shutil.copytree(P/'Assets',out/'runtime-source',ignore=shutil.ignore_patterns('*.unity','*.asset','*.meta','*.png','*.jpg'))
(out/'batch.json').write_text(json.dumps({'runs':[dict(run,seconds=6 if a.probe else run['seconds'])],'diagnostic_only':a.probe,'disk_guard':'One root per job; before unpacking native phone tar, reserve twice actual tar bytes plus256MiB'},ensure_ascii=False,indent=2),encoding='utf-8')
identity={'ids':[sid],'sha256':sha(out/'SsOriginalCapture.apk'),'package':pkg,'original_period_seconds':run['seconds'],'probe_only':a.probe,'source_previous_input':str(parent),'source_previous_input_sha256':sha(parent/'input.json'),'semantic_source_sha256':sha(out/'semantic-source.json'),'source_unchanged':True,'ready':False,'originalZeroSizeBillboardSlots':semantic.get('originalZeroSizeBillboardSlots',[])};(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'case':label,'input':str(out),'period':identity['original_period_seconds'],'probe_only':a.probe,'package':pkg},ensure_ascii=False))
