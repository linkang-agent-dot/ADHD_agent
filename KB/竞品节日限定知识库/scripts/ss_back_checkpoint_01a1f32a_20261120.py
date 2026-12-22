"""Refresh the active SS handoff from actual own jobs; preserve frozen review artefacts."""
import collections,json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=read(D/'范围与进度.json');jobs=read(D/'作业.json');byid={r['id']:r for r in scope['records']};assert scope['count']==111
for k,j in jobs['jobs'].items():
 if not j.get('encode_job'):continue
 p=E/'导出作业'/j['encode_job']/'out/manifest.json'
 if not p.is_file():continue
 m=read(p)
 for r in m['records']:
  if r['id'] in byid and not byid[r['id']]['qualified']:byid[r['id']].update(state='encoded_candidate_visual_review_pending',native_job=j['native_job'],encode_job=j['encode_job'],worker_candidate_manifest=str(p))
 for r in m['blocked']:
  if r['id'] in byid and not byid[r['id']]['qualified']:byid[r['id']].update(state='blocked_native_or_clock_diagnostic',original_diagnostic=r)
for p in D.glob('自验选择_*.json'):
 for sid,reason in read(p).get('rejected_visual_ids',{}).items():
  if sid in byid and not byid[sid]['qualified']:byid[sid].update(state='blocked_visual_reframe_or_source_audit',visual_blocker=reason)
