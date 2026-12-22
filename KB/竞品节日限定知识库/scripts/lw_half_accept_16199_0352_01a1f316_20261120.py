"""Record only the newly approved16199, retaining frozen prior review manifests."""
import hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path
from lw_half_acceptance_registry_01a1f316 import apply_acceptance,export_accepted,audit_exports,MEDIA
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';C=A/'新增16199_高光6秒_R8'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if (C/'放行自检_0352.json').is_file():
 assert read(C/'放行自检_0352.json')['result']=='PASS';print('ALREADY_APPLIED_AND_VERIFIED');raise SystemExit(0)
existing=(A/'leader验收_0352.json').exists()
master=read(A/'manifest.json');assert master['leader_accepted_count']==(155 if existing else 154) and master['configuration_count']==158
if existing:
 restored=read(A/'源审计/0352_冻结报审恢复.json');assert restored['applied'] and restored['exact_sealed_SHA_match']
frozen={}
for p in [*A.glob('*/manifest.json'),*A.glob('*/*/manifest.json')]:
 m=read(p)
 if m.get('review_batch_frozen') or m.get('sealed_at'):frozen[str(p)]=sha(p)
assert frozen
before={r['id']:{k:r[k]['sha256'] for k in MEDIA} for r in master['records']};now=datetime.now().astimezone().isoformat()
write(A/'源审计/0352_批准收尾冻结指纹.json',{'at':now,'phase':'resume after original sealed SHA restoration' if existing else 'before approval','frozen':frozen})
if not existing:subprocess.run([sys.executable,'-X','utf8',str(R/'scripts/lw_half_leader_acceptance_01a1f316_20261120.py'),'--approve-at','2026-11-20T03:52:00+08:00','--expected-count','1','--ids','16199','--authority','用户本轮转发leader linkang-25 03:52：38中37早已放行上线，新增仅16199救回放行，后半合计155/172；转WOS，不重复计算既有37，也不批准其余回补候选。'],check=True,capture_output=True,encoding='utf-8')
master=read(A/'manifest.json');assert master['leader_accepted_count']==155 and master['leader_final_release_pending']==3
for row in master['records']:
 assert all(row[k]['sha256']==before[row['id']][k] for k in MEDIA),'Approval must not change any media'
 if row['id']!='16199':continue
 assert row['ready_for_gallery'] and row['leader_verdict']=='passed'
 row['display_label']='主体相对偏小'
 row['display_warnings']=list(dict.fromkeys(v.replace('·待leader确认','') for v in row.get('display_warnings',[])))
 if 'self_visual_notes' in row:row['self_visual_notes_at_review']=row.pop('self_visual_notes')
 row['leader_visual_notes']='leader03:52已放行；原主体与原Timeline可辨，主体相对偏小提醒保留'
 active=row
write(A/'manifest.json',master);apply_acceptance([active]);export_accepted(master);audit=audit_exports(master)
for p in (A/'leader已批1_0352/manifest.json',):
 m=read(p);assert [r['id'] for r in m['records']]==['16199'];m.update(records=[active],ready_for_gallery=True,leader_verdict='passed',acceptance_receipt=str(A/'leader验收_0352.json'));write(p,m)
 item=p.parent/'逐款JSON/16199.json'
 if item.is_file():write(item,active)
assert all(sha(Path(p))==digest for p,digest in frozen.items()),'Frozen submissions must remain byte-identical'
result={'at':now,'result':'PASS','ids':['16199'],'ready_for_gallery':True,'leader_approved_total':155,'self_verified_total':158,'other_new_candidates_pending':['16176','16203','16274'],'all_media_hashes_unchanged':True,'frozen_manifests_unchanged':frozen,'new_A_B_C':[0,0,0],'website_modified':False}
write(C/'放行自检_0352.json',result)
old_readme=C/'README_0352前.md';assert not old_readme.exists();old_readme.write_bytes((C/'README.md').read_bytes())
(C/'README.md').write_text('''# 16199：leader03:52已放行

精确ID：[16199]，正式接库清单ready=true。此为原154之外唯一新增获批配置，后半累计155/172；此前37已批不重计，放行本身新增A/B/C=0/0/0。当前接库取../leader已批1_0352/manifest.json或../leader已批_汇总/manifest.json；本目录manifest.json保持原冻结报审状态，历史pending不代表当前未获批。回执../leader验收_0352.json，机器检查放行自检_0352.json。主体相对偏小提醒保留，其他三根新回补候选没有自动获批。

原生SignalReceiver来自原Unity.Timeline.dll，原信号/反应两列表为空；R8原生绑定1、原程序集与0注册信号逐项核。没有删除组件/改事件；原138PS/6Animator/1Director/143LOD，完整原Timeline17.833秒214帧。job20261119-192729-0e40ba源verify通过、工具已卸载归还。

封面原速10~16秒节选6秒，2,002,977B；仅裁选段全部原前景并集外背景，前景删除0，完整GIF/原生MP4/PNG ZIP仍保留。所有媒体SHA不变；历史38清单及原六批已按原封存SHA复核/恢复，恢复记录见../源审计/0352_冻结报审恢复.json。16199单独冻结原件的恢复依据为原38封存记录和原字段，并无独立旧文件SHA，未冒称该项有旧SHA证明。早期待审描述见README_0352前.md，当前是否已批以正式接库清单和03:52回执为准。中性原资源宿主预览，不声称原客户端全环境等价。

最新工作已转WOS，见../../WOS_01a1f316/README.md与manifest.json。10根重新取回仍60B，官方旧patch/split未闭合同版本CDN/原根依赖，0合格已报阻塞，不重复空壳下载。其余偏小根按02:57留以后，无在途设备/渲染、网页未改。
''',encoding='utf-8')
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);phase='03:52仅16199新增放行，原154+1=155已批；其他三根回补仍待验/留以后，不再同参数重录；WOS官方索引探针0合格源阻塞已交证据，设备/渲染0，网页未改'
state.update(checkpoint_at=now,leader_accepted_count=155,phase=phase,owned_active_AWM_jobs=[]);state['current_files']['LW_16199_approved']=str(A/'leader已批1_0352/manifest.json');state['next_steps']=['WOS缺匹配版本CDN/完整原索引及有效原根，依据交付README补输入；不重复取空壳','其他偏小根和未批回补候选留以后，不再同参数重录；只有夜班写网页'];write(state_path,state)
progress=read(A/'后半进度.json');progress.update(at=now,leader_accepted_count=155,leader_pending=3,phase=phase,active_jobs=[]);write(A/'后半进度.json',progress)
print(json.dumps({k:v for k,v in result.items() if k!='frozen_manifests_unchanged'},ensure_ascii=False))
