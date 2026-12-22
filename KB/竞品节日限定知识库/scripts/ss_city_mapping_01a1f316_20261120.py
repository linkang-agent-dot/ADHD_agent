"""Read existing SS config/Lua and indexed original containers; never request an APK."""
import argparse,hashlib,json,re
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/gamelab_cache/State_of_Survival');C=Path('D:/gamelab_cache/skin_catalog_8games_20261117/State_of_Survival/missing_media_boundary')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--plan',action='store_true',required=True);args=ap.parse_args()
A.mkdir(parents=True,exist_ok=True);E.mkdir(parents=True,exist_ok=True)
scope=R/'美术资产/主城皮肤_批次_20261119/SS/batch.json';rows=read(scope)['records'];assert len(rows)==314
lua=D/'probe_20261116/code/storehousemodule.lua';text=lua.read_text(encoding='utf-8');start=text.index('function StoreHouseModule:GetStrongHoldModel(');end=text.index('\n---主城组合预览',start);source=text[start:end]
assert 'modelName = configCell.Image' in source and 'modelName = isCity and modelName .. "_city" or modelName .. "_kingdom"' in source
lines=text[:start].count('\n')+1;proof={'path':str(lua),'sha256':sha(lua),'function':'StoreHouseModule:GetStrongHoldModel','first_line':lines,'last_line':lines+source.count('\n'),'original_text':source,'default_branch':'requires live building/kingdom level and original BuildingsConfig; not guessed','nondefault_branch':'Image or selected StarSet.PreviewLevelup, then _city for home view or _kingdom for world view','limitation':'Lua source proof only; exact original bundle/root and dynamic contents must still be verified; native hotpatch/loading may alter live-client behavior'}
write(A/'源审计/原Lua加载映射.json',proof)
containers=read(C/'source_containers.json');assert isinstance(containers,dict);names={}
for key,value in containers.items():
 name=Path(key.replace('\\','/')).stem.casefold();names.setdefault(name,[]).append({'key':key,**value})
mapped=[]
for row in rows:
 cfg=row['configuration'];image=cfg['Image'];record={'id':row['id'],'key':row['key'],'name':row['name'],'version':row['version'],'configuration':cfg,'source_configuration_sha256':row['source_table_sha256'],'loading_proof':str(A/'源审计/原Lua加载映射.json'),'has_dynamic':'未确定','qualified':False,'ready_for_gallery':False}
 for view in ('city','kingdom'):
  resource=image+'_'+view if image and image!='stronghold_dress_up_default' else None
  matches=names.get(resource.casefold(),[]) if resource else []
  record[view]={'resource_key':resource,'mapping_basis':'original nondefault Image suffix branch; no StarSet upgrade selected','exact_container_matches':matches,'match_count':len(matches),'verified_original_root':False}
 record['status']='mapped_container_candidate' if record['kingdom']['match_count'] else 'lua_mapping_proved_but_original_world_container_not_found'
 mapped.append(record);write(A/'逐款JSON'/(row['id']+'.json'),record)
summary={'at':datetime.now().astimezone().isoformat(),'scope_count':314,'original_scope':str(scope),'scope_sha256':sha(scope),'lua_proof':proof,'source_containers':str(C/'source_containers.json'),'source_containers_sha256':sha(C/'source_containers.json'),'source_container_count':len(containers),'city_candidates':sum(r['city']['match_count']>0 for r in mapped),'kingdom_candidates':sum(r['kingdom']['match_count']>0 for r in mapped),'unique_kingdom_bundles':len({m['bundle'] for r in mapped for m in r['kingdom']['exact_container_matches']}),'records':mapped,'new_A_B_C':[0,0,0],'new_apk_downloaded':False,'original_sources_modified':False,'website_modified':False}
write(A/'加载映射总账.json',summary)
selected=[];seen=set()
for r in mapped:
 if r['kingdom']['match_count']!=1:continue
 match=r['kingdom']['exact_container_matches'][0];identity=(match['bundle'],match['pathId'])
 if identity in seen:continue
 selected.append({'id':r['id'],'name':r['name'],'resource_key':r['kingdom']['resource_key'],**match});seen.add(identity)
 if len(selected)==10:break
write(A/'原根候选_首10.json',{'at':summary['at'],'goal':'Verify original world prefab and native animations/material closure before producing10 faithful preview samples','selection':'first10 distinct exact indexed world roots in original314 order; not dynamic/quality approval','records':selected,'ready_for_gallery':False})
print(json.dumps({k:v for k,v in summary.items() if k not in ('records','lua_proof')},ensure_ascii=False));print(json.dumps({'selected':selected},ensure_ascii=False))
