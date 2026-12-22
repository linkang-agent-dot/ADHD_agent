"""Record live R11 preparation/transport failures without rewriting review manifests."""
import json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');at=datetime.now().astimezone().isoformat()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=D/'接管_续做.md';old=p.read_text(encoding='utf-8');backup=D/'接管_v7_1608.md';assert not backup.exists();backup.write_bytes(p.read_bytes())
scope=read(D/'范围与进度.json');assert scope['qualified_count']==50 and scope['ready_count']==0
for r in scope['records']:
 if r['id'] in ('29201279','29201283'):
  sid=r['id'];stamp={'29201279':'162841','29201283':'161831'}[sid];proof=E/'原Sprite颜色诊断'/sid/('原生输入直接审计_'+stamp)/'原Sprite与颜色_证据.json'
  assert read(proof)['id']==sid;r.update(state='source_sprite_verified_candidate_pending_batch',source_sprite_audit=str(proof),source_sprite_audit_sha256=sha(proof),candidate_visual_note='Source Sprite contact and actual GIF viewed.1279 original white snowy ramp;1283 original red/purple castle, white tints/no color curves. Not judged by name; preserve original pixels.',visual_blocker=None)
scope.update(at=at,next_work='50 self/ready0/41 undelivered. R52 zero5b original R10 native083731-ed302d running, due17:02:30. R11 original event-free Mecanim default compiled exit0/errors0/NDK restored16:38; event4 input frozen, not runtime-qualified. 1279/1283 source Sprite audit passed, hold with1335 for next10.1135 still tiny, min6s selection under test. No web writes.')
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
text=f'''# SS后半当前入口 v8

更新 {at}。**有效91，自验50／ready0／待leader50，余41。** 第五批10已16:00报，冻结manifest不改；批准另出。原111让渡20，原37在途仍归LZ。最新任务以本节为准，[v7历史方法与细节](接管_v7_1608.md)，更早v6/v5继续保留。

## 当前游标与在途

当前手机 **R52N91BQZ0X**，own_zero5b_r10_r52_retry / native **20261120-083731-ed302d**，输入E/原生输入/ss_back_zero5b_r10，fingerprint08ec5270bcbcfaae6362f63f678693da7ae0e73d7a884b3f9501a721d0d1ec2a。借16:37:30，到期17:02:30，完成先真回执归还再取大文件。精确 **29201338,29201363,29201368,29201378,29201517**，原区间60/60/36.1333351/60/60秒。白天最多1台，当前未开镜像；新作业输出D实体/E联接。R52曾被peer使用，但对方明确可fresh free/released时轮用；不要只看后端ready忽视登记。

4款事件根 **29201038,29201247,29201455,29201658** 输入 **E/原生输入/ss_back_event4_r11** 已冻结，原区间34.7666664/60/60/60。**仅编译通过，未真机验证，不能计合格。** 新私有宿主APK SHA35a682f8aaf28be0b5d46981a4fe7988d6a73d2c6830e0e91cd76b1a65b3df55；实际项目仍叫UnityProjectNightR6，但内容为R11。16:38:23 process exit0、build Succeeded/errors0、NDK前后相等；R10备份E/冻结宿主_R10_before_event_R11，所有已投递R10输入独立冻结，不能用当前R11源码补它们。

零脚本5a native071001-d1e0c1 / encode073125-29877b：**1279/1283/1335留下一批候选，不增计数**。1279原Sprite是白雪坡底座，与GIF白底对应；1283原Sprite本身红/紫，renderer/material白tint，引用clip无颜色曲线，与GIF一致，不凭“冰晶”名称猜蓝色。原图与证据E/原Sprite颜色诊断/各ID/原生输入直接审计_162841或161831。1335原城堡/吸血鬼化蝠已实看。1135仍小，尝试只在原全前景不删像素前提选紧6s；964影子原网格空槽仍待精确PPtr证据与单独准入，严格不放行。

## R11原事件默认分支与复用边界

程序集/全名 Assembly-CSharp::GameEventReceiver，原_type0，同GO原Animator；四根原精确引用片段events0/MonoBindings0。原Awake仅CreateGameAnimator，原Mecanim构造缓存Animator、可选helper和参数hash；原Update先遍历空VFX集合、无GameSkill返回；原LateUpdate转Mecanim，两个原默认flags false不强播。ELF VA1e36f20原字节0000803f000080bf已读出speedFactor1、lastNormalizedTime−1，不猜默认值。空集合版本行为保留Clear。

恢复源S/ss_back_game_event_original_01a1f32a.cs，宿主实际执行构造/Update/LateUpdate，有计数与原状态probe，非空Mono占位。GameSkill/非空VFX/可选helper/色变或fade未恢复分支直接拒绝。仅资源宿主默认预览，卡片详情须标“原事件组件默认分支预览·未注入技能或外部触发·非完整游戏角色等价”。848/849原_type1 MeshAnimator、SkinEvtAnimBinder/缺脚本不适用。R11 stage先校四根精确clip events0和5个原receiver字段；freezer另校运行计数、原审计SHA和标签。原资源、Default控制器、PS和时钟均未改，未手动Play。

## 本轮设备异常的真实回执

DXQ SDK29两次081257-d7200a/082024-6602de install300s超时，普通继续安装提示；AWM tap因mac13三镜像上限409未执行，不抢别人镜像/不改系统安全设置。清理job082704-a458e3自动abandon旧安装session680640102，pm path确认工具不存在；**从未装成，不造uninstall Success**。实际清理receipt E/安装失败清理/20261120-082704-a458e3/out/receipt.json，16:28归还。

R52首次082933-683b87安装和1338诊断成功，但16:30抓下一request报共享ADB daemon not running/server didn't ACK/device not found，全5完整区间未录。原失败receipt真实uninstall Success/viewer absent，16:31归还。未自行重启共享ADB。peer16:32以后新原生成功证明链路已恢复，fresh登记后才重试083731。失败不能写通过，也不加计数。

## 剩余、交付与资源规则

五批50准确入口见范围账review_batches；第五批manifest SHAe1d83962945d717db8f9e01ddba8c93a7765929094fc979ec01c9a35314d03fc。原图/GIF/full MP4/PNG均保留；每10一次manifest和实际解码接触表，future联系标题用短contact_note防溢出。自验与leader批准分开，peer SS40批准不继承。网页仅夜班01a1ef08写。

历史404同指纹只读认证、FX7管理器未初始化分支、921原54–125帧紧窗、86/87 Legacy和25 ExitTime1采样证明、5根正确PPtr补证、D实体媒体等见v7/v6。未知5仍832/690链未判完与1110/1111/1112缺精确世界键；1292/1053原空槽候选待具体SS准入，1564/1387昼夜校准负例，其他U2D/URP等按范围账不猜。

D<5GiB停新渲染并跑已授权disk_cleanup auto --execute；不删别人文件。≥3GiB空闲且无其他batch Unity才开1个无头构建；16:38本次已结束。租设备fresh devices+worker槽+全局登记，排队15min取消自己，完成立即卸自己工具归还。
'''
p.write_text(text,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n有效91，自验50／ready0／待leader50，余41。[唯一续做入口v8](接管_续做.md)。含R11事件默认分支候选、零脚本后5在途、SDK29安装清理与共享ADB异常的真实回执。冻结报审件不改写，网页只夜班写。\n',encoding='utf-8');print(json.dumps({'handoff':str(p),'counts':[50,0,41],'at':at},ensure_ascii=False))
