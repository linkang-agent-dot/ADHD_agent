"""Keep cold-start entries accurate; media/approval authority remains per-item JSON."""
import json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
scope=json.loads((STAGE/'LW_前半_范围与进度.json').read_text(encoding='utf-8-sig'))
status=f"已批{scope['done_configurations']}配置/{scope['done_appearances']}外观；另自验待批{scope['staged_pending_configuration_count']}配置/{scope['staged_pending_appearance_count']}外观；未交{scope['not_staged_configuration_count']}配置。"
if scope.get('delegation'):
    status=f"本窗已批{scope['done_configurations']}配置/{scope['done_appearances']}外观；另自验待批{scope['staged_pending_configuration_count']}配置/{scope['staged_pending_appearance_count']}外观；保留未交{scope['retained_unstaged_count']}配置；另已转交50条，后续状态由接收窗总账维护。"
host_proof=json.loads((ROOT/'scripts/lw_timeline_front_01a1f32a/source_origins.json').read_text(encoding='utf-8-sig'))
host_revision=host_proof.get('current_revision','unknown');host_verified=host_proof.get('current_revision_render_verified',False)
now=datetime.now().astimezone().isoformat()
nova_reuse=(STAGE/'Nova原链复用_LW已批_LZ接管_20261120.md').read_text(encoding='utf-8')
retained_issue_notes=(STAGE/'LW_当前剩余问题_模块说明.md').read_text(encoding='utf-8')
closeout_path=STAGE/'收口_20261120_0824.md';closeout_notes=closeout_path.read_text(encoding='utf-8') if closeout_path.exists() else ''
boundary=scope['last_boundary'];other_boundary=scope['first_other_boundary']
sort_alignment_note=f'''### 总账排序、原分界与当前游标

- **排序唯一依据**：[第4轮冻结总账](主城判定总账_第4轮.json) 的 records 原始插入顺序；筛 Last War、has_dynamic=是且有第4轮原源审计，排除344清单外的旧16002。不要按ID/名称重排，也不要删除已完成项后重新编号。冻结总账SHA `{scope['source_ledger_sha256']}`；完整序号和key见[范围与进度JSON](LW_前半_范围与进度.json)。
- **原前半1～172**归本窗：首条10007神秘蘑菇；第{boundary['ordinal']}条为 `{boundary['key']}`，{boundary['id']} {boundary['name']}。
- **原后半173～344**归01a1f316：第{other_boundary['ordinal']}条从{other_boundary['id']}开始，交付 `LW_后半_01a1f316/`。边界按序号和精确key对齐，不凭ID数值猜范围。
- **最新游标**：本窗自留{scope.get('retained_execution_count',scope['count'])}配置，已批{scope['done_configurations']}配置/{scope['done_appearances']}外观，未交{scope['retained_unstaged_count']}、待审{scope['staged_pending_configuration_count']}；游标为{scope['retained_current_cursor']['id'] if scope.get('retained_current_cursor') else '无，全部已交并收口'}。04:08又转出的50个非连续ID仍属于对方，精确清单见下一节，不能把它们重新算成本窗余量。
- **常规报审口径（leader11-19 23:25）**：不逐款报审；凑满10款，统一一个manifest＋一张接触表报一次。后续已获明确批准的收尾批次保留，不拆开重复报审。10011火鸡花车已获批，纸屑触底warning按原验收结论保留，不为消除旗标删原特效。

'''
delegation=scope.get('delegation');delegation_note=''
if delegation:
    transferred='、'.join(delegation['ids']);retained='、'.join(scope['retained_unstaged_ids']);retained_cursor=scope['retained_current_cursor']['id'] if scope.get('retained_current_cursor') else '无，全部已交'
    delegation_note=f'''### 04:08最新分工：后50条已转交

leader指定执行接收者 `{delegation['owner']}`；按原总账顺序从当时未交78条取后50条，已交待审14条不重复转交。冻结清单与逐款原资源/既有作业/质量缺口见 [转交后50精确清单](LW_前半_转交后50_0408.json)。

**转交精确ID（50）**：{transferred}。

**本窗当前游标 `{retained_cursor}`；前段未交{scope['retained_unstaged_count']}条**{('：'+retained) if retained else '，已收口待命'}。已批和待批仍由本窗报审；原前172总量保留作溯源口径，本窗当前执行范围122条。

**在途交接**：Q/R/S共13条全部落在转交50内，作业 `20261119-200329-56765f` / `20261119-200405-595b0b` / `20261119-200500-be5784` 已先行提交。本窗仅负责等原作业终态、fetch/verify、卸载回执核验与归还租约，再交原PNG/输入/回执；新窗从导出GIF及自验继续，禁止重复租机录制。具体位置见在途JSON和转交清单。

04:13已完成上述交接准备：[Q/R/S原帧交接](LW_转交50_QRS原帧交接_0413.json) 包含9成功/4失败、逐款输入与原PNG/时间记录、三个verify匹配回执；三台工具卸载、租约归还。原V14准确代码及构建证据已冻结 [V14来源快照](原宿主_v14-before-mixed-0417/manifest.json)，APK在原不可变输入内保留；接收窗口必须归档这个V14来源，不能以其当前宿主源码替原APK补证。

'''
active_path=STAGE/'LW_前半_在途作业.json'
active=json.loads(active_path.read_text(encoding='utf-8-sig')) if active_path.exists() else {}
pending='、'.join(scope['staged_pending_ids'])
third=json.loads((STAGE/'LastWar_第三批10配置10外观/manifest.json').read_text(encoding='utf-8-sig'))
third_status='leader02:01已通过、ready=true；10008/16019标主体偏小·待重取景' if third.get('ready_for_gallery') else '待leader明确验收'
approved_batches=[]
for p in sorted(STAGE.glob('LastWar_*/manifest.json')):
    m=json.loads(p.read_text(encoding='utf-8-sig'))
    count=sum(bool(r.get('ready_for_gallery')) for r in m['records'])
    if count:approved_batches.append(f"[{p.parent.name}]({p.parent.name}/manifest.json)"+(f"（仅{count}/{m['configuration_count']}已批）" if not m.get('ready_for_gallery') else ''))
