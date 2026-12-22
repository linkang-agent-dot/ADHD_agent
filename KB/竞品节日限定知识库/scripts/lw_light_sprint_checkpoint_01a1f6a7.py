"""Verify prepared inputs and leave a compact handoff; never submit native work."""
import hashlib,json,os,shutil
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent
C=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7'
D=C/'冲刺_1356'
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120')
S=E/'冲刺准备_第一10/sample_stage.json'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.now().astimezone().isoformat()
stage=read(S);plan=read(D/'下一10_离线兼容计划.json')
assert stage['ids']==plan['selected_ids'] and len(stage['records'])==10
apk=E/'冻结宿主_成功版/LwCityOriginal.apk'
apk_hash=sha(apk)
assert apk_hash=='97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e'
linked_apk=E/'UnityProjectCold/outputs/LwCityOriginal.apk'
assert sha(linked_apk)==apk_hash
proof=[]
for row in stage['records']:
    sid=row['id'];p=Path(row['input']);metadata=read(p/'input.json')
    assert metadata['sha256']==apk_hash and os.path.samefile(linked_apk,p/'LwCityOriginal.apk')
    original=read(Path(row['old_capture_request']))
    assert sha(Path(row['old_capture_request']))==row['old_capture_request_sha256']
    cam=row['fixed_camera']
    for label,capture in [('diagnostic',False),('cycle',True)]:
        request=read(p/'requests'/(sid+'-'+label+'.json'))
        assert request['capture'] is capture
        assert request['comparisonCameraPosition']==cam['position']
        assert request['comparisonCameraEuler']==dict(zip(['x','y','z'],cam['euler']))
        assert request['comparisonCameraFOV']==cam.get('FOV',cam.get('field_of_view',10))
        for k,v in original.items():
            if k not in {'capture','runId'}:assert request[k]==v,(sid,k)
    assert all(b['old_native_bytes_matched'] for b in row['native_bundles'])
    metadata.update(color_approval_required=True,color_approval_status='pending',offline_preparation_only=True,source_stage=str(S))
    (p/'input.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    proof.append({'id':sid,'input':str(p),'input_metadata_sha256':sha(p/'input.json'),'bundles':len(row['native_bundles']),'same_old_camera_and_source_request':True,'apk_same_frozen_file':True})
task=read(D/'定时任务运行验收.json');assert task['lastResult']==0 and task['state']=='Ready'
state=read(D/'状态.json');assert state['LW_color_approval']['status']=='pending' and not state['LW_bulk_review_events']
state.update(checkpoint_at=now,current_phase='SS40 complete; LW next10 original inputs and frozen APK ready offline; awaiting three-sample color approval before native bulk',next10_stage=str(S),next10_prepared=True)
(D/'状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':now,'ids':stage['ids'],'records':proof,'stage':str(S),'stage_sha256':sha(S),'apk_sha256':apk_hash,'source_and_camera_check':'passed','scheduler_last_result':task['lastResult'],'scheduler_next_run':task['nextRun'],'color_approval':'pending','new_native_jobs':0,'new_leases':0,'formal_cover_replacements':0,'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']}}
(D/'下一10_离线准备验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
doc='''# 冲刺接管入口：先出图，每10款报审

本窗SS40已经交齐。当前LW三款颜色样本已交，批量尚未获批；下一10款原资源、原机位和已验证V28宿主输入已离线准备好。正式封面替换0，不把风险候选数当作修复数。

- 截止：11月22日24:00；周一仅验收和补漏。单款实际卡住超过30分钟记待续及原因，继续下一款。
- 当前审色入口：[三款同机位同帧](../../../../审查接触表/20261120/LW角色发黑_三款_01a1f6a7_1127/README.md)，16166/16216/16054。11:03与11:27明确要求先确认颜色再批量；13:56冲刺未撤销此门槛。收到明确批准后在状态.json记录批准依据，再启动真机批次。
- 下一10：10008、16010、16016、16019、16060、16100、16128、16062、16065、16139。精确原来源及机位见[计划](下一10_离线兼容计划.json)，实际输入及校验见[验收](下一10_离线准备验收.json)。E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10/native_inputs/。仅支持当前原单Timeline及原脚本范围；其余24条待续原因在计划中，不强行泛放原其他宿主。
- 当前风险池98，3款样本已录，95款待重录对照；其中71款满足当前宿主离线兼容条件，不等于71款已渲染通过。新10尚无运行时媒体。已冻结APK97ef21d2，仅新增通用受光和固定旧机位，原Shader/材质/贴图不改。硬链接APK禁止覆盖重建。
- 每10款立即交精确ID与封面接触表。新版本另存，保原ID，不重复计新增；旧已批媒体及冻结清单保留，不改写。
- 最新13:56磁盘规则：D<5GiB时新文件写E，不能沿用旧D低即停止规则。写大文件前实测E空间，任何删除须先报leader。工作日白天最多3台free；21:00–09:00及周末全天free不限；不抢任务/镜像，用完卸载归还。排队超过15分钟取消自己的作业。
- 整点任务Codex-CompetitorSprint-01a1f6a7-Hourly，16:00起每小时至11-23 00:00。试跑退出0，见[机器验收](定时任务运行验收.json)。需要Windows及用户会话可执行；错过触发会标实际补写时间。它只报已存证据，不自动租机、渲染、批准或删文件。
- 实际工作后更新状态.json的checkpoint_at；新增成片自验写LW_bulk_review_events的{id,at}，正式替换另记official_replacement_ids，不能把准备输入或标签变化计成片。首个真实10批后按实测速率估ETA；预计赶不上周日即[需加人]。执行状态75分钟未更新会明示陈旧，不虚构持续工作。

制作入口：lw_light_sprint_next10_01a1f6a7.py为首次选源；lw_light_sprint_stage_next10_01a1f6a7.py为首次资源准备及--attach-apk。这两项已做，不可盲重跑；checkpoint脚本可重复核验。实际启动与编码沿已有LW三款流程，必须先读冻结版本，勿复制Library或重建已硬链接APK。无网页修改，无新增设备占用。
'''
(D/'README.md').write_text(doc,encoding='utf-8')
header='> 当前13:56冲刺：SS40已交齐；LW下一10离线输入及冻结宿主已核验，原机位/原资源不变，尚无新原生作业。三款颜色批准仍pending，批量0/正式替换0。整点回报已试跑exit0，下次16:00；当前规则/设备与磁盘政策/接管入口见[冲刺README](冲刺_1356/README.md)。旧D低即停已被13:56的D低写E覆盖。\n\n'
p=C/'README.md';text=p.read_text(encoding='utf-8-sig')
if not text.startswith('> 当前13:56冲刺：'):p.write_text(header+text,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md');text=p.read_text(encoding='utf-8-sig')
heading='# 当前13:56冲刺：SS40完成，LW下一10离线就绪，等三款颜色批准\n\n'
if not text.startswith(heading):p.write_text(heading+now+'：下一10原资源/旧机位/冻结97ef21d2 APK核验完成，0新原生作业/0租机/0正式替换；整点任务试跑exit0、下次16:00。入口A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/README.md；三款颜色仍待leader确认。最新D低写E、不删文件、单款30分钟待续、每10报审执行。历史口径以下方最新覆盖。\n\n---\n\n'+text,encoding='utf-8')
print(json.dumps({k:result[k] for k in ['ids','stage_sha256','scheduler_last_result','scheduler_next_run','new_native_jobs','disk_free_GiB']},ensure_ascii=False))
