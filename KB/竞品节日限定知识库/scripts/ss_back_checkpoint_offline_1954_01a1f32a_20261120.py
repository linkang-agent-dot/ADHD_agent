"""Persist exact remaining27 and safe idle state after15min AWM queue cancellation."""
import json,hashlib,subprocess,shutil
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;A=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();at=datetime.now().astimezone().isoformat();scope=read(A/'范围与进度.json')
groups={'U2D原方法限定分支待评估':['29200810','29200811','29200977','29200978','29200979','29201062','29201126','29201127','29201134','29201160'],'原动态未确定_原键或加载链缺证':['29200832','29200690','29201110','29201111','29201112'],'MeshAnimator和SkinEvtAnimBinder方法待恢复':['29200848','29200849'],'原网格空槽_SS精确准入待定':['29200964','29201053','29201292'],'声音事件方法待恢复':['29201233'],'R12灯数据已编译_队列取消未录制':['29201327','29201328','29201386'],'1336精确外部Particle已识别_原输入已备未录制':['29201336'],'受光或原布局待核_仅有R13候选':['29201387','29201564']}
remaining={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert remaining=={sid for ids in groups.values() for sid in ids} and len(remaining)==27 and scope['qualified_count']==64 and scope['ready_count']==0
st=json.loads(subprocess.check_output([awm,'status','20261120-113305-4c46e3','--json'],encoding='utf-8'));assert st['state']=='cancelled' and not st.get('assigned') and not st.get('started') and not st.get('device');book=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'));own=[sid for sid,r in book['devices'].items() if r.get('state')=='in_use' and r.get('current_owner')=='主城Codex01a1f32a / SS后半原资源'];assert not own
receipt=next(p for p in (A/'设备回执').glob('20261120-113305-4c46e3_*_未分配取消.json'));assert read(receipt)['own_job_installed_tool'] is False
for r in scope['records']:
 if r['id'] in groups['R12灯数据已编译_队列取消未录制']:r.update(state='native_queue_cancelled_never_assigned_source_ready',native_prepared_input=str(D/'原生输入/ss_back_light3_r12'),cancelled_native_job=st['id'],next_step='Fresh backend availability/service recovery before retry; never recapture/cancel others. R12 compiled, zero raw media from cancelled job.')
scope.update(at=at,next_work='Offline:64 self/ready0/rem27. Seventh10=4new+6cover updates submitted. Light3 native113305 cancelled after15min neverassigned, OXF returned19:48:21,0 own phones.1336 resolved exact external Particle,42sR12 input prepared. U2D limited inactive branch proposed, not rendered/qualified. R13 generic light-data hypothesis source prepared only, not built/tested. New production physically D; E read-only.');(A/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
new=A/'报审_第七批10变更_4新增6封面_1904/manifest.json';assert sha(new)=='ac4d1365fb3074acaf0a89cb019f22142b203c5c78750d281c7822978381fc7f';base=A/'报审_当前91第六批10款_1727/manifest.json';assert sha(base)=='4c423abe1055a42d84d374688081230732f053cbab517db5b604b9e413321ec6';first=A/'报审_当前91新增4与近封面_1854/manifest.json';assert sha(first)=='dcf71979da4f4e6ee115ffd0c8618ed6e8dfc84d34a0be958a648eb5fa6707f5'
state=dict(at=at,qualified_total=64,ready=0,remaining_count=27,remaining_groups=groups,own_phone_count=0,native_queue_cancelled=st,cancel_receipt=str(receipt),cancel_receipt_sha256=sha(receipt),last_submission=str(new),last_submission_sha256=sha(new),new_large_outputs_drive='D',no_new_E_files=True,R12_build=read(D/'UnityProjectLightR12/outputs/android-process-result.json'),R12_native_verified=False,R13_built_or_native_verified=False,drive_free_GiB={drive:round(shutil.disk_usage(drive+':/').free/2**30,3) for drive in ['C','D','E']});(D/'当前运行与剩余27.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# SS后半当前离线游标

有效91，自验64／待leader64／ready0，剩余27。第七批4新增＋6封面更新已报；后续未有新增合格。原37在途和另让渡20保持归属，不回收；网页仍只夜班写。

R12灯3原生113305-4c46e3在排队15分钟后19:48:21取消；从未分配/启动/安装，OXF本地预约已归还，当前0手机，无本窗Unity/原生/编码在途。未伪造卸载Success。R12编译exit0/errors0/NDK还原，尚无真机证据；新源/宿主/媒体全D，旧E只读。

当前可接的原输入：D:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_light3_r12（1327/1328/1386：60/30/20.8667秒）；同父ss_back_1336_r12（1336：42秒）。1336外部MonoScript已精确闭合为原ParticleVisualEffect，不能再叫原空脚本。两输入同APK af527be9e0c9d11c56ce2ef7a383f57e8a690ab01af898c2916e90566063a2d8，无需重新编译。恢复设备后fresh devices/worker/登记再试，继续白天同时1台、排队15min取消自己。旧取消任务不rerun冒充新录制。

U2D10的20组件原父全inactive，64个GO动画绑定全部解析且不激活禁用名称栏父，原事件/Mono绑定0；原116方法已读。限定原构造与全字段＋任何主动回调硬停的分支方案已报leader评估，尚未实现/录制/计合格。不要把等待当批准或用空shim跳过。

黑色主体1387/1564新诊断：原SS GetPerObjectLightFlags的非Forward+为0x51b，当前SS预览DrawingSettings未设置逐对象灯光数据，且只有主光uniform没有实际cull Light。这与LW受光黑角色已证方法相近；D/管线候选_R13有通用中性主光＋原0x51b代码及原ARM64证据，**未编译/未测试/不称已修**。以后独立D宿主验证两根同机位并回归1145等普通根；原R12/APK和旧已交版本保持冻结，不覆盖。

未交精确分家：

'''
for name,ids in groups.items():text+='- '+name+'：'+','.join(ids)+'。\n'
text+='\n详尽机器状态：D:/CompetitorRender/SSBack_01a1f32a_20261120/当前运行与剩余27.json。方法、源指针与旧批次接管_续做.md；本节取代其历史队列/编译状态。\n';(A/'当前游标_离线_1954.md').write_text(text,encoding='utf-8');print(json.dumps(dict(status_file=str(D/'当前运行与剩余27.json'),cursor=str(A/'当前游标_离线_1954.md'),self=64,ready=0,remaining=27,own_phones=0,frozen_manifests_unchanged=True,drives=state['drive_free_GiB']),ensure_ascii=False))
