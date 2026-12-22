"""Audit an observed existing-package SS root and close source-coverage gaps; no rendering or APK fetch."""
import json,sys,hashlib,re,warnings
from collections import Counter
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';D=Path('D:/gamelab_cache/State_of_Survival');B=D/'ss_city_01a1f316_20261120';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117/State_of_Survival/missing_media_boundary')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=read(A/'加载映射总账.json');scope=read(Path(ledger['original_scope']))['records'];meta=read(C/'source_bundles_meta.json');missing=read(B/'verification/cdn_bundles_not_in_package.json');assert len(missing)==13275
lookup={r['name']:r for r in missing};vfs=[r for r in missing if r['name']=='vfs+prefab+kingdom+dressup'];assert len(vfs)==1
stars_path=B/'tables/dress_up_starlevel.csv'
import csv
with stars_path.open(encoding='utf-8-sig',newline='') as f:stars={r['InternalId']:r for r in csv.DictReader(f)}
containers=read(C/'source_containers.json');star_matches=[];referenced=[]
for row in ledger['records']:
 refs=json.loads(row['configuration']['StarSet']) if row['configuration']['StarSet'] else [];assert isinstance(refs,list)
 row['star_variants']=[]
 for sid in refs:
  star=stars.get(str(sid));assert star is not None,(row['id'],sid)
  preview=star['PreviewLevelup'];referenced.append(str(sid))
  if not preview:continue
  paths={view:preview+'_'+view for view in ('city','kingdom')}
  found={view:containers.get(key) for view,key in paths.items()};row['star_variants'].append({'id':str(sid),'StarLevel':star['StarLevel'],'PreviewLevelup':preview,'resource_keys':paths,'container_matches':found})
  if found['kingdom']:star_matches.append({'id':row['id'],'star_id':str(sid),'resource_key':paths['kingdom'],'container':found['kingdom']})
 row['city']['exact_ota_missing_record']=lookup.get('ota+'+row['city']['resource_key'])
 row['kingdom']['exact_ota_missing_record']=lookup.get('ota+'+row['kingdom']['resource_key'])
 row['original_prefab_scanned']=False
 if not row['kingdom']['match_count']:row.update(status='blocked_original_world_root_not_in_archived_package_index',reason='原Lua已证明资源键；当前原包83192容器未命中该世界根。原缺包清单同时记载world dressup VFS不在安装包，但未凭VFS名推断每个ID的确切成员；未判静态/永久原资源缺。')
