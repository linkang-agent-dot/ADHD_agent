"""After visual inspection, verify exported media and checkpoint only owned data."""
import argparse,json,hashlib
from pathlib import Path
from datetime import datetime
from lw_half_leader_acceptance_01a1f316_20261120 import apply_acceptance,aggregate_status,export_accepted,prefer_for_delivery
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--review-batch');ap.add_argument('--exclude-ids',nargs='*',default=[]);ap.add_argument('--exclude-reason',default='visual review pending');ap.add_argument('--phone-job',default='');ap.add_argument('--phone-jobs',nargs='*',default=[]);ap.add_argument('--source-job',default='');ap.add_argument('--phase',required=True);args=ap.parse_args()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now().astimezone().isoformat()
if args.review_batch:
 p=A/args.review_batch/'manifest.json';m=read(p)
 for row in m['records']:
  if row['id'] in args.exclude_ids:
   assert not row.get('qualified'),'Do not silently revoke a previously reported qualification'
   row.update(self_visual_review='pending: '+args.exclude_reason,qualified=False);write(p.parent/'逐款JSON'/(row['id']+'.json'),row);continue
  for item in [row['cover'],row['details'],row['original_frames'],row['original_render_frames_mp4']]:assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256']
  assert row['cover']['bytes']<=3*2**20 and row['cover']['duration_ms']<=6000 and row['background_rgb']==[85,97,111]
  assert row['max_foreground_edge_pixels']==0 and row['exact_error_magenta_pixels']==0 and row['motion_changed_pixels']>0
  row.update(self_visual_review='passed: original body and attached effect visible; all-frame edges/motion/native time/source counts/background verified',qualified=True,qualification_scope='self-verified original resource neutral-host preview; pending leader',ready_for_gallery=False,leader_verdict='pending',reviewed_at=now)
  if row.get('leader_body_verdict')=='passed':row['leader_cover_verdict']='highlight revision self-verified; final leader release pending'
  apply_acceptance([row])
  write(p.parent/'逐款JSON'/(row['id']+'.json'),row)
 m.update(self_review='passed' if all(r.get('qualified') for r in m['records']) else 'partial',ready_for_gallery=False,leader_verdict='pending');aggregate_status(m);write(p,m)
rows={}
for p in A.glob('*/manifest.json'):
 m=read(p)
 for row in m.get('records',[]):
  if row.get('qualified') and row.get('self_visual_review','').startswith('passed'):
   previous=rows.get(row['key'])
   rows[row['key']]=prefer_for_delivery(previous,row)
records=sorted(rows.values(),key=lambda r:r['ledger_ordinal']);aggregate={'at':now,'owner':'01a1f316','scope':'LW344 DLC动态总账第173~344条，仅后半172根','configuration_count':len(records),'appearance_count':len(records),'records':records,'self_review':'passed' if records else 'pending','ready_for_gallery':False,'leader_verdict':'pending','blocked':[{'id':'16151','ordinal':178,'reason':'原NovaDistortionCounter尚未适配，不删原组件，不记完整表现；先换同后半16156'}],'website_modified':False}
if (A/'阻塞清单.json').is_file():aggregate['blocked']=read(A/'阻塞清单.json')['records']
apply_acceptance(records);aggregate_status(aggregate);export_accepted(aggregate)
aggregate['leader_body_accepted_count']=sum(r.get('leader_body_verdict')=='passed' for r in records)
aggregate['leader_body_accepted_ids']=[r['id'] for r in records if r.get('leader_body_verdict')=='passed']
aggregate['leader_final_release_pending']=sum(not r.get('ready_for_gallery') for r in records)
write(A/'manifest.json',aggregate)
scope_rows=read(A/'范围与避撞.json')['records'];done_ids={r['id'] for r in records};blocked_ids={r['id'] for r in aggregate['blocked']}-done_ids
write(A/'后半进度.json',{'at':now,'scope_count':len(scope_rows),'self_verified_count':len(records),'leader_pending':len(records),'blocked_count':len(blocked_ids),'pending_count':len(scope_rows)-len(done_ids)-len(blocked_ids),'self_verified_ids':[r['id'] for r in records],'blocked':aggregate['blocked'],'pending_ids':[r['id'] for r in scope_rows if r['id'] not in done_ids|blocked_ids],'active_jobs':args.phone_jobs or ([args.phone_job] if args.phone_job else []),'phase':args.phase,'website_modified':False})
progress=read(A/'后半进度.json');progress.update(leader_accepted_count=aggregate['leader_accepted_count'],leader_pending=aggregate['leader_final_release_pending']);write(A/'后半进度.json',progress)
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);events=state.setdefault('qualified_events',[]);existing={r.get('key') for r in events}
for row in records:
 if row['key'] not in existing:events.append({'at':row['reviewed_at'],'category':'A','key':row['key'],'source_manifest':str(A/'manifest.json'),'scope':'self-verified original resource neutral host, pending leader'})
