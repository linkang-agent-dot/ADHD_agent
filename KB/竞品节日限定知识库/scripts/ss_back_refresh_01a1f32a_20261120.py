"""Refresh own111 source/media states and a cold-start handoff; no frozen review rewrite."""
import collections,hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=D/'范围与进度.json';scope=read(p);assert scope['count']==111;byid={r['id']:r for r in scope['records']};audit=read(D/'后半原prefab动态审计.json');jobs=read(D/'作业.json')
for r in audit['records']:
 own=byid[r['id']];own.update(has_dynamic=r['has_dynamic'],dynamic_evidence=r.get('dynamic_evidence'),dynamic_unknown_reason=r.get('unknown_reason'),original_source_path=r.get('source_path'),original_source_sha256=r.get('source_sha256'),dynamic_audit=str(D/'后半原prefab动态审计.json'),original_script_classes=sorted({s.get('class') or 'external_unresolved' for s in r.get('original_attached_scripts',[])}))
 if r.get('original_attached_scripts') and not own['qualified']:own['state']='original_script_semantics_required'
 if r['has_dynamic'] is None and not own['qualified']:own['state']='dynamic_undetermined_with_source_reason'
for group,t in jobs['jobs'].items():
 t['business_owner']='01a1f32a' if set(t['ids'])&set(byid) else '01a1f316';t['own_scope_ids']=[sid for sid in t['ids'] if sid in byid]
 if not t.get('encode_job'):continue
 mf=E/'导出作业'/t['encode_job']/'out/manifest.json'
 if not mf.is_file():continue
 m=read(mf)
 for rec in m['records']:
  sid=rec['id']
  if sid not in byid:continue
  own=byid[sid];own.update(native_job=t['native_job'],encode_job=t['encode_job'],worker_candidate_manifest=str(mf))
  if not own['qualified']:own['state']='encoded_candidate_visual_review_pending'
 for rec in m['blocked']:
  if rec['id'] not in byid:continue
  own=byid[rec['id']]
  if not own['qualified']:own.update(state='blocked_native_or_clock_diagnostic',original_diagnostic=rec,native_job=t['native_job'],encode_job=t['encode_job'])
for review in D.glob('自验选择_*.json'):
 for sid,reason in read(review).get('rejected_visual_ids',{}).items():
  if sid in byid and not byid[sid]['qualified']:byid[sid].update(state='blocked_visual_reframe_or_source_audit',visual_blocker=reason)
script_plan=read(E/'脚本8/取源计划.json')
for sid in script_plan['selected_ids']:
 if not byid[sid]['qualified']:byid[sid].update(state='original_nexgen_runtime_restoration_and_host_build',script_source_plan=str(E/'脚本8/取源计划.json'))