assert not star_matches,'New star roots need separate explicit audit, not automatic qualification'
selected=read(A/'原根候选_首10.json')['records'];assert len(selected)==1 and selected[0]['id']=='29201454';selection=selected[0]
p=B/'roots'/Path(selection['bundle']).name;raw=p.read_bytes();assert len(raw)==meta[selection['bundle']]['size'] and raw.startswith(b'UnityFS\0') and b'2022.3.62f2\0' in raw[:100]
receipt=read(p.with_suffix(p.suffix+'.receipt.json'));assert receipt['http']==200 and receipt['exit']==0 and receipt['bytes']==len(raw)
env=UnityPy.load(raw);objects={o.path_id:o for o in env.objects};bundle=next(o for o in env.objects if o.type.name=='AssetBundle');tree=bundle.read_typetree();binding=[entry for entry in tree['m_Container'] if entry[0]==selection['resource_key']];assert len(binding)==1
assert str(bundle.assets_file.name).casefold()==selection['cab'].casefold(),'Original CAB must match the archived index'
assert str(binding[0][1]['asset']['m_PathID'])==str(selection['pathId']) and binding[0][1]['asset']['m_FileID']==0
goid=int(selection['pathId']);assert objects[goid].type.name=='GameObject'
transforms={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'};root=next(pid for pid,t in transforms.items() if t['m_GameObject']['m_PathID']==goid);gids=set();paths={};todo=[(root,[])]
while todo:
 pid,names=todo.pop();t=transforms[pid];gid=t['m_GameObject']['m_PathID'];gids.add(gid);names=names+[objects[gid].read_typetree()['m_Name']];paths[gid]='/'.join(names);todo.extend((c['m_PathID'],names) for c in t['m_Children'])
attached=[];scripts=[];animators=[]
for gid in gids:
 for component in objects[gid].read_typetree()['m_Component']:
  ptr=component.get('component',component);assert ptr['m_FileID']==0;o=objects[ptr['m_PathID']];attached.append(o.type.name)
  if o.type.name not in ('MonoBehaviour','Animator'):continue
  t=o.read_typetree()
  if o.type.name=='Animator':animators.append({'path':paths[gid],'path_id':str(o.path_id),'enabled':bool(t['m_Enabled']),'controller':t['m_Controller'],'avatar':t['m_Avatar']});continue
  sp=t['m_Script'];assert sp['m_FileID']==0;script=objects[sp['m_PathID']].read_typetree();scripts.append({'path':paths[gid],'path_id':str(o.path_id),'class':script['m_ClassName'],'namespace':script['m_Namespace'],'assembly':script['m_AssemblyName'],'serialized_original_fields':t})
closure=set();unknown=set();todo=[selection['bundle']]
while todo:
 key=todo.pop()
 if key in closure:continue
 if key not in meta:unknown.add(key);continue
 closure.add(key);todo.extend(meta[key]['deps_bundle'])
audit={'at':datetime.now().astimezone().isoformat(),'id':selection['id'],'name':selection['name'],'original_root':str(p),'sha256':sha(p),'bytes':len(raw),'unity_version':'2022.3.62f2','resource_key':selection['resource_key'],'bundle':selection['bundle'],'root_path_id':str(goid),'container_key_and_path_id_match_index':True,'source_root_is_GameObject':True,'component_counts':dict(Counter(attached)),'scripts':scripts,'animators':animators,'dependency_closure':sorted(closure),'dependency_bundle_count':len(closure),'dependency_indexed_bytes':sum(meta[k]['size'] for k in closure),'unresolved_dependency_bundle_names':sorted(unknown),'has_dynamic':'是','dynamic_evidence':'Original attached Animator/ParticleSystem counts only; playback fidelity not yet validated','qualified':False,'ready_for_gallery':False,'render_blocker':'Only one archived world root is available for the requested10. Its original SS ParticleVisualEffect/NexgenDragon assembly and original animator/shader pipeline need independent adaptation/validation; the LW host must not silently drop source components.'}
assert audit['component_counts']['Animator']>0 and audit['component_counts']['ParticleSystem']>0
audit.update(original_cab=str(bundle.assets_file.name),cab_matches_index=True)
audit_path=A/'源审计/29201454_原世界根与组件.json';write(audit_path,audit)
for row in ledger['records']:
 if row['id']==selection['id']:
  row.update(status='blocked_SS_original_runtime_adaptation_pending',reason=audit['render_blocker'],original_prefab_scanned=True,original_prefab_audit=str(audit_path),has_dynamic='是',dynamic_evidence=audit['dynamic_evidence']);row['kingdom']['verified_original_root']=True
 write(A/'逐款JSON'/(row['id']+'.json'),row)
boundary={'at':audit['at'],'version':'1.27.200 /5155/config1793005693','triage':str(B/'indices/TRIAGE.md'),'triage_sha256':sha(B/'indices/TRIAGE.md'),'source_bundle_meta_count':len(meta),'original_container_count':len(containers),'missing_CDN_list':str(B/'verification/cdn_bundles_not_in_package.json'),'missing_CDN_list_sha256':sha(B/'verification/cdn_bundles_not_in_package.json'),'missing_CDN_top_level_count':len(missing),'missing_CDN_declared_bytes':sum(r['size'] for r in missing),'missing_world_dressup_VFS':vfs[0],'example_city_key_missing_CDN':lookup['ota+stronghold_dress_up_fire_city'],'scope314_base_world_root_hits':1,'scope314_base_world_root_misses':313,'scope314_city_container_candidates':ledger['city_candidates'],'city_candidates_not_claimed_as_world_samples':True,'star_table':str(stars_path),'star_table_sha256':sha(stars_path),'referenced_star_ids':len(set(referenced)),'referenced_nonempty_preview_variants':sum(len(r['star_variants']) for r in ledger['records']),'extra_world_roots_from_star_variants':star_matches,'new_APK_downloaded':False,'original_sources_modified':False,'no_static_classification_from_name_or_missing_data':True}
write(A/'源审计/原包覆盖与CDN缺口.json',boundary)
ledger.update(at=audit['at'],world_roots_verified=1,world_roots_missing_in_archived_index=313,rendered_samples=0,qualified_count=0,star_variants_additional_world_roots=0,source_boundary=str(A/'源审计/原包覆盖与CDN缺口.json'));write(A/'加载映射总账.json',ledger)
blocked=[{'id':row['id'],'name':row['name'],'status':row['status'],'reason':row['reason'],'evidence':str(A/'逐款JSON'/(row['id']+'.json'))} for row in ledger['records']]
assert len(blocked)==314 and sum(r['original_prefab_scanned'] for r in ledger['records'])==1
write(A/'manifest.json',{'at':audit['at'],'scope_count':314,'configuration_count':0,'appearance_count':0,'records':[],'qualified_count':0,'world_root_verified_count':1,'world_root_unavailable_count':313,'requested_sample_count':10,'produced_sample_count':0,'blocked':blocked,'source_mapping_ledger':str(A/'加载映射总账.json'),'source_boundary':str(A/'源审计/原包覆盖与CDN缺口.json'),'original_root_audit':str(audit_path),'status':'blocked_by_archived_resource_coverage_and_original_runtime_gap','ready_for_gallery':False,'new_A_B_C':[0,0,0],'new_APK_downloaded':False,'original_sources_modified':False,'website_modified':False})
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state.update(checkpoint_at=audit['at'],phase='SS314原Lua世界加载映射已闭合，现有包仅1世界根/313未命中，另有缺失world dressup VFS证据；10样本受阻，0合格；不下新APK、不租机空跑',SS_delivery=str(A),owned_active_AWM_jobs=[]);state['current_files'].update(SS_manifest=str(A/'manifest.json'),SS_mapping=str(A/'加载映射总账.json'));state['next_steps']=['取得同版本缺失world dressup VFS/相关DLC及原成员/依赖目录后补齐至少10世界原根','现有29201454需独立闭合原SS ParticleVisualEffect/Animator/Shader运行语义，不删组件套LW宿主','原SS包保持只读，不下载新APK；网页只夜班写'];write(state_path,state)
print(json.dumps({'scope':314,'mapping_proved':314,'world_roots_verified':1,'world_roots_unavailable':313,'additional_star_world_roots':0,'root_component_counts':audit['component_counts'],'root_dependency_bundles':len(closure),'root_dependency_bytes':audit['dependency_indexed_bytes'],'missing_world_dressup_VFS':vfs[0],'samples_produced':0,'manifest':str(A/'manifest.json')},ensure_ascii=False))
