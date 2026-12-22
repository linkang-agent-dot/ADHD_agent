"""Freeze/preflight a precise SS approval into the bulk queue without building a website."""
import argparse,copy,json,os,subprocess,sys
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');S=R/'scripts';T=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,required=True);args=ap.parse_args();plan=read(args.config);ids=plan['ids'];keys=['State_of_Survival-skin-'+v for v in ids];assert len(keys)==len(set(keys))
 e=A/('网页待合批_'+plan['title']+'_20261120');physical=T/(plan['title']+'_待合批');assert not e.exists() and not physical.exists()
 source=Path(plan['manifest']);assert sha(source)==plan['manifest_sha256'];m=read(source);original={v['id']:v for v in m['records']};assert set(ids)<=set(original) and all(original[i]['qualified'] for i in ids)
 qpath=A/'网页接库_待接队列_20261119.json';q=read(qpath);queued=set().union(*(set(v['keys']) for v in q.get('approved_pending',[])));assert not queued&set(keys)
 overlay=read(C/'native_appearance_overlays.json');assert all(not overlay.get(k,{}).get('original_world_proof',{}).get('leader_approved') for k in keys),'Previously approved versions require a separate explicit revision scope'
 protected=[C/'demo/index.html',C/'demo/media-manifest.json',C/'native_appearance_overlays.json',A/'核心三类_has_dynamic_缓存扫描_20261119.json'];before={str(p):sha(p) for p in protected}
 physical.mkdir();(physical/'inputs').mkdir();r=subprocess.run(['cmd.exe','/d','/c','mklink','/J',str(e),str(physical)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr
 inputs=e/'inputs';snap=inputs/('original_manifest_'+sha(source)+'.json');snap.write_bytes(source.read_bytes());assert sha(snap)==plan['manifest_sha256'];rows=[]
 for i in ids:
  row=copy.deepcopy(original[i]);row['source_manifest_origin']=dict(path=str(snap),sha256=sha(snap),original_path=str(source));rows.append(row)
 union=inputs/'approved_manifest_union.json';write(union,dict(schema='explicit_ss_approved_manifest_union_v1',records=rows,configuration_count=len(ids),appearance_count=len({v['source_world_key'] for v in rows}),source_manifests=[dict(path=str(snap),sha256=sha(snap),original_path=str(source),approved_ids=ids)],scope='Source admission only; original flags retained; pending one future combined publication.'))
 authority=inputs/'leader_dispatch.md';authority.write_text(plan['authority_text'],encoding='utf-8');scope=dict(result='EXPLICIT_APPROVED_IDS',approved_keys=keys,source_manifest_snapshot=str(union),source_manifest_snapshot_SHA=sha(union),authority=dict(leader_dispatch=str(authority)),authority_label=plan['authority_label'],selection_note='精确已批版本预检入队，等30–50合批；不apply、不构建、不发布。',quality_warning_ids=plan['quality_warning_ids'])
 write(e/'approved_scope.json',scope);write(e/'keys.json',dict(keys=keys,expected_count=len(keys),scope_SHA=sha(e/'approved_scope.json')))
 profiles={i:str(Path(plan['profile_directory'])/(i+'.json')) for i in ids} if plan.get('profile_directory') else {};assert all(Path(v).is_file() for v in profiles.values())
 variants=plan.get('native_variant_by_id') or {i:plan.get('native_variant') for i in ids};assert set(variants)==set(ids)
 if any(v in ['visibility_v13','visibility_v14','visibility_v15','visibility_v16','visibility_v17','visibility_v18'] for v in variants.values()):assert set(profiles)==set(ids)
 cfg=dict(admission_only=True,title=plan['title'],evidence_dir=str(e),source_manifest=str(union),ids=ids,replacement_ids=[],quality_warning_ids=plan['quality_warning_ids'],source_native_variant_by_id=variants,original_component_profiles=profiles,require_frozen_APK=True,display_note_by_id={})
 write(e/'batch.json',cfg);write(e/'source-plan.json',plan)
 result=subprocess.run([sys.executable,'-X','utf8',str(S/'attach_ss_city_explicit_batch.py'),'--evidence-dir',str(e)],capture_output=True,encoding='utf-8',errors='replace');(e/'preflight.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');assert result.returncode==0,result.stdout+result.stderr;packet=read(e/'attachment-plan.json');assert packet['result']=='PASS' and packet['applied'] is False
 assert {v['key'] for v in packet['actions'] if v['quality_warning']}=={'State_of_Survival-skin-'+i for i in plan['quality_warning_ids']}
 assert all(sha(p)==h for p,h in before.items()) and not (e/'attachment.json').exists() and not (e/'gui-evidence.json').exists()
 entry=dict(game='State of Survival',keys=keys,state=plan['authority_label'],stage='frozen_preflight_waiting_bulk',scope_resolution=str(e/'approved_scope.json'),admission_evidence_dir=str(e),source_manifest=str(source),source_manifest_sha256=plan['manifest_sha256'],frozen_manifest=str(snap),quality_warning_ids=plan['quality_warning_ids'],source_native_variant_by_id=cfg['source_native_variant_by_id'],original_component_profiles=profiles,source_ready_flags_modified=False,excluded_ids=plan.get('excluded_ids',[]))
 q.setdefault('approved_pending',[]).append(entry);q.update(observed_at=datetime.now().astimezone().isoformat(),approved_pending_batches=len(q['approved_pending']),approved_pending_keys=sum(len(v['keys']) for v in q['approved_pending']));write(qpath,q)
 proof=e/'source-admission.json';write(proof,dict(result='PREFLIGHT_PASS_WAITING_COMBINED_PUBLICATION',at=datetime.now().astimezone().isoformat(),keys=keys,source_manifest_sha256=plan['manifest_sha256'],source_files_checked=len(packet['source_SHA']),card_quality_warning_ids=plan['quality_warning_ids'],raw_source_warning_ids=[r['id'] for r in rows if r.get('warnings')],publication_count=0,apply_count=0,GUI_begin_count=0,live_files_sha256_unchanged=before,pending_keys=q['approved_pending_keys'],target_publication_size=[30,50],scope_approval=str(authority)))
 policy=read(A/'网页接库_批验收节奏_20261119.json');count=policy['published_batches_since_full_regression'];due=policy['next_full_web_regression_due_at']
 (e/'README.md').write_text(f'''# {plan['title']}：已预检，待合批

{len(keys)}款精确批准媒体已冻结并通过只读来源预检，卡面偏小按本次精确派送：{','.join(plan['quality_warning_ids']) or '无'}，原manifest其他警告保留详情。没有apply/构建/发布/GUI begin，不能计成已上线或新增外观。原输入/宿主/profile/manifest旗标不改，新产物实际D，E只读。排除ID：{','.join(plan.get('excluded_ids',[])) or '无'}。

队列当前{q['approved_pending_keys']}款，按30–50合批，继续接后续精确批准，不因每10款报审单独发布。下一批新增来源可继续用admit_ss_approved_for_bulk.py登记；不要对本目录调用build/accept，缺media-before/GUI证据是有意的防线。

凑齐后新建独立发布证据目录，把选中的SS队列条目合成一个exact-key entry（保每份原来源与SHA，未选条目不动），配置accept_existing_queued_scope=true；用prepare_ss_manifest_union生成正式多来源scope，按各ID的source_native_variant_by_id及profile合并，卡面警告并集，expected_A按新独立外观数重算。当前正式发布计数{count}；第3次实际发布或{due}先到触发全站回归，正式发布前重新读全局节奏。不得按源包数重复发布计数。预检版本不自动给新版资格；源变化先对冻结SHA，不覆盖旧批准。

[来源准入证据](source-admission.json) · [精确批准](inputs/leader_dispatch.md) · [预检](attachment-plan.json)。
''',encoding='utf-8')
 print(json.dumps(dict(result='PREFLIGHT_PASS_QUEUED',source_files=len(packet['source_SHA']),pending=q['approved_pending_keys'],published=0,evidence_dir=str(e)),ensure_ascii=False))
if __name__=='__main__':main()
