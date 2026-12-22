"""Freeze source-faithful V10 and stage claimed10 as two separate five-root native inputs."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303/前段Visibility10';O=B/'原根与闭包';P=E/'UnityProject';D=P/'outputs/v10';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
claim=read(A/'认领_前段Visibility10_1338.json');ids=claim['ids'];validate_ids(ids);build=read(D/'build-result.json');process=read(D/'android-process-result.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0
assert sorted(read(D/'ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(read(D/'ndk-preferences-after.json'),key=lambda r:r['Name']);semantic=read(D/'semantic-source.json');assert semantic['host_capture_max_seconds']==180
for name,h in semantic['source_files'].items():assert sha(P/name)==h
graph=read(O/'十根原对象引用闭包.json');bygraph={r['id']:r for r in graph['records']};profiles={r['id']:r for r in read(O/'十根原生渲染输入预检.json')['records']};intervals={r['id']:r for r in read(B/'原区间计划.json')['records']};plan=read(B/'取源计划.json');roots={r['id']:r for r in plan['selected_roots']};logical=read(B/'全部原逻辑源.json');byid={r['catalog']['id']:r for r in logical['records']}
# AnimationEvents outside this restored source branch must not silently run with missing receivers.
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
bycab={n['name'].lower():r for r in logical['records'] for n in r['nodes'] if n['flags']&4};cache={};events=[]
for sid in ids:
 for clip in bygraph[sid]['original_clips']:
  cab=clip['cab'].lower()
  if cab not in cache:cache[cab]=UnityPy.load(bycab[cab]['path'])
  obj=next(o for o in cache[cab].objects if str(o.assets_file.name).lower()==cab and str(o.path_id)==clip['path_id']);tree=obj.read_typetree();ev=tree.get('m_Events',[]);events.append({'id':sid,'clip':clip['name'],'event_count':len(ev),'events':ev})
assert all(r['event_count']==0 for r in events),('Original AnimationEvents need explicit receiver recovery',[(r['id'],r['events']) for r in events if r['event_count']])
write(B/'原AnimationEvents审计.json',{'records':events,'all_empty':True})
f=E/'宿主源码/v10_冻结宿主.json';assert not f.exists();apk=D/'SsOriginalCapture_v10.apk';write(f,{'APK':str(apk),'APK_SHA256':sha(apk),'semantic_source':str(D/'semantic-source.json'),'semantic_source_sha256':sha(D/'semantic-source.json'),'source_files':semantic['source_files'],'build':build,'process':process,'NDK_restored':True,'capture_max_seconds':180,'claimed_ids':ids,'NightElement_source_unchanged':semantic['NightElement_SHA256'],'full_world_Night_equivalence':False,'ready':False})
outputs=[]
for group,chosen in [('N101',ids[:5]),('N102',ids[5:])]:
 out=E/'原生输入'/('ss_visibility10_'+group+'_v10_1350');assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir();rows=[bygraph[sid] for sid in chosen];union={b for r in rows for b in r['logical_bundle_ids']}
 for bid in union:
  r=byid[bid];p=Path(r['path']);assert sha(p)==r['sha256'];os.link(p,out/'original-bundles'/(str(bid)+'.unity3d'))
 shutil.copyfile(apk,out/'SsOriginalCapture.apk')
 for name in ['device_batch.py','png_probe.py']:shutil.copyfile(E/'原生输入/ss_visibility2_v9_1250'/name,out/name)
 worker=out/'device_batch.py';s=worker.read_text(encoding='utf-8');assert s.count('time.monotonic()-start<360')==1;s=s.replace('time.monotonic()-start<360','time.monotonic()-start<900');worker.write_text(s,encoding='utf-8')
 for name,h in semantic['source_files'].items():p=out/'runtime-source'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(P/name,p);assert sha(p)==h
 shutil.copyfile(D/'semantic-source.json',out/'semantic-source.json');runs=[]
 for sid in chosen:
  row=bygraph[sid];pr=profiles[sid];sec=intervals[sid]['seconds'];assert sec<=180;expected=pr['component_counts']['MonoBehaviour'];assert len(row['unsupported_MonoBehaviour'])==expected
  cfg={'skinId':sid,'rootBundle':roots[sid]['bundle']['name'],'rootPath':row['resource_key'],'bundles':[{'name':byid[b]['catalog']['name'],'file':str(b)+'.unity3d','sha256':byid[b]['sha256']} for b in row['logical_bundle_ids']],'fps':12,'width':768,'height':768,'expectedParticles':len(pr['systems']),'expectedAnimators':len(pr['animators']),'expectedSprites':pr['component_counts'].get('SpriteRenderer',0),'expectedOriginalSorters':0,'originalEffects':[],'expectedNight':expected,'nightRuntimeLoad':True,'previewScope':'original_prefab_state_no_world_override','seconds':sec,'padding':1.35,'pixelFit':True,'cameraEuler':{'x':45,'y':45,'z':0}}
  for capture,label in [(False,'diagnostic'),(True,'cycle')]:write(out/'requests'/(sid+'-'+label+'.json'),dict(cfg,capture=capture,runId=sid+'-'+label))
  runs.append(dict(intervals[sid],original_bundle_count=row['bundle_count'],original_prefab_activation_unchanged=True,original_full_world_equivalence=False))
 gp=out/'original_object_closure.json';write(gp,dict(graph,records=rows,union_bundle_ids=sorted(union),union_bundle_count=len(union)));write(out/'batch.json',{'runs':runs,'scope_note':'Unapproved claimed original front157 only. Original speed; 365 samples60s of continuing emitters, no all-phase return claim. Original70s273 retained.'});identity={'revision':out.name,'ids':chosen,'sha256':sha(out/'SsOriginalCapture.apk'),'original_PPtr_closure':str(gp),'original_PPtr_closure_sha256':sha(gp),'runtime_source_files':{str(p.relative_to(out)):sha(p) for p in (out/'runtime-source').rglob('*') if p.is_file()},'source_snapshot':[{'copy':str(p.relative_to(out)),'sha256':sha(p)} for p in (out/'runtime-source').rglob('*') if p.is_file()],'semantic_source':str(out/'semantic-source.json'),'semantic_source_sha256':sha(out/'semantic-source.json'),'frozen_host_manifest':str(f),'source_original_bytes_unchanged':True,'full_world_Night_equivalence':False,'ready':False};write(out/'input.json',identity);outputs.append({'group':group,'input':out.name,'ids':chosen,'seconds':[r['seconds'] for r in runs],'input_MiB':round(sum(p.stat().st_size for p in out.rglob('*') if p.is_file())/2**20,2)})
write(A/'前段Visibility10_分组原生计划.json',{'groups':outputs,'frozen_host':str(f),'new_A_B_C':[0,0,0],'native_jobs':[]});print(json.dumps({'groups':outputs,'APK_SHA256':sha(apk),'all_original_AnimationEvents_empty':True},ensure_ascii=False))
