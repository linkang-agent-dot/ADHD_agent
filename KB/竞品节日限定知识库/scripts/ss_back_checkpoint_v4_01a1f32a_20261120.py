"""Cold-start current SS phase after transport guards, R6/R7/R8 and controller clock proof."""
import json,subprocess
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));jobs=read(D/'作业.json')['jobs'];a=jobs['own_night2_long_r6'];awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');state=json.loads(subprocess.check_output([awm,'status',a['native_job'],'--json'],encoding='utf-8'));at=datetime.now().astimezone().isoformat()
phase=f'''# SS后半当前入口 v4（旧当下段仅历史）

更新 {at}。当前有效91（原111让渡20给01a1f6a7），自验30/ready0/leader待批30，未交61。原37仍归LZ，Night20归对方，不夺回。第三批10已11:57报，冻结SHA829438c5f9ff9e2bfea7c8d2ebe49076703c3487f40db8d4cc28f3136491c2cc；当前新候选均尚未凑10冻结，不加累计。

## 当下设备和最短后续

**当前原生051953-2cc791 / own_night2_long_r6，state={state['state']}**。R52N91BQZ0X于13:19:51借入，预计13:44:51归还（job20m上限约13:39:53），本窗仅1台/0镜像。录29200835银河战舰42s、29200688仙境圣诞城60s；835已504帧完整，688仍cycle。输入E/原生输入/ss_back_night2_long_r6、56包122.89MiB，取帧前有“本次raw*2.2+既有out*1.1+256MiB”空间门，保原PNG，不删文件。先collect核artifact/卸载/归还，再编码；若整任务超时，保原timeout，用已有partial工具只回收完整根，不改成全绿。

此前原生045533-e4b398（1231/1497/1158）与050410-14348d（182/178）、050753-ba6804（原空槽2）、051603-018ed2（26）都passed/verify/原帧已取回/工具卸载/设备已逐次归还。最后一次26于13:18:14归还。普通候选实际GIF已看5：1231/1497主体完整大，1158赤龙可辨但详情略小保标签，182/178原双人投影与城堡完整。选择记录[候选5](自验选择_第四批候选5_1310.json)，实际解码接触表E/自验接触表/第四批候选5_1308.png。对应编码050316-67db84、050621-4d2d5c均passed/verify/取回。

26原控制器自然A→B→A→B，源两状态非loop、ExitTime1、无条件、0过渡/offset；12fps/2.13333s导致最后采样.9765625，旧单状态span门误拦。源controller与每帧速度/跨帧overshoot实证误差2.526e-7s，**没有改时间/强播/重录**。证明E/原时钟诊断/29200026/原ExitTime1_12fps跨帧时钟证明.json；编码新052252-0d1640已经passed/verify取回（实际GIF尚需本轮看），旧051819-be5091的0候选/blocked原样保留在prior_encode_attempts。新输入ss_back_encode_own_night26_r6_transition只对精确26/Santa路径+原probe/frames/request SHA/原状态机允许量化退出，其它时钟门不变。

## 两个原网格空槽只候选，不能算合格

1292/1053按原PPtr0 slot0的R7预览已录成/编码051512-148782取回，实际GIF接触表已看，两个主体都偏小，需重取景。未补材质/未删对象。**现标准仅批准LW16023/16028，不能继承到SS**；freeze已硬拦expectedOriginalNullMeshSlots，待leader明确批精确SS根后另出批准版本。

[候选manifest](候选_原网格空槽2_1325/manifest.json)，SHA09ffe066682128fe329f026b0606b7b206b2f8995bedd304b372c7943f46b04b，qualified0/readyfalse/新增0，和普通候选分开。原槽证据[只读源槽](SS两根原网格空材质槽_只读证据.json)。1292原彩色礼物表面全129帧最多7个孤立纯洋红像素，原Shader严格支持/除精确PPtr0槽外无缺材质，候选编码绑定原129帧SHA，不涂改原像素；[稀疏原色诊断](SS1292稀疏洋红原帧诊断_候选不放行.json)。这个稀疏色候选例外不是普通合格豁免，不能放宽其它根。

## R8已编译，下一步短4根，尚未提交

原Night10字段审计E/Night保留10/原Night与排序字段审计.json。先前R6 type0合格5为835/688/26/182/178；原0/未知枚举引用和世界昼夜分开，不改原prefab激活。R6冻结输入ss_back_night5_r6 APK572e9aab91b219b75d729036487d13639a1a55d2c06ba233136a1176003b1f6f。182/178实录NightEnable/Refresh/AssetRequest都是0，不宣称其Night生命周期已经触发或世界夜间已恢复；卡片/详情标“原prefab默认激活状态预览·未触发世界昼夜切换”，并保具体计数。

未知枚举5为86/87/25/44/45（完整ID计划内），原type=2147483647且inAnim/inSprite/inLight空、ambient/bloom false。原ARM64 CorrectElementType72c3514→IsTypeValid72c3e50(unsigned<6)→FigureOutType72c3ea4，全空分支返回0。**R8只允许此源未知值经过原OnEnable/Refresh，不在捕帧时调用Correct或Show/Hide，不自动把源type改0**；原静态CorrectElementType API用于源Show/Hide，仅其已证空引用分支，非完整世界Night/ILFix。probe记录每个Night的type/enabled/active及CorrectTypeCalls，应据实际值判断，任何AssetManager请求/非支持分支仍拒绝。

私有工程仍E/UnityProjectNightR6，当前内容是R8（复用自己的Library省盘，**不要误当旧R6源码**），13:25:35编译Succeeded/0errors/exit0；APK86db1051d2218277f60a11b8bfb7dc5aa87a39d835076ecbcc54f718faed13f4。旧R6/R7输入APK/源码均冻结不改：E/冻结宿主_NightR6_before_nullslot_R7、冻结宿主_R7_before_unknown_R8及对应原生输入runtime-source。R7 APK42dd6b...仅空槽候选。

原Night10余3官方包256423B由051934-75979d/node16下载passed/verify取回，复用之前15包5440485B；闭包E/Night保留10闭包，10根总76whole bundles124.676MiB。catalog候选2812/3.6GiB不进原生，只取逐根PPtr闭包。没有下载新游戏APK。

R8原始待机输入ss_back_unknown5_r8；实际下一批**ss_back_unknown4_r8_cycles**，精确29200044/29200045/29200087/29200025，原区间8.2/8.2/16.5/20s，源共20.09MiB。25从源max-clip10s延到20s连续原速，便于覆盖原控制器自然状态循环，原clip/速率/字段均没改，实际全周期仍须时钟核实。[待原生计划](R8未知枚举自动4根_待原生.json)。**当前尚未租机/发这个输入**，等当前R52长2完成归还、fresh设备+worker空槽+空间后再借。86无PS/Animator、仅原legacy Animation另查自动/Default，未跟这4根混跑、不手动强启组件。

## 不再重复的诊断与协作约束

R5同机位昼夜0/1对照未救1564黑轮廓/1387分离影，原PNG已看且归还，不再重复昼夜试录。原Shader/原Sprite与Mesh/Distortion只读证据都在E/原Shader诊断与[负结果方法](R5昼夜原Shader_续做.md)。Distort_2Layer没有抓屏采样器，不能凭名字补抓屏RT；GlobalPlanarShadow具体缺失输入尚未定位。Night20协作窗XZ实测仅省1%且spool仍双份，不造XZ新管线。

mac13近期多次spool ENOSPC，曾0.9GiB；当前任务改短小批和每次pull留spool空间，13:19 fresh约3.52GiB才开长2。AWM状态passed不等于artifact可用，必须fetch成功。队列>15min仅取消自己，不抢设备/镜像，不删别人文件。D<5GiB按已授权cleanup，最多1 headless Unity、内存≥3GiB。所有大文件E，C只元数据/接触表。网页只夜班01a1ef08写。

普通编码submit必须 `--input 原生job:native`，编码器读取native/out。050248-ef4c9a漏:native已failed/cancelRequested，保失败尝试；正确050316-67db84已取回。不要只拿命令不报错当结果。

当前续做生成器用v4，v2/v3/day_phase会回写旧设备/项目状态。新产物满10再freeze/接触表/报leader，ready=false；冻结报审JSON不改写，批准另出。未知5原has_dynamic理由保持，LW122已收口。

## 历史方法链（以下时间与当下设备描述只作历史）

'''
p=D/'接管_续做.md';old=p.read_text(encoding='utf-8');marker='# SS后半唯一续做入口';assert marker in old;p.write_text(phase+old[old.index(marker):],encoding='utf-8');(D/'当前_R6R7R8_续做.md').write_text(phase,encoding='utf-8');scope=read(D/'范围与进度.json');scope.update(at=at,next_work='Collect native051953-2cc791 long835/688 R52 due13:44, artifact/uninstall/return; encode/review. R8 unknown4 source20MiB compiled/frozen NOT submitted. Five ordinary GIF candidates viewed;26 transition-proof encode fetched pending GIF view. Null-slot2 are source-exception candidates qualified0. Count30 ready0;61 remain.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'handoff':str(p),'current_job':a['native_job'],'state':state['state'],'qualified':scope['qualified_count']},ensure_ascii=False))
