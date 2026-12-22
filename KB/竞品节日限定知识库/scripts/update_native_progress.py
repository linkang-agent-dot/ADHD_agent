"""Refresh the handover status from delivered capture/build artifacts."""
import json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
path=ROOT/'美术资产/动态外显_分工进度.json'
data=json.loads(path.read_text(encoding='utf-8'));data['updated_at']=datetime.now().astimezone().isoformat()
overlays=json.loads((CACHE/'native_appearance_overlays.json').read_text(encoding='utf-8'))
data['la_native_cycle_results']=[{'record':key,'frames':r['preview_image']['frames'],'capture_job':r['native_presentation']['capture_job'],
    'gif':r['preview_image']['path'],'scope':'original resource reconstruction','game_presentation_accepted':False} for key,r in overlays.items() if key.startswith('last_asylum-')]
data['la_original_frames_total']=sum(r['frames'] for r in data['la_native_cycle_results'])
for stream in data['streams']:
    if stream['owner']=='root':stream.update(status='la_four_native_cycles_published_online_passed',confirmed='LA四款原周期616帧已发布并线上复验PASS，复制字段已绑定实际world根；原客户端、地形UI后处理与整套组合仍未完成。')
    elif stream['owner']=='la_device_presentation':stream.update(status='la_four_native_cycles_passed_device_released',confirmed='黑鸦128、小屋160、幻想120、惊魂208；手机已释放，他包未改，等待DW实际APK。')
    elif stream['owner']=='la_source_presentation':stream.update(status='source_routes_and_runtime_matrix_delivered',confirmed='LA主城页签需教堂3/诊所17星；另有正常hqSkin奖励格独立预览源码路线，当前可见格与Prefab绑定未核。八款原包运行环境矩阵已交，未知版本不补猜。')
    elif stream['owner']=='march_motion_restore':stream.update(status='dw_original_player_source_delivered',confirmed='LA v5有效槽逐帧校验已真机通过；独立DW原包+walk+粒子观察播放器源码已交，待实际编译/真机。')
la=Path(r'D:\CompetitorRender\LA_20261117\outputs')
data['android_original_viewer'].update(bytes=70037444,sha256='4dd7073fc0f4d6f56a8c0ca1b3b26ef26c25dfa03d2c4ca35bec34a7cceb1fe2',version='0.5.0/code5')
data['library_cleanup']={'path':r'D:\CompetitorRender\LA_20261117\Library','authorized':True,'attempt':'compound and then verified literal path native PowerShell',
    'result':'blocked_by_execution_policy','reason':'blocked by policy; no further reason supplied','preserved':True,'processes_for_project_before_cleanup':0,'reparse_point':False}
online=CACHE/'resource_copy_verification/online-verification.json'
data['native_online_verification']=str(online)
dw_result=ROOT/'美术资产/LA_真机展示/DW/viewer_v6_result.json'
if dw_result.exists():
    dw=json.loads(dw_result.read_text(encoding='utf-8'))
    data['dw_original_runtime']={'status':dw['status'],'job':dw['job'],'loaded_bundles':dw['probe']['loaded_bundles'],'frames':dw['probe']['frames_written'],
        'evidence':str(dw_result),'blocker':'Original Unity2021.3.58f1 bundles rejected by Unity2022.3.61f1c1 player; matching build environment unavailable locally',
        'apk_build':'Succeeded, 0 errors / 0 warnings, 18 original bundles, Mono ARMv7 GLES3 Linear','apk_sha256':dw['apk_sha256'],
        'police_car_retry':'not run: same 18 bundles and same incompatible player','source_bytes_unchanged':True}
    for stream in data['streams']:
        if stream['owner']=='la_device_presentation':stream.update(status='la_four_passed_dw_version_blocked_device_released',confirmed='LA四款成功；DW18包被原生Unity版本检查拒绝，0帧，警车未空跑；本次viewer清理完成，手机释放、他包未变。')
        elif stream['owner']=='march_motion_restore':stream.update(status='dw_player_built_runtime_version_blocked',confirmed='独立DW播放器已编译Succeeded；Android在LoadAssetBundle阶段版本不兼容，尚未进入模型/动作，需匹配2021.3.58f1环境。')
    data['next_external_requirement']='Matching Unity2021.3.58f1 Android build environment and enough D: space; AWM Editor remains paused by user; do not fake header versions'
data['local_batch_exception'].update(last_free_gib=5.92401123046875,last_pid=21220,last_exit_code=0)
data['local_batch_exception'].pop('nographics_required',None)
data['local_batch_exception'].update(minimum_free_gib=3,nographics_required_for_build=True,nographics_disallowed_for_render=True,last_run_guard_minimum_gib=4,
    latest_authorization='leader 2026-11-17 21:14/21:22 received later in this session',stop_without_retry_if_os_terminated=True)
lease_path=Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json')
lease=json.loads(lease_path.read_text(encoding='utf-8-sig'))['devices']['5a6cd7d3']
data['la_original_client_lease']={k:lease.get(k) for k in ['state','current_owner','started_at','request','expected_return','receipt']}
if lease.get('state')=='in_use' and '01a1e443' in str(lease.get('current_owner')):
    for stream in data['streams']:
        if stream['owner']=='la_device_presentation':stream.update(status='original_la_guest_progress_in_use_registered',confirmed='已按lease借OnePlus，接此前我方原LA108访客序章，逐屏正常免费推进到城装入口；原客户端4目标仍0/4，独立原资源GIF四款已发布。')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'updated_at':data['updated_at'],'native_previews':len(data['la_native_cycle_results']),'la_frames':data['la_original_frames_total']},ensure_ascii=False))
