"""Bounded delivery check and cold-start entry for the assigned20; no capture or approval."""
import hashlib,json,shutil,subprocess
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7'
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
SID='01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.now().astimezone().isoformat()
t=read(D/'20款_报审汇总.json');s=read(D/'范围与进度.json')
assert len(t['records'])==len(set(t['ids']))==20 and set(t['ids'])==set(s['active_ids'])
assert set(t['batches'][0]['ids']).isdisjoint(t['batches'][1]['ids'])
assert all(sha(Path(b['manifest']))==b['sha256'] for b in t['batches']+[t['historical_partial5']])
assert t['gallery_ready_count']==0 and not t['gallery_updated'] and not t['ready_for_gallery']
media=[]
for r in t['records']:
 assert r['qualified'] and not r['ready_for_gallery'] and r['leader_verdict']=='pending'
 assert r['cover']['duration_ms']==6000 and r['cover']['bytes']<=3*2**20
 assert r['max_foreground_edge_pixels']==r['max_exact_magenta_pixels']==r['native_night_asset_requests']==0 and r['max_motion_pixels']>0
 for kind in ['cover','detail','mp4','original_frames']:
  p=Path(r[kind]['path']);assert p.is_file() and p.stat().st_size==r[kind]['bytes']
  if kind=='cover':assert sha(p)==r[kind]['sha256']
 media.append({'id':r['id'],'four_media_exist_and_sizes_match':True,'cover_SHA_fresh_match':True})
assert set(t['small_subject_warning_ids'])=={'29200824','29200879','29200689','29201159','29200861'}
z=next(r for r in t['records'] if r['id']=='29200687')['native_original_zero_size_slot_checks']
assert sum(x['totalLiveParticlesChecked'] for x in z)==252 and all(x['maxCurrentSize']==0 for x in z)
registries={}
for name in ['jobs.json','one_jobs.json']:
 jobs=read(E/name)['jobs'];assert all(j['released'] for j in jobs.values())
 registries[name]={k:{'job':j['job'],'released':j['released'],'state':j.get('last_status',{}).get('state')} for k,j in jobs.items()}
final_jobs=[]
for job in ['20261120-050350-8436ef','20261120-051045-1921ff','20261120-053050-4f8e0f']:
 p=E/'导出作业'/job;status=read(p/'status.json');assert status['state']=='passed' and status['hasOutputs']
 final_jobs.append({'job':job,'status':str(p/'status.json'),'verify':str(p/'verify.json')})
leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))
mine=[k for k,v in leases['devices'].items() if v.get('state')=='in_use' and '01a1f6a7' in str(v.get('current_owner'))]
assert not mine
devices=subprocess.run(['C:/Users/linkang/AppData/Local/awm/bin/awm.exe','devices'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30)
assert devices.returncode==0
(E/'设备回执/20款交付_devices.txt').write_text(devices.stdout,encoding='utf-8')
own_jobs={j['job'] for x in registries.values() for j in x.values()}
assert not any(job in devices.stdout for job in own_jobs)
lw=read(A/'LW角色发黑_01a1f6a7/报审_三款对照.json')
assert sha(Path(lw['source_frozen_sample_manifest']))==lw['source_frozen_sample_manifest_sha256']
check={'at':now,'passed':True,'scope':'20 native self-reviewed review candidates, not leader acceptance','ids':t['ids'],'self_reviewed_candidate_count':20,'gallery_ready_count':0,'summary_manifest_sha256':sha(D/'20款_报审汇总.json'),'batches':t['batches'],'historical_partial5_unchanged':True,'media':media,'big_media_SHA_scope':'Already bound and checked at each frozen batch; this closeout rechecks presence/size, covers SHA and frozen manifest SHA only.','max_cover_bytes':t['max_cover_bytes'],'native_frames':t['native_frame_count'],'small_subject_warning_ids':t['small_subject_warning_ids'],'687_zero_size_live_checks':252,'registries':registries,'final_encode_jobs':final_jobs,'own_active_device_leases':mine,'awm_devices_snapshot':str(E/'设备回执/20款交付_devices.txt'),'free_GiB':{drive:round(shutil.disk_usage(drive+':/').free/2**30,2) for drive in ['C','D','E']},'full_Night_runtime_restored':False,'world_daynight_equivalence_claimed':False,'LW_verdict':lw['leader_verdict'],'LW_replacements':lw['qualified_replacement_count']}
(D/'交付自检.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
first=','.join(t['batches'][0]['ids']);second=','.join(t['batches'][1]['ids'])
(D/'README.md').write_text(f'''# SS 让渡 Night20 交付入口

指定20根已完成原DLC原生录制、原帧及实际GIF目视，自验候选20，正式已批0、ready=false、未改图库。交付时间 {now}。原prefab启用状态与原Shader/材质/PS保留；本宿主仅恢复已审type0高细节Visibility分支，完整世界昼夜、低配、ILFix环境未闭合，须连同宿主范围报审。

- [20款汇总及全部媒体路径](20款_报审汇总.json) · [实际封面GIF接触表](20款封面GIF实际解码接触表.png) · [原生区间接触表](20款原生区间接触表.png) · [交付自检](交付自检.json)
- [首10冻结清单](报审_原prefab状态_首10/manifest.json)：{first}。
- [第二10冻结清单](报审_原prefab状态_第二10/manifest.json)：{second}。包含原续5＋新增尾5，累计20，不计成25。原续5冻结清单保留历史、SHA未变。

封面全部原速6秒、≤3MiB，最大 {t['max_cover_bytes']} 字节；全区间MP4/GIF和原PNG共 {t['native_frame_count']} 帧留详情。大文件在 `E:/CompetitorRender/SS_01a1f6a7_20261120/`，逐款记录给出绝对路径及四媒体SHA。小主体警示保留：29200824、29200879、29200689、29201159、29200861。687另选原7–13秒圣诞老人飞行段，仅封面变更，原自动封面及其他三媒体保留。

技术接管看[受限Visibility方法与边界](技术说明_Visibility受限原生预览.md)。R1用于19根，R2用于687；R2只修正原零面积Billboard主片的验证：3个实例、2条路径、252次真实存活粒子检查均尺寸0，原尾迹材质有效。不补材质、不换Shader、不篡改粒子。任一实际动态AssetManager加载、非空动画引用、未支持Night类型或非零尺寸空槽均拒绝。

本人原生工具已卸载、全部登记释放，交付时本人设备0占用。旧001失败和002退出0但无归档的远端磁盘事故原回执保留；最终媒体来自原15根回收＋补录尾5，不以旧job退出码证明20成功。远端空间恢复由外部完成，本窗未删文件。旧阻塞报告、候选回收目录、续5均为历史；不得运行旧 `ss_block_checkpoint_01a1f6a7.py` 或 `ss_night20_checkpoint_01a1f6a7.py` 覆盖当前状态。

分工以[共享分工](../SS_01a1f316/分工_SS_20261120.md)最新口径为准；本窗仍持40未批归属，本次完成其中后窗让渡20，另前窗20后排。接回[LW角色发黑三款](../LW角色发黑_01a1f6a7/README.md)：16166/16216/16054已交同机位同周期旧新对照，颜色确认pending，批量和正式替换均0；遵循11:03“先确认颜色再批量”。WOS/C继续挂起。不操作网页，不重计新增外观。
''',encoding='utf-8')
tech=D/'技术说明_Visibility受限原生预览.md'
with tech.open('a',encoding='utf-8') as f:f.write('''

## 20款交付后的接管增量

本批已全部实际原生及GIF复核，最新20款/两批10/自检均从README进入。上文探针后“其他18根仍须验证”描述的是当时阶段，现已验证，但世界昼夜等价仍不成立。共享归属总数按共享分工最新已批/未批分账；不能相加下文历史173与最新已批30。

R1冻结宿主 `E:/CompetitorRender/SS_01a1f6a7_20261120/冻结宿主_VisibilityR1/manifest.json`，APK SHA 29e4c48b3069970f8d65bd6132708db5c754d4c85c7f92612cf934ceab4dee5e。R2同根`冻结宿主_VisibilityR2/manifest.json`，APK SHA 9f9fb86a69c9945a2ebb410dcf78eaa47f58871291682540dc918ecd11f19590。687原NULL主材质＋原有效尾迹材质＋恒零主片尺寸按精确路径/槽位核验：GetParticles/GetCurrentSize3D逐accepted帧真实存活检查，252次全0，尾迹保原有效材质。新根必须重新审原序列化和真实尺寸，不得白名单泛化或改成补材质。证据`来源证据/29200687_全部原空槽核验.json`及R2冻结native-verified目录。

最终原生记录`one_jobs.json`，原始批`jobs.json`；15根回收指针`recovered_parts.json`；最终后处理作业050350-8436ef/051045-1921ff/053050-4f8e0f，目录名含完整20261120前缀。旧批passed但无artifact不是完成；逐根captured、原帧数量、可取outputs与verify均应核。远端手机tar拉回同时有设备tar、Mac解包和AWM输出spool，提交/拉取前按实际tar至少2倍＋256MiB验余量；不靠XZ节省峰值。输入/认领/冻结构建脚本只执行一次，新增根另建私有工程、包名与冻结输入，不覆盖hardlink旧APK，不复制Library。
''')
claim=A/'SS_01a1f316/分工_SS_20261120.md';old=claim.read_text(encoding='utf-8-sig');marker='<!-- DELIVERY_NIGHT20_01a1f6a7_FINAL -->'
assert marker not in old
claim.write_text(marker+'\n01a1f6a7已交指定后窗Night20，两批各10：首批 '+first+'；第二批 '+second+'。原生/实际GIF自验20，ready=false、leader/宿主待审、图库0，完整世界昼夜未恢复；原续5包含于第二10不重计。本窗40归属不变，另前窗20后排，接回LW颜色确认。入口[SS20](../SS_01a1f6a7/README.md)及[20汇总](../SS_01a1f6a7/20款_报审汇总.json)。总账沿用下方最新153+91+40+已批30=314；旧173+91+40+10仅历史。\n\n'+old,encoding='utf-8')
handover=A/'接管_续做.md'
with handover.open('a',encoding='utf-8') as f:f.write('''

## 11-20 SS 让渡Night20受限原生预览交付（01a1f6a7）

入口[SS20](SS_01a1f6a7/README.md)：两批10、20原生自验候选、0已批，原PNG/MP4及6秒封面留E盘。原type0/高细节Visibility按ARM64恢复状态、Refresh、Show/Hide、Unload，330原引用动画/灯/贴图字段全null才允许；任何真实AssetManager请求拒绝。不删组件、不强开原inactive，不宣称完整世界昼夜或低配/热更等价。R1用于19根，687的R2仅验证原零面积Billboard主片和有效原尾迹；252次存活粒子尺寸0，未补材质。冻结宿主/精确来源/方法/复用皮与骨均在入口技术说明；新ID需重新审计，不能直接改白名单扩批。小主体5款保警示，687原7–13秒高光仅封面另选。首10与历史续5冻结SHA不改，续5已包含第二10，不重计。旧磁盘失败作业保留；最终逐根来源回收/补录齐全，所有本人设备已卸工具释放。此交付完成后接回LW三款颜色确认，未获批准不批量替换。
''')
report=Path('C:/ADHD_agent/CodexDispatch/reports')/(SID+'.md')
report.write_text('# 当前：SS指定20已交候选；LW等待三款颜色确认\n\n'+now+'：SS20两批10均完成原生与实际GIF自验；冻结入口 `'+str(D/'README.md')+'`，第二10 SHA '+t['batches'][1]['sha256']+'，20汇总 SHA '+check['summary_manifest_sha256']+'。原续5已含于第二10，候选累计20/ready0/图库0；原prefab状态受限type0预览，完整世界昼夜未恢复。5款小主体警示保留。交付自检passed，设备0占用，旧15回收及尾5补录证据齐，未删文件。\n\n下一步LW：16166/16216/16054三款旧新对照已交，当前报审仍pending，正式替换0、批量0；按11:03先颜色确认再扩批。其他SS前窗20后排、C/WOS挂起。以下为历史进展，不覆盖本条。\n\n---\n\n'+report.read_text(encoding='utf-8-sig'),encoding='utf-8')
memory=Path('C:/ADHD_agent/CodexMemory/MEMORY.md')
with memory.open('a',encoding='utf-8') as f:f.write('\n- [SS让渡Night20受限原生预览交付](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f6a7/README.md)：20候选/0已批，两批10冻结，续5不重计；type0高细节Visibility范围受限，687零面积主片252活粒子核验保原尾迹，不补材质；世界昼夜/低配未闭合。旧Mac ENOSPC退出0非完整，原15回收＋尾5补录留证，设备0。之后LW三款颜色pending不扩批。\n')
print(json.dumps({'passed':True,'count':20,'native_frames':t['native_frame_count'],'second10':t['batches'][1],'summary_SHA':check['summary_manifest_sha256'],'free_GiB':check['free_GiB'],'LW_verdict':lw['leader_verdict']},ensure_ascii=False))
