"""Persist exact15 dispositions and cold-start handover without changing approved media."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');C=A/'SS_01a1f6a7'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
causes={
'29200052':('原世界Ticker/Stronghold事件未恢复','原PlayCityAnimation.OnEnable→GameFacade.AddTicker、Tick→Animator.Play/Random.Range；另StrongholdAnimEvent与原gun事件。冻结R14b无这些原类，不能删组件或加空类。',['原方法证据/余10_原方法精简入口.json']),
'29200076':('原Night动态字符串Sprite加载未恢复','静态PPtr已补齐，但原Night要加载light_open/close命名Sprite；闭包29原Sprite中未见这两个精确名。ResConfigToolProvider.GetAssetDataBundleName→原AssetManager/配置别名仍断，不置RuntimeLoad=false绕过。',['只读准备/76_闭包真实Sprite查名.json']),
'29200227':('原递归排序/SharedMaterialSaver世界初始化未恢复','原递归排序Start/InitOnce和SharedMaterialSaver.Init/RestoreMaterials/ReplaceMaterial语义已定位；不在现役R14b受限原类集合，不用空shim假装原脚本恢复。',['原方法证据/余10_原方法精简入口.json']),
'29200494':('原PS多材质空槽的真实使用边界未闭合','vfx_huaban原3槽[有效,null,有效]，renderMode=Billboard、trails=false、每秒5粒子；现役宿主按全部sharedMaterials校验会拦null。不能据此断言原源坏，也未证明中间槽全程无几何，不填材质/删槽。',['只读准备/原空材质三根_完整PS与Renderer.json']),
'29200598':('原世界Ticker/音乐事件未恢复','原PlayCityAnimation启用时注册世界Ticker；原isRandomTime=true/min15/max30；PlayCityMusic_Event注册事件并走SoundManager。不能强播idle或删原音乐事件组件。',['原方法证据/余10_原方法精简入口.json']),
'29200600':('原世界Ticker/音乐事件未恢复','原PlayCityAnimation与PlayCityMusic_Event活跃，现役R14b无其原类。0粒子不等于静态已证；未取得新原生画面，不能冒充静图合格。',['原方法证据/余10_原方法精简入口.json']),
'29200643':('原GPU动画Binder/命名Night加载未恢复','已把external_unresolved精确解为NexgenDragon.MeshAnimControllerForAnimation；同根SkinEvtAnimBinder原IsPlayAutomatic=0/DefaultAnimClipName空/idle_GPU。原Night还有命名Sprite；不能改自动播放来出主体。',['只读准备/643_真实原外部脚本.json','原方法证据/余10_原方法精简入口.json']),
'29200713':('原零尺寸主粒子/有效拖尾的材质边界未闭合','两个空主材质PS原Emission=false；另vfx_tex_ljw_0914_03主槽null/第二槽有效，trails=true、原startSize=0且有1粒子burst。尚未证明动画全区间主几何为零；不把有效拖尾删掉、不补主材质，未重试旧失败条件。',['只读准备/原空材质三根_完整PS与Renderer.json']),
'29201288':('原主体001/002外部启用条件未恢复','原主体001/002禁用，003阴影启用；已按原Animator路径CRC核对全部GameObject激活绑定，没有指向主体001/002。旧leader拒绝烟雾无主体仍有效，不能强开主体或靠换机位重录。',['只读准备/1288_原主体与绑定真实路径.json','只读准备/1288_原动画激活分支核对.json'])}
state=rd(D/'状态.json');matrix=[]
for r in state['records']:
 sid=r['id']
 if sid not in causes:continue
 title,reason,paths=causes[sid];evidence=[]
 for n in paths:
  p=D/n;assert p.is_file();evidence.append(dict(path=str(p),sha256=sha(p)))
 entry=dict(id=sid,status='施工中·待续',blocker=title,reason=reason,original_source=r['original_record']['source_file'],original_source_sha256=r['original_record']['source_sha256'],static_PPtr_closure_resolved=True,evidence=evidence,source_resources_declared_missing=False,original_source_bytes_changed=False,new_native_job_submitted=False,qualified=False,ready_for_gallery=False,per_skin_budget_minutes=30,stopped_at=now,stop_reason='原生必要分支未闭合，按冲刺先交已可辨5款，未等待失败空跑；不冒称本款已耗满30min',same_condition_failures_not_reset=True)
 matrix.append(entry);r.update(status=entry['status'],blocker=title,reason=reason,evidence=evidence,investigation_checkpoint_at=now,qualified=False,ready_for_gallery=False)
for r in state['records']:
 if r['id']=='29200940':r.update(status='待合批·不足10不提交',prepared_input=str(D/'待合批/29200940_R14b'),prepared_evidence=str(D/'待合批/29200940_R14b/来源与待合批.json'),qualified=False,ready_for_gallery=False)
assert len(matrix)==9;assert len(state['self_visual_qualified_ids'])+len(matrix)+1==15
state.update(at=now,construction_ids=[r['id'] for r in matrix],waiting_batch_ids=['29200940'],current_AWM_active_jobs=[],AWM_this_hour=dict(all_jobs=2,device_jobs=1,artifact_collection_jobs=1,average_planned_skins_per_device_job=10,encoding_jobs=0),ETA='9原世界/材质/激活分支无可靠ETA；940等真实合批组或leader尾单例外；5已交审',task_complete=False)
(D/'状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
report=dict(at=now,records=matrix,count=9,source_PPtr_closure=str(D/'余10原源闭包/十根原对象引用闭包.json'),source_PPtr_closure_sha256=sha(D/'余10原源闭包/十根原对象引用闭包.json'),original_source_resource_missing_not_asserted=True)
(D/'施工中9_原源与续做入口.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# SS技术15 · 当前接管入口','',f'更新时间：{now}。目标：原源主体可辨即交；静态有实际原帧才交静图，不伪造。','',
'已自验交审5：29200526、29200597、29201669、29200647、29200648；leader尚待批，未上线。先看 `交付暂存/技术15_首5_20261121/README.md` 和实际GIF接触表。新媒体未获精确上线回执，原帧不得清。',
'','待合批1：29200940。32完整原包、20秒原请求已备于 `待合批/29200940_R14b/`；原3个null材质PS都是renderModeNone且无拖尾，R14b按无渲染器保原数据，区别旧V8条件。LZ和主城均确认没有稳定未录组可凑10；已报leader请求尾单例外或真未录组，未提交。',
'','施工中9如下；详证见 `施工中9_原源与续做入口.json`。全15静态PPtr已闭合，不代表字符串资源加载/原世界事件链已闭合。这里没有把卡点写成“缺原源”，没有重置旧失败次数。','',
'|ID|具体断点/续做入口|','|---|---|']
lines.extend('|'+r['id']+'|'+r['reason']+'|' for r in matrix)
lines.extend(['','原方法ARM64、真实调用目标在 `原方法证据/余10_原方法精简入口.json`；完整84方法在同目录txt。Cpp2IL存根不当方法体。643原外部类身份、1288激活绑定、PS原完整字段分别留只读准备目录。',
'','可复用方法：原精确洋红像素不自动等于错误材质。首5的526/597/1669保9/24/1个原像素，原Shader/材质运行检查和原色不改，再看实际GIF排除大块错材质面；此结论只限本5，不泛放其他洋红根。647/648仅原禁用U2D及原排序支路，不能泛称原UI或世界昼夜恢复。',
'','首批原生producer `20261120-160216-40420b` / APK不变R14b，原收集pattern误写out导致0输出；已用同workspace `20261120-161427-c1c1a9` 仅补收out/**，3530文件，无重录/无编码/无租设备。receipt卸载Success且viewer不存在。补收来源JSON与原producer完整输入SHA都保留。主城5由主城窗后处理，不计本窗新增。今后output必须out/**。',
'','本小时AWM总2=1device(10款)+1补收，远程encode0；本窗当前0在途、无租机空跑。新大产物全D，D<5GiB停止；E原源只读。不清GIF/MP4/manifest/逐款JSON/接触表/原bundle/宿主；本批原帧未上线不清。',
'','后续入口：先处理leader首5审查与940合批裁定；9原链按逐款30min上限恢复已指明的真实方法/材质/启用条件，有新条件再安排原生合批，不盲重试。原SS40已批上线，LW150替换+3方法样本+16023保原已收口，不重开历史任务。'])
(D/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(C/'技术15_接管_当前.md').write_text('# SS技术15接管\n\n原22:00正式认领不变。5自验已交审、1原生输入待合批、9施工中；不是15全部完成。\n\n唯一入口：[当前接管说明](D:/CompetitorRender/SSHard15_01a1f6a7_20261120/README.md)；[首5报审指针](技术15_首5_报审.json)。\n\n其余证据与精确ID见D入口和状态.json。原SS40已批上线不重做；以下21:28未分工为历史，已被22:00正式技术15覆盖。\n',encoding='utf-8')
p=C/'README.md';s=p.read_text(encoding='utf-8-sig');marker='<!-- TECH15_CURRENT_01a1f6a7 -->';assert marker not in s
p.write_text(marker+'\n# 当前：22:00技术15攻坚\n\n5款自验已交审（526/597/1669/647/648），940待合批，另9施工中；未获新批准、不声称上线。[精确ID、原源断点及续做入口](技术15_接管_当前.md)。本次联合原生10包含主城5，不重复计新增；2job含1原帧补收、0远程编码。下方21:28“无新认领”等是被新派单覆盖的历史。\n\n'+s,encoding='utf-8')
p=A/'SS_01a1f316/分工_SS_20261120.md';s=p.read_text(encoding='utf-8-sig');marker='<!-- TECH15_PROGRESS_01a1f6a7_0028 -->';assert marker not in s;pos=s.index('<!-- CLAIM_TECH15_2200_01a1f6a7 -->')
note=marker+'\n01a1f6a7技术15进展：自验交审5=29200526/29200597/29201669/29200647/29200648（leader待批）；待合批1=29200940；施工中9=29200052/29200076/29200227/29200494/29200598/29200600/29200643/29200713/29201288。归属15不变，LZ不回收。原生联合10含主城5不重复计；当前0在途。唯一入口D:/CompetitorRender/SSHard15_01a1f6a7_20261120/README.md。\n\n';p.write_text(s[:pos]+note+s[pos:],encoding='utf-8')
print(json.dumps(dict(reviewed=5,waiting_batch=1,construction=9,task_complete=False,readme=str(D/'README.md'),disk={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in 'CDE'}),ensure_ascii=False))
