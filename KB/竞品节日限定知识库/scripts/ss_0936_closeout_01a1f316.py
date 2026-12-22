"""Persist cancellation, exact acceptance scope and the next safe retake boundary."""
import json,hashlib,subprocess
from pathlib import Path
from datetime import datetime
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';D=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
at=datetime.now().astimezone().isoformat();awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');job='20261120-130213-f2e6dc'
status=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));log=subprocess.check_output([awm,'logs',job,'--tail','30'],encoding='utf-8')
assert status['state']=='cancelled' and 'collected 0 output file(s)' in log and 'device cleanup: nothing to undo' in log
receipt=D/'任务回执/0936重取景_验证码取消_2106.json';assert not receipt.exists()
write(receipt,{'at':at,'job':status,'log':log,'ids':['29201248','29201659'],'frames':0,'new_qualified_A_B_C':[0,0,0],'original_sources_modified':False,'uninstall_success_claimed':False,'return_evidence':'cancelled; backend device cleanup: nothing to undo','next':'Do not resubmit the2-root frozen input. Stage a new10-20-root owned batch only when enough legitimate unresolved candidates exist; skip LEM captcha device.','input':str(D/'原生输入/ss_small0936_v5_D_2103')})
regfile=A/'批量原生作业.json';reg=read(regfile);task=reg['jobs']['SR936'];assert task['native_job']==job
task.update(native_state='cancelled',released=True,frame_count=0,qualified=False,blocker='Own tool installation hit security captcha before recording; original2-root input held by10-20-root batch rule.',return_evidence={'receipt':str(receipt),'receipt_sha256':hashlib.sha256(receipt.read_bytes()).hexdigest(),'backend':'device cleanup: nothing to undo','uninstall_success_claimed':False});write(regfile,reg)
compat=D/'设备兼容性.json';c=read(compat);entry=c.setdefault('XNC0224425002837',{});entry.update(render_preflight_hold=True,hold_reason='Own renderer install encountered security captcha; no bypass or reuse of stale install session',hold_evidence=str(receipt));write(compat,c)
scope=current_scope();progress=read(A/'本窗当前_范围与进度.json');assert len(scope['completed'])==80 and len(scope['active'])==143 and progress['self_verified_count']==108 and progress['remaining_count']==35
validate_ids(['29201248','29201659']);negative=[]
for sid in ['29201660','29201420','29201189']:
 try:validate_ids([sid])
 except AssertionError:negative.append(sid)
 else:raise AssertionError(('approved or transferred incorrectly allowed',sid))
text=(A/'方法与接管_当前.md').read_text(encoding='utf-8-sig')
text=text.replace('当前为原三批30＋协作窗精确40，共70；','当前80：原三批30＋协作窗40＋09:36本窗4放行＋主城原版本6补闭合；')
text=text.replace('本窗147、主城97，另已批70，共314','本窗143、主城91，另已批80，共314').replace('本窗115自验待leader、32未通过','本窗108自验待leader、35未通过').replace('后余14；','后余10；')
marker='\n## 09:36精确验收与重取景入口\n'
assert marker not in text
text+=marker+'\n放行29201660/29200909/29200911/29200963；911保主体偏小标签。退回29201248/29201659/29201668/29201669。主城已批29201420/29201337/29201528/29201146/29201061/29201064只绑定其原批准版本，不重复生产。旧3条不合格自验事件撤回，累计341；审批/归属新增为0。正式回执见leader已批_批003四款_0936补达与leader已批_主城六款_0936补达。\n\n1248/1659原22.3667秒、12fps、45/45参数及资源保留，仅复用V5像素取景1536²，输入在D盘原生输入/ss_small0936_v5_D_2103。job '+job+'因LEM自有工具安装验证码取消，零输出，后端仅证明nothing to undo，不冒称实际卸载。其两款输入禁止重投：共享17:43规则device每job10–20款，不足10先攒；新批要重新查共享分工、已批闭集、时段并发及设备。原submit入口已加批量硬拦；LEM本会话挂起。1668此前V5像素取景768仍小，1669仍有洋红；不重复同条件，不继承ready。\n\n交付新鲜复核_2055.json记录已批80中66条原帧ZIP在原路径不存在，本窗待审另5条ZIP缺口；GIF/MP4均可用。这里只证明路径缺口，原因/是否迁移未证，已报leader请来源窗核对。清理执行时的保留回执不能代替当前文件可用性。\n'
(A/'方法与接管_当前.md').write_text(text,encoding='utf-8')
(A/'leader已批_汇总/README.md').write_text('# SS已批80：精确版本入口\n\n原三批30＋协作窗40＋09:36本窗4放行＋主城已批6补闭合，共80。以本目录manifest绑定的原媒体版本为准；同ID其他本地版本不继承ready。29200911保「主体偏小·待重取景」。协作40仅按其leader13:50日间默认形态准入，不泛放其他根。历史70/50/30汇总均保留，批准不新增A/B/C。\n\n已批不代表文件永远可用：最新交付新鲜复核_2055.json发现66条原帧ZIP原路径当前不存在，展示GIF/MP4存在；原因与迁移未证，已报leader。\n',encoding='utf-8')
p=A/'分工_SS_20261120.md';shared=p.read_text(encoding='utf-8-sig');tag='<!-- LZ_LEADER0936_APPLIED_2106 -->';assert tag not in shared
p.write_text(tag+'\n01a1f316按09:36补达验收更新：闭集80，LZ未批143=108待审+35未过，主城未批91，共314；精确批准/退回/重复版本见方法与接管_当前.md及正式已批清单。1248/1659像素取景1536的2款job '+job+'因安装验证码取消，零帧；无本窗新在途，不重投不足10的输入，后续遵守17:43 device每job10–20款规则。1668/1669仍未通过。其他窗口认领及bulk004接回不动，审批/取消新增A/B/C=0，撤回3旧事件后累计341。\n\n'+shared,encoding='utf-8')
write(D/'任务回执/0936收口边界自检_2106.json',{'at':at,'global_completed':80,'own_scope':143,'own_pending':108,'own_unqualified':35,'main_scope':91,'sum':314,'negative_scope_ids_rejected':negative,'cancelled_job':job,'new_A_B_C':[0,0,0],'shared_doc_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'receipt':str(receipt),'web_modified':False})
print(json.dumps({'global_completed':80,'own_pending':108,'own_unqualified':35,'cancelled_job':job,'receipt':str(receipt),'scope_negative_checks':negative},ensure_ascii=False))
