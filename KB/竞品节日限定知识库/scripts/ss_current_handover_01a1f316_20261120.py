"""Refresh current ownership/state at the one handover entry, leaving frozen reports unchanged."""
import json
from datetime import datetime
from pathlib import Path
if (Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316/最终口径_0921.json').is_file():
 import runpy
 runpy.run_path(str(Path(__file__).with_name('ss_final_current_handover_01a1f316_20261120.py')),run_name='__main__')
 raise SystemExit()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));root=read(A/'manifest.json');ownership=read(A/'分工对齐_0952.json');scope=(set(read(A/'当前执行分工_1110.json')['own_ids']) if (A/'当前执行分工_1110.json').exists() else set(ownership['own_front157_plus_retained37_excluding_approved_ids']));scope-=(set(read(A/'bulk004_0906_禁发与交回.json')['ids']) if (A/'bulk004_0906_禁发与交回.json').exists() else set());done=[r['id'] for r in root['records'] if r['id'] in scope];approved=[r['id'] for r in root['records'] if r['id'] in scope and r.get('leader_verdict')=='通过' and r.get('ready_for_gallery')];at=datetime.now().astimezone().isoformat();f=A/'本窗193_范围与进度.json';data=read(f) if f.exists() else {};data.update(at=at,authority=ownership['shared_doc'],ids=sorted(scope),count=len(scope),self_verified_ids=done,self_verified_count=len(done),leader_approved_ids=approved,leader_approved_count=len(approved),leader_pending_ids=[sid for sid in done if sid not in approved],leader_pending_count=len(done)-len(approved),remaining_count=len(scope)-len(done),other111_new_production_stopped=True);f.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
