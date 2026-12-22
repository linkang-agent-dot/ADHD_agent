"""Current deliverable and remaining-work entry after fourth ten; no stale phone/host claims."""
import json
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=read(D/'范围与进度.json');byid={r['id']:r for r in scope['records']};assert sum(r['qualified'] for r in scope['records'])==40 and sum(not r.get('delegated_to') for r in scope['records'])==91
byid['29200087'].update(state='visually_accepted_candidate_pending_batch',candidate_manifest='E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业/20261120-054611-351680/out/manifest.json',candidate_visual_note='Actual GIF reviewed, Christmas tree/city complete and source snow/light visible; not counted until next batch frozen.')
byid['29200025'].update(state='source_original_controller_transition_clock_proof_pending',candidate_native_job='20261120-054149-a4e111',clock_blocker='Original ExitTime1 Santa state stops sampled span at .9765625; source clocks intact. Same method as26 can prove transitions from new job, do not force state/speed.')
for sid in ['29201292','29201053']:byid[sid].update(state='source_empty_mesh_slot_exception_and_reframe_pending',candidate_manifest=str(D/'候选_原网格空槽2_1325/manifest.json'),qualification_gap='Exact SS source-empty-slot exception not approved; subject small. LW16023/16028 approval not inherited.')
at=datetime.now().astimezone().isoformat();scope.update(at=at,qualified_count=40,ready_count=0,effective_scope_count=91,next_work='Fourth10 frozen/reported, total40 self/ready0; retained51 remain. All phones returned13:46:06, no native/build/encode running.87 actual GIF good hold next batch;25 prove original controller transitions from R9 raw without replay edits.86 legacy-only auto/Default audit; then remaining FXQuality/U2D/event/quality source semantics. Root-null mesh2 remain candidates only. Current project is R9 keep-awake; frozen R6/R7/R8 inputs immutable.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
text=f'''# SS后半当前入口 v5

更新 {at}。有效91（原111让渡20），**自验40／ready0／leader待批40，未交51**。原37归LZ、让渡Night20归01a1f6a7；对方40与本窗91交集0，精确[归属复核](Night40归属复核_1350.json)。不重复对方40，也不把其受限Visibility当完整Night。

## 最新交付

[第四批10 manifest](报审_当前91第四批10款_1356/manifest.json)，SHA **b9c9d7e41e7cbc6fdcdaba692d972a84402d17c031b28defa96328d4245d3c6c**。精确29200835,29200688,29200026,29200182,29200178,29200044,29200045,29201158,29201231,29201497。最终封面实际GIF四时点接触表与原区间接触表均已看，同目录10份逐款JSON，封面全原速6s/≤3MiB、最大2.98102856MiB，1158保主体偏小标签。本小时13–14新增A静图/GIF=0/10，B/C=0/0；冻结已报leader，仍未批准，不能置ready。

前三批30仍有效，第三批SHA829438c5f9ff9e2bfea7c8d2ebe49076703c3487f40db8d4cc28f3136491c2cc。所有冻结manifest/媒体不改，批准另出，不能重复计数。网页只夜班01a1ef08写。

## 当下设备/作业与下一步

本窗**0在途手机、0原生/编码/构建作业**。R52最后原生054149-a4e111完整4根44/45/87/25，99/99/198/240原帧均取回/verify/卸工具，13:46:06归还。编码054611-351680也passed/verify/取回，3候选44/45/87；25被旧单状态span门拦。44/45进第四批，87实际GIF已看且主体完整，**未凑下一批不计新增**；25原帧留档，继续按原状态机证明再编码，不能强播或改速。0活跃为此更新时间状态，之后以jobs/lease/fresh AWM为准。

下一步最短路径：①给25复用26的原ExitTime1跨帧时钟证明（必须新job/probe/frames/request/controller源SHA绑定，不能拿26证明直接放25）；先看source Santa controller及A→B→A完整周期，20s原自动连续播放已录成。单根后处理可用新的own别名，只编码25，保原4根编码entry与已冻44/45不变。②86仅legacy Animation、无PS/Animator，先查原自动/Default/启用字段与片段名；允许原idle>show>act手动片段的既有口径，但不改组件启用状态，需保指定标签；不能瞎强播。③其余FXQuality/U2D/事件/原质量控制按原CIL恢复，卡点写精确原因换下一项。

## 最重要的方法与已修问题

**688的长录卡697/720是Dozing，不是资源或原动画坏。** 原生051953-2cc791录835504帧、688720帧，全部原PNG/artifact已取回。fresh电源053646-27d8de显示Dozing；确认自有job/lease后重复原驱动KEYCODE_WAKEUP，Awake并进709，继而完成720；原engineTime误差8355.72e-6s／6881.144e-5s，未补时间或造帧。两次只读进度053212/053504证明697；其旧ON_DEVICE_FRAME_FILES175是Android ls多列行数，**不作文件数证据**，未来helper已改ls -1/token。

**当前私有项目E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNightR6实际上是R9。** R9 Start加Screen.sleepTimeout=SleepTimeout.NeverSleep，只在自己工具活跃期，不改Android持久设置。13:39:21编译Succeeded/0errors/exit0，NDK偏好还原。冻结输入ss_back_unknown4_r9_keepawake，APK28c940abe5e4b6d3e6678858de6b5fb92e07285ff881107107a6983106a88ece，native054149-a4e111实测probe值-1；原type2147483647逐项保留，CorrectTypeCalls0、AssetRequests0、Night组件均原默认未激活，不调用世界Show/Hide。原R6/R7/R8 APK和runtime-source均各自冻结输入/备份，别拿当前可变项目冒充旧版源码。

26新编码052252-0d1640绑定原Santa controller：非loop、ExitTime1、无条件、0过渡/offset，A→B→A→B；12fps/2.13333s最后采样.9765625是正常过渡前采样。逐帧增量和跨状态overshoot误差2.526e-7s，原controller/原帧都没改。原证明E/原时钟诊断/29200026/原ExitTime1_12fps跨帧时钟证明.json，新输入ss_back_encode_own_night26_r6_transition；旧051819-be5091的blocked0候选原样保留。这个精确证明**不是放宽所有低span**。

第四批3个零脚本根1231/1497/1158的宿主identity继承Sorting2闭包旧指针，交付前已用[逐根正确闭包补证](原空槽复用5根_正确原PPtr闭包补证.json)修正，SHA4e504fed828ea4f98f778310af25e78baf6c5599380aef13950c81a4fbd4d737。精确原job/input/request SHA、原父输入逐字段资源/时钟/0脚本完全一致；正确图分别原批006/007，不改冻结native input或媒体。manifest source_original_object_closure指正确图，host_provenance保历史，另绑补证。freeze已要求正确图含精确ID/resource_key，不能只核文件SHA。SS空槽候选2的正确原图也在同份补证。

## 明确不算合格的候选和余账

1292/1053原网格slot0 PPtr均0，R7按原样录成，没补材质/没删对象；两款实际GIF已看，主体偏小需重取景。现标准仅精确批准LW16023/16028，**SS两根未获批准，qualified0/readyfalse**。[候选包](候选_原网格空槽2_1325/manifest.json) SHA09ffe066682128fe329f026b0606b7b206b2f8995bedd304b372c7943f46b04b。1292原彩色面最多7个孤立纯洋红像素/帧，逐129帧SHA/坐标证明已留，只允许生成待审候选，不涂像素、不作为普通合格豁免；freeze硬拦这类未批网格空槽。

1564/1387的R5昼夜0/1对照是负结果，不再重复“调日间就修好”。原Sprite/Matcap/GlobalPlanarShadow/Distortion原GLSL已只读提取，未替Shader或涂色。Distort_2Layer无抓屏采样器，不能凭名字补抓屏RT。两根未计第四批。完整证据见[R5负结果](R5昼夜原Shader_续做.md)。

原has_dynamic审计111=106动态/5未定，扣让渡20后有效91=86动态/5未定。未定832/690（Night/UV/加载语义未闭合）及1110/1111/1112（精确世界键官方索引0命中）保理由，不换近似根。原资料与原PPtr闭包入口[范围](范围与进度.json)、[审计](后半原prefab动态审计.json)、[v4方法细节](当前_R6R7R8_续做.md)。v4设备时刻/当下计数均已过时，优先本v5。

## 执行与复用

KB/scripts的jobs登记/collect、freeze显式10、actual_gif_contact可复用。新原生只借空闲设备并fresh devices+workers+lease，昼间本窗≤1且0镜像；queue>15m取消自己。原生工具不装游戏APK，结束卸自己的com.tap4fun.ssoriginal、核artifact/归还。mac13曾spool写满，后来fresh余量约64GiB，仍保每次pull预算门（raw*2.2+既有out*1.1+256MiB）；不删他人文件。原PNG/GIF/MP4全E，C只元数据/接触表。

同一私有工程复用Library时必须核**process完成时间≥semantic-source版本时间**和源码SHA/NDK还原；只见旧Succeeded不代表新源码已编译。底层stage_nexgen8已加门。编码器读取native/out，提交必须--input 原生job:native；旧050248漏目标已失败留档。所有原输入/报审manifest冻结不改。

当前续做生成器v5，旧v2/v3/v4/day_phase会回写历史设备状态，不要误运行。LW自留122已收口，不重开；网页不碰；每10款报精确ID/manifest SHA/最终接触表，readyfalse待leader。
'''
p=D/'接管_续做.md';p.write_text(text,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n当前有效91，SS自验40待leader／ready0，未交51。[唯一续做入口](接管_续做.md)为v5，含最新第四批10、R9防休眠、状态机时钟证明、闭包补证及明确未批候选。[精确分工](../SS_01a1f316/分工_SS_20261120.md)与[Night40交集复核](Night40归属复核_1350.json)。\n',encoding='utf-8');print(json.dumps({'handoff':str(p),'qualified':40,'remaining_retained':51,'own_active_devices':0},ensure_ascii=False))
