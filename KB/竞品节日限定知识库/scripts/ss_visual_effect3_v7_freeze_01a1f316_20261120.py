"""Freeze the exact V7 player build and source effect field bindings for three originals."""
import json,hashlib,shutil,os,math,zipfile,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';V=P/'outputs/v7';B=E/'批量303/原脚本4/原VisualEffect3';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(V/'build-result.json')['result']=='Succeeded' and read(V/'build-result.json')['errors']==0 and read(V/'android-process-result.json')['exitCode']==0 and read(V/'ndk-preferences-before.json')==read(V/'ndk-preferences-after.json');assert shutil.disk_usage('D:/').free>=5*2**30
graph=read(B/'十根原对象引用闭包.json');assert len(graph['records'])==3 and all(r['all_original_PPtrs_resolved'] and not r['unsupported_MonoBehaviour'] for r in graph['records'])
D=E/'原生输入/ss_effect3_v7_1105';assert not D.exists();D.mkdir();[(D/n).mkdir() for n in ['runtime-source','requests','original-bundles']]
byid={r['catalog']['id']:r for r in read(B/'原逻辑依赖已解包.json')['records']};roots={r['id']:r for r in read(B/'十根与依赖下载计划_原生组件10.json')['selected_roots']};profiles={r['id']:r for r in read(B/'十根原生渲染输入预检.json')['records']}
for bid in graph['union_bundle_ids']:
 r=byid[bid];p=Path(r['path']);assert sha(p)==r['sha256'];os.link(p,D/'original-bundles'/(str(bid)+'.unity3d'))
base=E/'原生输入/ss_sorter22_v6r2_1040';identity=read(base/'input.json')
for n in ['device_batch.py','png_probe.py']:shutil.copyfile(base/n,D/n)
shutil.copyfile(V/'SsOriginalCapture_v7.apk',D/'SsOriginalCapture.apk');identity.update(sha256=sha(D/'SsOriginalCapture.apk'),revision=D.name,source_snapshot=[],host_revision='v7_original_visual_effect_player_logic',authority='SS owned193 original-source render; exact original ARM64 VisualEffect/Simple/Particle player logic rebuilt. Original editor core unsupported. No new lifecycle/autoplay; source fields checked at runtime. Original game DLL not claimed.',original_PPtr_closure=str(B/'十根原对象引用闭包.json'),original_PPtr_closure_sha256=sha(B/'十根原对象引用闭包.json'),source_restored_classes=['Kingsgroup.NexgenDragonFramework.Runtime:NexgenDragon.VisualEffect','Kingsgroup.NexgenDragonFramework.Runtime:NexgenDragon.ParticleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime:NexgenDragon.SimpleVisualEffect','Assembly-CSharp-firstpass:NexgenDragon.RendererSortingLayerRecursiveModifier'],original_managed_DLL_claim=False)
sources=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json']+list((P/'Assets/OriginalFramework').glob('*.cs'))+list((P/'Assets/OriginalFramework').glob('*.asmdef'))+list((P/'Assets/Plugins/SSOriginalSource').glob('*.cs'))+[V/n for n in ['build-result.json','android-process-result.json','android-launch-guard.json','ndk-preferences-before.json','ndk-preferences-after.json']]+[E/'来源证据'/n for n in ['ParticleVisualEffect_all.txt','SimpleVisualEffect_all.txt','VisualEffect_framework_all.txt','ParticleVisualEffectCorePlayer_all.txt']]
for p in sources:
 q=D/'runtime-source'/p.name;assert not q.exists();shutil.copyfile(p,q);identity['source_snapshot'].append({'source':str(p),'copy':q.relative_to(D).as_posix(),'sha256':sha(q)})