state.update(checkpoint_at=now,LW_delivery=str(A),DW_original_particles_paused=True,phase=args.phase,owned_active_blender=False,owned_active_AWM_jobs=list(dict.fromkeys(s for s in [args.phone_job,*args.phone_jobs,args.source_job] if s)))
state['current_files']['LW_scope']=str(A/'范围与避撞.json');state['current_files']['LW_manifest']=str(A/'manifest.json');state['next_steps']=['LW后半原Timeline成批，实际目视后才计自验；满10款报，网页夜班接','16151原扭曲脚本待适配；原粒子DW按22:15暂停，不安装新Unity','分别记录R52及华为8UR设备的自有工具卸载与登记还机；不动他人job/镜像']
write(state_path,state)
state['leader_accepted_count']=aggregate['leader_accepted_count'];write(state_path,state)
(A/'README.md').write_text('''# LW后半：01a1f316唯一接管入口

03:52新增16199已批，取leader已批1_0352/manifest.json；其原报审manifest继续冻结，pending是历史。批准刷新不可写review_batch_frozen/sealed_at清单；原38封存SHA已恢复核同，9份冻结清单与全部媒体选择刷新回归PASS，见源审计/0352_冻结刷新回归.json。其余回补未自动获批，留以后；WOS已有官方索引取源阻塞证据，不重复空壳下载。

02:57三根封面批准及停止重复偏小回补的最新分工，见R7回补三根_六秒裁空白_0115/README.md与主体回补_0221/任务与进度.json。已批封面优先按leader验收_0257_封面.json组合原已批详情，标签保留；不把历史待验口径当现状。

最新计数和在途只读后半进度.json与交付自检.json。02:21后原154配置已全部放行，新增突破另验；本窗后续回补8ID见主体回补_0221/任务与进度.json，五根新宽画幅/原速高光封面见主体回补_5根候选_0221/manifest.json与旧新实际GIF_对照.png。WOS官方热更取源结论在../WOS_01a1f316/README.md。不把下文历史批次计数当当前数量，不以新封面清晰代表全周期取景已修复。

最新授权22:15：DW原粒子暂停，不装Unity2021；本窗口只做LW第4轮总账344条DLC动态的173~344条，172配置/172不同原world根。起16146 Quack Dealer，末16317 sToNeS；前半止16145 MOP，原根交集0。范围与避撞.json固定总账SHA与原顺序。网页仅01a1ef08写。

当前完整自验台账见manifest.json，已批/待审按逐款leader及ready记账；全量已批入口leader已批_汇总/manifest.json，原48与第2批13保持独立manifest和精确ID。R7新补录单独报审，旧已批版保留。逐款JSON保留原源/机位/Timeline/组件/边界/时序/背景与SHA，这是原资源中性宿主预览；16151原Nova待适配，不删源组件假通过。

## 原源与宿主

沿主城窗已验UniversalForward/SRPDefaultUnlit原pass+Shader.globalRenderPipeline=UniversalPipeline，中性预览照明；CIL原机位45/0/0 FOV10，纯底85/97/111。独立工程D:/CompetitorRender/LWCityHalf_01a1f316_20261119，工具包com.tap4fun.lwcityhalf01a1f316。没有改主城窗LWCity_20261119或共享Unity/网页。

原Unity.Timeline.dll直接从已缓存原APK的assets/Assemblies/Unity.Timeline.mdl解头保留完整DLL，SHA8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d；编译后插件字节仍一致。原Animator/Timeline/粒子都由Unity原生运行；仅原CIL SceneLODEffect LOD0手工重放（缺失数精确等于此类个数，其他缺失拒收）。Particle/TrailRenderAdjuster等从原Assembly-CSharp反编译，wrapper Transform getter换原生transform访问，序列化字段及原方法逻辑保留。原Script其他类未适配则预检拒收。

原UnityFS7 revision0运行副本只补2019.4.41f1/对齐/头长度，压缩payload逐字节相同；原件HTTP/大小/CRC32/SHA全核。原源目录D:/gamelab_cache/last_war/city_dlc_20261119；本窗口cache=half_01a1f316。下载失败原件保留，勿原样重跑覆盖；本机CDN超时可派无设备AWM精确bundle下载，四文件4秒/后322文件61秒均已验证成功，勿全包重下或下新APK。

## 工具与批次顺序

KB/scripts/lw_half_scope：原总账顺序分半；lw_half_audit：后172原组件审计；lw_half_managed_probe：提原Timeline和脚本；lw_half_prepare_project：最小独立工程（禁止覆盖已存在）；lw_city_half_01a1f316/run_local.ps1：隐藏本地batch且全机仅一个batch、RAM≥3GiB/D≥5GiB，NDK偏好备份还原；当前buildSucceeded/0errors。

lw_half_stage：--preflight生成精确pending_downloads；可--skin-ids显式选后半根，原组件预检后才组批，--revision新值留历史。source_fetch.py无设备AWM下载公共精确URL→lw_half_import_sources核CRC/SHA后入本窗口cache。原生输入D:/gamelab_cache/_awm/20261119/lw_half_01a1f316_*，原输入一经job绑定不再修改。lw_half_export按原原生时序导GIF/MP4/ZIP，完整全帧union裁空白，固定镜头不逐帧追框；复用original_gif_codec固定原背景到palette255，封面≤6s/≤3MiB，长Timeline标“节选，完整周期见详情”。目视接触表后再lw_half_review_checkpoint记自验与整点事件，不能自动把未看批次标通过。

## 当前作业与设备

当前阶段：'''+args.phase+'''

首根job20261119-143616-fb13cb passed/verify=true，工具uninstall=Success且pm path阴性。R52及S21本人租约已结束；当前设备以共享lease和夜班状态owned_active_AWM_jobs为准。后续fresh devices+worker槽，不抢镜像/他人job；明确--worker mac13。--wait/queue-timeout不是设备队列参数；排队15分取消本人。DW/P&S旧租约均结束。

后续状态读DW_20261119/01a1f316_夜班/夜班状态.json及本目录manifest；整点脚本仅发已存台账，不自动研究。禁止重跑早前block/checkpoint脚本覆盖当前LW在途状态。
''',encoding='utf-8')
print(json.dumps({'self_verified_A':len(records),'phone_job':args.phone_job,'source_job':args.source_job,'manifest':str(A/'manifest.json')},ensure_ascii=False))