approved_batch_links='；'.join(approved_batches)
body=f'''## 当前执行状态（{now}）

{sort_alignment_note}{delegation_note}{status} 数量以 [范围与进度JSON](LW_前半_范围与进度.json) 的实际逐款manifest为准；“自验”和“leader通过”分开，不按源条数/作业passed虚增GIF。

{closeout_notes}

- 原始分工前半1～172，末16145 MOP；04:08再分工以上方精确转交清单优先。原后半173～344从16146起归01a1f316。严格按第4轮总账原插入顺序过滤，源总账SHA `6c30e6d89ff519eb2493c09c5521f8ba290b1c3baae61630d088c7b1c7a8b1c8`。不碰后半工程/job/网页。
- FINAL已批：首批10配置6外观 [manifest](manifest_LW原DLC首批10条_修订.json)；后续已批：{approved_batch_links or '无'}。逐款ready=true及明确leader回执才可接库，10011不重复计。
- 自验待批ID：{pending or '无'}。第三批10配置10外观 [manifest](LastWar_第三批10配置10外观/manifest.json)：{third_status}。本次快照中的待批数以上述总账为准。16016/17/19收束形态较小、原展开完整，warning已入JSON；不可自动沿用其他批放行。
- 10017月夜狼魂、10018冰封龙堡旧R1未过：前者爆发环边界不足，后者最大触边帧125确实切到龙翼尖，不把3像素归为小粒子。R2用原速、同角度、padding2.5、1024×1536重录，AWM `20261119-172004-b761d2`，01:25:11已卸工具归还R52。16109原Timeline20秒通过原作业 `20261119-173040-8a2127`，01:33:46已归还R52；均已随第三批获leader02:01通过。
- 在途登记（{active.get('at','尚未登记')}）：{active.get('summary',scope.get('current_work','请查作业JSON'))}。详见 [在途作业](LW_前半_在途作业.json)；这是时间快照，接管须现查AWM和租约，不据文档抢机。
- 阻塞总账：[逐款阻塞清单](LW_前半_阻塞清单.json)。10019空主材质原maxParticles=0证据解决门控，但原Default `idle` 长2秒、全采样time=0且playing=false，禁止强播假通过；16013 Default未绑定。旧16001/16007/16018及新失败款保留完整probe，不把首条取景错误当唯一原因；16043另有原组件计数不匹配。16083原Smoke05/Smoke主材质PPtr0但maxParticles10/emission=true/trail=false，不能套trail-only/zero-capacity门控，未放行。

### 当前可复用链与限制

**05:25新增已定口径（同类不用再问）**：允许按原组件方法触发原资源已命名的片段，**优先idle，其次show，act仅在前两者没有时用**；不改片段、不拼接、不造动作。详情和卡片必须标 **「原片段手动触发展示·非地图默认自动循环」**。10019源m_PlayAutomatically=0、16013源Default与m_Clip为空，转走其原idle；不得把这类手动展示冒称原Default自动播放。权威派送 `CodexDispatch/delivered/01a1f32a-4bea-7b42-981d-5548556a8442__1120-052527__queued1120-0525.md`，原字段证据 night/10019_original_simple_fields.json、16013_original_simple_fields.json。此前“原Default不推进/不绑定”仅是旧自动路径的缺口，不是禁止播放原已命名片段。

经验入口 [LastWar夜班原资源方法链](LastWar夜班原资源方法链.md)。**当前代码宿主 `{host_revision}`，当前版原机验证标记 `{host_verified}`**；准确逐款验证范围看 source_origins.json 的 current_revision_verified_captures，不据编译成功声称原机通过。当前工作：{scope.get('current_work','见在途作业')}。

**按原结构选路**：原自动Simple/Timeline保持原默认与启用状态；非自动命名片段按05:25已批口径展示；原Default确实全空的16015/16030已于07:45通过，只保原空绑定、选择原启用自动主Timeline，不强播空Default或原禁用的第二Director。原SimpleTimelinePlayer则恢复管理器自己的自动首条与时钟，不能套单Director Loop假设，当前10022的具体G5问题见下方模块说明。来源程序集、Shader、帧时钟和每次真实原机验证范围取逐款原证据及 source_origins.json，不按同一ID继承新版本资格。原Unity.Timeline.dll SHA `8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d`。独立工程 `D:/CompetitorRender/LWCity_20261119`，包 `com.tap4fun.lwcityoriginal`。中性原通道预览，不冒称原客户端全环境等价。

**已批经验**：V23原Nova扭曲链已获06:44与07:45精确批准，完整方法见下方原Nova复用节；10015根相对机位已于06:44获批。10019距离200的完整原手动idle已于07:45获批，旧距离100越边版不合格。16011完整尾段7帧稀疏过渡随14.433秒原区间保留并于07:45获批；不能用逐帧最小前景硬门槛删原过渡。小主体及手动展示标签仍保留。原Nova清屏64像素无模型校准是RGB85/98/112，不得拿旧85/97/111硬码误判整屏越边；校准仅切预览相机cullingMask后恢复，源像素不重染。R1整文件包装、V20空像、V24旧越边版保留为失败历史，不能覆盖已批新版本。

用 `export_lw_city_runtime_support.py --skin-ids ...` → `stage_lw_particle_batch.py --revision 新唯一值 --skin-ids ... --timeline` 或原Simple参数 → 必要时隐藏batch编译 → 同revision `--attach-apk` → AWM → `export_lw_particle_batch.py` → 看首中末及 `inspect_lw_native_edges.py` 的最大越边原帧 → `review_lw_simple_capture.py` → `update_lw_front_progress.py`。Nova新增 `--restore-nova-distortion`，根里有原Simple还须 `--restore-simple-animation`；R2容器与原Counter类已编入V23，不要在新批重复编译。源码改版前必须先审完/归档在途旧APK成品；旧review脚本会校验归档源码，不能用新宿主替旧作业补假来源。

原依赖本机CDN超时，直接 `lw_source_fetch_retry.py --ids ... --revision ...` 生成仅失败文件的无设备AWM输入，复用固化source_fetch；fetch+verify后同脚本 `--import-dir ... --job ...` 验size/CRC/SHA导入。实测353文件25.8MB用49秒，作业 `20261119-174055-57198b` 源指纹匹配且已全部导入。保留残包/失败回执，不删/覆盖失败证据，不下新游戏APK。

设备优先已验证SDK≤32的空闲且登记released设备。Android14 S21/Fold遇兼容弹窗；APK实际target35已核，不乱归因低target。Fold确认尝试未成功，相关 `lw_owned_compat*.py` 为失败诊断历史，不是成功配方；未关他人镜像/改安全设置，旧Fold作业已取消并由AWM卸工具，00:30归还；S21亦已归还。当前是否占用以租约JSON和本窗job新鲜回执为准。

磁盘D约5GiB，任何新渲染前现查；D<5GiB立即按授权 `python -X utf8 C:/ADHD_agent/KB/方法论/tools/disk_cleanup.py auto --execute`，只清可直接删档。02:18已查E是本机固定NTFS、余59.5GiB，新重型输入/原帧留档改本窗专属 `E:/CompetitorRender/LWFront_01a1f32a_20261119/`，既有C/D文件不搬不删。stager `--output-root E专属/原AWM输入`（attach同路径）；fetch到E专属/原AWM作业，export可用 `--archive-root E专属/原帧留档`。成品GIF/MP4/逐款JSON/接触表仍写C指定暂存，原帧ZIP实际E路径及SHA入JSON；登记同步用 `--native-dir E原作业/out`。child TEMP仍D，不改全局TEMP。RAM≥3GiB、全机最多1个Unity batch，隐藏-nographics；不碰共享Unity/主仓。每小时按视觉核验JSON.at分桶，取回时间不算合格时间。每满10用 `collect_lw_review_batch.py --ids 精确10个` 合manifest/接触表；放行用 `apply_lw_explicit_batch_acceptance.py`，不得审批同源manifest内不在10个ID里的候选。

{retained_issue_notes}

{nova_reuse}

以下为原源索引与早期取源说明；渲染现状、FINAL/待审/废弃边界一律以上文和逐款JSON为准。

'''
p=STAGE/'接管_续做.md';old=p.read_text(encoding='utf-8');tail=old[old.index('责任：'):];p.write_text('# A 主城接管：从这里续做\n\n'+body+tail,encoding='utf-8')
p=STAGE/'README.md';old=p.read_text(encoding='utf-8');idx=old.index('**最新LA封面入口：');p.write_text('# A主城交付暂存（2026-11-19夜班延续）\n\n'+status+'\n\n[唯一接管入口](接管_续做.md)｜[最新源方法](LastWar夜班原资源方法链.md)｜[已批第二批](LastWar_第二批10配置7外观/manifest.json)。网页唯一写者仍01a1ef08。\n\n'+old[idx:],encoding='utf-8')
print(json.dumps({'status':status,'handoff':str(STAGE/'接管_续做.md'),'at':now},ensure_ascii=False))
