"""Current decision-oriented SS handoff. Do not use old hardcoded refresh/checkpoint generators."""
import collections,json,subprocess
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=read(D/'范围与进度.json');jobs=read(D/'作业.json');byid={r['id']:r for r in scope['records']};assert scope['count']==111 and sum(not r.get('delegated_to') for r in byid.values())==91
for key,j in jobs['jobs'].items():
 if not j.get('encode_job'):continue
 p=E/'导出作业'/j['encode_job']/'out/manifest.json'
 if not p.is_file():continue
 for r in read(p)['records']:
  own=byid.get(r['id'])
  if own and not own['qualified'] and not own.get('delegated_to'):own.update(state='encoded_candidate_visual_review_pending',native_job=j['native_job'],encode_job=j['encode_job'],worker_candidate_manifest=str(p))
 for r in read(p)['blocked']:
  own=byid.get(r['id'])
  if own and not own['qualified'] and not own.get('delegated_to'):own.update(state='blocked_native_or_clock_diagnostic',original_diagnostic=r)
for review in sorted([read(p) for p in D.glob('自验选择_*.json')],key=lambda r:r.get('reviewed_at','')):
 for candidate in review.get('acceptable_candidates_not_yet_qualified',[]):
  sid=candidate['id']
  if sid in byid and not byid[sid]['qualified'] and not byid[sid].get('delegated_to'):byid[sid].update(state='visually_accepted_candidate_pending_batch',candidate_visual_review=candidate,visual_blocker_is_historical=True)
 for sid,reason in review.get('rejected_visual_ids',{}).items():
  if sid in byid and not byid[sid]['qualified'] and not byid[sid].get('delegated_to'):byid[sid].update(state='blocked_visual_reframe_or_source_audit',visual_blocker=reason)