# Keep the takeover current even when the older template above is regenerated.
with (A/'README.md').open('a',encoding='utf-8') as f:
 f.write('''
## 当前方法修订（覆盖上文旧实现细节）

已验主宿主R6：自有Android getFilesDir内部目录，adb shell -T的shell-v2协议run-as tar/tee传原bundle及JSON，启动前逐字节回读JSON，不改外置存储权限。旧exec-in截断98691字节请求为31229字节，改shell-v2后148000字节测试全等且多批原生完成。R6据原对象路径处理同GO原无ParticleSystem的PSR：16165有3个Missing Prefab(Dummy)源残留，组件保留，只处理宿主测界/材质访问空值；原17.3秒208帧、原PS/Animator/Director计数与目视已过。证据=源审计/16165_PSR归属.json、原孤立PSR回归_两根_r6。R7已完成原生回归：模型bounds起步，跳过400~700单位巨型PS AABB初始机位，再核完整原Timeline实际像素、最多5轮固定取景；16164/16167/16201/16222四个旧失败根及16146对照已实际目视自验，原PS/Animator计数、背景、0触边/粉色、原时序均过。不是编译成功即通过，其余根仍逐款验。

设备登记按公共lease与夜班状态owned_active_AWM_jobs核：R52和S21已释放本人登记；常用Huawei8UR(owner夜班Codex01a1f316/LW后半原Timeline并行B)、P30 22X0219724008559(owner夜班Codex01a1f316/LW后半原Timeline并行F)、MateXS9H0221902005147(owner夜班Codex01a1f316/LW后半原Timeline并行I)。每批必须取uninstall=Success和viewer_present_after=false回执，结束后带ended-job/receipt释放本人登记；不动别人的当前job或镜像。

清晰取景以原完整Timeline的实际渲染像素并集估算一个固定机位距离，Euler45/0/0与FOV10不变，不逐帧追框；原Renderer/PS bounds曾让主体过小的旧批不记合格。--fit-visible-pixels显式开关，新批必须保留capture_request证据。16149清晰回归已见主体/特效完整，其它批次须各自目视。

源Trail主材质本来PPtr=0、trail材质非零且Trails.enabled时，精确绑定原对象路径允许空主材质，仍验证原trail材质；证据原Trail空材质审计.json。不得普遍忽略缺材质。原NovaDistortionCounter等未知脚本仍拒收。

GIF改用本窗口lw_half_gif_codec_01a1f316_20261119：native逐帧hold累计到百分秒，忽略百分秒量化为0的尾帧；原Timeline周期用double，避免float人为增加微秒帧。固定原背景到palette255，解码时间轴与原native量化时间轴匹配；共享original_gif_codec未改。旧小主体候选与失败输出均保留历史，不接库。

长Timeline新封面取原速中段6秒，开始秒在逐款JSON；7款开场遮挡旧封面另存封面中段精选_7款_0028，旧封面和长版/原帧SHA保持。相同key以reviewed_at最新自验版为准，不按目录枚举顺序覆盖；修封面不重复计新增A。

原组件+单导演结构可走163/172，仅是预检资格；实际原生运行/材质/边界/目视仍逐款验。结构缺口9：4 NovaDistortionCounter、1 SignalReceiver原事件未核、2 TrailRendererRestrict、2原双导演16224/16262。其余运行及清晰度问题见阻塞清单.json，不统称原资源缺。16219原luodi节点材质PPtr=0、容量50，原始Emission=false而原LOD0可开启；不是主城窗maxParticles0案例，不套零容量豁免、不造材质。

余103根2785文件171296529字节已通过原CDN大小/CRC/SHA，job20261119-162406-7a2128/verify=true。下载副本在本目录源暂存/remaining103，已导入D缓存original_cdn_retry2，勿重下/重复import。D盘余量低，runtime bundle及APK按SHA只建不可变共享hardlink；旧输入一经job绑定不改。脚本import新增--source-path接C盘源取回目录，守D≥5GiB、不装新Unity、不清理旧文件。

当前新批使用lw_half_stage --c-stage：原生输入/lw_half_01a1f316_*，原生输入/_immutable_runtime_cache按SHA不可变hardlink，D原件只读且缺源即拒收，保C≥5GiB。用awm_run_lw_owned_temp_01a1f316.py将子进程TEMP/TMP限定到原生输入/_temp，不改全局；不再用旧D_TEMP包装器。AWM verify必须显式--dir精确INPUT --no-git --json；C输入属于ADHD仓，漏旗会误扫整仓并报不规则文件。

原生receipt captured=true仍须最终原帧全帧闸门；16256预取景通过但最终485像素触边已排除，不能以job passed覆盖。lw_half_native_frame_audit只读定位，export --exclude-ids须给原因并存excluded_runs.json；保留失败目录与原帧，其他独立款可导出，不改任何原动画或特效。

R7偏小回补反例：16184/16189/16215已按01:15实录，完整区间镜头/主体尺度未明显改善，不能把“模型bounds初始化”当成一切偏小的通解；完整原PS展开仍决定全周期并集。新候选在R7回补三根_六秒裁空白_0115，固定精确3ID、ready=false：12~18/10~16/12~18秒，只裁这6秒全部原前景并集外纯背景，原前景删除0像素，完整详情/原帧保留。相对全周期裁框线性增益1.035/1.564/1.144，主要收益是高光时段与封面可辨性，不宣称完整周期已修好。旧已批版继续供接库；全周期及实际解码封面对照和回补自验见该目录README。未获leader新回执不撤小主体标签、不替换媒体，不新增A。

放行历史：00:52原48、01:15精确13、01:51精确33，累计94；精确ID及媒体SHA分别见leader验收_0052/0115/0151.json。其余60已拆为后续报审_六批10ID_0151的批04~09，实际GIF四时点接触表已逐看、ID和媒体快照已固定；不把追加总manifest当报审批次。16184/16189/16215替换候选另验，旧版及提醒保留。高光原速6秒节选不新增A，长版留详情。

## 接管决策与换批清单

表现：保原DLC、材质、Shader、Animator/Timeline/PS，选择原pass中性宿主；没有原客户端全场景/后处理证据，因此不标等价真机。取景：固定原Euler/FOV，模型bounds仅初始化，再按完整原Timeline像素拟合固定距离；不用逐帧追框或PS巨型AABB。传输：私有getFilesDir+shell-v2，只卸本人临时工具；不改手机安全权限、不碰他人job。存储：D原件不动、新运行副本及TEMP进本交付C盘，禁止清理旧缓存换空间。

换批时骨架不变：原DLL SHA/原组件计数、机位与底色、原速12fps、完整Timeline及6秒封面限制、全帧门禁。只替换本窗范围里的ID、world根、精确依赖闭包与原组件证据；先读范围/能力/历史阻塞，--revision与导出--name必须新值。新增原脚本或多导演不能靠删组件适配；需独立方法验证才扩白名单。

R8新增16199已自验、仍待leader：原SignalReceiver确在原Unity.Timeline.dll（原SHA8adadcd...不改），原m_Signals/m_Events两列表均空；仅豁免该精确源数据情形，非空事件仍拒收。旧R7诊断可出但完整捕获被宿主独立脚本名单拒绝，不能只改stager；R8对原生接收器数量、原程序集、Count/注册信号为空逐项验，实际绑定1、原138PS/6Animator/1Director、214帧17.833s，未删组件/改事件。证据见源审计/16199_SignalReceiver原绑定.json、R8_原生Signal门禁构建.json及新增16199_高光6秒_R8。该新根另缺33依赖1.5MB，已由AWM1.65s取齐并CRC/SHA导入；“原源已齐”只覆盖当时已预检根闭包，扩资格须重做preflight。预检资格现164/172，不等于全部交付；其余8结构/原脚本仍不放。既有2022.3隐藏batch编译，无新Unity，D/RAM/单batch守卫、NDK偏好还原及旧R7输入SHA均留证。该单款封面10~16秒，主体相对偏小可辨、待leader；不混入已报60固定清单、不自动加入已批94。

## 产物目录与交付裁决

根manifest是混合自验台账；网页接库取leader已批_汇总/manifest.json，原批次在leader已批48_0052及leader已批13_0115。leader验收_*.json固定精确ID与媒体SHA，任何新SHA须另验；聚合优先保留已批版，新补录在pending_media_revision及独立候选manifest。封面/完整详情/原帧按各指针取，未交不计A。

旧r1/r2微小主体候选、失败/不完整导出、被supersedes_cover替换的旧封面均为历史，不接库；文件保留不自动删。所有原生输入一经job绑定不可改，原生暂存保卸载receipt及源时序，源暂存保HTTP/CRC/SHA证据。若需重做，新增版本并实际目视，通过后才用review_checkpoint替换同key；按首次自验时间只计一次新增，不回填到原帧生成时间。
''')
