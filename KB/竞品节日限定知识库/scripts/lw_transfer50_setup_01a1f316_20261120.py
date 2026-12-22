"""Freeze the explicitly delegated front50 and archive the original handed-over V14 provenance."""
import copy,hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119';A=P/'LW_前半让渡_01a1f316';E=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120');B=Path('D:/gamelab_cache/last_war/city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
transfer=read(P/'LW_前半_转交后50_0408.json');handoff=read(P/'LW_转交50_QRS原帧交接_0413.json');ids=transfer['ids'];assert len(ids)==len(set(ids))==50
assert all(r['new_execution_owner']=='01a1f316-d2da-7420-be35-e7b1cfa90582' for r in transfer['records'])
assert not (A/'范围与避撞.json').exists(),'Do not overwrite a completed scope/setup'
A.mkdir(exist_ok=True);E.mkdir(parents=True,exist_ok=True)
for name in ('原生输入','原生暂存','交付','_temp'):(E/name).mkdir(exist_ok=True)
for name in ('原宿主_V14','逐款JSON','源审计'):(A/name).mkdir(exist_ok=True)
for name in ('LW_前半_转交后50_0408.json','LW_转交50_QRS原帧交接_0413.json'):shutil.copyfile(P/name,A/name)
archive=read(P/'原宿主_v14-before-mixed-0417/manifest.json')
for item in archive['files']:
 src=Path(item['archive']);assert sha(src)==item['sha256'];dest=A/'原宿主_V14'/src.name;shutil.copyfile(src,dest);assert sha(dest)==item['sha256']
shutil.copyfile(P/'原宿主_v14-before-mixed-0417/manifest.json',A/'原宿主_V14/manifest.json')
assert sha(Path(archive['apk_preserved_in_immutable_input']))==archive['apk_sha256']
records=[];summary=[]
for assigned in transfer['records']:
 sid=assigned['id'];audit_path=R/f'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/{sid}.json';audit=read(audit_path)
 assert audit['configured_root']==assigned['configured_root'] and sha(Path(audit['source']['path']))==audit['source']['sha256']
 support_path=B/'night'/(sid+'_runtime_support.json');support=read(support_path) if support_path.is_file() else None
 row={'id':sid,'key':assigned['key'],'name':assigned['name'],'ordinal':assigned['ordinal'],'configured_root':assigned['configured_root'],'source':audit['source'],'root_path_id':audit['root_path_id'],'component_counts':audit['component_counts'],'source_audit':str(audit_path),'source_audit_sha256':sha(audit_path),'runtime_support':str(support_path) if support else None,'runtime_support_sha256':sha(support_path) if support else None,'scripts':support['scripts'] if support else None,'existing_jobs':assigned['existing_jobs'],'quality_block':assigned['quality_block']};records.append(row)
 summary.append({'id':sid,'directors':audit['component_counts'].get('PlayableDirector',0),'animators':audit['component_counts'].get('Animator',0),'scripts':sorted(set(support['scripts'])) if support else None,'existing':bool(assigned['existing_jobs']),'needs_support':not bool(support),'quality_block':assigned['quality_block']})
for job in handoff['jobs']:
 assert sha(Path(job['receipt']))==job['receipt_sha256'] and read(Path(job['input_verify']))['matches']
 assert read(Path(job['receipt']))['uninstall']=='Success' and not read(Path(job['receipt']))['viewer_present_after']
 assert all(r['id'] in ids for r in job['runs'])
write(A/'范围与避撞.json',{'at':datetime.now().astimezone().isoformat(),'owner':'01a1f316','authority':'leader04:08 exact50 handoff, read from current takeover header','source_transfer_sha256':sha(P/'LW_前半_转交后50_0408.json'),'source_ledger_sha256':transfer['source_ledger_sha256'],'ids':ids,'records':records,'untouched_other_front_ids':transfer['retained_unstaged_ids'],'original_rear_scope_unchanged':True,'website_modified':False})
write(A/'源审计/能力与历史.json',{'records':summary,'handed_over_captured_ids':handoff['captured_ids'],'handed_over_failed_ids':handoff['failed_ids']})
write(A/'manifest.json',{'at':datetime.now().astimezone().isoformat(),'configuration_count':0,'appearance_count':0,'records':[],'ready_for_gallery':False,'leader_verdict':'pending','scope_count':50,'website_modified':False})
wos=P/'WOS_01a1f316/manifest.json';v=read(wos);v.update(work_status='paused_by_leader',paused_directive_at='2026-11-20T04:08:00+08:00');write(wos,v)
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state.update(checkpoint_at=datetime.now().astimezone().isoformat(),phase='04:08精确让渡前半50已接管，先复用Q/R/S九成功原帧，保原V14源码/APK，不重复租机；WOS按令暂停',LW_delivery=str(A),owned_active_AWM_jobs=[])
state['current_files'].update(LW_transfer_scope=str(A/'范围与避撞.json'),LW_transfer_manifest=str(A/'manifest.json'));state['next_steps']=['原Q/R/S九根全帧门禁/导出/高光封面目视，凑10精确ID报','剩余仅该50原源预检后分批；失败记录保留，不碰主城窗保留27根、工程或网页'];write(state_path,state)
(A/'README.md').write_text('''# LW前半让渡50：01a1f316执行入口

leader04:08授权，以范围与避撞.json的精确50ID为唯一执行范围；来源转交后50清单及SHA已冻结，不碰主城窗其余27未交根、前后半既有交付/工程或网页。WOS已暂停，原卡点证据保留。

先复用LW_转交50_QRS原帧交接_0413.json的9成功原捕获，不重复租机。源V14代码/构建/原DLL快照在原宿主_V14，精确APK SHA在其manifest；原输入/原帧仍位于主城窗已归还的不可变E目录，只读使用，不能用当前宿主源码替旧APK补证。4失败及每根已有质量缺口保留。

新输入/原帧/大媒体放E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120，交付JSON与入口在此。全长原区间留详情，封面选完整主体/高光原速<=6s、<=3MiB，Euler45/0/0 FOV10/背景85,97,111、原组件/Shader/Timeline不改。逐款自验才计新增A，每10精确ID报leader，未批ready=false；全网站只夜班写。
''',encoding='utf-8')
from collections import Counter
print(json.dumps({'scope':str(A/'范围与避撞.json'),'captured_reuse':handoff['captured_ids'],'failed_retain':handoff['failed_ids'],'director_counts':dict(Counter(r['directors'] for r in summary)),'missing_support':sum(r['needs_support'] for r in summary),'existing_quality_gaps':[r for r in summary if r['quality_block']]},ensure_ascii=False))
