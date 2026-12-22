"""Refresh current SS source status without rerunning the historical package audit."""
import json,subprocess,shutil,sys
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554'
job='20261119-222825-b1b626';awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
if (A/'manifest.json').is_file() and read(A/'manifest.json').get('qualified_count',0)>0:
 print('SS media review already exists; source-only checkpoint is a no-op. Preserve latest frozen media review.');raise SystemExit(0)
status=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'))
plan=read(E/'下载输入/ss_city_native10_0554_r2/download_plan.json')
assert status['workspace']=='ss_city_native10_0554_r2' and len(plan['downloads'])==2343
assert shutil.disk_usage('D:/').free>=5*2**30
now=datetime.now().astimezone().isoformat()
download_path=E/'下载作业'/job/'out/download_manifest.json';download=read(download_path) if download_path.is_file() else None
logical_path=O/'原逻辑依赖已解包.json';logical=read(logical_path) if logical_path.is_file() else None
download_complete=bool(download and download['complete']);prepared=bool(logical and logical['status']=='selected10_complete_original_dependencies_prepared_not_rendered')
if prepared:assert download_complete and logical['selected_ids']==plan['selected_ids']
proof={'at':now,'status':'official_dependency_resume_'+status['state'],'sample_ids':plan['selected_ids'],'job':status,'input':str(E/'下载输入/ss_city_native10_0554_r2'),'remaining_plan':2343,'prior_accepted_reused':167,'local_source_physical_reused':2,'official_indices_verified':6,'world_roots_verified':10,'prior_HTTP503_recovery':str(O/'单请求复核_503/932e2b04202e3ba45066983b0a49642c.receipt.json'),'attempt1_historical_snapshot':str(O/'本轮取源收口.json'),'source_plan':str(O/'十根与依赖下载计划_原生组件10.json'),'no_source_scripts_removed':True,'GIF_count':0,'qualified_count':0,'new_APK_downloaded':False,'APK_installed':False,'device_used':False,'website_modified':False,'D_free_GiB':shutil.disk_usage('D:/').free/2**30,'E_free_GiB':shutil.disk_usage(E).free/2**30,'render_install_scope':'Pending explicit answer to earlier no-install clarification; no APK installed.'}
build_path=E/'UnityProject/outputs/build-result.json';build=read(build_path) if build_path.is_file() else {}
proof.update(remote_download_complete=download_complete,remote_accepted=download['accepted'] if download else None,physical_source_verified_count=2512 if prepared else None,logical_source_prepared_count=logical['logical_count'] if prepared else None,logical_source_proof=str(logical_path) if prepared else None,render_host=str(E/'UnityProject'),render_host_built=build.get('result')=='Succeeded' and build.get('errors')==0)
if download_complete:proof.update(status='remote_dependencies_complete_local_assembly_pending',remaining_plan=0)
if prepared:proof.update(status='original_dependencies_prepared_render_not_started')
cab_path=O/'原CAB依赖闭合.json';cab=read(cab_path) if cab_path.is_file() else {}
host_check=E/'UnityProject/outputs/构建核验.json';host=read(host_check) if host_check.is_file() else {}
proof.update(CAB_closure_evidence=str(cab_path),CAB_unresolved_count=cab.get('unresolved_count'),host_build_check=str(host_check),host_APK_sha256=host.get('APK_sha256'),diagnostic_input=str(E/'待运行诊断输入/manifest.json'),render_blocker='Awaiting explicit scope of leader05:54 no-install instruction for temporary own GLES3 tool; no install or native-frame validation performed.')
authorized=(A/'leader_0710_工具安装授权.json').is_file()
if authorized:proof.update(render_install_scope='AUTHORIZED leader07:10: own render/probe tool install/run on idle AWM allowed; no game APK; uninstall and receipt required',render_blocker='No authorization blocker; native capture and visual review pending.',authorization=str(A/'leader_0710_工具安装授权.json'))
write(O/'当前取源状态.json',proof)
m=read(A/'manifest.json');m.update(at=now,status=proof['status'],official_DLC_current=str(O/'当前取源状态.json'),source_download_job=job,source_dependency_accepted_before_resume=167,source_dependency_failed=[],source_dependency_remaining_plan=proof['remaining_plan'],official_DLC_sample_ids=plan['selected_ids'],source_note='Attempt1 HTTP503 recovered by one same-URL HTTP200 with original CRC; historical stopped snapshot superseded. R2 downloads only remaining2343. No rendered qualification.',qualified_count=0,produced_sample_count=0,records=[],ready_for_gallery=False)
m.update(archived_package_audit={'manifest':str(A/'manifest_原包审计_0554前.json'),'world_root_verified_count':1,'world_root_unavailable_count':313,'scope':'historical installed-package coverage only, not current official DLC availability'},world_root_verified_count=10,source_verified_root_count_scope='selected original-native sample10 only',source_dependency_accepted=167+(download['accepted'] if download else 0),archived_package_status_note='Package-only blockers are historical; exact current status is official_DLC_current. No current HTTP503 source blocker asserted after recovery.')
m.pop('world_root_unavailable_count',None);m['blocked']=[{'id':sid,'status':'render_not_started','reason':'Original selected sources prepared; awaiting own-tool no-install scope and actual native/visual validation. No qualified GIF.' if prepared else 'Source preparation in progress; no GIF qualification.','evidence':str(A/'DLC逐款JSON'/(sid+'.json'))} for sid in plan['selected_ids']]
m.update(outside_selected_sample_not_media_processed_count=304,CAB_unresolved_count=cab.get('unresolved_count'),render_blocker=proof['render_blocker'],host_build_check=str(host_check))
if authorized:
 for item in m['blocked']:item['reason']='Own-tool install authorized07:10. Native capture and visual verification pending; not yet qualified.'
