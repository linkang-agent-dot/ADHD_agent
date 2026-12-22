"""Package locally compiled original227 candidate; preserve every original asset entry."""
import json,hashlib,zipfile,os,subprocess,shutil,sys
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');T=D/'原组件候选227_R15r2';H=D/'原生输入/ss_hard_first10_r14b_2355';O=D/'余10原源闭包';N=D/'待合批/29200227_R15';assert not N.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();proof=rd(T/'编译候选回执.json');audit=rd(T/'原Prefab默认支路审计.json');assert all(r['exit_code']==0 for r in proof['compiled_assemblies']);assert all(n['disabled_ancestors'] for n in audit['night']);assert all(not c['events'] and not c['MB_bindings'] and not c['GO_binding_hashes'] for c in audit['original_clips'])
assert shutil.disk_usage('D:/').free>5*2**30+180*2**20
SDK=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data/PlaybackEngines/AndroidPlayer');java=SDK/'OpenJDK/bin/java.exe';keytool=SDK/'OpenJDK/bin/keytool.exe';bt=SDK/'SDK/build-tools/34.0.0';signer=bt/'lib/apksigner.jar';zipalign=bt/'zipalign.exe';assert all(p.is_file() for p in [java,keytool,signer,zipalign])
env=dict(os.environ,JAVA_HOME=str(SDK/'OpenJDK'),TEMP=str(T/'temp'),TMP=str(T/'temp'));logs=[]
def call(args,name):
 r=subprocess.run([str(x) for x in args],capture_output=True,env=env);raw=r.stdout+r.stderr
 try:text=raw.decode('utf-8')
 except UnicodeDecodeError:text=raw.decode('gb18030',errors='replace')
 (T/name).write_text(text,encoding='utf-8');logs.append(dict(log=name,exit_code=r.returncode));assert r.returncode==0,(name,text[-1500:]);return text
# Local development signing key for this isolated viewer. It is not an account credential
# and is never sent to AWM; there are no device security-setting changes.
key=T/'viewer-development.keystore';assert not key.exists()
call([keytool,'-genkeypair','-alias','ssoriginalresearch','-keyalg','RSA','-keysize','2048','-validity','3650','-dname','CN=Offline Renderer,O=Research,C=CN','-keystore',key,'-storetype','JKS','-storepass','android','-keypass','android','-noprompt'],'development-signing-key.log')
changed={r['name']:T/'managed-built'/r['name'] for r in proof['compiled_assemblies']};removed=[];unsigned=T/'candidate-unsigned.apk'
with zipfile.ZipFile(H/'SsOriginalCapture.apk') as old,zipfile.ZipFile(unsigned,'w') as new:
 for info in old.infolist():
  name=info.filename;leaf=Path(name).name
  if name.startswith('META-INF/') or (name.startswith('assets/bin/Data/Managed/') and leaf.endswith('.pdb') and leaf.removesuffix('.pdb')+'.dll' in changed):removed.append(name);continue
  data=changed[leaf].read_bytes() if name.startswith('assets/bin/Data/Managed/') and leaf in changed else old.read(name)
  new.writestr(info,data)
aligned=T/'candidate-aligned.apk';signed=T/'SsOriginalCapture_R15.apk';call([zipalign,'-p','4',unsigned,aligned],'zipalign.log')
call([java,'-jar',signer,'sign','--ks',key,'--ks-key-alias','ssoriginalresearch','--ks-pass','pass:android','--key-pass','pass:android','--out',signed,aligned],'apksigner-sign.log')
call([java,'-jar',signer,'verify','--verbose',signed],'apksigner-verify.log');call([zipalign,'-c','-p','4',signed],'zipalign-check.log')
preserved=0;diff=[]
with zipfile.ZipFile(H/'SsOriginalCapture.apk') as old,zipfile.ZipFile(signed) as new:
 for name in old.namelist():
  if name in removed:continue
  a=old.read(name);b=new.read(name)
  if a==b:preserved+=1
  else:assert name.startswith('assets/bin/Data/Managed/') and Path(name).name in changed;diff.append(dict(entry=name,old_sha256=hashlib.sha256(a).hexdigest(),new_sha256=hashlib.sha256(b).hexdigest()))
