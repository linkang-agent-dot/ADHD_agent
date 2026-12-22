"""Freeze three original full-interval roots plus one six-second ordinary regression in R13."""
import json,hashlib,shutil,os
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=D/'UnityProjectNeutralR13';O=D/'原生输入/ss_back_neutral3_reg1_r13';assert not O.exists() and shutil.disk_usage('D:/').free>=5*2**30
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert rd(P/'outputs/build-result.json')['result']=='Succeeded' and rd(P/'outputs/build-result.json')['errors']==0 and rd(P/'outputs/android-process-result.json')['exitCode']==0
roots=[('29201387',E/'原生输入/ss_back_nexgen6_r3_pixelfit'),('29201564',E/'原生输入/ss_back_r3_retry1564_cover1454'),('29201336',D/'原生输入/ss_back_1336_r12'),('29201145',E/'原生输入/ss_back_nexgen6_r3_pixelfit')]
O.mkdir();(O/'requests').mkdir();(O/'original-bundles').mkdir();(O/'runtime-source').mkdir()
for n in ['device_batch.py','png_probe.py']:shutil.copyfile(D/'原生输入/ss_back_1336_r12'/n,O/n)
shutil.copyfile(P/'outputs/SsOriginalCapture.apk',O/'SsOriginalCapture.apk');shutil.copyfile(P/'outputs/semantic-source.json',O/'semantic-source.json')
for p in (P/'Assets').rglob('*'):
 if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']:
  out=O/'runtime-source'/p.relative_to(P/'Assets');out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out)
for name in ['build-result.json','android-process-result.json','android-launch-guard.json','ndk-preferences-before.json','ndk-preferences-after.json']:shutil.copyfile(P/'outputs'/name,O/'runtime-source'/name)
graphrows=[];scripts=[];runs=[];source_proofs=[]
for sid,src in roots:
 identity=rd(src/'input.json');gp=Path(identity['original_PPtr_closure']);assert sha(gp)==identity['original_PPtr_closure_sha256'];gr=next(r for r in rd(gp)['records'] if r['id']==sid);assert gr['all_original_PPtrs_resolved'];graphrows.append(gr)
 sp=Path(identity['original_script_closure']);assert sha(sp)==identity['original_script_closure_sha256'];scripts.append(next(r for r in rd(sp)['records'] if r['id']==sid))
 for label,capture in [('diagnostic',False),('cycle',True)]:
  c=rd(src/'requests'/(sid+'-'+label+'.json'));seconds=6 if sid=='29201145' else rd(src/'requests'/(sid+'-cycle.json'))['seconds'];c.update(seconds=seconds if capture else 3,capture=capture,width=768,height=768,pixelFit=True)
  if sid=='29201145':c['evidencePurpose']='ordinary_regression_only_not_new_qualification'
  (O/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in c['bundles']:
   p=src/'original-bundles'/b['file'];dest=O/'original-bundles'/b['file'];assert sha(p)==b['sha256']
   if dest.exists():assert sha(dest)==b['sha256']
   elif p.drive.lower()==dest.drive.lower():os.link(p,dest)
   else:shutil.copyfile(p,dest)
 runs.append(dict(id=sid,seconds=seconds,regression_only=sid=='29201145'));source_proofs.append(dict(id=sid,parent_input=str(src),parent_input_sha256=sha(src/'input.json'),source_closure=str(gp),source_closure_sha256=sha(gp),original_resources_unchanged=True))
gp=O/'original_object_closure.json';gp.write_text(json.dumps(dict(records=graphrows,all_original_PPtrs_resolved=True,source_proofs=source_proofs),ensure_ascii=False,indent=2),encoding='utf-8');sp=O/'original_script_closure.json';sp.write_text(json.dumps(dict(records=scripts,source_scripts_removed=False),ensure_ascii=False,indent=2),encoding='utf-8')
identity=dict(at=datetime.now().astimezone().isoformat(),revision=O.name,sha256=sha(O/'SsOriginalCapture.apk'),own_package='com.tap4fun.ssoriginal',original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),original_script_closure=str(sp),original_script_closure_sha256=sha(sp),semantic_source=str(O/'semantic-source.json'),semantic_source_sha256=sha(O/'semantic-source.json'),runtime_source_files={str(p.relative_to(O)):sha(p) for p in (O/'runtime-source').rglob('*') if p.is_file()},authority='Own retained SS roots; generic neutral-main-light/perObjectData hypothesis requires fresh exact visual review. Original source resources unchanged;1145 regression only, no new count.',qualification=False,no_game_APK=True,hostScreenSleepTimeout=-1,source_original_resources_changed=False,source_scripts_removed=False,original_world_environment_asserted=False)
identity['neutral_main_light_preview']=True
(O/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(O/'batch.json').write_text(json.dumps(dict(runs=runs,scope='Three new full intervals + one previously-qualified ordinary root regression; fixed-camera controls disabled in these four baseline requests.'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(input=str(O),runs=runs,APK_sha256=identity['sha256']),ensure_ascii=False))
