"""Stage exact494/713 source-null-slot probes on an already compiled, matching host; no new build."""
import argparse,json,hashlib,shutil,os,re,sys
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import validate_ids
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');DATA=Path('D:/CompetitorRender/SSCity_01a1f316_20261120');A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True,choices=['29200494','29200713']);ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.replace('_','').isalnum();validate_ids([a.id])
reg=read(A/'批量原生作业.json');parent=reg['jobs']['N201' if a.id=='29200494' else 'F1002'];S=Path(parent.get('data_root',str(E)))/'原生输入'/parent['native_input'];identity=read(S/'input.json');assert sha(S/'SsOriginalCapture.apk')==identity['sha256'];graph=read(Path(identity['original_PPtr_closure']));assert sha(Path(identity['original_PPtr_closure']))==identity['original_PPtr_closure_sha256'];rows=[r for r in graph['records'] if r['id']==a.id];assert len(rows)==1
source_profile=E/'批量303'/('前段Visibility_N201_1440' if a.id=='29200494' else '前段Visibility_F1001_1748')/'原根与闭包/十根原生渲染输入预检.json';profiles=[r for r in read(source_profile)['records'] if r['id']==a.id];assert len(profiles)==1;profile=profiles[0];assert sha(Path(profile['source_path']))==profile['source_sha256']
scope=[r for r in read(E/'来源证据/余项Night原字段候选_1512.json')['records'] if r['id']==a.id]
if scope:
 assert len(scope)==1 and scope[0]['all_original_Night_nullable_Visibility_scope'];scope=scope[0]
else:
 prior=[r for r in read(E/'来源证据/本窗Night120_Visibility字段适用性.json')['records'] if r['id']==a.id];assert len(prior)==1 and prior[0]['matches_peer_Visibility_type0_field_scope'];prior=prior[0];raw=read(Path(prior['source_profile']));assert prior['source_sha256']==raw['source_sha256']==profile['source_sha256'] and sha(Path(raw['source_file']))==raw['source_sha256'];night=[s for s in raw['scripts'] if s['class']=='NightElement'];assert len(night)==prior['night_count'] and all(s['source_fields']['type']==0 for s in night);scope={'night_types':{'0':len(night)}}
H=S;host=read(H/'input.json');frozen=read(Path(host['frozen_host_manifest']));assert a.id in frozen['claimed_ids'] and sha(H/'SsOriginalCapture.apk')==host['sha256']==frozen['APK_SHA256']
for name,h in frozen['source_files'].items():assert sha(H/'runtime-source'/name)==h
code=(H/'runtime-source/Assets/Preview/SsNativePlayer.cs').read_text(encoding='utf-8-sig');allowed=re.findall(r'new string\[\]\{(?:"292\d{5}",?)+\}\.Contains\(cfg\.skinId\)',code);assert len(allowed)==1 and '"'+a.id+'"' in allowed[0];assert 'originalEmptyParticleSlots.Contains' in code and 'if(live==0)' in code
cfg=read(S/'requests'/(a.id+'-cycle.json'));assert not cfg.get('originalEmptyParticleSlots'),'Do not repeat a prior identical null-slot trial';required={b['file'] for b in cfg['bundles']};budget=sum((S/'original-bundles'/name).stat().st_size for name in required)+4*2**20;assert shutil.disk_usage('D:/').free>=5*2**30+budget
D=DATA/'原生输入'/a.revision;assert not D.exists();D.mkdir();[(D/n).mkdir() for n in ['requests','runtime-source','original-bundles']]
def copy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if src.drive.lower()==dst.drive.lower():os.link(src,dst)
 else:shutil.copyfile(src,dst)
 assert sha(src)==sha(dst)
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:copy(H/name,D/name)
for name in required:copy(S/'original-bundles'/name,D/'original-bundles'/name)
for p in (H/'runtime-source').rglob('*'):
 if p.is_file():copy(p,D/'runtime-source'/p.relative_to(H/'runtime-source'))
