"""Current50/91 handoff, preserve historical proofs and frozen review artifacts."""
import json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(D/'范围与进度.json');assert scope['qualified_count']==50 and scope['ready_count']==0
byid={r['id']:r for r in scope['records']};assert sum(not r.get('delegated_to') for r in byid.values())==91
for sid in ['29201135','29201279','29201283','29201335']:
 byid[sid].update(candidate_native_job='20261120-071001-d1e0c1',candidate_encode_job='20261120-073125-29877b',candidate_manifest=str(E/'导出作业/20261120-073125-29877b/out/manifest.json'))
byid['29200964'].update(state='source_shadow_empty_material_slot_audit_pending',native_blocker='R10 failed before capture: original SkinnedMeshRenderer wanshengjiegaojisishen_shadow material null. Do not fill/remove or apply an unapproved SS mesh-slot exemption.')
byid['29201135'].update(state='blocked_visual_subject_too_small_after_R10',visual_blocker='Actual R10 GIF still a tiny subject; full-interval pixel-fit retry did not solve it. No new qualification.')
byid['29201279'].update(state='candidate_subject_or_material_audit_pending',visual_blocker='Actual GIF shows portal and white fragments; main-body completeness/material fidelity requires original-source/frame audit. Do not qualify from code gates alone.')
byid['29201283'].update(state='candidate_source_sprite_color_audit_pending',visual_blocker='Actual GIF has readable red/pink crystal city. Compare source Sprite/tint/animation color before claiming material fidelity; name alone does not establish blue.')
byid['29201335'].update(state='visually_accepted_candidate_pending_batch',candidate_visual_note='Actual GIF reviewed: castle/base, vampire/bat transformation, smoke and blue light visible; clean background. Hold for next10, no count yet.')
at=datetime.now().astimezone().isoformat();scope.update(at=at,qualified_count=50,ready_count=0,effective_scope_count=91,next_work='Fifth10 frozen/reported,50 self/ready0,41 undelivered. Zero5a native071001 and encode073125 passed/fetched;964 blocked null shadow,1135 still tiny,1279 body/material audit,1283 original Sprite color audit,1335 actual GIF good hold next10. No owned devices now. Stage last zero5b, fresh devices/global lease before borrowing; peer01a1f6a7 uses R52, do not take its registration. GameEvent4 source closure/empty exact clip events ready, runtime not restored.')
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
p=D/'接管_续做.md';old=D/'接管_v6_1442.md'
if not old.exists():old.write_bytes(p.read_bytes())
text=f'''# SS后半当前入口 v7

更新 {at}。**本窗有效91，自验50／ready0／leader待批50，余41**。原111已让渡20，原37在途归LZ，本窗精确归属仍以分工与范围账为准。对方SS40独立获批不扩成本窗批准；本窗所有5批保持ready=false，网页只夜班01a1ef08写。

## 当前交付与当下动作

[第五批10 manifest](报审_当前91第五批10款_1553/manifest.json)，SHA **e1d83962945d717db8f9e01ddba8c93a7765929094fc979ec01c9a35314d03fc**。精确86/87/25/920/921/1317/1373/1456/1544/1549（均完整2920前缀见JSON）。10份逐款JSON、全区间和实际GIF解码接触表同目录，封面原速6s、最大2.74441051MiB；921保主体偏小待重取景。最终接触表已看，16:00已报leader。前4批40仍待批，冻结报审件均不重写，批准另出。

当前**0手机／0镜像／0本地Unity构建**。R52两次原生FX7于15:05:54归还、零脚本5a于15:22:10归还；原日志Success/viewer absent与实际原receipt均在本窗留档。peer01a1f6a7后接R52跑LW，虽轮转时device ready，也必须先看全局登记，不抢它的owner。新原生可选其他fresh空闲设备，ARMv7工具要求abilist支持32位、仅装自己的工具，不下载游戏APK。

**零脚本前5** native071001-d1e0c1、encode073125-29877b均passed/verify/取回，4候选/1源材质阻塞；数据不算新增。964原影子SkinnedMeshRenderer空槽先证实PPtr，保持严格拦截；1135 R10重录仍很小，未救好；1279见传送门/白色片段，先核原资源主体及材质；1283红/粉水晶城可认，先核原Sprite/渲染色，不凭“冰晶”名字猜应该蓝；1335实际GIF城堡/吸血鬼变蝠可认，留下一批候选。接触图E/自验接触表/零脚本前5四候选实际GIF_1548.png。

下一步先做余5零脚本 **29201338,29201363,29201368,29201378,29201517**（原完整区间均已备在ss_back_zero10_r10），同时可核1283原Sprite颜色/1279全区间主体。GameEvent4 **1038/1247/1455/1658** 的114 whole bundles166.42MiB闭包已齐；原_type全Mecanim0，同GO确有Animator。精确引用片段全部events0、Mono绑定0，整bundle15个事件来自1038非引用片段，不能误套到本根。原Awake只建Mecanim缓存、LateUpdate转Mecanim默认flags分支；可继续按原ARM64研究，**目前运行时还没恢复，不许写已可录或空Mono占位**。848/849另有_type1 MeshAnimator、SkinEvtAnimBinder和缺脚本，不能套type0。

## 已验证方法与边界

当前私有项目 **E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNightR6 实际R10**，APK fcc748b0b7958c776a01406bfc30f07fda51c32bfab5f779f07d8da8f9cfee24，14:35新鲜build exit0/errors0与NDK还原齐。R9冻结备份、R10已投递输入与runtime-source都是独立冻结副本，别拿当前可变项目补旧版源码。源CIL/源码路径和完整解释见[方法v6](接管_v6_1442.md)，更早例外见[v5](接管_v5_1400.md)。

FX7 native **065024-07db54** 原帧全取回4370文件，encoder **070643-ca8904** 7/7通过。原FXQualityPlayer正确程序集/类型，原OnEnable在autoPlay时Init→Play(2)，High→Mid→Low按原数组累加，管理器构造/Singleton getter不Initialize，资源宿主保持false分支；任何依赖SettingModule的Play()、手动触发或managerInitialized=true都拒绝。记录probe实际fx计数和原字段，卡片标“原未初始化管理器自动分支·非地图画质等价”。1373原组件disabled保留。原资产/材质/Shader/PS/clip都没改，不以空组件消MissingScripts。

**921封面重选**：本地遍历原720帧所有6s全前景并集，最紧窗口原54–125帧即4.5–10.5s；边框636→448，线性显示1.4196倍。新编码 **073821-a2e1dd / own_fx921_tight6**，完整60s原帧不改，不删任何可见特效、不改速、不重录；旧7款包保留。新GIF实看后入第五批，仍保小主体提示。工具ss_back_min_cover_window / fx921_tight_cover_stage，证据E/封面选窗诊断/29200921。不能把“最紧”当“必然主体合格”，还要实际看GIF。

86/87原Legacy动画有默认自动启播配置，没调用Animation.Play、没改组件；JSON保原属性，明确没记录Legacy状态时钟、不宣称地图默认循环。86原片段1s源标记与6s原录留档。25只复用原20s/240帧，原Santa A→B→A→B ExitTime1过渡证明绑本次source/probe/frames/request，误差2.526e-7s；不强播、不改源周期。旧单状态span .9765625是12fps正常采样，非动画损坏。

**4个旧服务索引404**：060417-acaa9b、062248-b1a765、054149-a4e111、054611-351680原passed/verify/receipt/raw都留档；按原006既有方法，用字节相同输入硬链接副本跑python pass只读快照，4条新fingerprint逐一等于原。新认证不是新录制或新编码，不增计数。回执在[历史索引认证回执](历史索引认证回执)，作业总账记录archived_job_recertifications；冻结manifest诚实保当前HTTP404与原归档。不要为补“新鲜”重录原素材。

## 磁盘与工具

大媒体保D/E，C只JSON/接触表。E曾数次低至150MiB，未删其他窗口文件。FX7整份已完成未交媒体迁D，E原逻辑路径改目录联接，原空目录树重命名保留；manifest SHA不变，最终freezer全4类媒体SHA重新通过。回执[FX7媒体迁D](FX7媒体迁D回执.json)。零脚本5a及新921输出也用D物理目录，E逻辑路径不改；全部源输入与冻结manifest没改。当前磁盘是共享实时变化，以fresh读数为准，不把外部释放空间归功于本窗。

D<5GiB照当前用户直接指令停新渲染并跑已授权disk_cleanup auto --execute；没有继承别窗口头例外。租前fresh devices+workers+全局登记，白天仅1台，队列15min取消自己的。原FX旧未定worker任务064039排队10min已取消，同输入显式mac13后立即开跑；不猜后台原因。AWM output必须out/**、Windows用worker或os:windows标签，os不是require cap；指定worker时不用wait。新的collect helper失败先保stdout/stderr/result，不再丢诊断。本次大编码第一次fetch125只到部分，原始错误被旧包装器遮住、未证原因；保失败状态后同源重取完成，没重新编码来伪造取回。

## 明确仍阻塞

SS1292/1053原网格空槽候选未获本窗具体准入、仍需重取景，不套LW16023/16028；964同样先查源PPtr。1564/1387 R5日夜Shader0/1同机位对照为负，不能再说改日间已修好。未知5：832/690 Night Sprite/UV/加载链未穷尽，1110/1111/1112当前官方索引缺精确世界键，均保未确定原因，不猜近邻、不填静态。其余U2D、GameEvent、URP附加灯、未知脚本按范围账保留具体卡点。
'''
p.write_text(text,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n当前有效91，自验50／ready0／待leader50，余41。[唯一续做入口](接管_续做.md)为v7，含第五批10、R10原方法、同指纹历史索引补证、D实体媒体及余项原因。[精确分工](../SS_01a1f316/分工_SS_20261120.md)与[Night40交集复核](Night40归属复核_1350.json)。\n',encoding='utf-8')
print(json.dumps(dict(handoff=str(p),self_reviewed=50,ready=0,remaining=41),ensure_ascii=False))