jobs=read(A/'批量原生作业.json')['jobs'];current={g:{k:r[k] for k in ('native_job','native_input','encode_job','encode_input') if k in r} for g,r in jobs.items() if g in ['P1472','F1638','R002','P01','P02','P03','S22','VE3','BL5','BL1474','BL1475']};block='''<!-- SS_OWNERSHIP_CURRENT_BEGIN -->

## 当前执行入口（{at}）

**最新分工：本窗原193先释放20给01a1f6a7，再按最新09:06补达交回bulk004十根，现{scope_count}条；01a1f32a应为101（待其读取交接对账），01a1f6a7为40，首10已批另记。** [释放精确ID与取源](释放20给01a1f6a7_1110.json)，20均未原生提交/无在途，已排除本窗新生产。 精确依据[共享分工](分工_SS_20261120.md)，当前[本窗有效范围与进度](本窗当前_范围与进度.json)。本窗当前自验{count}（已批{approved_count}、待批{pending_count}），余{remaining}；首10已批另记，未把旧303范围或两窗合计当本窗数量。

发现分工增量前产生25条重叠，已全部撤本窗新增事件；其中20对方已有，另外5：29200992/29201112/29201283/29201516/29201517交给对方复用。只按外观ID去重，媒体不删除；[交接SHA](分工对齐_0952.json)、[计数撤回](分工重叠计数撤回_0955.json)。历史冻结报审不改写，本节覆盖下方“余303继续”叙述。

**最新可接管入口：[方法与接管](方法与接管_当前.md)、[未完成逐款126](当前剩余_0906补达/manifest.json)。** {count}自验（已批{approved_count}、待批{pending_count}）；余{remaining}=120Night原语义未闭合+2根原Shader/原生15秒180帧全相同，未见独立动态+4技术/视觉拒收。Gamelab新鲜认证200但asset_lock=true、目录404，已停止新取源，不判缺源、不绕锁。本轮所有已装自有工具卸载，ABI失败未安装；网页未改。

按最新收到09:06明确修正，bulk004精确10根的后续编码/报审已交主城窗，原37例外现余27；[交接源/原帧/9款现成媒体](bulk004交回主城_0906补达/manifest.json)。29201052仍视觉拒收。旧冻结报审和下文1475/1472/1189/1190等方法历史保留，不代表本窗继续申报这10款；9个本窗历史A归属事件已撤回留档，非新增，正式SS已批20不变。

V9 Night两根29200668/29200712已准备（原10/30秒，原PPtr24整包101.59MiB）：只允许原type0 Visibility、保原prefab启用状态，原资源请求未恢复则失败，不冒充原世界昼夜。已编译Succeeded/0错/exit0、NDK还原，冻结输入及源码见[运行阻塞_VN2_1247](运行阻塞_VN2_1247/README.md)。mac13提交前空间不足3GiB（首次118MiB，最新复核1.72GiB），无job/无安装/未占手机。空间恢复后fresh设备/worker再用冻结输入，不降门禁不清别人文件。Night120中92仅字段匹配、28要原判型，均未新增合格。对方40归属不变，最新回到Night20私有宿主试录；本窗没有DayR5，日夜校准入口属于SS_后半_01a1f32a/接管_续做.md。

V8救回29201474/29201475：原40/60秒三状态三退出边完整，原空粒子槽只在实际粒子0时允许，实际启用检查384/721次均0；原槽/PS/材质不改。两根6s封面1.954/2.231MiB，主体可辨但偏小，保待重取景与原空槽标签；精确冻结报审_原空槽与FSM1474_1143、1475_1143。29200940白名单后仍在lizi002失败，未计。29201473和29201052虽原时钟/边缘过，实际封面主体极小，视觉拒收未计。V8 APK d660f71411ab49e8aab7ebc4d1286ec99b8ee8e25b3f075826f2bc5bafb33db4，不泛放任何空主材质。

29201638原FSM救回已自验报审：原控制器idle在exitTime0.833333+0.25秒切换，真实两状态/两条退出边与逐段原时钟均通过；不强播idle到归一化1。29201472补原40秒完整三状态循环，并用V5实际像素取景后自验报审；保“主体偏小”标签。原Controller/实际状态JSON在E盘时钟分析/，校验工具ss_original_fsm_clock有“停止时钟拒绝、缺状态循环拒绝”负例，精确源证据绑定后才允许此校验。

像素取景V5仅改中性预览相机：原包围盒拟合后，完整原速区间实际渲染像素做3轮取景；最终每帧实际边缘门禁、原Shader/PS/Animator/材质计数与原速均保留。不改任何原bundle。V5已构建Succeeded/errors0，APK SHA03b1bf5797056a3314705535f621387dbd7845f9abd056ee7451a5d7c01a7a3c，冻结入口E盘宿主源码/v5_冻结宿主.json；原V4冻结APK与源码逐字节未改。除1472外，29201388/29201189/29201190/29201668四根自验报审，仍保主体偏小；29201288仅原粒子/阴影，29201052后续V8已不越边但主体仍极小，29201669精确洋红，均不计合格。下方JSON为已结束作业溯源，不代表仍在录制。

原脚本：29200022按原ARM64重建RendererSortingLayerRecursiveModifier，保原序列化字段/原Start→UpdateSortingLayer→InitOnce含inactive，实际原Start调用1次、HUD绑定10个Renderer、missingScripts=0。V6r2 APK SHA74d1cf5f7f59d50ffe0ce2f928c7f352c77c4abccfeca211d2cdefaac243f79b；明确是原逻辑重建，不是原游戏DLL。报审_原排序脚本29200022_1050已自验1根，6s/2.55MiB。源脚本对象及bundle未改；V6r2仅支持排序，V7/V8另含下述Particle/Simple原逻辑，Night及其他未知脚本仍拒绝，不用stub。

NightElement空Sprite是夜景叠加，不能说主体资源缺失：本窗Night主体Sprite抽查10根均有原非空主体引用（如29200096为38个非空/39总数）。原Night运行时依赖审计保留历史217分类；原IsRuntimeLoad及世界昼夜上下文仍待闭合。29201288原001/002主体GameObject原本inactive、003阴影active，追原MapTileAsset世界加载/启用链，禁止猜测强启用。29200001/29200002/29200019原Particle/Simple播放器分支已按ARM64恢复并真机字段绑定通过，原生五点+GIF四点自验完整；封面均6s，最大2.971MiB，报审_原VisualEffect3_1115，待leader。Simple原speed0/原RET方法不强播；V7原生APK69a1692b7b9df03367fcaf33d80cfe58c1c2d9de7026324501a354accb5fe908，非原游戏DLL。Night原链已交01a1f6a7，该窗40认领保留，按最新11:11先做Night20私有宿主；本窗后续只读补查了原生交叉引用/既有APK Resources，仍未闭合，未使用Night空实现，29201164/29201165源无动态组件；补齐唯一原图集后各15秒180帧全RGB相同，原Shader未检出时间变量；原Shader动态核查2_1235有五点接触表和完整证据，未计合格、不推断完整客户端永久静态。证据在E盘批量303/本窗Night主体Sprite抽查10.json、29201288_原主体Sprite启用审计.json、原脚本4/及来源证据/。

网页只夜班01a1ef08写；所有新媒体E盘。D低于5GiB时本地打包停止；10:14已回升且原门禁通过，未清理任何文件。整点按本窗去重后事件回报，10:00为A34/B0/C0。当前业务批准：SS07:54首10＋09:01批量001精确10，合计20已批，现行取SS本目录leader已批_汇总/manifest.json；本窗自验{count}中{approved_count}已批、{pending_count}待批，批准不新增A；Nova于08:27/08:34两批20加08:37精确G5放行16079，21/21已批；现行取LW_Nova重试_01a1f316/leader已批_汇总/manifest.json。16079原紫色边缘1点保留，仅此原媒体版本放行。剩余11_合并报审_0922为批准补达前冻结历史，未改写。

```json
{jobs}
```

<!-- SS_OWNERSHIP_CURRENT_END -->
'''.format(at=at,scope_count=len(scope),count=len(done),approved_count=len(approved),pending_count=len(done)-len(approved),remaining=len(scope)-len(done),jobs=json.dumps(current,ensure_ascii=False,indent=2))
(A/'本窗当前_范围与进度.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'README.md';text=p.read_text(encoding='utf-8-sig');start='<!-- SS_OWNERSHIP_CURRENT_BEGIN -->';end='<!-- SS_OWNERSHIP_CURRENT_END -->'
if start in text:text=text[:text.index(start)]+block+text[text.index(end)+len(end):]
else:text='# SS主城：当前分工与接管\n\n'+block+'\n---\n\n'+text
p.write_text(text,encoding='utf-8');M=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');lines=M.read_text(encoding='utf-8-sig').splitlines()
for k,line in enumerate(lines):
 if line.startswith(('- [SS314','- [SS主城')):
  lines[k]='- [SS主城'+str(len(scope))+'当前分工与原DLC11-20](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f316/README.md)：本窗自验'+str(len(done))+'（已批'+str(len(approved))+'、待批'+str(len(done)-len(approved))+'），旧303仅历史；分工163/101待主城窗对账/40+首10已批。最新09:06补达bulk004十根交回主城，原37例外余27，9款媒体留源复用、1052未合格；原脚本/FSM/精确空PS槽及'+str(len(scope)-len(done))+'逐款卡点、冻结输入见入口。Gamelab锁不判缺源；媒体E，D≥5GiB，网页只夜班。'
M.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({'own_scope':len(scope),'self_verified':len(done),'remaining':len(scope)-len(done),'entry':str(p)},ensure_ascii=False))