at=datetime.now().astimezone().isoformat();scope.update(at=at,qualified_count=sum(bool(r['qualified']) for r in byid.values()),ready_count=sum(bool(r['ready_for_gallery']) for r in byid.values()),state_counts=dict(collections.Counter(r['state'] for r in byid.values())),next_work='Collect own NexgenR2 024313-7df4e8, uninstall/return R52; encode four captures. Collect ice activation export024828-133570 and visually review. Reframe tiny1147/1564 before acceptance. Original source scripts remain the main work queue.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
active={k:{q:j.get(q) for q in ['native_job','native_input','encode_job','encode_input','ids']} for k,j in jobs['jobs'].items() if k.startswith('own_')}
text=f'''# SS后半续做唯一入口（01a1f32a）

更新时间：{at}。有效范围仅111条，精确ID和原序见[范围与进度](范围与进度.json)；原37在途全归LZ01a1f316，裁定08:59于09:20到达。共享边界见[分工](../SS_01a1f316/分工_SS_20261120.md)。原序主游标158 / 29200810 幽冥武士仍需Night/U2D语义，不猜。

## 已交与当前工作

本窗有效自验{scope['qualified_count']}，ready={scope['ready_count']}，待leader。最新两份来源字段完整版本：[首批10](报审_111首批10款_0923_来源补齐/manifest.json)、[第二批10](报审_111第二批10款_0934_来源补齐/manifest.json)。原报审与媒体字节冻结不改；补字段新增A/B/C=0/0/0，不重复计数。[20款补证回执](来源字段补齐_20款回执.json)。GIF原速6秒≤3MiB，完整原生记录区间GIF/MP4/PNGZIP在E；不宣称所有随机粒子严格回相。

10–11点尚无新批合格。本轮R1新链4个编码候选已看实际GIF：29201145冰蓝城、29201265铜色剑城主体可辨，可凑批，尚未计数；29201147/29201564只有极小主体，退回重取景，不靠标签放行。原候选29201516/29200992仍可凑批待正式冻结。

R2原生作业20261120-024313-7df4e8：R52N91BQZ0X，10:42预登记，10:43实际启动；只本窗1台，无镜像。原063与1387空粒子主材质槽完整保留，R2每个预检/录制帧在particleCount=0时不要求不可见主材质，trail启用仍查trail，活粒子材质异常仍失败。01454有限PS原区间121s，R2仅把请求上界60→180，不截断/倍速。1145为参考。输入 `E:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_nexgen4_r2`，APK73262983c996a16c8600a8d7fac6c5ac2756b1e5f2ee883ca609a4ec5c9b61ce。**取回后核receipt卸载Success/工具不存在，再归还本地租约。** 手机任务不传wait/queue-timeout（需require）；detach后手工监控排队，超15分钟仅取消自己的job。

R1原生20261120-020125-af3551已passed/verify、原帧取回、8UR已10:12:44归还。5录成、063/1387原材质失败。编码20261120-022756-648c26已passed/verify，4候选，1188严格子clip时钟拦下。node16编码021559-a62677排队已本窗取消，改空闲pc-2010092 Python3.9；原cp310输入不改，新cp39只封装官方numpy2.0.2/pillow11.3.0 wheels，codec/原像素不变。

## 冰火1188原父子时钟解释

原主控制器ctl_dress_up_2025knight_fire_to_ice_lv4，原clip18.766666s循环，第0秒ice=1/fire=0，第5秒ice=0/fire=1；loop时原激活重新初始化子Animator。根和controller原源SHA、绑定路径CRC与原streamed片段已解码，见 `E:/CompetitorRender/SSBack_01a1f32a_20261120/原时钟诊断/29201188/父完整周期_子激活时钟证明.json`。实录父走1.15897周期，子启用96/166帧，逐帧激活与源完全吻合，启用区间最大走时误差<0.000001s；不是慢速/冻结，不强播子片段。

独立编码变体作业20261120-024828-133570、输入ss_back_encode_own_ice_r1_activation_pc39：只允许29201188这两个精确原子路径，绑定request/原frames.jsonl/源job/证明SHA，其他时钟门照旧。原片段/原生输入/旧编码输入不改，实际GIF仍需自验。完整父子证明不等于媒体合格，不泛放其它零时钟根。解码格式参照[AssetStudio原实现](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs#L423-L512)。

## 源判定与方法链

[逐条原prefab动态审计](后半原prefab动态审计.json)111全覆盖：106有动态、0已证静态、5未定。29200832/29200690只有NightElement.Visibility+Sprite，须核Night/ShaderUV；29201110/111/112精确原世界键当前官方G/R索引0命中，不能拿近似根替换。其余Night/U2D/事件/质量控制/排序组件，未恢复原语义不得删组件或造空实现。

8根纯Nexgen闭包在E/脚本8：185whole bundles237.196MiB、全部PPtr闭合；21缺源10.371MiB由014154-b84e4e原CRC补取。原SS1.27.200程序集Kingsgroup.NexgenDragonFramework.Runtime、namespace NexgenDragon；源码/原ARM64证据见D:/gamelab_cache/State_of_Survival/source_trace_20261117和E/原脚本证据。原Particle.InitOnce建Android PlayerCore，Play逐PS Simulate(simulateStartTime,false,true)+Play(false)，Stop(false)；SetLooping按参数。**Simulate/SetSpeed均读effect.speed，非dt或speed传参。** 原Simple五个void API确为RET，IsPlaying返回true；没有Awake/Start/OnEnable，不能新增自动Play。

独立asset-free R1/R2均Succeeded/0errors/exit0；严格expectedScripts身份/数量/missing0。原Shader/PS/Animator、Gamma/GLES3/原15排序层、45/45正交Sprite朝向、时间与源材质不改。不宣称已证原客户端机位/全环境。R2私有工程编译已10:20:33结束；不重写已发输入，不动共享X3Unity/客户端DLL。未来小主体可研究像素取景，必须保全周期所有前景，边缘零像素；20px主体不能冒充可辨高分辨率。

## 工具、租约与接管动作

KB/scripts/ss_back_*_01a1f32a_20261120.py：jobs取回/登记、freeze显式10条自验冻结、source_audit原根审计、native_methods原ARM64、script8_plan/assemble、prepare/stage_nexgen_*、stage_activation_export、activation_clock_proof、checkpoint（本文件）。**旧refresh为09:55历史硬编码，不再运行**；用checkpoint。freeze已修own_*原生生产者为01a1f32a，旧媒体不回写。每满10精确ID+manifest+实际GIF接触表报leader，ready=false待批，批准另出冻结新版。

AWM用ss_back_awm，仅自有E目录，子TEMP到D；原生任务python3 device_batch.py、输出out/**。fresh devices+worker regular空槽+本地lease，白天最多1台、不抢别job/镜像。R2卸载取回后用la_device_original_lease.py --release --ended-job及原owner/request归还。

大源/帧/媒体在E，C仅JSON/接触表。D<5GiB停渲染跑已授权disk_cleanup.py auto --execute；10:10已执行一轮，别自行删别人的文件。内存≥3GiB最多1个headlessbatch。网页只夜班01a1ef08；不重跑上游303台账，不改别人源/在途输入。原37回划见[回执](37在途归还LZ_裁定0859_0920.json)，历史09:12十款不计本窗。

## 本窗最新作业索引

```json
{json.dumps(active,ensure_ascii=False,indent=2)}
```
'''
scope['effective_scope_count']=sum(not r.get('delegated_to') for r in byid.values());scope['next_work']='Finish own R3 025628-81e65e full-interval pixel framing; fetch and uninstall/return R52, encode on free node27, re-prove1188 clocks for exact new job, review actual GIFs. SortingR4 rebuilt after D guard; stage source2 only if success. Released Night20 belong01a1f6a7; never record them.';(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
text=text.replace('有效范围仅111条，精确ID和原序见','原分配111条；11:06已让渡20未录/无在途Night根给01a1f6a7，当前有效91条（含已交20），[让渡精确ID](让渡Night20给01a1f6a7_1107.json)。原111历史记录不删除，delegated_to的20项不再是本窗待办。精确ID和原序见')
text=text.replace('**取回后核receipt卸载Success/工具不存在，再归还本地租约。**','R2已passed/verify、四根原帧和编码取回，工具卸载Success/不存在，R52于10:51:17归还。实际GIF1063/1145可辨；1387/1454需重取景，暂不合格。')
text=text.replace('实际GIF仍需自验。完整父子证明','已看实际GIF，但主体极小，仍退回R3重取景。完整父子证明')
current='''
## 当前最高优先级（覆盖下方阶段描述）

R3全原区间像素取景，已编译Succeeded/0errors/exit0，APK5ba6f3cbd5df40a03f30ba13803ba621c0e39352997ae1d6ca23e0f8586a2009。冻结输入E/原生输入/ss_back_nexgen6_r3_pixelfit，原生job20261120-025628-81e65e，R52于10:56:20本窗重新登记、预期11:21归还。六根1145/1147/1188/1387/1454/1564，先原renderer bounds宽取景，再重放完整原区间累计每个前景像素拟合固定机位，最后fresh actor原生连续录制；每帧实际像素越边仍失败。原Shader/PS/Animator/材质/时钟不改，无放大像素、无伪动作。1454仍121s，worker900秒单请求等待只延长墙钟。完成后必须取回卸载回执、归还，逐款实际GIF自验，不能凭像素数增长放行。1188须对R3新request/原帧再次运行activation_clock_proof --job --input，旧R1证明不直接放行R3。

排序993/994源44 whole bundles131.217MiB、0新下载、全部PPtr与4个Mono闭合，E/排序2。原Assembly-CSharp-firstpass::NexgenDragon.RendererSortingLayerModifier方法已依原ARM64恢复，4实例均源序列化BuildingLightCustom、同对象PSRenderer；ctor原字符串尚未独立解出，但4实例均反序列化覆盖后才Start，宿主仅允许这两个原根，不宣称新组件/通用构造等价。独立E/UnityProjectSortingR4正在重编；首轮D门正确失败保留outputs/attempt_1103_D_guard，Unity退出但Start-Process -Wait仍等子树。确认无batch Unity且NDK偏好不变后，仅停本窗pwsh12872，启动器改PassThru+root.WaitForExit/Refresh；其他进程未停。第二次编译须读fresh build-result/process-result，不凭旧日志通过。输入stager=ss_back_stage_sorting_r4；暂未租第二台手机，先等R3归还。

D在11:03跌破5GiB，已按授权auto --execute清7项1.04G，约5.89GiB；原清单KB/_自动流水/磁盘清理/统一入口/auto_run_latest.md。没有自行删除其它文件。11:00新增A/B/C=0/0/0，仍累计20待leader。

'''
text=text.replace('## 已交与当前工作',current+'## 已交与当前工作');(D/'接管_续做.md').write_text(text,encoding='utf-8');print(json.dumps({'handoff':str(D/'接管_续做.md'),'qualified':scope['qualified_count'],'effective_scope':scope['effective_scope_count'],'states':scope['state_counts']},ensure_ascii=False))
