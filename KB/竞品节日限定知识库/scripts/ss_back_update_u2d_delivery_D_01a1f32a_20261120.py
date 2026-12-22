"""Reconcile this window's U2D delivery and resumable state without altering frozen media manifests."""
from pathlib import Path
from datetime import datetime
import hashlib,json
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a')
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now().astimezone().isoformat();mp=B/'待凑批_U2D5新增_2225/manifest.json';m=rd(mp)
assert sha(mp)=='b518c529f4276c76288d8d07e1b2cd9f6aa842a66c3bfcae0656305100049cf9'
assert m['new_A_B_C']==[5,0,0] and not m['ready_for_gallery']
p=B/'范围与进度.json';s=rd(p);own=[r for r in s['records'] if not r.get('delegated_to')]
approved=[r for r in own if r.get('globally_approved_configuration')];pending=[r for r in own if r['qualified'] and not r['ready_for_gallery']]
unapproved=[r for r in own if not r.get('globally_approved_configuration')];remaining=[r for r in own if not r['qualified']]
assert (len(own),len(approved),len(unapproved),len(remaining),len(pending))==(97,53,44,20,27)
s.update(at=now,qualified_count=77,ready_count=50,approved_configuration_count=53,unapproved_configuration_count=44,self_reviewed_current_version_pending_count=27,self_reviewed_unapproved_configuration_count=24,pending_approved_ID_cover_updates=3,next_work='剩余未合格20；原灯2+U2D5为7款待凑10。仅5款U2D可直接录，按17:40不足10先攒，不为凑数重录已完成款。其余离线卡点见接管。',latest_u2d_delivery=str(mp))
wr(p,s)
jobs=rd(B/'作业.json');j=jobs['jobs']['own_u2d5_r14b'];j.update(native_state_at_registration='passed',native_terminal_state='passed',native_device_returned_at='2026-11-20T22:16:07+08:00',frozen_self_review_manifest=str(mp),frozen_self_review_manifest_sha256=sha(mp));wr(B/'作业.json',jobs)
p=D/'当前运行与剩余25.json';x=rd(p);x.update(at=now,self_reviewed_pending=24,ready=50,remaining=[{k:r.get(k) for k in ['id','ordinal','state','native_blocker','visual_blocker','qualification_gap']} for r in remaining],own_devices=[],build_jobs=[],native_jobs=[],encode_jobs=[],latest_terminal_native=j['native_job'],latest_terminal_encode=None,latest_terminal_local_encode=j['local_encode_run_id'],self_reviewed_current_version_pending=27,qualified_total=77,latest_u2d_delivery=str(mp),latest_u2d_delivery_sha256=sha(mp),unqualified_count=20,AWM_current_policy='17:43 Shanghai: weekdays09..21 hourly5/own1/account3; night+weekend hourly10/own2/account6; native10..20; local encode; fewer than10 wait',next_native_eligible_ids=['29200810','29200811','29201126','29201134','29201160'],next_native_submission_blocker='Only5 compatible not-yet-captured roots; need10..20, do not pad with duplicate or known failures')
wr(p,x);wr(D/'当前运行与剩余20.json',x)
p=B/'接管_续做.md';t=p.read_text(encoding='utf-8');t=t.replace('当前唯一入口 v13','当前唯一入口 v14').replace('44个未批ID＝19自验待批＋25待续','44个未批ID＝24自验待批＋20待续')
anchor='## 当前运行与立即下一步\n';assert t.count(anchor)==1
block='''## R14b原禁用U2D分支与本机编码（当前）

新增五款29200977/29200978/29200979/29201062/29201127：[待凑批U2D5](待凑批_U2D5新增_2225/manifest.json)，SHA b518c529f4276c76288d8d07e1b2cd9f6aa842a66c3bfcae0656305100049cf9。实际最终GIF四时点已看，主体完整；原速6秒封面最大2.953MiB；完整10/10/10/26.6667/10秒原PNG/GIF/MP4在D。自验累计77、当前版ready50，另27当前版待审（24未批ID＋3已批ID换封面）。本五款不继承旧宿主批准，ready=false。与原灯1327/1328合计7款，满10统一报审。

**支持边界**：保原prefab父节点inactive，恢复原U2D字段与构造缓存，原HUD SortingLayer与SortingOrder3/4逐帧核对；原64动画激活绑定无命中，原Clip事件/Mono绑定0，禁止任何主动UI回调。五根probe均原U2D2、排序4且active=False，拒绝回调0、排序Start/Update0。不移除或禁用源组件、不展示原禁用名称栏；不宣称主动UI或原游戏世界环境完整等价。卡片/详情保「原资源默认激活形态·原禁用名称栏未展示，原UI主动功能未还原」。

方法源：KB/scripts/ss_back_u2d_inactive_original_01a1f32a.cs、ss_back_sorting_order_original_01a1f32a.cs；原ARM64和常量见D/U2D14/原构造与常量证据.json，完整原证据SHA在冻结semantic-source.json。R14首试134725-42ce4e因缺两个原SortingOrder脚本真失败，原输入/失败回执保留，不算成片；R14b补原方法后APK7617785d871aa358b1b981d55b5fc9bc2ffa090e3e65d10ad9521ad7d3fc1a9b，warm构建exit0/errors0且NDK还原。该已有缓存warm启动需D≥6GiB，冷构建仍7GiB，RAM≥3GiB/私有batch最多1。

R14b原生job20261120-141133-822fd7 passed＋原输入verify一致，DBY工具真实卸载Success，22:16:07已归还；本机编码run=local_own_u2d5_r14b不是AWM job。D/导出作业/local_own_u2d5_r14b/local_process.json记录exit0、源回执、环境及冻结输入SHA；本机Python3.14.2/NumPy2.4.2/Pillow12.1.0、ffmpeg2线程，无新远端编码。复用入口KB/scripts/ss_back_local_encode_u2d_01a1f32a_20261120.py；严格freezer分支只核原生AWM、单独核本机回执，不拿本机run查AWM。

**当前0手机/0构建/0原生/0编码在途。** 剩余可复用R14b的五根29200810/29200811/29201126/29201134/29201160尚未录，需原Night逐项门禁，不能视为已合格。按新限流不够10先攒，不填失败根或重录已完成款凑数。

**现行AWM（17:43原文已读）**：上海工作日09–21每窗每小时≤5/并发窗1账号3，21–次09及周末全天≤10/并发窗2账号6；真机每作业10–20不同款、不足10先攒；编码本机；mac13不新设备镜像会话，独立workspace允许。单款真失败2次停报，不自动重试/不强杀在途。22–23目前1原生job、设备平均计划5款，该job在22:18收到17:40前已录完；此后没有新提交。原文D:/CompetitorRender/LWLight_01a1f6a7_20261120/AWM限流_1710/leader_1743_原文.md；本窗提交器已加10–20、上海分时小时量/并发与失败次数门禁。整点报实际总job数/设备平均计划不同ID数，无device时平均不适用。

'''
assert '## R14b原禁用U2D分支' not in t;t=t.replace(anchor,block+anchor)
t=t.replace('U2D10原父inactive且64激活绑定无命中，但原构造/生命周期完整性仍待恢复/裁定，未默认批准。','R14b已恢复U2D原禁用分支的构造/字段/排序并原生验证五根；只支持原禁用分支，主动UI生命周期仍不支持，不泛放其他根。')
start=t.index('## 精确待续25（全部未合格）');end=t.index('## 历史与复用',start)
groups=[('U2D五根可复用，尚未录（攒足10再提交）',['29200810','29200811','29201126','29201134','29201160']),('动态未定：832/690待原Night与Shader机制穷尽；1110–1112无官方索引精确匹配',['29200832','29200690','29201110','29201111','29201112']),('原MeshBinder/事件Type1方法未还原',['29200848','29200849']),('源空Mesh材质槽，待SS精确准入，不继承LW特定根批准',['29200964','29201053','29201292']),('原PlaySound主动方法尚未还原',['29201233']),('R13主光对照仍显示不合格',['29201336','29201387','29201564']),('原生已过但零容差紧窗后主体仍小，不合格',['29201386'])]
assert sorted(sum((ids for _,ids in groups),[]))==sorted(r['id'] for r in remaining)
t=t[:start]+'## 精确待续20（全部未合格）\n\n'+''.join('- '+reason+'：'+','.join(ids)+'。\n' for reason,ids in groups)+'\n单款卡>30分钟记待续，先推进可交者。当前D约5.56GiB/C约5.31GiB（22:30采样），不足warm构建6GiB；任一盘<5GiB停大产物报leader，不删挪。冷构建7GiB不变。\n\n'+t[end:];p.write_text(t,encoding='utf-8')
p=B/'README.md';t=p.read_text(encoding='utf-8').replace('19自验待批+25待续','24自验待批+20待续');t+='\n新增U2D5已自验冻结、ready=false；当前总自验77，原灯2+U2D5共7待凑10。原生/本机编码均已完成，设备归还。现行AWM上海分时：白天5/1/3、夜周末10/2/6；真机10–20/本机编码，详见接管v14。\n';p.write_text(t,encoding='utf-8')
p=B.parent/'接管_续做.md';t=p.read_text(encoding='utf-8');old='SS最新归属、72自验待批/25待续、R13在途与接管统一读';assert t.count(old)==1;t=t.replace(old,'SS历史责任97：自验77、当前版本ready50、未批ID44（24自验待批/20待续）；原生/编码无在途。方法与接管统一读');p.write_text(t,encoding='utf-8')
print(json.dumps(dict(qualified=77,ready=50,unqualified=20,unapproved_IDs=44,current_versions_pending=27,new_A_B_C=[5,0,0],handoff=str(B/'接管_续做.md')),ensure_ascii=False))
