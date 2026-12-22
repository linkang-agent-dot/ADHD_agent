"""Cold-start current60/91 handoff with exact remainder and live queue, no gallery writes."""
import json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');at=datetime.now().astimezone().isoformat();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=D/'接管_续做.md';archive=D/'接管_v8_1641.md';assert not archive.exists();archive.write_bytes(p.read_bytes());scope=read(D/'范围与进度.json');assert scope['qualified_count']==60 and scope['ready_count']==0
groups={'U2D原方法待恢复':['29200810','29200811','29200977','29200978','29200979','29201062','29201126','29201127','29201134','29201160'],'动态未定5':['29200832','29200690','29201110','29201111','29201112'],'MeshAnimator和缺绑定器':['29200848','29200849'],'原网格空槽3待SS具体准入':['29200964','29201053','29201292'],'零脚本3需近封面':['29201363','29201368','29201378'],'PlaySound原方法':['29201233'],'URP附加灯原方法':['29201327','29201328','29201386'],'原空脚本待溯源':['29201336'],'原Shader或布局待核':['29201387','29201564'],'混合FX原方法候选':['29201595']}
remaining={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert len(remaining)==31 and set(s for ids in groups.values() for s in ids)==remaining
scope.update(at=at,effective_scope_count=91,next_work='60 self/ready0/31 remaining. Sixth10 frozen/reported. Cover replacement4 native084912/encode093147 passed/fetched, actual GIF reviewed, full detail bytes unchanged; not submitted/count0, original sixth manifest unchanged. Mixed1595 full+zero3 separate6s native093749 queued waiting-device on R52; local reservation17:37:20 due18:02:20, backend currently another0391dd SS job. Own queue starts17:37:49, cancel own if still queued after17:52:49, never touch0391dd. Disk recovered externally after auto clean freed0; fresh drives each new render.')
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
text=f'''# SS后半当前入口 v9

更新 {at}。**本窗有效91，自验60／leader待批60／ready0，余31**。原111让渡20、原37在途归LZ，不回收；精确归属用范围账和共享分工。别窗口SS40批准不继承。本窗6批全为FINAL_自验待批，冻结manifest不改写，leader批准另出；网页只夜班01a1ef08写。

## 当下先做

1. 第六批10已报leader：**1135,1279,1283,1335,1338,1517,1038,1247,1455,1658**（完整2920前缀见JSON）。入口[第六批manifest](报审_当前91第六批10款_1727/manifest.json)，SHA **4c423abe1055a42d84d374688081230732f053cbab517db5b604b9e413321ec6**，封面原速6s/最大2.85802746MiB，最终接触表已看；小主体及1135低像素都标。六批总账=范围与进度.json/review_batches；第5批SHAe1d839...完整见v8。不重复计算替封面或历史认证为新增。
2. **R52本地预登记**17:37:20，到期18:02:20；自己 native **20261120-093749-58dbbe / own_fx1595_cover3_r11**，输入E/原生输入/ss_back_fx1595_cover3_r11，fingerprint **dc4f2b2476ad5834e8f1012501eed7e542808c5d711fd0f354f5c8cb70cdf995**。截至17:42仍queued/waiting-device，**未开录**；R52实际被另一窗口SS作业 **093746-0391dd / ss_visibility_S802_t860_v17_1740**先接走，不取消别人。自己提交17:37:49，**17:52:49仍排队就取消自己的**；取消未分配任务没有device字段，不能伪造卸载，也不要用只能处理已分配job的release快捷脚本。若需清本地登记，应证明自己从未分配且只清自己，后端其他作业保持原样。
3. 上述4根：**1595原完整45.3666687s；1363/1368/1378是另次6秒近景封面**。后三完整详情分别绑091705-759a6d（1363）和085226-565569（其他2），原生083731-ed302d。新输入149 whole bundles，准确合并4根PPtr图和各原字段；R11APK与方法未改，只将tar传输超时延长900，避免首次完整pull误报。仅1595可能新增全长，其他3必须把新封面与已证完整详情组合，不能称6秒完整周期。
4. 事件4紧窗新版本 **093147-0377dc / own_event4_tight6** 已passed4/0blocked、取回且实际GIF已看。4封面原0–6秒完整前景，尺度1.352/2.335/1.922/2.335倍，长版GIF/MP4/PNG ZIP逐一SHA等于原090634-58ccce，**无新录制、无重编码长版、新增0**。E/自验接触表/原事件4紧窗实际GIF_1738.png。尚未报审替换，也没覆盖第六批，后续与其他凑10个变更一并报，分清新增与仅替封面。1038仍偏小，其他3明显改善。

## 方法决策与不可跨的边界

**原方法/R11。** 可变项目名UnityProjectNightR6，实际R11；APK **35a682f8aaf28be0b5d46981a4fe7988d6a73d2c6830e0e91cd76b1a65b3df55**，16:38:23编译exit0/errors0/NDK还原。R10完整备份E/冻结宿主_R10_before_event_R11，已投递R9/R10/R11的runtime-source独立冻结，不能拿当前代码补旧输入。GameEventReceiver原_type0/同GO Animator，5个原receiver、四根精确clips events0/Mono绑定0；原构造ELF字节0000803f000080bf=速度1/last−1，Awake建Mecanim缓存/参数hash，Update遍历空原VFX集合、nullSkill返回，LateUpdate走原默认false flags。实际probe记录构造/Update/Late计数及skillNull。非空Skill/可选helper/触发分支硬拒绝，未手动Play、不写空Mono、不宣称完整游戏角色等价。卡片保“原事件组件默认分支预览·未注入技能或外部触发”。848/849的type1、SkinEvtAnimBinder/缺脚本不能套。

**1455真实全帧回收。** native084912-888537整体passed，原1455 cycle done=true/failed=false，但首次tar300秒超时令原receipt captured=false；第二次自动failure-outputs取回720全帧。新编码仅在此精确job/ID/错误/完成标记匹配时选择原failure-outputs目录，原receipt不改、不造captured=true，帧数/时钟/原probe/原frames JSON及ZIP样帧全核。freezer独立核原清理receipt与SHA。第六批JSON保完整回收说明；新紧窗也继承这条来源。

**GIF稀疏调色板修复。** 1363不是缺帧：原atlas只有204色、getpalette612字节，旧代码把背景追加在204却强制像素索引255，255被补零变黑。证据E/编码诊断/29201363/原帧调色板长度证据.json；新独立输入 **ss_back_encode_own_zero1363_palettefixed** 将palette先补足765字节再追加原灰背景至255，不改原PNG/时钟，严格原10ms解码时间线不降级。encode **091705-759a6d** 1/0通过并取回，但主体小、仍未计合格。共享original_gif_codec.py及旧失败输入/产物没改；新事件紧窗也使用已修私有codec。源码工具ss_back_1363_palette_fix_stage / ss_back_gif_corner_probe，不能把修背景说成修好主体取景。

**源图比名称优先。** 1279原Sprite是白雪坡底座，1283本身红/紫、renderer/material白tint且引用clip无色曲线，实际GIF对应，未凭名字改成蓝。证据E/原Sprite颜色诊断/各ID/原生输入直接审计_*，已绑定第六批逐款JSON。原图颜色探针要先取root AssetBundle.m_Container再按cfg装精确依赖，别全env.container宽解；instrumentation phase-stack可定位慢点。

**历史索引过期。** 第六批用的071001-d1e0c1、073125-29877b当前404，原passed/verify/原帧仍完整。原输入同指纹只读noop认证 **092153-65136f /092216-bde0e1** 已passed+verify，回执在历史索引认证回执并挂入源别名，不是新录制/新编码、不增量。1135新紧窗084525-c86798因旧AWM input409而附本地保存原帧509文件逐字节核，不重录。原原生输入没改，新编码输入显式local_source_recovery证据。

## 剩余31的分家原因（精确无交叠）

'''
for name,ids in groups.items():text+='- '+name+'：'+','.join(ids)+'。\n'
text+='''
动态未定5：832/690的Night Sprite/UV/真实加载链未证；1110/1111/1112当前官方索引缺精确世界键，不猜近邻、不填静态。网格空槽964原shadow SkinnedMesh slot0 PPtr0已证，另1292/1053也有原证；既有候选未获具体SS准入，LW16023/16028批准不继承，不补材质、不关renderer，freezer严格拒绝未获准请求。1564/1387的R5昼夜Shader0/1同机位校准为负例，不再说切白天已修。U2D/URP/声音等按原source方法审，不以空组件或跳脚本消MissingScripts。原1595/16脚本混合FX字段已核，精确4clip事件/绑定审计仍须查看本次新文件后定边界。

## 换皮/续做清单与产物状态

换ID只替官方精确world key、根+依赖、原字段/clip证据、业务元数据；不替原材质/Shader/PS/Animator/Default/active状态。每新根须正确PPtr图包含该root，不照抄别根图。原默认回调按真实原方法，外部游戏环境未证就写范围，不补一个“合理默认”。运行先diag再原完整区间；封面6s/3MiB，长区间原速节选，原MP4/PNG留证。另次近封面显式绑完整源、不同take/取景，不能丢全长。

FINAL_自验待批：范围账review_batches中的6份manifest+逐款JSON+最终实际GIF接触表。候选/待审：事件4紧窗、1363修codec、源空槽2、R5色校准等，均不伪装批准或覆盖旧批。废弃仅是“旧方案不用”，实际文件全部保留，未自行删。方法v8/v7/v6里有FX7源管理器未初始化、921紧窗、86/87 Legacy、25/26 ExitTime1与5根正确闭包、D实体媒体等完整旧证据；不要把历史状态当当前游标。

## 磁盘和设备

17:24 D4.97GiB，按授权auto --execute仅释放3项0.00G；E同时降1.33GiB，未跨盘搬大文件/未删别人。17:28之后D9.51/E10.62GiB为外部释放，**不归功于本窗**，后续fresh读数。当前大文件仍D/E，C只JSON/接触表。新事件原生084912输出改为E实体，旧D空预留联接改名保留，没有删文件；其余D实体/E逻辑联接见storage-location。D<5继续停新render+auto，仍不足报leader；E至少3GiB才借手机开始新大作业。

白天同时最多1台，fresh devices+worker槽+全局登记；global登记仅本地预约，不是后端锁，必须看实际job assigned/running。排队>15min取消自己，不动他人job/镜像；未安装不造卸载Success。原SDK29 DXQ安装提示/mac13三镜像409、R52共享ADB重启失败的回执见v8，设备均已归还。当前仅预登记R52排队，backend实际他人作业；别再借第二台。任务结束先真实卸载/归还再取大文件。新私有工具NeverSleep只作用活跃期，不改系统安全设置。
'''
p.write_text(text,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n有效91，自验60／待leader60／ready0，余31。[唯一续做入口v9](接管_续做.md)。第六批10已冻结报审，原事件4替封面候选新增0；混合FX1595+3近封面原生等待设备，精确队列截止与31根分家原因见入口。6份冻结报审件不改写，网页只夜班写。\n',encoding='utf-8');print(json.dumps({'handoff':str(p),'self':60,'ready':0,'remaining':31,'at':at},ensure_ascii=False))