at=datetime.now().astimezone().isoformat();scope.update(at=at,effective_scope_count=91,qualified_count=sum(bool(r['qualified']) for r in byid.values()),ready_count=sum(bool(r['ready_for_gallery']) for r in byid.values()),state_counts=dict(collections.Counter(r['state'] for r in byid.values())),next_work='Collect/review Sorting2 encode033647-87654d and own native033650-538d23; return R52. Freeze next10 only after actual GIF review.1454 separate6s cover must retain R2 original121s details and explicit two-capture note. Night20 delegated01a1f6a7 remain excluded.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
active={k:{n:j.get(n) for n in ['ids','native_job','native_input','encode_job','encode_input','native_recovery_proof']} for k,j in jobs['jobs'].items() if k in ['own_nexgen6_r3','own_sorting2_r4','own_r3_retry1564_cover1454']}
text=f'''# SS后半唯一续做入口（01a1f32a）

更新 {at}。当前有效91条（含已交20）；原111账保留20条已让渡记录，不删除历史。`delegated_to=01a1f6a7`的20项不再由本窗生产。原37在途仍归LZ。[范围与进度](范围与进度.json)、[共享精确分工](../SS_01a1f316/分工_SS_20261120.md)、[让渡Night20](让渡Night20给01a1f6a7_1107.json)。对方已接总40（另20来自LZ），现因leader新派LW发黑修复暂挂SS，不能擅自夺回。

## 当下动作与计数

本窗SS自验{scope['qualified_count']}，ready={scope['ready_count']}，均待leader，尚无第三批；候选/取源/编译/作业passed不算新增。10–11新增A/B/C=0/0/0。最新已交两份：[首10来源完整](报审_111首批10款_0923_来源补齐/manifest.json) SHA8c757240ddf90cf41c66d527ec258f39ffb6edbdee4568761b52080e1b2b6dd2；[第二10来源完整](报审_111第二批10款_0934_来源补齐/manifest.json) SHAaafe17d52722e40c7dc42d568e2aa1a1892b078c8b250e5fe371e327d53b67b9。原报审和媒体冻结；补字段新增0，不重复计数。

优先凑下一批10：R3新原帧1145/1147/1188（已看GIF，后两款仍偏小须保标签，尚未冻结自验）；R1的1265；R2的1063；旧原生候选1516/0992；新排序993/994编码待实际GIF；补录1564待完成。1387天谕神坛虽录成、天使可辨，但黑色原阴影与主体分离，当前保留核源/质量缺口，不为凑数直接放行。1454近景封面另采样可作额外候选，必须保121秒原完整详情。

当前原生job20261120-033650-538d23，R52N91BQZ0X，11:36:50重新登记，预计归还12:01:50；本窗仅1台、0镜像，35分钟job上限。先1454仅6秒封面、后1564完整60秒。结束马上collect/核卸载/return；若12:01前仍活跃，用本窗renew_active_lease工具核它确是自己登记的running job后续登记，别误清他人job。新输入`E:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_r3_retry1564_cover1454`。

排序993/994原生job20261120-032549-717d5a已passed/verify、720+720帧取回、工具卸载Success/不存在，R52于11:36:24归还。编码20261120-033647-87654d/node27，取回后看实际GIF。原输入ss_back_sorting2_r4_identity_complete；初版ss_back_sorting2_r4仅身份文字不完整，未发作业，保历史。R4 APK7862685b9ace0193de473a52633a8c0ab9bc6ec01c900056dc0900b8667d3fd1。

## R3超时回收与资格边界

原生20261120-025628-81e65e触发25分钟整任务超时，原state=timeout绝不改passed。完整录成仅1145/1147/1188/1387，1454仅诊断而完整cycle未完成，1564未开始；后两者不算完整记录。原始receipt、job.log、done/probe/frames与input匹配证明在E/原生作业/该job，`partial_recovery.json` SHA0f0c64c7cda84c11327b3f3791ee685b5238d269848e0a3e6fef1943772fa7c6。后台明确uninstalled com.tap4fun.ssoriginal，本地登记11:24:13已归还。

仅四个完整根按其真实done/probe/帧数/时钟/源SHA回收；编码输入`ss_back_encode_own_nexgen6_r3_partial_activation`保原receipt在source_receipt.json，receipt.json明确“后台卸载/整任务timeout/仅完整根”，不是伪造正常finally。编码job20261120-032546-f8b16a已passed/verify并取回，四GIF均已看；1145封面3036851B，其余小于3MiB、均原速6秒。freeze工具只对精确回收根、完整done/probe/原帧SHA、后台卸载原日志、源输入matches放行；在JSON保整任务timeout，编码任务仍须passed。其它根不自动享有例外，视觉门照旧。

长121秒根不要混进短批：全区间bounds→全区间像素拟合→fresh actor完整录制多遍耗墙钟，R3高像素回读与复杂特效显著比小图慢。后续长录需独立足够墙钟，或使用已完整录好的详情加另次原速6秒封面，不能把6秒冒充完整121秒。

## 1454两个来源怎样交

[补录计划](R3补录1564与1454封面计划.json)。R2原生024313-7df4e8 / 编码025142-1a203f已有原121秒/1452帧全区间，原材质、Shader、PS/Animator及参数不改，原生与编码passed/verify、卸载归还，详情GIF/MP4/原PNG档保留。新R3只录6秒近景，原PS length121仍不改。卡片/详情必须标“封面另次6秒原速近景节选；详情为原121秒全区间宽景”。新worker6s detail不可当全周期主详情；**两个来源合并/冻结的工具尚未实现**，需把新cover证明与旧full媒体分别验证、原SHA保留；若来不及则先不计1454，不要覆盖旧全版。

## 原链与机位方法（可复用）

8根纯Particle/Simple在E/脚本8，185whole bundles237.196MiB、PPtr全部闭合；原SS1.27.200原生证据D:/gamelab_cache/State_of_Survival/source_trace_20261117，原ARM64/调用链在E/原脚本证据/Night与排序_*。程序集Kingsgroup.NexgenDragonFramework.Runtime，namespace NexgenDragon，不能混LW。原VisualEffect没有Awake/Start/OnEnable，不新增自动Play；原Particle.InitOnce建Android PlayerCore，Play逐PS Simulate(simulateStartTime,false,true)+Play(false)，Stop(false)，SetLooping读参数；**Simulate和SetSpeed都读取effect.speed，不读dt/传参speed**。原Simple五个void方法确为RET、IsPlaying=true；这是原指令，不是猜空壳。

SS2022/Gamma/GLES3、原15排序层、45/45正交Sprite平面朝向，不宣称已证原客户端机位/全环境。R1/R2/R3/R4均独立asset-free工程，严格expectedScripts身份/数量、missing0；所有原资源字节、Shader/PS/Animator/材质/时间不改。R2只在PS particleCount0时允许不可见原主材质槽，活PS材质仍失败，trail启用仍查trail；零槽证据E/原材质诊断/29201063.json，1387也按每帧活粒子门保原槽。

R3可选pixelFit：先原renderer bounds宽取景，再完整原区间重放累计每个实际前景像素，固定机位拟合，然后fresh actor连续原生录制；每帧实际像素碰边仍失败。无放大像素、无删粒子、无造动作。R3 APK5ba6f3cbd5df40a03f30ba13803ba621c0e39352997ae1d6ca23e0f8586a2009。

1188冰火原父clip18.766666s循环、5秒冰关火开，源m_IsActive流式绑定已按CRC精确解码。实录父1.15897周期，冰/火启用96/166帧，启用区间clock误差<0.000001s、逐帧激活无差异。原子Animator在原父停用时归零重启是原行为，不强播子clip。E/原时钟诊断/29201188/父完整周期_子激活时钟证明_20261120-025628-81e65e.json绑定R3新request/frames/APK/sourcejob；旧R1证明不能放行新录制。解码格式来源[AssetStudio](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs#L423-L512)，不能泛放其他零时钟根。

排序993/994：E/排序2，44whole bundles131.217MiB，0新下载；4原Mono、全部PPtr闭合。原Assembly-CSharp-firstpass::NexgenDragon.RendererSortingLayerModifier Start→UpdateSortingLayer→InitOnce、同对象Renderer、layer getter/setter依原ARM64恢复；四实例都序列化BuildingLightCustom，严格层名存在。ctor原字符串未独立解码，但4实例全在Start前由原序列化覆盖，因此仅这两个原根状态等价，不宣称新组件通用ctor等价；原组件未删。R4源码/semantic-source在E/UnityProjectSortingR4/outputs。

## 判定与待解

[原prefab动态审计](后半原prefab动态审计.json)原111全覆盖：106有动态/0已证静态/5未定；扣已让渡20后本窗有效91=86动态+5未定。29200832忍者神龟/29200690冰雪之城只有Night.Visibility+Sprite，仍要原Night/材质UV/SpriteName加载证据才能判静；29201110/111/112精确世界键当前官方G/R索引0命中，不换近似根。剩Night/U2D/事件/质量控制原方法未恢复前不得造空组件。让渡20Night已排除，保留原源审计便于对方复用；其挂起不等于归还范围。

LW前半自留122配置115外观已收口，不重开。01a1f6a7新接LW发黑修复，本窗已回V28冻结APK/源码/构建入口和Abbaddon16166精确根，见../LW_V28给01a1f6a7_精确入口_1135.json；熊16075仅候选未新鲜目视确认，别写成已确定。本窗未开LW修复。

## 执行工具与环境

KB/scripts中ss_back_*_01a1f32a_20261120.py：jobs登记/collect/stageencode（保留附加recovery元数据，排除delegated）、freeze显式10条+每个原生/编码job分别verify、collect_partial_native仅回收timeout的完整根、stage_partial_export保原receipt及后台卸载来源、activation_clock_proof --job --input、guard_activation_export隔离编码变体、stage_short_cover_retry。**更新续做只用checkpoint_v2；旧refresh/checkpoint有历史硬编码，别再运行覆盖。** 所有冻结报审/输入不改字节，修订新建。

AWM own辅助ss_back_awm仅自有E目录，TEMP/TMP子进程在D；native python3 device_batch.py，输出out/**；通常node27 Python3.10编码，pc-2010092需独立cp39 wheel输入（已有numpy2.0.2/pillow11.3.0）。手机白天本窗仍≤1、0镜像，fresh devices+worker普通空槽+本地登记；排队>15分钟只取消自己。--wait/queue-timeout是require环境参数，别给设备任务套；wait没有tail，用--quiet。长活登记续期用renew_active_lease，只能本窗activejob；timeout归还用release_timeout_lease验证后台卸载证明，不伪造脚本finally成功。

磁盘D<5GiB停后续渲染，跑已授权disk_cleanup.py auto --execute，不自行删别人文件。11:03那轮清7项1.04G，后续D约13GiB，C/E均fresh查。所有大源/帧/媒体在E，C只JSON/接触表。最多1个headlessbatch、内存≥3GiB，不碰共享X3GUI Unity/客户端DLL。R4首轮D门失败、root Unity已退出但PS Start-Process -Wait等子树，核无batch和NDK偏好不变后仅停自己的pwsh12872；改PassThru+root.WaitForExit/Refresh，重编11:12:50 exit0/Succeeded。原失败保outputs/attempt_1103_D_guard。没有停止其它进程。源资源宿主是3D取证，不改GUI界面；原GUI role dispatcher只媒体范围有效。

网页只夜班01a1ef08，本窗不改。每10条manifest+实际GIF解码接触表+精确ID报leader，ready=false待批；批准另出冻结版本不重计新增。回报命令dispatch.py report --session 01a1f32a-4bea-7b42-981d-5548556a8442 --status 已提交/已改未验/阻塞/完成 --msg …。

## 当前三组精确作业

```json
{json.dumps(active,ensure_ascii=False,indent=2)}
```
'''
latest='''## 当下动作与计数

**第三批10已于11:57报leader，自验累计30、ready0、待leader30；有效91内未交61。11–12新增A静图/GIF=0/10，B/C=0/0。** 新冻结[第三批10](报审_当前91第三批10款_1152/manifest.json)，SHA829438c5f9ff9e2bfea7c8d2ebe49076703c3487f40db8d4cc28f3136491c2cc；同目录中文名实际GIF四时点接触表和原区间表，均已看最终接触表，封面全原速6s/≤3MiB，最大2.896MiB。精确ID：29200992,29200993,29200994,29201063,29201145,29201147,29201188,29201265,29201454,29201516。小主体标签逐款保留，不替leader批准，冻结manifest不改写。

前两批来源完整版本仍有效：[首10](报审_111首批10款_0923_来源补齐/manifest.json) SHA8c757240ddf90cf41c66d527ec258f39ffb6edbdee4568761b52080e1b2b6dd2；[第二10](报审_111第二批10款_0934_来源补齐/manifest.json) SHAaafe17d52722e40c7dc42d568e2aa1a1892b078c8b250e5fe371e327d53b67b9。补字段/重认证/封面组合均不额外计数。

**本窗目前无活跃原生/编码/认证job、无设备占用。** R52最后原生033650-538d23完整录成1454封面72帧和1564完整720帧，工具卸载Success/不存在，11:41:26已归还；编码034228-194a0c passed/verify已取回。排序993/994原生032549-717d5a及编码033647-87654d均passed/verify取回，原Start与源序列化层已原样运行，11:36:24已先行归还。

下一步离线查1564外星人黑色剪影的原Sprite/原clip颜色，以及1387分离黑影的原材质/原布局；二者未计入第三批，不能为凑数放行或按ID涂色/替Shader。1564源材质名mat_city_tile_default、Shader Universal Render Pipeline/SS/2D/TimeCycle Sprite，黑色节点路径anim/waixingren/body与head，不能混用LW CharactorV1修复。原91仍有原脚本链等待恢复；已让渡Night20归对方挂起，不夺回。

原006的旧原生005556-d5b8ca、编码012536-892674实时服务索引已404，原passed/verify/卸载/原帧完整归档仍在，编号与原receipt一致。两个原输入硬链克隆后派新**只读python-c-pass快照认证**（035507-eeb641、035506-b079f1）均passed且对原目录fresh verify matches，新旧指纹逐字一致：0f277babf5fac8c4ffb425212fda55ea51878d9b1412c534f7eb216277c1bb66 / da44630914320c1571296991f08e19833ed4846ce9145a096b5f819f9b82711c。原服务当前404保留，不叫新任务原录制/原编码，也不重新生成媒体。回执[原006认证](原006历史404_输入快照重认证.json)及原006认证回执/native.json、encode.json。freeze对这两个精确ID的归档状态与SHA、新快照相同指纹、当前原目录matches分别验证；其它job不自动享例外。

'''
begin=text.index('## 当下动作与计数');end=text.index('## R3超时回收与资格边界');text=text[:begin]+latest+text[end:];text=text.replace('**两个来源合并/冻结的工具尚未实现**','**第三批已实现并验证两来源合并**：freeze显式cover_override_batch，逐一核四个原生/编码job passed+verify、源root/bundles/scripts/角度相同、新封面原帧零越边/零洋红/原时钟，以及旧121秒full媒体SHA不变。');scope['next_work']='Third10 frozen/self-reviewed, cumulative30 ready0 awaiting leader; all own devices returned/jobs terminal. Offline original Sprite/clip/material audit1564 black alien and1387 displaced shadow, then remaining original script chains. DelegatedNight20 excluded.';(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');(D/'接管_续做.md').write_text(text,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n当前有效91（原111已让渡20给01a1f6a7）；自验30待leader、ready0。[唯一续做入口](接管_续做.md)按决策/工具/原链列全。逐款账[范围与进度](范围与进度.json)，精确边界[共享分工](../SS_01a1f316/分工_SS_20261120.md)。\n',encoding='utf-8');print(json.dumps({'handoff':str(D/'接管_续做.md'),'active_scope':91,'qualified':scope['qualified_count'],'states':scope['state_counts']},ensure_ascii=False))
