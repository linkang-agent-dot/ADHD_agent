"""Prepare one reviewed LW lighting release from multiple exact frozen submissions."""
import argparse,copy,json,os,subprocess,sys
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready

R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=R/'scripts';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*args):
 r=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout,flush=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,required=True);args=ap.parse_args();plan=read(args.config)
 queue_only=bool(plan.get('admission_only'));prefix='网页待合批_' if queue_only else '网页验收_';suffix='_待合批' if queue_only else '_验收'
 e=A/(prefix+plan['title']+'_20261120');physical=T/(plan['title']+suffix);contact=A/'审查接触表/20261120'/plan['title']
 assert not e.exists() and not physical.exists() and not contact.exists()
 groups=plan['groups'];ids=[i for g in groups for i in g['ids']];assert len(ids)==len(set(ids)) and 0<len(ids)<=50
 assert queue_only or len(ids)>=30 or plan.get('approved_short_tail_recommendation')
 qpath=A/'网页接库_待接队列_20261119.json';queue=read(qpath)
 if not queue_only:assert queue['approved_pending_keys']==0
 else:assert not set('last_war-skin-'+i for i in ids)&set().union(*(set(v['keys']) for v in queue.get('approved_pending',[])))
 protected=[C/'demo/index.html',C/'demo/media-manifest.json',C/'native_appearance_overlays.json',A/'核心三类_has_dynamic_缓存扫描_20261119.json'];before={str(p):sha(p) for p in protected} if queue_only else {}
 # Validate exact source versions before creating or changing any gallery data.
 prepared=[];allrows=[];stage_rows=[];media_only=plan.get('use_2127_media_policy',True)
 for g in groups:
  m=read(g['manifest']);pd=read(g['producer_approval']);assert pd['source_review_manifest_sha256']==sha(g['manifest']) and set(g['ids'])<=set(pd['ids'])
  rows=[v for v in m['records'] if v['id'] in g['ids']];assert len(rows)==len(g['ids']) and {v['id'] for v in rows}==set(g['ids'])
  for row in rows:
   p=next(v for v in pd['records'] if v['id']==row['id'])
   for k in (['cover','mp4'] if row.get('sample_full_MP4_only') else ['cover','detail','mp4'] if media_only else ['cover','detail','mp4','original_frames']):assert row[k]['sha256']==p[k]['sha256']
   if row.get('sample_full_MP4_only'):assert media_only and row['detail'] is None and p['detail'] is None
  if media_only:selected=[]
  else:
   stage=read(g['stage']);selected=[v for v in stage['records'] if v['id'] in g['ids']];assert len(selected)==len(g['ids'])
  prepared.append((g,m,rows));allrows+=rows;stage_rows+=selected
 overlay=read(C/'native_appearance_overlays.json');add_warnings=plan.get('preview_warning_additions',{});assert set(add_warnings)<=set(ids)
 for sid,value in add_warnings.items():assert value=='主体偏小·待重取景' and not overlay['last_war-skin-'+sid]['preview_image'].get('quality_warning')
 warnings=[i for i in ids if overlay['last_war-skin-'+i]['preview_image'].get('quality_warning') or i in add_warnings];assert set(warnings)==set(plan['quality_warning_ids'])
 missing=[v['id'] for v in allrows if not v.get('old_original_frames',{}).get('path') or not Path(v['old_original_frames']['path']).is_file()]
 if not media_only:assert set(missing)<=set(plan['allowed_missing_old_frames_ids'])
 physical.mkdir();[(physical/v).mkdir() for v in ['inputs','contacts','browser-temp']]
 run('cmd.exe','/d','/c','mklink','/J',e,physical)
 if not queue_only:run('cmd.exe','/d','/c','mklink','/J',contact,physical/'contacts')
 os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp')
 if not queue_only:run(sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',plan['title']+'合并发布','--view','mixed_desktop','--view','mixed_detail','--view','mixed_mobile','--view','mixed_login','--view','replacement_history','--view','replacement_mobile','--view','d_first_10')
 inputs=e/'inputs';sources=[];supplements={};frozen=[]
 def snap(p,label):
  p=Path(p);dest=inputs/(label+'_'+sha(p)+p.suffix);dest.write_bytes(p.read_bytes());assert sha(dest)==sha(p)
  v=dict(path=str(dest),sha256=sha(dest),original_path=str(p));frozen.append(v);return v
 for n,(g,m,rows) in enumerate(prepared):
  src=snap(g['manifest'],'source_'+str(n));sources.append(dict(role='lighting_replacement',ids=g['ids'],**src))
  supplements['producer_approved_'+str(n)+'.json']=snap(g['producer_approval'],'producer_'+str(n))
  if not media_only:supplements['original_stage_'+str(n)+'.json']=snap(g['stage'],'stage_'+str(n))
  if g.get('dispatch_reference_manifest'):supplements['dispatch_reference_'+str(n)+'.json']=snap(g['dispatch_reference_manifest'],'reference_only_'+str(n))
 stage=inputs/'combined_native_stage.json';write(stage,dict(records=stage_rows,original_stages=[v for k,v in supplements.items() if k.startswith('original_stage_')],derived_exact_ID_union=True,source_records_modified=False))
 method=snap(A/'LW媒体替换_旧帧清理口径_20261121.md' if media_only else plan['method_approval'],'lighting_method_approval');supplements['lighting_method_approval.json']=method
 authority=inputs/'leader_dispatch.md';authority.write_text(plan['authority_text'],encoding='utf-8');keys=['last_war-skin-'+i for i in ids]
 scope=dict(result='EXPLICIT_APPROVED_MIXED_SCOPE',approved_keys=keys,sources=sources,supplements=supplements,authority=dict(leader_dispatch=str(authority)),authority_label=plan['authority_label'],quality_warning_ids=warnings,new_A_B_C_D=[0,0,0,0],replacement_keys=keys)
 if add_warnings:scope['preview_warning_additions']=add_warnings
 write(e/'approved_scope.json',scope);write(e/'keys.json',dict(keys=keys,expected_count=len(keys),scope_SHA=sha(e/'approved_scope.json')))
 registry=A/'LW后半154_当前封面清单_20261120.json';reg_before=snap(registry,'lighting_cover_registry_before');regkeys=sorted(set(keys)&{v['key'] for v in read(registry)['rows']});assert len(regkeys)==plan['expected_registry_key_count']
 cfg=dict(title=plan['title'],evidence_dir=str(e),ids=ids,replacement_ids=ids,quality_warning_ids=warnings,authority_label=plan['authority_label'],selection_note=plan['selection_note'],expected_A=plan['expected_A'],expected_D=12,expected_replacements=len(ids),expected_new_D=0,expected_batches_since_full=plan['expected_batches_since_full'],full_regression=plan['full_regression'],close_script='close_lw_configured_batch.py',expected_remaining_pending=0,contact_name=plan['title']+'/lighting_replacement_首中帧',marker=plan['marker'],upload_archive_path=str(T/'uploaded_archives'/plan['archive_name']),attach_script='attach_lw_reviewed_media_batch.py',verifier_script='verify_lw_reviewed_media_batch.py',new_media_storage_drive='D',media_archive_mode='memory',extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json'],lighting_source_stage=str(stage),lighting_method_approval=method['path'],minimal_native_input_ids=ids,missing_old_frames_ids=missing,retained_old_evidence_ids=plan.get('retained_old_evidence_ids',[]),lighting_cover_registry_before=reg_before['path'],lighting_cover_registry_keys=regkeys,combined_source_batches=len(groups),regression_counter_unit='one actual combined publication')
 for field in ['lighting_APK_by_id','original_component_state_pair_ids','component_host_method_evidence','recovered_png_component_pair_ids','lighting_native_revision_by_id','recovered_png_full_preroll_ids','legacy_recovered_capture_variants','recovered_png_report_by_id']:
  if field in plan:cfg[field]=plan[field]
 if media_only:
  from lw_approved_media_replacement import POLICY_ID
  cfg['lw_replacement_policy_2127']={'id':POLICY_ID,'authority':method}
 write(e/'batch.json',cfg);write(e/'source-plan.json',plan)
 if queue_only:
  cfg['admission_only']=True;write(e/'batch.json',cfg)
  result=subprocess.run([sys.executable,'-X','utf8',str(S/'attach_lw_reviewed_media_batch.py'),'--evidence-dir',str(e)],capture_output=True,encoding='utf-8',errors='replace');(e/'preflight.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');assert result.returncode==0,result.stdout+result.stderr
  packet=read(e/'attachment-plan.json');assert packet['result']=='PASS' and packet['applied'] is False and all(sha(p)==h for p,h in before.items())
  assert not (e/'attachment.json').exists() and not (e/'gui-evidence.json').exists()
  queue.setdefault('approved_pending',[]).append(dict(game='Last War',keys=keys,state=plan['authority_label'],stage='frozen_preflight_waiting_bulk',priority=0,source_role='lighting_replacement',scope_resolution=str(e/'approved_scope.json'),admission_evidence_dir=str(e),source_plan_path=str(e/'source-plan.json'),source_groups=plan['groups'],source_preflight_passed=True,source_ready_flags_modified=False,quality_warning_ids=warnings))
  queue.update(observed_at=datetime.now().astimezone().isoformat(),approved_pending_batches=len(queue['approved_pending']),approved_pending_keys=sum(len(v['keys']) for v in queue['approved_pending']));write(qpath,queue)
  write(e/'source-admission.json',dict(result='PREFLIGHT_PASS_WAITING_COMBINED_PUBLICATION',keys=keys,replacements=len(keys),new_A_B_C_D=[0,0,0,0],source_files_checked=len(packet['source_SHA']),source_approved_batches=len(groups),publication_count=0,apply_count=0,GUI_begin_count=0,live_files_sha256_unchanged=before,pending_keys=queue['approved_pending_keys'],target_publication_size=[30,50]))
  (e/'README.md').write_text(f'# {plan["title"]}：已预检，待合批\n\n精确{len(keys)}款V28媒体替换已通过只读预检，原source/producer/stage快照、媒体SHA与原根依赖均按实际项核对，ID/标签/历史媒体保持，原旗标不改。没有apply/构建/发布/GUI begin，不计作已上线替换。当前总待接{queue["approved_pending_keys"]}款，按30–50合批，LW优先于SS。\n\n不要对本准入目录调用build/accept；待凑齐后新建正式发布目录，把选中已批scope合成实际批次，未选条目保持；新目录源SHA先与本准入快照比对，不按ID继承新版本批准。下一实际发布按全局计数检查是否需全站回归，不按源包计数。\n\n[准入证据](source-admission.json) · [预检](attachment-plan.json) · [来源计划](source-plan.json)。新证据实际D、E只读，AWM提交0。\n',encoding='utf-8')
  if media_only:
   (e/'README.md').write_text(f'# {plan["title"]}：已预检待合批\n\n按11-20 21:27口径冻结精确{len(keys)}个ID、新manifest/producer及新封面/GIF/MP4的SHA，旧封面SHA匹配。旧ZIP/stage/宿主不要求；缺档{len(missing)}项记授权清理，不追找、不重渲。原标签、旧媒体和源旗标保留；不宣称本轮核过组件/时钟/依赖等价。没有apply/构建/发布/GUI begin，不算上线。后续正式合批使用本目录source-plan.json内冻结批准版本，网页仍由唯一写者操作。\n',encoding='utf-8')
  print(json.dumps(dict(result='PREFLIGHT_PASS_QUEUED',replacements=len(keys),source_files=len(packet['source_SHA']),pending=queue['approved_pending_keys'],published=0,evidence_dir=str(e)),ensure_ascii=False));return
 for src,dst in [(C/'demo/media-manifest.json',inputs/'media-manifest-before.json'),(A/'核心四类_进度矩阵_20261120.json',e/'before-matrix.json')]:dst.write_bytes(src.read_bytes())
 inspection=read(plan['inspection_template']);inspection['references']=[str(A/'外显预览_审查合格标准.md'),str(authority),str(e/'approved_scope.json')]
 inspection['targets']=list(dict.fromkeys(inspection['targets']+[str(S/'prepare_lw_lighting_combined_batch.py'),str(S/'attach_lw_reviewed_media_batch.py'),str(S/'verify_lw_reviewed_media_batch.py'),str(S/'lw_approved_media_replacement.py')]+[str(e/v) for v in ['approved_scope.json','keys.json','batch.json','source-plan.json']]+[v['path'] for v in frozen]+[str(stage)]));assert all(Path(p).is_file() for p in inspection['targets'])
 nodes=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(C/'demo/index.html',verified=True));wait_gallery_ready(p);p.locator('#game').select_option('Last War');p.locator('#core-categories [data-core="city"]').click();wait_gallery_ready(p)
  for sel in ['#gallery','#detail','#verified-count','#core-categories','#construction-section']:
   layout=p.locator(sel).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width,overflow:getComputedStyle(n).overflow})');nodes.append(dict(path=sel,parent_chain=['html','body','main',sel],layout_owner='Existing gallery, source detail and prior-media history; one combined data release',layout=layout,binding_review=plan['selection_note']))
  p.screenshot(path=str(e/'before-LW-desktop.png'));b.close()
 inspection['nodes']=nodes;write(e/'inspection.json',inspection);gui=read(e/'gui-evidence.json');gui['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',gui);write(e/'interface-batch.json',dict(construction_groups=True))
 queue.update(observed_at=datetime.now().astimezone().isoformat(),approved_pending_batches=1,approved_pending_keys=len(keys),approved_pending=[dict(game='Last War',keys=keys,state=plan['authority_label'],scope_resolution=str(e/'approved_scope.json'),source_batch_count=len(groups))]);write(qpath,queue)
 write(e/'combined-release-plan.json',dict(result='FROZEN_INSPECTED',sources=sources,producer_approvals={k:v for k,v in supplements.items() if k.startswith('producer_')},replacements=len(ids),new_A_B_C_D=[0,0,0,0],original_frame_count=sum(v.get('frames',0) for v in allrows),missing_old_frames_ids=missing,registry_keys=regkeys,source_flags_modified=False,physical_publication_count=1,source_batch_count=len(groups),version_resolution=plan.get('version_resolution')))
 print(json.dumps(dict(result='FROZEN_INSPECTED',replacements=len(ids),source_batches=len(groups),missing_old_frames=missing,warnings=warnings,registry_keys=regkeys,evidence_dir=str(e)),ensure_ascii=False))
if __name__=='__main__':main()