identity['reconstructed_player_assemblies']=[]
with zipfile.ZipFile(D/'SsOriginalCapture.apk') as z:
 for name in ['Assembly-CSharp-firstpass.dll','Kingsgroup.NexgenDragonFramework.Runtime.dll']:
  entries=[n for n in z.namelist() if n.endswith('/'+name)];assert len(entries)==1;q=D/'runtime-source'/name;q.write_bytes(z.read(entries[0]));identity['reconstructed_player_assemblies'].append({'APK_entry':entries[0],'copy':q.relative_to(D).as_posix(),'sha256':sha(q)})
runs=[]
for row in graph['records']:
 sid=row['id'];profile=profiles[sid];loop=1;finite=0
 for ps in profile['systems']:
  if ps['looping']:loop=math.lcm(loop,round(ps['lengthInSec']*1000))
  else:finite=max(finite,ps['lengthInSec']+max(ps['startDelay']['scalar'],ps['startDelay']['minScalar'])+max(ps['startLifetime']['scalar'],ps['startLifetime']['minScalar']))
 clip=max([0]+[(c['muscle_stop'] or 0)-(c['muscle_start'] or 0) for c in row['original_clips']]);seconds=max(6,min(loop/1000,60),finite,clip);assert seconds<=60
 env=UnityPy.load(str(B/'roots'/(sid+'.unity3d')));objects={o.path_id:o for o in env.objects};transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[int(profile['root_game_object_path_id'])]
 def path_of(gid):
  pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name'];parent=t['m_Father']['m_PathID'];return name+'(Clone)' if pid==roottr else path_of(transforms[parent]['m_GameObject']['m_PathID'])+'/'+name
 expected=[];sorters=[]
 for mb in row['supported_original_MonoBehaviour']:
  st=mb['original_script'];fields=mb['original_source_fields'];name=st['m_ClassName']
  if name=='RendererSortingLayerRecursiveModifier':sorters.append(fields['m_SortingLayerName']);continue
  r={'path':path_of(fields['m_GameObject']['m_PathID']),'className':'NexgenDragon.'+name}
  for field in ['duration','delay','simulateStartTime','speed','offset','rotation','scale']:r[field]=fields[field]
  for field in ['autoPlay','autoDisable','autoDelete','updateLoopingOnAwake','loopingOnAwake']:r[field]=bool(fields[field])
  expected.append(r)
 assert len(expected)==1 and (not sorters or set(sorters)=={'HUD'})
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:
  cfg={'skinId':sid,'runId':sid+'-'+label,'rootBundle':roots[sid]['bundle']['name'],'rootPath':row['resource_key'],'bundles':[{'name':byid[b]['catalog']['name'],'file':str(b)+'.unity3d','sha256':byid[b]['sha256']} for b in row['logical_bundle_ids']],'fps':12,'width':768,'height':768,'expectedParticles':len(profile['systems']),'expectedAnimators':len(profile['animators']),'expectedSprites':sum(r['type']=='SpriteRenderer' for r in profile['renderers']),'expectedOriginalSorters':len(sorters),'originalSortingLayer':sorters[0] if sorters else '', 'originalEffects':expected,'seconds':seconds,'padding':1.35,'capture':capture,'pixelFit':True,'cameraEuler':{'x':45,'y':45,'z':0}};(D/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
 runs.append({'id':sid,'seconds':seconds,'original_scripts_preserved':row['object_type_counts']['MonoBehaviour']})
(D/'batch.json').write_text(json.dumps({'runs':runs,'capture_only':True},ensure_ascii=False,indent=2),encoding='utf-8');(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8')
assert sha(E/'原生输入/ss_native10_v4_4545_0735/SsOriginalCapture.apk')=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'
f=E/'宿主源码/v7_冻结宿主.json';assert not f.exists();f.write_text(json.dumps({'APK_sha256':identity['sha256'],'input':str(D),'build_succeeded':True,'v4_snapshot_unchanged':True,'source_restored_classes':identity['source_restored_classes'],'no_original_game_DLL_claim':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(D),'APK_sha256':identity['sha256'],'runs':runs,'original_sources_modified':False},ensure_ascii=False))