for name in ['source_effect_binding_audit.json']:
 if (S/name).is_file():copy(S/name,D/name)
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
env=UnityPy.load(profile['source_path']);roots=[o for o in env.objects if o.type.name=='GameObject' and str(o.path_id)==str(profile['root_game_object_path_id'])];assert len(roots)==1;objects=roots[0].assets_file.objects;transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[roots[0].path_id]
def path_of(gid):
 pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name']
 if pid==roottr:return name+'(Clone)'
 assert t['m_Father']['m_FileID']==0
 return path_of(transforms[t['m_Father']['m_PathID']]['m_GameObject']['m_PathID'])+'/'+name
proof=[];cfg['originalEmptyParticleSlots']=[]
for renderer in profile['renderers']:
 if renderer['type']!='ParticleSystemRenderer':continue
 for slot,ref in enumerate(renderer['m_Materials']):
  if ref['m_PathID']!=0:continue
  assert ref['m_FileID']==0;path=path_of(renderer['game_object']['m_PathID']);cfg['originalEmptyParticleSlots'].append(path+'|'+str(slot));proof.append({'id':a.id,'path':path,'slot':slot,'source_renderer_path_id':renderer['path_id'],'source_material_PPtr':ref,'source_file':profile['source_path'],'source_sha256':profile['source_sha256'],'condition':'Only original null PS slots; actual live particles must remain0 whenever validated; no replacement/disable/forced Play.'})
assert proof;source_types=sorted(int(k) for k,v in scope['night_types'].items() for _ in range(v));assert len(source_types)==cfg['expectedNight'] and source_types==[0]*cfg['expectedNight']
if 'expectedOriginalNightTypes' in cfg:assert cfg['expectedOriginalNightTypes']==source_types
for capture,phase in [(False,'diagnostic'),(True,'cycle')]:(D/'requests'/(a.id+'-'+phase+'.json')).write_text(json.dumps(dict(cfg,capture=capture,runId=a.id+'-'+phase),ensure_ascii=False,indent=2),encoding='utf-8')
union=sorted({b for r in rows for b in r['logical_bundle_ids']});graph.update(selected_ids=[a.id],records=rows,union_bundle_ids=union,union_bundle_count=len(union),union_bundle_bytes=sum((D/'original-bundles'/name).stat().st_size for name in required));gp=D/'source_object_closure.json';gp.write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf-8')
fp=DATA/'宿主源码'/(Path(host['frozen_host_manifest']).stem+'_空槽_'+a.id+'_1957.json');derived=dict(frozen,claimed_ids=[a.id],derived_scope_from_frozen_host=str(Path(host['frozen_host_manifest'])),source_allowlist_explicitly_contains_ids=True,compiled_host_or_original_runtime_behavior_changed=False,request_scope_is_not_visual_approval=True,ready=False)
if fp.exists():assert read(fp)==derived
else:fp.write_text(json.dumps(derived,ensure_ascii=False,indent=2),encoding='utf-8')
identity.update(ids=[a.id],revision=a.revision,derived_from_input=str(S),derived_from_input_json_sha256=sha(S/'input.json'),sha256=host['sha256'],runtime_source_files=host['runtime_source_files'],source_snapshot=host['source_snapshot'],semantic_source=str(D/'semantic-source.json'),semantic_source_sha256=sha(D/'semantic-source.json'),frozen_host_manifest=str(fp),compiled_host_reused_from=str(H),source_empty_PS_slot_proof=proof,source_null_slot_profile=str(source_profile),source_null_slot_profile_sha256=sha(source_profile),original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),qualified=False,ready=False)
(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');batch=read(S/'batch.json');batch['runs']=[r for r in batch['runs'] if r['id']==a.id];(D/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8');(D/'source_empty_slot_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');assert sha(S/'input.json')==identity['derived_from_input_json_sha256']
print(json.dumps({'input':str(D),'id':a.id,'source_null_slots':len(proof),'original_source_or_material_modified':False,'existing_compiled_host_reused':True,'new_Unity_build':False,'seconds':cfg['seconds'],'new_A_B_C':[0,0,0]},ensure_ascii=False))