at=datetime.now().astimezone().isoformat();scope.update(at=at,qualified_count=sum(r['qualified'] for r in scope['records']),ready_count=sum(r['ready_for_gallery'] for r in scope['records']),dynamic_summary={'dynamic':audit['dynamic'],'static':audit['static'],'unknown':audit['unknown']},state_counts=dict(collections.Counter(r['state'] for r in scope['records'])),next_work='Eight pure original Particle/SimpleVisualEffect roots: source closure ready185 whole bundles237.2MiB, own asset-free NexgenR1 host building; no media qualification yet.');p.write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');(D/'作业.json').write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
handoff=f'''# SS后半续做唯一入口（01a1f32a）

当前有效范围111条：leader08:59裁定于09:20到达，覆盖最初148认领。原37在途全部归LZ01a1f316；本窗只做[范围与进度](范围与进度.json)的111 records，原序游标158/29200810。共享精确分工见[分工](../SS_01a1f316/分工_SS_20261120.md)。

## 现在做什么

有效范围自验累计{scope['qualified_count']}，ready={scope['ready_count']}，均待leader；已报两批精确10，来源/实际GIF解码接触表/原区间接触表见[首批](报审_111首批10款_0923/manifest.json)和[第二批](报审_111第二批10款_0934/manifest.json)。封面原速6秒≤3MiB，完整原生记录区间GIF/MP4/PNG ZIP在E，不宣称所有随机粒子严格回相。小主体按逐款标签。

当前正在恢复8根原Nexgen脚本链：{','.join(script_plan['selected_ids'])}。只带原ParticleVisualEffect或SimpleVisualEffect，不混Night/U2D/事件/灯光组件。21缺依赖10.371MiB已由AWM源作业20261120-014154-b84e4e下载并原CRC/输入匹配通过；取源计划与对象闭包在 `E:/CompetitorRender/SSBack_01a1f32a_20261120/脚本8/`，185 whole bundles、237.196MiB、全部PPtr闭合，所有原Mono逐根与scene数量相等，无脚本删除。

独立asset-free宿主 `E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNexgenR1/`，启动器同父 `build_ss_nexgen_r1.ps1`。本轮09:47:53启动batchmode/nographics，空闲内存11.05GiB/其它batch=0，编译输出和guard在outputs。当前需读取 `android-process-result.json`、`build-result.json` 和APK真实落盘，0错误/exit0才能继续；不要重复开Unity进程，不改在途代码。当前没有本窗在途手机，003重试已卸载归还。

## 原方法恢复要点

原SS1.27.200的C++/Cpp2IL证据位于 `D:/gamelab_cache/State_of_Survival/source_trace_20261117/`，原libil2cpp.so及native/native_methods.json。原程序集名 `Kingsgroup.NexgenDragonFramework.Runtime`，namespace NexgenDragon，和LW版本不可混。完整方法/字段映射见本宿主outputs/semantic-source.json及 `E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/Night与排序_原ARM64.txt` / 原调用链JSON。

恢复的是原Android PlayerCore路径；EditorCore明确拒绝，不宣称编辑器等价。VisualEffect原构造默认duration=-1/speed=1/offset与rotation=zero/scale=one/布尔false；没有Awake/Start/OnEnable，不新增自动Play。原Particle.InitOnce只在API调用时建立PlayerCore、空列表时GetComponentsInChildren(true,list)；IsPlaying不调用InitOnce。原Core.Play逐PS Simulate(simulateStartTime,false,true)+Play(false)，Stop(false)，SetLooping按传参，**Simulate与SetSpeed读取effect.speed，不能凭函数名改用dt/传入speed**。原Simple五个void API本来就是RET，IsPlaying返回true；这两个事实已核原指令，不是造空实现。

新宿主只在严格请求expectedScripts身份与数量相等、缺脚本0时容许这两种原类型；其余脚本仍拒绝。原V4 45/45正交、Gamma/GLES3/15原排序层、原Shader/PS/Animator/材质及机位/时间不改。尚未录制/验收这8根，不凭宿主恢复或编译通过计新增。下一步：编译成功→按原根profile/clip/有限PS计算区间→制作8根新输入及expectedScripts→fresh设备/槽+租约→原生诊断/录制→编码/实际解码自验；不要删原组件或静默替材质过关。

## 判定与分家

[原prefab动态审计](后半原prefab动态审计.json)已逐条覆盖111：106有动态、0已证静态、5未确定。未定29200832/29200690只有NightElement.Visibility+Sprite，原Night有Show/Hide/动态环境分支，仍需核原方法和材质UV后才可判静；[Night两根原字段](Night两根原字段.json)含精确源SHA/字段，不猜。29201110/111/112的原世界键当前G/R官方索引0命中，不换近似皮肤。六个先前缺根已官方补取575625B，回执[六根官方补源](六根官方补源回执.json)。其余按state_counts与逐款原诊断继续，Night/U2D/质量控制器/事件绑定未恢复前不造空脚本。

37 native候选（本窗111内）已全部走原v4录制/编码，20自验已报；2候选29201516/29200992仍未交，先保留。原native/clock/material失败和视觉退回均在逐款范围账，不能把job passed算合格。原002/004和003重试业务归LZ，见[回划回执](37在途归还LZ_裁定0859_0920.json)；历史09:12首10冻结SHA不变但已撤出本窗计数，别重复记账。003换机job20261120-011407-b6aec1源录成9/10，out/receipt.json uninstall Success、pm不存在，R52N91BQZ0X已09:23:30归还；原帧交LZ，不再本窗编码。

## 工具与边界

可复用脚本在KB/scripts，前缀ss_back_、后缀01a1f32a_20261120：jobs（取回/分工/编码准备）、freeze（显式10条实际自验冻结）、source_audit（只读原根动态判定）、native_methods（原ARM64证据）、script8_plan/assemble、prepare_nexgen_host、refresh。awm辅助入口ss_back_awm仅允许自有E目录，TEMP/TMP子进程留D。旧awm_run_d_temp不接受SSBack目录，别再调用。

不改别人303进度/源码/工程/已发作业；只共享分工文件可写。网页只夜班01a1ef08。所有大媒体/新源/帧在E，C只JSON/接触表。D<5GiB停渲染跑已授权disk_cleanup auto；不要自行删文件。原SS已批首10及v4路径见../SS_01a1f316/README.md。整点报本小时A/B/C及交付路径；当前scope状态计数：{json.dumps(scope['state_counts'],ensure_ascii=False)}。
'''
(D/'接管_续做.md').write_text(handoff,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n当前仅111条，LZ保留37条跳过。[续做唯一入口](接管_续做.md)含最新进度、原方法链、阻塞分家、工具与下一步。逐款状态见[范围与进度](范围与进度.json)，精确边界见[共享分工](../SS_01a1f316/分工_SS_20261120.md)。\n',encoding='utf-8');print(json.dumps({'qualified':scope['qualified_count'],'source':scope['dynamic_summary'],'states':scope['state_counts'],'handoff':str(D/'接管_续做.md')},ensure_ascii=False))
