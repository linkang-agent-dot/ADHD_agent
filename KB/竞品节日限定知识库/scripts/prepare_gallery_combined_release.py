"""Turn frozen read-only source admissions into one mixed-game publication.

Source adapters remain separate, but apply sequentially, build once, publish once,
and finish one GUI ledger. No source qualifications are modified.
"""
import argparse,copy,json,os,subprocess,sys
from datetime import datetime
from core_appearance_scope import progress,compliant,identity
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
R=Path(__file__).resolve().parent.parent;S=R/'scripts';A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*args):
 r=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout[-800:],flush=True)
def aggregate(e,applied=False):
 cfg=read(e/'batch.json');packets=[read(Path(v['evidence_dir'])/('attachment.json' if applied else 'attachment-plan.json')) for v in cfg['partitions']];checks={}
 for p in packets:
  assert p['result']=='PASS' and p['applied']==applied
  for k,h in p['source_SHA'].items():assert k not in checks or checks[k]==h;checks[k]=h
 keys=[k for p in packets for k in p['keys']];assert len(keys)==len(set(keys)) and set(keys)==set(cfg['explicit_mixed_keys'])
 out=dict(result='PASS',applied=applied,approved_dispatch_count=len(keys),attached_subset=len(keys),approved_remaining_after_batch=0,keys=keys,actions=[v for p in packets for v in p['actions']],source_SHA=checks,new_A_B_C=[sum(p['new_A_B_C'][i] for p in packets) for i in range(3)],new_A_B_C_D=[sum(p['new_A_B_C'][0] for p in packets),0,0,0],replacement_keys=[k for p in packets for k in p['replacement_keys']],partition_receipts=[str(Path(v['evidence_dir'])/('attachment.json' if applied else 'attachment-plan.json')) for v in cfg['partitions']],physical_publication_count=1)
 assert len(out['replacement_keys'])==cfg['expected_replacements'] and out['new_A_B_C']==cfg['expected_new_A_B_C']
 write(e/('attachment.json' if applied else 'attachment-plan.json'),out)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--title',required=True);ap.add_argument('--authority',required=True);ap.add_argument('--allow-short-approved-queue',action='store_true');args=ap.parse_args();title=args.title;e=A/('网页验收_'+title+'_20261121');physical=STORE/(title+'_验收');assert not e.exists() and not physical.exists()
 qpath=A/'网页接库_待接队列_20261119.json';q=read(qpath);entries=q['approved_pending'];assert entries and q['approved_pending_keys']==sum(len(v['keys']) for v in entries) and all(v['stage']=='frozen_preflight_waiting_bulk' for v in entries)
 assert (30<=q['approved_pending_keys']<=50) or (args.allow_short_approved_queue and 0<q['approved_pending_keys']<30)
 assert {v['game'] for v in entries}=={'Last War','State of Survival'}
 policy=read(A/'网页接库_批验收节奏_20261119.json');next_counter=policy['published_batches_since_full_regression']+1;full=next_counter>=3 or datetime.now().astimezone()>=datetime.fromisoformat(policy['next_full_web_regression_due_at'])
 source_packets=[read(Path(v['admission_evidence_dir'])/'attachment-plan.json') for v in entries];expected_new=[sum(v['new_A_B_C'][i] for v in source_packets) for i in range(3)];replacements=sum(len(v['replacement_keys']) for v in source_packets)
 current=read(A/'八款游戏皮肤索引.json')['records'];matrix=progress(current);baseline_A=sum(v['resource_gif_appearances'] for v in matrix if v['category']=='city')
 qualified_ss={identity(v) for v in current if v['game']=='State of Survival' and v['kind']=='主城外观' and compliant(v)}
 new_ss_roots=[a['root'] for packet in source_packets for a in packet['actions'] if a['key'].startswith('State_of_Survival-') and not a.get('is_revision')]
 assert len(new_ss_roots)==len(set(new_ss_roots))==len(set(new_ss_roots)-qualified_ss)==expected_new[0]
 physical.mkdir();[(physical/v).mkdir() for v in ['inputs','browser-temp','contacts','lw','ss']]
 run('cmd.exe','/d','/c','mklink','/J',e,physical);contact=A/'审查接触表/20261121'/title;contact.parent.mkdir(exist_ok=True);run('cmd.exe','/d','/c','mklink','/J',contact,physical/'contacts')
 os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp');write(e/'inputs/queue-before.json',q)
 protected=[C/'demo/index.html',C/'demo/media-manifest.json',C/'native_appearance_overlays.json',A/'核心三类_has_dynamic_缓存扫描_20261119.json'];before={str(p):sha(p) for p in protected}
 common=dict(expected_A=baseline_A+expected_new[0],expected_D=sum(v['resource_gif_appearances'] for v in matrix if v['category']=='city_fx'),authority_label=args.authority,selection_note='按本次恢复指令将当前全部已批队列合成一次发布；来源版本、各ID宿主/profile与R2例外分别绑定，原ready/qualified和旧媒体保持。')
 partitions=[];scopes=[];source_inputs=[]
 for role,game in [('lw','Last War'),('ss','State of Survival')]:
  dest=e/role;(dest/'inputs').mkdir();selected=[v for v in entries if v['game']==game];admissions=[Path(v['admission_evidence_dir']) for v in selected];cfg=copy.deepcopy(read(admissions[0]/'batch.json'));cfg.pop('admission_only',None);cfg.update(common,evidence_dir=str(dest),title=title+'_'+role,ids=[i for p in admissions for i in read(p/'batch.json')['ids']],quality_warning_ids=[i for v in selected for i in v['quality_warning_ids']]);scope=copy.deepcopy(read(admissions[0]/'approved_scope.json'));scope['approved_keys']=[k for v in selected for k in v['keys']];scope['quality_warning_ids']=cfg['quality_warning_ids'];scope['authority_label']=common['authority_label']
  if role=='lw':
   scope['sources']=[];scope['supplements']={};stages=[]
   for n,p in enumerate(admissions):
    sc=read(p/'approved_scope.json');scope['sources']+=sc['sources'];scope['supplements'].update({str(n)+'_'+k:v for k,v in sc['supplements'].items()});stages+=read(read(p/'batch.json')['lighting_source_stage'])['records']
   stage=dest/'inputs/native_stage_union.json';write(stage,dict(records=stages,source_records_modified=False));cfg.update(lighting_source_stage=str(stage),expected_replacements=len(cfg['ids']),minimal_native_input_ids=cfg['ids'],replacement_ids=cfg['ids'],expected_new_D=0);scope['replacement_keys']=scope['approved_keys']
   for field in ['lighting_APK_by_id','component_host_method_evidence']:
    combined={}
    for origin in admissions:
     for k,v in read(origin/'batch.json').get(field,{}).items():assert k not in combined or combined[k]==v;combined[k]=v
    if combined:cfg[field]=combined
   for field in ['original_component_state_pair_ids','missing_old_frames_ids','retained_old_evidence_ids']:cfg[field]=list(dict.fromkeys(i for origin in admissions for i in read(origin/'batch.json').get(field,[])))
   script='attach_lw_reviewed_media_batch.py';verifier='verify_lw_reviewed_media_batch.py'
  else:
   records=[v for p in admissions for v in read(read(p/'batch.json')['source_manifest'])['records']];union=dest/'inputs/approved_manifest_union.json';write(union,dict(schema='explicit_ss_approved_manifest_union_v1',records=records,configuration_count=len(records),appearance_count=len({v['source_world_key'] for v in records}),scope=common['selection_note']));assert len(records)==len(cfg['ids'])
   cfg.update(source_manifest=str(union),source_native_variant_by_id={k:v for p in admissions for k,v in read(p/'batch.json')['source_native_variant_by_id'].items()},original_component_profiles={k:v for p in admissions for k,v in read(p/'batch.json')['original_component_profiles'].items()},excluded_ids=list(dict.fromkeys(i for p in admissions for i in read(p/'batch.json').get('excluded_ids',[]))));scope.update(source_manifest_snapshot=str(union),source_manifest_snapshot_SHA=sha(union));script='attach_ss_city_explicit_batch.py';verifier='verify_lw_half_explicit_subset.py'
  write(dest/'batch.json',cfg);write(dest/'approved_scope.json',scope);write(dest/'keys.json',dict(keys=scope['approved_keys'],expected_count=len(scope['approved_keys']),scope_SHA=sha(dest/'approved_scope.json')))
  run(sys.executable,'-X','utf8',S/script,'--evidence-dir',dest);partitions.append(dict(role=role,evidence_dir=str(dest),attach_script=script,verifier_script=verifier));scopes.append(scope)
  source_inputs += [str(p/f) for p in admissions for f in ['batch.json','approved_scope.json','source-admission.json']]
 authority=e/'inputs/leader_dispatch.md';authority.write_text(common['authority_label']+'\n'+common['selection_note']+'\n\n'+ '\n'.join(read(p/'approved_scope.json')['authority_label'] for p in [Path(v['admission_evidence_dir']) for v in entries]),encoding='utf-8')
 keys=[k for sc in scopes for k in sc['approved_keys']];scope=dict(result='EXPLICIT_APPROVED_COMBINED_SCOPE',approved_keys=keys,quality_warning_ids=[i for sc in scopes for i in sc['quality_warning_ids']],authority=dict(leader_dispatch=str(authority)),source_admissions=entries);write(e/'approved_scope.json',scope);write(e/'keys.json',dict(keys=keys,scope_SHA=sha(e/'approved_scope.json')))
 registry=A/'LW后半154_当前封面清单_20261120.json';snap=e/'inputs/cover_registry_before.json';snap.write_bytes(registry.read_bytes());lwkeys=scopes[0]['approved_keys'];registry_keys=sorted(set(lwkeys)&{v['key'] for v in read(registry)['rows']})
 cfg=dict(**common,title=title,evidence_dir=str(e),ids=[k.rsplit('-',1)[-1] for k in keys],explicit_mixed_keys=keys,ss_keys=scopes[1]['approved_keys'],partitions=partitions,quality_warning_ids=scope['quality_warning_ids'],excluded_ids=[],expected_batches_since_full=next_counter,full_regression=full,expected_replacements=replacements,expected_new_A_B_C=expected_new,close_script='close_lw_configured_batch.py',expected_remaining_pending=0,contact_name='../20261121/'+title+'/combined',marker=title+'-combined-current',attach_script='attach_gallery_combined_release.py',verifier_script='verify_gallery_combined_release.py',new_media_storage_drive='D',media_archive_mode='memory',extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json'],lighting_cover_registry_before=str(snap),lighting_cover_registry_keys=registry_keys,upload_archive_path=str(STORE/'uploaded_archives'/(title+'-20261121.tar.gz')))
 write(e/'batch.json',cfg);aggregate(e)
 (e/'inputs/media-manifest-before.json').write_bytes((C/'demo/media-manifest.json').read_bytes());(e/'before-matrix.json').write_bytes((A/'核心四类_进度矩阵_20261120.json').read_bytes());write(e/'interface-batch.json',dict(construction_groups=True));write(e/'protected-live-before.json',before)
 from gallery_test_support import load_gallery_payload
 write(e/'construction_records_before.json',load_gallery_payload(C/'demo/index.html').get('construction_records',[]))
 write(e/'publication-authorization.json',dict(authority=args.authority,allow_short_approved_queue=args.allow_short_approved_queue,approved_queue_count=q['approved_pending_keys'],source_batches=len(entries),expected_new_A_B_C=expected_new,expected_replacements=replacements))
 run(sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',title,'--view','mixed_desktop','--view','mixed_detail','--view','mixed_mobile','--view','mixed_login','--view','replacement_history','--view','replacement_mobile','--view','d_first_10','--view','half_covers','--view','half_details','--view','half_warnings','--view','half_mobile','--view','half_login')
 previous=read(A/'网页验收_LW发黑修复补列20合批_20261120/inspection.json');targets=previous['targets']+source_inputs+[str(S/n) for n in ['prepare_gallery_combined_release.py','attach_gallery_combined_release.py','verify_gallery_combined_release.py','close_lw_configured_batch.py','attach_ss_city_explicit_batch.py','verify_lw_half_explicit_subset.py']]+[str(e/n) for n in ['batch.json','approved_scope.json','keys.json']]+[str(Path(v['evidence_dir'])/n) for v in partitions for n in ['batch.json','approved_scope.json','keys.json']];previous.update(targets=list(dict.fromkeys(targets)),references=[str(authority),str(A/'外显预览_审查合格标准.md')]);assert all(Path(p).is_file() for p in previous['targets'])
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(C/'demo/index.html',verified=True));wait_gallery_ready(p);nodes=[]
  for selector in ['#gallery','#detail','#verified-count','#core-categories','#construction-section']:
   nodes.append(dict(path=selector,parent_chain=['html','body','main',selector],layout_owner='Existing mixed-game lazy gallery, source details and preserved media history',layout=p.locator(selector).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width,overflow:getComputedStyle(n).overflow})'),binding_review=common['selection_note']))
  previous['nodes']=nodes;p.screenshot(path=str(e/'before-combined.png'));b.close()
 write(e/'inspection.json',previous);gui=read(e/'gui-evidence.json');gui['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',gui)
 assert all(sha(p)==h for p,h in before.items());print(json.dumps(dict(result='FROZEN_INSPECTED',evidence_dir=str(e),keys=len(keys),new_A=expected_new[0],replacements=replacements),ensure_ascii=False))
if __name__=='__main__':main()