assert len(diff)==3
(N/'requests').mkdir(parents=True);(N/'original-bundles').mkdir();shutil.copytree(T/'runtime-source',N/'runtime-source');os.link(signed,N/'SsOriginalCapture.apk')
row=next(r for r in rd(O/'十根原对象引用闭包.json')['records'] if r['id']=='29200227');pr=next(r for r in rd(O/'十根原生渲染输入预检.json')['records'] if r['id']==row['id']);root=next(r for r in rd(O/'十根与依赖下载计划_原生组件10.json')['selected_roots'] if r['id']==row['id']);logical={r['catalog']['id']:r for r in rd(O/'原逻辑依赖已解包.json')['records']};orig=next(r['original_record'] for r in rd(D/'状态.json')['records'] if r['id']==row['id']);scripts=rd(Path(orig['source_profile']))['scripts'];expected=[s['assembly'].removesuffix('.dll')+'::'+(s.get('namespace','')+'.' if s.get('namespace') else '')+s['class'] for s in scripts]
for b in row['logical_bundle_ids']:
 src=Path(logical[b]['path']);target=N/'original-bundles'/f'{b}.unity3d';assert sha(src)==logical[b]['sha256'];os.link(src,target) if src.drive.lower()==target.drive.lower() else shutil.copyfile(src,target)
seconds=max(6,max((c['muscle_stop']-c['muscle_start'] for c in row['original_clips']),default=0),max((s['lengthInSec'] for s in pr['systems']),default=0));cfg=dict(skinId=row['id'],rootBundle=root['bundle']['name'],rootPath=row['resource_key'],bundles=[dict(name=logical[b]['catalog']['name'],file=f'{b}.unity3d',sha256=logical[b]['sha256']) for b in row['logical_bundle_ids']],fps=12,width=768,height=768,expectedParticles=len(pr['systems']),expectedAnimators=len(pr['animators']),expectedSprites=pr['component_counts'].get('SpriteRenderer',0),expectedScripts=expected,expectedOriginalNullMeshSlots=[],sourceInactiveU2D=[],sourceInactiveSorting=[],sourceDefaultMaterialSavers=audit['sourceDefaultMaterialSavers'],sourceRecursiveSorting=audit['sourceRecursiveSorting'],seconds=seconds,padding=1.35,pixelFit=True,cameraEuler=dict(x=45,y=45,z=0))
assert len(expected)==16 and len(cfg['sourceDefaultMaterialSavers'])==1 and len(cfg['sourceRecursiveSorting'])==1
for label,capture in [('diagnostic',False),('cycle',True)]:
 c=dict(cfg,runId=row['id']+'-'+label,capture=capture);c['seconds']=seconds if capture else 3;(N/'requests'/(row['id']+'-'+label+'.json')).write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(H/name,N/name)
identity=dict(package='com.tap4fun.ssoriginal',revision='R15-original-material-saver-default-recursive-sorting',sha256=sha(signed),runtime_source_files={str(p.relative_to(N)):sha(p) for p in (N/'runtime-source').rglob('*.cs')},build_kind='local managed recompilation, reuse unchanged original R14b Unity player/assets',derived_from_frozen_input=str(H),derived_input_sha256=sha(H/'input.json'),scope='Original untouched material-saver default constructor/destruction and recursive Start/InitOnce sorting; explicit material APIs reject; no full world/Night claim')
(N/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(N/'batch.json').write_text(json.dumps(dict(runs=[dict(id=row['id'],seconds=seconds,owner='01a1f6a7',strict_all_emitters_loop_claim=False)],new_visual_qualification=False),ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(at=datetime.now().astimezone().isoformat(),id=row['id'],status='APK/原请求候选已备·待合法合批原生验证',input=str(N),APK_sha256=sha(signed),signature_and_alignment_checked=True,member_data_unchanged=preserved,changed_entries=diff,removed_obsolete_debug_or_signature_entries=removed,original_asset_shader_material_entries_unchanged=True,source_bundles_whole_and_SHA_unchanged=len(row['logical_bundle_ids']),seconds=seconds,original_components_added_autoplay=False,source_audit=str(T/'原Prefab默认支路审计.json'),source_audit_sha256=sha(T/'原Prefab默认支路审计.json'),compile_receipt=str(T/'编译候选回执.json'),compile_receipt_sha256=sha(T/'编译候选回执.json'),key_kept_local_not_in_native_input=True,logs=logs,native_validation_completed=False,qualified=False,new_AWM_jobs=0,new_approved_media=0)
(N/'候选与待合批.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');(T/'APK候选回执.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in proof.items() if k not in ['changed_entries','removed_obsolete_debug_or_signature_entries','logs']},ensure_ascii=False))
