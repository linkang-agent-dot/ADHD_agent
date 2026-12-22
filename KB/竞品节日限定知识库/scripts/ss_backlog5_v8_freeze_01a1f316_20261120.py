"""Freeze five exact owned source retries: full FSM, pixel margins, source-proven empty PS slots."""
import json,hashlib,shutil,os,sys,zipfile
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';V=P/'outputs/v8';B=E/'批量303';A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(V/'build-result.json')['result']=='Succeeded' and read(V/'build-result.json')['errors']==0 and read(V/'android-process-result.json')['exitCode']==0 and read(V/'ndk-preferences-before.json')==read(V/'ndk-preferences-after.json');assert shutil.disk_usage('D:/').free>=5*2**30
selected=[('003','29201473'),('003','29201474'),('004','29201475'),('004','29201052'),('008','29200940')];own=read(A/'本窗当前_范围与进度.json');assert set(s for _,s in selected)<=set(own['ids'])-set(own['self_verified_ids']);graphs=[];profiles={};roots={};reg=read(A/'批量原生作业.json')['jobs'];logical=read(B/'全部原逻辑源.json');byid={r['catalog']['id']:r for r in logical['records']}
for g,sid in selected:
 O=B/('批'+g);graph=next(r for r in read(O/'十根原对象引用闭包.json')['records'] if r['id']==sid);assert graph['all_original_PPtrs_resolved'] and not graph['unsupported_MonoBehaviour'] and graph['object_type_counts'].get('MonoBehaviour',0)==0;graphs.append(graph);profiles[sid]=next(r for r in read(O/'十根原生渲染输入预检.json')['records'] if r['id']==sid);roots[sid]=next(r for r in read(O/'十根与依赖下载计划_原生组件10.json')['selected_roots'] if r['id']==sid)
union=sorted({bid for r in graphs for bid in r['logical_bundle_ids']});C=E/'积压分析/原积压5';assert not C.exists();C.mkdir();closure=C/'十根原对象引用闭包.json';closure.write_text(json.dumps({'selected_ids':[s for _,s in selected],'records':graphs,'union_bundle_ids':union,'all_original_sources_byte_identical':True},ensure_ascii=False,indent=2),encoding='utf-8')
D=E/'原生输入/ss_backlog5_v8_1125';assert not D.exists();D.mkdir();[(D/n).mkdir() for n in ['runtime-source','requests','original-bundles']]
for bid in union:
 r=byid[bid];p=Path(r['path']);assert sha(p)==r['sha256'];os.link(p,D/'original-bundles'/(str(bid)+'.unity3d'))
base=E/'原生输入/ss_effect3_v7_1105';identity=read(base/'input.json')
for n in ['device_batch.py','png_probe.py']:shutil.copyfile(base/n,D/n)
shutil.copyfile(V/'SsOriginalCapture_v8.apk',D/'SsOriginalCapture.apk');identity.update(sha256=sha(D/'SsOriginalCapture.apk'),revision=D.name,source_snapshot=[],host_revision='v8_source_proven_null_PS_slots_actual_zero_only',authority='Owned173 native backlog; original null PS slots preserved, exact source path/slot whitelist requires every measured/captured frame actual particleCount0. Live/null, unsupported nonnull, trails and native magenta/edge/time checks still fail. Original world full environment not asserted.',original_PPtr_closure=str(closure),original_PPtr_closure_sha256=sha(closure),source_restored_classes=[],host_available_reconstructed_classes=identity['source_restored_classes'],original_managed_DLL_claim=False)
sources=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json']+list((P/'Assets/OriginalFramework').glob('*.cs'))+list((P/'Assets/OriginalFramework').glob('*.asmdef'))+list((P/'Assets/Plugins/SSOriginalSource').glob('*.cs'))+[V/n for n in ['build-result.json','android-process-result.json','android-launch-guard.json','ndk-preferences-before.json','ndk-preferences-after.json']]+[E/'积压分析/两根原空材质与PS.json']
for p in sources:
 q=D/'runtime-source'/p.name;assert not q.exists();shutil.copyfile(p,q);identity['source_snapshot'].append({'source':str(p),'copy':q.relative_to(D).as_posix(),'sha256':sha(q)})
with zipfile.ZipFile(D/'SsOriginalCapture.apk') as z:
 identity['reconstructed_player_assemblies']=[]
 for name in ['Assembly-CSharp-firstpass.dll','Kingsgroup.NexgenDragonFramework.Runtime.dll']:
  entries=[n for n in z.namelist() if n.endswith('/'+name)];assert len(entries)==1;q=D/'runtime-source'/name;q.write_bytes(z.read(entries[0]));identity['reconstructed_player_assemblies'].append({'APK_entry':entries[0],'copy':q.relative_to(D).as_posix(),'sha256':sha(q)})
runs=[];whitelistproof=[]
for g,sid in selected:
 cfg=read(E/'原生输入'/reg[g]['native_input']/'requests'/(sid+'-cycle.json'));assert cfg['skinId']==sid;cfg.update(pixelFit=True,padding=2.0 if sid=='29201052' else 1.35,expectedOriginalSorters=0,originalEffects=[],originalEmptyParticleSlots=[])
 if sid in ['29201473','29201474']:cfg['seconds']=40
 profile=profiles[sid];env=UnityPy.load(profile['source_path']);objects={o.path_id:o for o in env.objects};transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[int(profile['root_game_object_path_id'])]
 def path_of(gid):
  pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name'];parent=t['m_Father']['m_PathID'];return name+'(Clone)' if pid==roottr else path_of(transforms[parent]['m_GameObject']['m_PathID'])+'/'+name
 if sid in ['29201475','29200940']:
  for r in profile['renderers']:
   if r['type']!='ParticleSystemRenderer':continue
   for slot,ref in enumerate(r['m_Materials']):
    if ref['m_PathID']==0:
     assert ref['m_FileID']==0;name=path_of(r['game_object']['m_PathID']);cfg['originalEmptyParticleSlots'].append(name+'|'+str(slot));whitelistproof.append({'id':sid,'path':name,'slot':slot,'source_renderer_path_id':r['path_id'],'source_material_PPtr':ref,'source_file':profile['source_path'],'source_sha256':profile['source_sha256'],'qualification':'Every measured/captured native sample must have actual particleCount==0; any live particles with source null main material still fail. Original slot, renderer and source source/Shader unchanged.'})
  assert cfg['originalEmptyParticleSlots']
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:
  request=dict(cfg,capture=capture,runId=sid+'-'+label);(D/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
 runs.append({'id':sid,'seconds':cfg['seconds'],'original_scripts_preserved':0,'original_empty_particle_slots':len(cfg['originalEmptyParticleSlots'])})
identity['source_empty_PS_slot_proof']=whitelistproof;(D/'source_empty_slot_proof.json').write_text(json.dumps(whitelistproof,ensure_ascii=False,indent=2),encoding='utf-8');(D/'batch.json').write_text(json.dumps({'runs':runs,'capture_only':True},ensure_ascii=False,indent=2),encoding='utf-8');(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');f=E/'宿主源码/v8_冻结宿主.json';assert not f.exists();f.write_text(json.dumps({'APK_sha256':identity['sha256'],'input':str(D),'build_succeeded':True,'v4_snapshot_unchanged':sha(E/'原生输入/ss_native10_v4_4545_0735/SsOriginalCapture.apk')=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a','no_original_game_DLL_claim':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(D),'sha256':identity['sha256'],'runs':runs,'original_PS_empty_slot_count':len(whitelistproof)},ensure_ascii=False))
