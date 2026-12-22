"""One-page construction handover mandated by leader01:03; does not edit website."""
import json,hashlib
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');C=A/'SS_01a1f6a7';Q=D/'技术15_收口_0103';assert not Q.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s=rd(D/'状态.json');approved=set(s['leader_approved_ids']);ids=s['construction_ids'];assert len(approved)==5 and len(ids)==len(set(ids))==10 and approved.isdisjoint(ids) and approved|set(ids)==set(s['ids'])
data={
'29200052':('施工中·原动画事件未恢复','原世界Ticker及Stronghold事件链未闭合。','原方法证据/余10_原方法精简入口.json'),
'29200076':('施工中·原昼夜资源加载未恢复','原Night命名Sprite加载/配置映射未闭合；静态依赖齐不代表动态加载已还原。','只读准备/76_闭包真实Sprite查名.json'),
'29200227':('施工中·原组件待验证','R15默认材质保存/递归排序候选已备，未实机；显式材质替换等原分支未恢复。','待合批/29200227_R15/候选与待合批.json'),
'29200494':('施工中·原粒子材质空槽','vfx_huaban有原null槽，未证该槽全区间无几何；不填材质。','只读准备/原空材质三根_完整PS与Renderer.json'),
'29200598':('施工中·原动画事件未恢复','原世界Ticker/城市音乐事件链未闭合；不强播idle。','原方法证据/余10_原方法精简入口.json'),
'29200600':('施工中·原动画事件未恢复','原世界Ticker/城市音乐事件链未闭合；0粒子不等于已有合格静图。','原方法证据/余10_原方法精简入口.json'),
'29200643':('施工中·原GPU动画未恢复','原Binder/命名Night加载未闭合，原IsPlayAutomatic=0；不改为自动播放。','只读准备/643_真实原外部脚本.json'),
'29200713':('施工中·原粒子材质空槽','原null主槽与有效拖尾并存，主几何全区间零尺寸未证；不补主材质/删拖尾。','只读准备/原空材质三根_完整PS与Renderer.json'),
'29200940':('施工中·原资源主材质缺失','尾单280ff4诊断在原lizi002主槽null阻断，0成片；Mesh=4、None=5误判已更正。','940单款尾单_失败与枚举更正/失败与更正回执.json'),
'29201288':('施工中·原主体启用条件未恢复','原主体001/002禁用、003为阴影，原外部启用条件未证；旧烟雾无主体不收。','只读准备/1288_原主体与绑定真实路径.json')}
assert set(data)==set(ids);now=datetime.now().astimezone().isoformat();records=[]
for sid in ids:
 label,reason,rel=data[sid];p=D/rel;assert p.is_file();records.append(dict(id=sid,key='State_of_Survival-skin-'+sid,display_status=label,reason=reason,evidence_path=str(p),evidence_sha256=sha(p),qualified=False,ready_for_gallery=False,show_construction=True,suspended_by_leader=True,retry_allowed=False,owner='01a1f6a7'))
Q.mkdir();md=Q/'施工中清单_一页.md';lines=['# SS技术15：施工中清单（10款）','',f'依据：leader 2026-11-21 01:03收口指令。更新：{now}。下列精确ID供夜班显示施工中，停止重试；不补假材质、不强开主体。','',
'|精确ID|夜班显示标签|原因|证据路径|','|---|---|---|---|']
for r in records:lines.append('|'+r['id']+'|'+r['display_status']+'|'+r['reason']+'|[证据]('+Path(r['evidence_path']).as_posix()+')|')
lines.extend(['','**排除已批5款**：29200526、29200597、29201669、29200647、29200648，保留已批媒体与日间默认形态标签，不能改标施工中。已批入口：[冻结批准映射]('+ (D/'leader已批_技术15首5_0023/approved_manifest.json').as_posix()+')。','',
'当前为5已批＋10施工中，非15均合格。本窗未修改网页；夜班实际显示/上线回执尚待返回。940工具已卸载归还，其余未追加原生作业；227候选仅留续做，不计新增。原20/SS40历史成品不重开。'])
md.write_text('\n'.join(lines)+'\n',encoding='utf-8')
manifest=dict(at=now,authority='leader2026-11-21 01:03：技术15收口，940指定施工中·原资源主材质缺失，不再重试',workline_closed=True,all15_qualified=False,total=15,approved_count=5,approved_ids=sorted(approved),construction_count=10,records=records,one_page=str(md),one_page_sha256=sha(md),approved_manifest=str(D/'leader已批_技术15首5_0023/approved_manifest.json'),approved_manifest_sha256=sha(D/'leader已批_技术15首5_0023/approved_manifest.json'),website_modified=False,night_display_applied_by_this_window=False,night_display_receipt_received=False,new_AWM_jobs=0,new_encoding_runs=0,new_media=0)
p=Q/'夜班施工中映射.json';p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
for r in s['records']:
 if r['id'] in data:r.update(status=data[r['id']][0],display_status=data[r['id']][0],suspended_by_leader=True,retry_allowed=False,closure_evidence=str(p))
s.update(at=now,workline_closed=True,closeout_authority='leader01:03',closeout_manifest=str(p),closeout_manifest_sha256=sha(p),all15_qualified=False,ETA='技术15按leader01:03收口：5已批+10施工中，不再耗机重试；夜班显示待其回执')
(D/'状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');(C/'技术15_施工中_夜班指针.json').write_text(json.dumps(dict(at=now,one_page=str(md),manifest=str(p),manifest_sha256=sha(p),approved_ids=sorted(approved),construction_ids=ids,website_modified=False),ensure_ascii=False,indent=2),encoding='utf-8')
note='<!-- TECH15_FINAL_CLOSEOUT_0103 -->\n# 技术15按leader01:03收口：5已批、10施工中\n\n夜班只处理[一页施工中清单]('+md.as_posix()+')中的10精确ID；940指定标签「施工中·原资源主材质缺失」。[夜班机器映射]('+p.as_posix()+')含逐款原因/证据SHA，排除已批5，不改原成品。本窗不改网页，不再重试；227本机候选保留但未原生。不再续做下方历史待合批/混合3提案。已向主城窗询问余13可分部分，未收到精确让渡不认领。\n\n'
for target in [D/'README.md',C/'README.md',C/'技术15_接管_当前.md',A/'SS_01a1f316/分工_SS_20261120.md']:
 t=target.read_text(encoding='utf-8-sig');assert '<!-- TECH15_FINAL_CLOSEOUT_0103 -->' not in t;target.write_text(note+t,encoding='utf-8')
print(json.dumps(dict(one_page=str(md),manifest=str(p),manifest_sha256=sha(p),approved=5,construction=10,website_modified=False),ensure_ascii=False))
