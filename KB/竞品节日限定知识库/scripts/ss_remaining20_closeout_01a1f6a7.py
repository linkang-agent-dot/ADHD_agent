"""Final bounded check/hand-over for own40: approved20 + new self-reviewed20; resume LW color gate."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
scope=read(D/'范围与进度.json');batches=scope['remaining20_review_batches'];assert len(batches)==2 and all(sha(Path(b['manifest']))==b['sha256'] for b in batches);newrows=[r for b in batches for r in read(Path(b['manifest']))['records']];approved=read(D/'leader已批20_1347/manifest.json');assert len(newrows)==20 and len(approved['records'])==20 and len(set(approved['ids'])|{r['id'] for r in newrows})==40
for b in approved['source_batches']:assert sha(Path(b['manifest']))==b['sha256']
prior=read(D/'首15报审回执.json');assert all(sha(Path(b['manifest']))==b['sha256'] for b in prior['batches'])
for r in newrows:
 assert r['qualified'] and r['qualification_scope']=='self_review_only' and not r['ready_for_gallery'] and r['leader_verdict']=='pending';assert r['cover']['duration_ms']==6000 and r['cover']['bytes']<=3*2**20
 assert r['native_night_correct_type_calls']==r['native_night_asset_requests']==r['max_foreground_edge_pixels']==r['max_exact_magenta_pixels']==0 and r['native_screen_sleep_timeout']==-1 and r['max_motion_pixels']>0 and r['native_engine_time_max_error_s']<.015
 for kind in ['cover','detail','mp4','original_frames']:
  p=Path(r[kind]['path']);assert p.is_file() and p.stat().st_size==r[kind]['bytes']
 assert sha(Path(r['cover']['path']))==r['cover']['sha256']
assert [r['id'] for r in newrows if r['warnings']]==['29200049']
jobs=read(E/'remaining_jobs.json');enc=read(E/'remaining_encode_jobs.json');native_receipts=[]
for batch in ['031','032','033','034']:
 j=jobs['jobs'][batch];assert j['released'] and j['source_input_matches'] and j['last_status']['state']=='passed' and j['last_status']['hasOutputs'];entry=enc[batch];p=E/'导出作业'/entry['job'];state=read(p/'status.json');verify=read(p/'verify.json');assert state['state']=='passed' and state['hasOutputs'] and verify['matches']
 receipt=p/'out/device_receipt.json';data=read(receipt);assert data['serial']==j['serial'] and data['package']==j['package'] and data['uninstall']=='Success' and not data['viewer_present_after'] and not data['game_client_installed'];ids=read(Path(j['input'])/'input.json')['ids'];assert {r['id'] for r in data['runs']}==set(ids) and all(r['captured'] and not r.get('error') for r in data['runs'])
 j.update(original_device_receipt_local=str(receipt),original_device_receipt_sha256=sha(receipt));native_receipts.append({'batch':batch,'native_job':j['job'],'encoder_job':entry['job'],'receipt':str(receipt),'receipt_sha256':sha(receipt),'all5_captured':True,'uninstall':'Success','source_input_matches':True})
(E/'remaining_jobs.json').write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'));own=[k for k,v in leases['devices'].items() if v.get('state')=='in_use' and '01a1f6a7' in str(v.get('current_owner'))];assert not own
for field,name in [('source_contact','余20_原生区间接触表.png'),('decoded_cover_contact','余20_封面GIF实际解码接触表.png')]:
 ims=[Image.open(read(Path(b['manifest']))[field]) for b in batches];assert ims[0].width==ims[1].width;canvas=Image.new('RGB',(ims[0].width,sum(im.height for im in ims)));y=0
 for im in ims:canvas.paste(im,(0,y));y+=im.height
 canvas.save(D/name)
summary={'at':now,'ids':[r['id'] for r in newrows],'records':newrows,'batches':batches,'self_reviewed_candidate_count':20,'new_leader_approved_count':0,'ready_for_gallery':False,'leader_verdict':'pending','max_cover_bytes':max(r['cover']['bytes'] for r in newrows),'max_cover_duration_ms':max(r['cover']['duration_ms'] for r in newrows),'native_frames':sum(r['frames'] for r in newrows),'warning_ids':['29200049'],'source_contact':str(D/'余20_原生区间接触表.png'),'decoded_cover_contact':str(D/'余20_封面GIF实际解码接触表.png'),'native_receipts':native_receipts,'all_four_media_types_local_on_E':True,'full_world_Night_equivalence':False,'original_prefab_activation_enum_PS_shader_material_unchanged':True};(D/'余20_报审汇总.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
allstatus={'at':now,'all40_ids':scope['ids'],'native_media_count':40,'approved_count':20,'new_self_review_pending_count':20,'approved_manifest':str(D/'leader已批20_1347/manifest.json'),'approved_manifest_sha256':sha(D/'leader已批20_1347/manifest.json'),'pending20_summary':str(D/'余20_报审汇总.json'),'pending20_summary_sha256':sha(D/'余20_报审汇总.json'),'website_written_by_this_window':False,'new_approval_inherited':False,'old_approved_freezes_unchanged':True};(D/'40款_状态汇总.json').write_text(json.dumps(allstatus,ensure_ascii=False,indent=2),encoding='utf-8')
lw=A/'LW角色发黑_01a1f6a7/报审_1127同帧.json';lwr=read(lw);assert sha(Path(lwr['manifest']))==lwr['manifest_sha256'];free={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']}
check={'at':now,'passed_for_submission':True,'approved20_unchanged':True,'new20_exact_ids_and_two_disjoint10':True,'all4_new_media_types_exist_and_sizes_match':True,'new_covers_SHA_fresh_match':True,'big_media_SHA_scope':'All4 media SHA checked on verified encode collection; final check rechecks frozen manifests, cover SHA and all file sizes, without repeating whole-GB hashing.','new_native_frames':summary['native_frames'],'native_receipts':native_receipts,'new_max_cover_bytes':summary['max_cover_bytes'],'all20_cover6s_le3MiB':True,'warning_ids':['29200049'],'all_new20_original_correct_calls0_requests0_edge0_magenta0':True,'own_active_device_leases':own,'free_GiB':free,'all_local_artifacts_complete':True,'remaining_unrendered_ids':[],'new20_ready_for_gallery':False,'leader_verdict':'pending','full_world_Night_equivalence':False,'LW_review_manifest':str(lw),'LW_review_packet_SHA':lwr['manifest_sha256'],'LW_verdict':lwr['leader_verdict'],'LW_bulk_started':False,'website_modified':False};(D/'余20_交付自检.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
scope.update(at=now,qualified_count=40,qualified_count_scope='own40_native_self_reviewed; approval20 + pending20',approved_count=20,remaining20_self_review_count=20,current_task_status='SS remaining20 delivered pending leader; active next LW color review',current_priority='LW three color samples; wait color approval before bulk',remaining_ids=[],remaining20_unreviewed_ids=[],remaining20_summary=str(D/'余20_报审汇总.json'),remaining20_summary_sha256=sha(D/'余20_报审汇总.json'),all40_status=str(D/'40款_状态汇总.json'),SS40_suspended=False)
for r in scope['records']:
 if r['id'] in approved['ids']:r.update(state='leader_approved_exact_frozen_version',ready=True,approved_manifest=allstatus['approved_manifest'])
 else:r.update(state='self_reviewed_pending_leader',qualified=True,ready=False,review_manifest=next(b['manifest'] for b in batches if r['id'] in b['ids']))
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
first=','.join(batches[0]['ids']);second=','.join(batches[1]['ids'])
(D/'README.md').write_text(f'''# SS 本窗40款交付入口

按最新收到leader13:47，剩余20款已完成原生录制、四类成片与逐款原帧/实际GIF自验。当前是 **原20已批＋新20待批**，不是40全部获批；全部40均有原生媒体，旧挂起已作废。本窗没有写网页。更新时间 {now}。

- [原20明确批准回执](leader已批20_1347/manifest.json)：13:47称首10+第二10全部通过、已转夜班。旧两份报审及历史续5冻结SHA不改，不重计新增或继承到新版。
- [剩余20汇总及全部媒体路径](余20_报审汇总.json) · [实际GIF接触表](余20_封面GIF实际解码接触表.png) · [原生区间接触表](余20_原生区间接触表.png) · [本轮交付自检](余20_交付自检.json) · [40款状态](40款_状态汇总.json)。
- [余20首10冻结报审](报审_余20_首10/manifest.json)：{first}。
- [余20第二10冻结报审](报审_余20_第二10/manifest.json)：{second}。

新20封面全部原速6秒、≤3MiB，最大 {summary['max_cover_bytes']} 字节；完整原区间MP4/GIF和原PNG ZIP共 {summary['native_frames']} 帧全部留 `E:/CompetitorRender/SS_01a1f6a7_20261120/导出作业/`，逐款JSON给出路径及SHA。29200049保“主体偏小·待重取景”，未截断彩色光束、不冒称高清重录；其余逐款目视记录见[视觉复核](余20_逐款视觉复核.json)。本轮ready=false、leader待审，不继承原20批准。

## 原资源与宿主范围

原20采用冻结R1/R2，新20采用独立RemainingR3。原字段26个Night：22原int.MaxValue与4原0；原Show/Hide才条件CorrectElementType，本次实际纠正调用0，原枚举和启用状态保留；恢复原Sorting Start→InitOnce→sortingLayerName，未加自动播放/强开主体。原PS/Shader/材质不改，原Sprite平面45/45、Gamma/GLES3原生播放。RuntimeLoad=true/高细节是明确预览参数，世界昼夜/低配/动态AssetManager/ILFix等价不声称恢复；任何实际原贴图请求仍拒绝，本20全部请求0。详见[技术说明](技术说明_Visibility受限原生预览.md)。

新20全部静态PPtr闭合，74原包25.76MiB；只补官方索引19个小包共1.89MB，HTTP/大小/CRC逐包通过，未下/装游戏APK。冻结宿主 `E:/CompetitorRender/SS_01a1f6a7_20261120/冻结宿主_RemainingR3/manifest.json`，APK SHA `50d9b22a3243e02d3754f02e40265b38591ffe4ffbe3cc56c9da5e9be7d584fe`，构建Succeeded/0错/exit0。源码、原字段、闭包与补源回执均在E根`来源证据`/`余20补源`，不改他窗工程。

## 设备、磁盘与接管

四个原生组/四个编码组均passed且有可取产物，逐根captured与输入verify齐。本人两台设备全部工具卸载Success/包不存在/登记released，当前占用0。最后两组不额外拉一份散PNG，直接将原作业交编码，最终完整PNG ZIP仍已落E；其原始设备回执随编码输出落地，日志归还证据另保留，不伪造原回执。D<5与E骤低期间先停新打包/大fetch，余量恢复后再续；本窗没有删除、移动旧文件，Mac原tar拉取保2倍＋256MiB峰值余量，未发生本轮ENOSPC。

最新自检磁盘GiB：{free}。旧 `ss_block_checkpoint_01a1f6a7.py`/`ss_night20_checkpoint_01a1f6a7.py`/13:47恢复认领与构建冻结脚本不得重跑覆盖当前状态。新剩余批入口 `scripts/ss_remaining20_*.py`，`remaining_jobs.json`/`remaining_encode_jobs.json`为四组作业账，冻结输入不改。

SS剩余20做完后现接回[LW角色发黑](../LW角色发黑_01a1f6a7/README.md)：16166/16216/16054的三款同机位同帧对照已放审查接触表/20261120，715帧已核，颜色回执仍pending；按指令批后才能LW批量，正式替换0。C/WOS继续挂起。分工唯一真源[共享分工](../SS_01a1f316/分工_SS_20261120.md)。
''',encoding='utf-8')
shared=A/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8-sig');shared.write_text('<!-- SS_OWN40_NATIVE_COMPLETE_01a1f6a7 -->\n01a1f6a7按13:47完成本窗余20：首10 '+first+'；第二10 '+second+'。原生/四媒体/实际GIF自验全齐，两批冻结待leader，49主体偏小保警示。本窗40=原20已批＋新20待批，不冒称全批准；原先挂起/余20未做等为历史，原分工归属不变。[当前交付入口](../SS_01a1f6a7/README.md)。工具全卸/本人设备0，不改网页、不删文件；现回LW三款颜色确认，待批再LW批量。\n\n'+old,encoding='utf-8')
report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md');old=report.read_text(encoding='utf-8-sig');report.write_text('# 当前：SS余20自验交付完成；本窗已批20＋待批20；LW三款待颜色确认\n\n'+now+'：SS_01a1f6a7/README.md为新入口；余20两批SHA '+batches[0]['sha256']+' / '+batches[1]['sha256']+'。余20_报审汇总.json SHA '+allstatus['pending20_summary_sha256']+'，共'+str(summary['native_frames'])+'原帧，原速6s封面≤3MiB、全MP4/GIF/PNG ZIP已落E，49保主体偏小警示。原20获13:47明确批准，新20仅自验待审，冻结旧稿不改。本轮四原生/四编码verify/逐款captured/卸载归还齐，设备0；D/E低余量暂停后恢复，无删文件无ENOSPC。新自检余20_交付自检.json passed_for_submission。现回LW16166/16216/16054同机位同帧三款对照，封存包SHA '+lwr['manifest_sha256']+'，leader颜色'+lwr['leader_verdict']+'、LW批量0/正式替换0。以下旧挂起/未录/磁盘阻塞为历史，当前以上述状态为准。\n\n---\n\n'+old,encoding='utf-8')
with (D/'技术说明_Visibility受限原生预览.md').open('a',encoding='utf-8') as f:f.write('\n\n## 13:47恢复余20后的最终增量\n\n当前40=原20已批＋新20自验待审，最新入口README；此前SS挂起已被13:47覆盖。余20原26 Night全为null功能引用，其中22原非法枚举由原Show/Hide条件判为Visibility；R3只在原方法内部纠正，原生实际纠正调用0，保源枚举与启用，不在Awake/Start/OnEnable插纠正。补原firstpass排序组件，source字段非空BuildingLightCustom有据，不借空构造器泛化新组件。补源19包1.89MB逐索引CRC，74包25.76MiB完整原PPtr闭包；原AnimationEvents均空。R3冻结源码/包/NDK回滚/构建回执在E冻结宿主_RemainingR3，官方独立raw19与根20分开索引，不假定旧后窗四源覆盖前窗早期根。\n\nScreen.sleepTimeout=-1只限私有工具生命周期，防Dozing中断，不改Android持久安全/系统设置。最后两组原帧直接通过AWM job输入进Node27编码，不重复拉散PNG，按原作业日志真实OWN_TOOL_RETURN和terminal/verify先归还，再随最终编码产物取得完整原设备receipt/PNG ZIP。原生job终态不能替逐根captured，编码退出0不能替每根无blocked；候选每种媒体SHA在取回时核，最终不重复GB级rehash。E余量骤低先暂停大fetch，源/成片保远端，不删文件；恢复后分批取全。\n')
with Path('C:/ADHD_agent/CodexMemory/MEMORY.md').open('a',encoding='utf-8') as f:f.write('\n- [SS本窗40原生完成、已批20＋余20待审](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f6a7/README.md)：13:47覆盖挂起；新20R3保非法枚举/原激活、原纠正实际0，恢复firstpass排序，无自动播放；19官方小包补齐74包对象闭包。两批10六秒/≤3MiB，49小主体警示，全部原MP4/GIF/PNG ZIP已在E，0设备/0删文件。末两组用原生job直交编码，不重复散PNG；日志归还+最终原receipt留证。后转LW三款同帧待颜色批准。\n')
print(json.dumps({'new20_summary':str(D/'余20_报审汇总.json'),'new20_summary_SHA':allstatus['pending20_summary_sha256'],'batches':batches,'new_native_frames':summary['native_frames'],'max_cover_bytes':summary['max_cover_bytes'],'approved_count':20,'new_pending_count':20,'active_devices':0,'free_GiB':free,'LW_verdict':lwr['leader_verdict']},ensure_ascii=False))
