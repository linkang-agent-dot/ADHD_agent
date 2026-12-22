"""Four short automatic roots; keep the legacy-only86 aside and capture25 long enough for controller transitions."""
import json,shutil,os,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');src=E/'原生输入/ss_back_unknown5_r8';out=E/'原生输入/ss_back_unknown4_r8_cycles';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();ids=['29200044','29200045','29200087','29200025'];assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(src/name,out/name)
shutil.copytree(src/'runtime-source',out/'runtime-source');runs=[]
for sid in ids:
 run=next(r for r in read(src/'batch.json')['runs'] if r['id']==sid)
 if sid=='29200025':run=dict(run,seconds=20,source_clip_interval_seconds_before_controller_extension=run['seconds'],continuous_original_playback_note='Twenty seconds continuous original automatic controller playback; no clip/rate/field edits; enough observation for original nonloop state transitions, actual completeness still checked from native clocks.')
 runs.append(run)
 for label in ['diagnostic','cycle']:
  cfg=read(src/'requests'/(sid+'-'+label+'.json'))
  if sid=='29200025' and label=='cycle':cfg['seconds']=20
  (out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in cfg['bundles']:
   target=out/'original-bundles'/b['file']
   if not target.exists():os.link(src/'original-bundles'/b['file'],target)
identity=read(src/'input.json');identity.update(revision=out.name,selected_ids=ids,parent_frozen_input=str(src),parent_frozen_input_sha256=sha(src/'input.json'),legacy_only_86_excluded=True,original_Night_unknown_enum_preserved=True,host_invokes_world_Show_Hide=False,source_resources_changed=False);(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(out/'batch.json').write_text(json.dumps({'runs':runs,'scope':'Four retained automatic source roots only; legacy-only86 not attempted; no world day/night switching'},ensure_ascii=False,indent=2),encoding='utf-8');worker=out/'device_batch.py';s=worker.read_text(encoding='utf-8');old="raw=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.').stdout;dest.mkdir(parents=True,exist_ok=True);base=dest.resolve()";assert s.count(old)==1;new="raw=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.').stdout\n prior=sum(p.stat().st_size for p in out.rglob('*') if p.is_file());required=int(len(raw)*2.2+prior*1.1+256*2**20)\n assert shutil.disk_usage('.').free>required,'Insufficient space for original frames and artifact spool; no source files deleted'\n dest.mkdir(parents=True,exist_ok=True);base=dest.resolve()";worker.write_text(s.replace(old,new),encoding='utf-8');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';plan={'input':str(out),'input_sha256':sha(out/'input.json'),'ids':ids,'seconds':[r['seconds'] for r in runs],'source_MiB':sum(p.stat().st_size for p in (out/'original-bundles').glob('*'))/2**20,'job':None,'qualified_count':0};(D/'R8未知枚举自动4根_待原生.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(plan,ensure_ascii=False))
