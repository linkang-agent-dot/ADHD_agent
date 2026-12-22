"""Exact two-root original-source V9 probe; full original interval, no world-state assertion."""
import argparse,hashlib,json,math,os,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['source','native']);a=ap.parse_args()
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303/Visibility2';D=B/'批001';P=E/'UnityProject';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
plan=read(B/'取源计划.json');assert plan['selected_ids']==['29200668','29200712'];logical=read(B/'全部原逻辑源.json');byid={r['catalog']['id']:r for r in logical['records']}
if a.mode=='source':
 assert not D.exists();D.mkdir();write(D/'十根与依赖下载计划_原生组件10.json',plan);write(D/'原逻辑依赖已解包.json',logical)
 for row in plan['selected_roots']:
  p=Path(byid[row['bundle']['id']]['path']);q=D/'roots'/(row['id']+'.unity3d');q.parent.mkdir(exist_ok=True);os.link(p,q)
 for name in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
  p=R/name;s=p.read_text(encoding='utf-8-sig');assert s.count("O=E/'官方DLC_0554'")==1;s=s.replace("O=E/'官方DLC_0554'",'O='+repr(D).replace('WindowsPath','Path'))
  if 'native_profile' in name:
   assert "assert not counts['MonoBehaviour']" in s;s=s.replace("assert not counts['MonoBehaviour']","assert counts['MonoBehaviour']==1")
  exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
 raise SystemExit()
build=read(P/'outputs/v9/build-result.json');process=read(P/'outputs/v9/android-process-result.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0
assert sorted(read(P/'outputs/v9/ndk-preferences-before.json'),key=lambda r:r['Name'])==sorted(read(P/'outputs/v9/ndk-preferences-after.json'),key=lambda r:r['Name'])
semantic=read(P/'outputs/v9/semantic-source.json')
for name,h in semantic['source_files'].items():assert sha(P/name)==h
graph=read(D/'十根原对象引用闭包.json');profiles={r['id']:r for r in read(D/'十根原生渲染输入预检.json')['records']};roots={r['id']:r for r in plan['selected_roots']}
out=E/'原生输入/ss_visibility2_v9_1250';assert not out.exists();out.mkdir();(out/'requests').mkdir();F=E/'原生输入/ss_native10_v4_4545_0735'
for name in ['device_batch.py','png_probe.py']:os.link(F/name,out/name)
shutil.copyfile(P/'outputs/v9/SsOriginalCapture_v9.apk',out/'SsOriginalCapture.apk');shutil.copyfile(P/'outputs/v9/semantic-source.json',out/'semantic-source.json')
for name,h in semantic['source_files'].items():q=out/'runtime-source'/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(P/name,q);assert sha(q)==h
for bid in graph['union_bundle_ids']:
 r=byid[bid];p=Path(r['path']);assert sha(p)==r['sha256'];q=out/'original-bundles'/(str(bid)+'.unity3d');q.parent.mkdir(exist_ok=True);os.link(p,q)
runs=[]
for row in graph['records']:
 sid=row['id'];pr=profiles[sid];assert row['all_original_PPtrs_resolved'] and len(row['unsupported_MonoBehaviour'])==1 and pr['component_counts']['MonoBehaviour']==1
 source=read(E/'批量303/其余219原根'/(sid+'.json'));assert len(source['scripts'])==1 and source['scripts'][0]['class']=='NightElement' and source['scripts'][0]['source_fields']['type']==0
 assert row['unsupported_MonoBehaviour'][0]['path_id']==source['scripts'][0]['component_path_id']
 loops=[round(s['lengthInSec']*1000) for s in pr['systems'] if s['looping']];finite=max([0]+[s['lengthInSec']+max(s['startDelay']['scalar'],s['startDelay']['minScalar'])+max(s['startLifetime']['scalar'],s['startLifetime']['minScalar']) for s in pr['systems'] if not s['looping']]);clip=max([0]+[(c['muscle_stop'] or 0)-(c['muscle_start'] or 0) for c in row['original_clips']]);seconds=max(6,min(math.lcm(*loops)/1000 if loops else 0,60),finite,clip);assert seconds<=60
 cfg={'skinId':sid,'rootBundle':roots[sid]['bundle']['name'],'rootPath':row['resource_key'],'bundles':[{'name':byid[b]['catalog']['name'],'file':str(b)+'.unity3d','sha256':byid[b]['sha256']} for b in row['logical_bundle_ids']],'fps':12,'width':768,'height':768,'expectedParticles':len(pr['systems']),'expectedAnimators':len(pr['animators']),'expectedSprites':pr['component_counts'].get('SpriteRenderer',0),'expectedOriginalSorters':0,'originalEffects':[],'expectedNight':1,'nightRuntimeLoad':True,'previewScope':'original_prefab_state_no_world_override','seconds':seconds,'padding':1.35,'pixelFit':True,'cameraEuler':{'x':45,'y':45,'z':0}}
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:write(out/'requests'/(sid+'-'+label+'.json'),dict(cfg,capture=capture,runId=sid+'-'+label))
 runs.append({'id':sid,'seconds':seconds,'source_clip_max_seconds':clip,'original_bundle_count':row['bundle_count'],'strict_all_emitters_loop_claim':False,'original_prefab_activation_unchanged':True,'original_full_world_equivalence':False})
write(out/'batch.json',{'runs':runs});write(out/'input.json',{'revision':out.name,'sha256':sha(out/'SsOriginalCapture.apk'),'ids':plan['selected_ids'],'original_PPtr_closure':str(D/'十根原对象引用闭包.json'),'original_PPtr_closure_sha256':sha(D/'十根原对象引用闭包.json'),'runtime_source_files':{str(p.relative_to(out)):sha(p) for p in (out/'runtime-source').rglob('*') if p.is_file()},'semantic_source':str(P/'outputs/v9/semantic-source.json'),'semantic_source_sha256':sha(P/'outputs/v9/semantic-source.json'),'source_original_bytes_unchanged':True,'host_variant_leader_approved':False,'ready':False})
print(json.dumps({'input':str(out),'ids':plan['selected_ids'],'runs':runs,'APK_SHA256':sha(out/'SsOriginalCapture.apk'),'ready':False},ensure_ascii=False))