write(A/'manifest.json',m)
for sid in plan['selected_ids']:
 p=A/'DLC逐款JSON'/(sid+'.json');d=read(p);d.update(status=proof['status'],official_current=str(O/'当前取源状态.json'),dependencies_prepared=prepared,root_source_only=True,rendered=False,render_blocker=proof['render_blocker'],CAB_unresolved_count=cab.get('unresolved_count'));d.pop('blocker_http',None)
 if 'official_attempt' in d:d['historical_attempt1']=d.pop('official_attempt')
 write(p,d)
statepath=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statepath)
state.update(checkpoint_at=now,phase='SS官方6索引/10世界根通过，503同URL复核200；复用167必要依赖，R2续传2343；0GIF，无APK安装/设备',owned_active_AWM_jobs=[job] if status['state'] in ('running','queued','assigned') else [],SS_source_jobs=['20261119-221955-845371',job],next_steps=['取回R2依赖并核原索引CRC，合并已验源，不重复下载','仅解选定10世界根必要逻辑成员，准备SS原Shader/原生动画和粒子','安装口径尚未获答复，不安装APK；原机位未证不套LW机位'])
if download_complete:state['phase']='SS官方10世界根2343续传远端全部通过/退出0；本地回传/原CRC校验/逻辑成员仍待完成；0GIF，无APK安装/设备'
if prepared:state.update(phase='SS样本10必要物理源2512/逻辑成员2521全验，Gamma/URP/原排序层已证；原生工具准备，安装范围未答，0GIF/0新增',next_steps=['原Shader/原生Animator与粒子实际渲染自验，未验不计新增','自有离线工具已准备；不装包范围尚未获答复，暂不安装任何APK','SS世界机位未证，预览机位明确标注；封面≤6s/3MiB，全长留详情'])
if authorized:state.update(phase='SS自有工具07:10已授权，10根原对象PPtr闭包88完整原bundle约160MB，准备AWM原生诊断/全区间；尚0合格GIF',next_steps=['借空闲AWM设备跑SS10，原生诊断/源Animator时钟/完整边缘自验','工具完成卸载归还并留回执，不下载/安装SS游戏APK','SS之后按队列重试LW20 Nova+16088双Director；不自动放行'])
state.setdefault('current_files',{})['SS_official_DLC_current']=str(O/'当前取源状态.json');write(statepath,state)
print(json.dumps({k:v for k,v in proof.items() if k!='job'},ensure_ascii=False));print(json.dumps({'job':job,'state':status['state']},ensure_ascii=False))
